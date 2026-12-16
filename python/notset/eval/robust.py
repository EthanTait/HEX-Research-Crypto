# in-sample feature checks, constrained weights and the cutoff curve (the five checks from the
# jpm capstone, on minute bars). 2025 is refused here unless the holdout is opened on purpose
import os

import numpy as np
import pandas as pd
from scipy.optimize import nnls
from sklearn.linear_model import Ridge

from ..config import BARS_PER_DAY
from .metrics import daily_rank_ic
from .walkforward import HOLDOUT_START, standardize

# check 1: direction and reason, registered from the 2023 survey (d6) before any 2024 number
SIGNS = {"btc_ema3_15": 1, "gap15": -1, "gap60": -1, "own_ema3": -1, "tib": -1, "tib_diff": -1, "btc_vol": 1}
REASON = {
    "btc_ema3_15": "btc just moved, the alt has not fully followed yet",
    "gap15": "alt ahead of its btc-implied path gives it back, behind catches up (15 min)",
    "gap60": "same catch-up, over the last hour",
    "own_ema3": "the alt's own last move partly bounces back",
    "tib": "one-sided taker flow pushes price past fair, then it reverts",
    "tib_diff": "alt flow in excess of btc flow is the idiosyncratic part of that push",
    "btc_vol": "no directional story: a conditioning variable, sign taken from 2023 only",
}


def block_ci(x, stat="mean", block=7, n=2000, seed=42):
    # moving-block bootstrap over days: adjacent days are dependent, one day = one observation
    x = np.asarray(pd.Series(x).dropna(), dtype=float)
    if len(x) < 2 * block:
        return np.nan, np.nan, np.nan
    win = np.lib.stride_tricks.sliding_window_view(x, block)
    rng = np.random.default_rng(seed)
    k = int(np.ceil(len(x) / block))
    draw = win[rng.integers(0, len(win), size=(n, k))].reshape(n, -1)[:, :len(x)]
    boot = draw.mean(axis=1) if stat == "mean" else np.median(draw, axis=1)
    return float(boot.std()), float(np.quantile(boot, 0.025)), float(np.quantile(boot, 0.975))


def ic_stats(ic):
    # mean ic is the slope of the cumulative-ic line. cum_r2 and months_right describe that line and
    # are not tests: a pure-noise ic with a small mean already scores high on both (audit, 2026-12-14).
    # evidence is t (day blocks) and agreement across halves, years and coins
    ic = ic.dropna()
    if len(ic) < 30:
        return {"days": len(ic)}
    se, lo, hi = block_ci(ic)
    cum = ic.cumsum().to_numpy()
    t = np.arange(1, len(cum) + 1)
    months = ic.groupby(pd.to_datetime(pd.Series(ic.index, index=ic.index)).dt.to_period("M")).mean()
    half = len(ic) // 2
    return {"days": len(ic), "ic_mean": ic.mean(), "ic_median": ic.median(), "se": se, "t": ic.mean() / se,
            "lo": lo, "hi": hi, "pos_days": (ic > 0).mean(), "months_right": (months > 0).mean(),
            "cum_r2": np.corrcoef(t, cum)[0, 1] ** 2, "first_half": ic.iloc[:half].mean(), "second_half": ic.iloc[half:].mean()}


def to_long(w, index):
    # a wide (ts_end x coin) frame back onto the panel's (ts_end, sym) rows
    return pd.concat({j: w[j] for j in w.columns}, names=["sym", "ts_end"]).swaplevel().reindex(index)


def add_target(d, h):
    # y_h from the panel's own e and sigma_e, so a longer horizon needs no rebuild of the cache
    col = f"y{h}"
    if col in d:
        return d
    e, sig = d["e"].unstack("sym"), d["sigma_e"].unstack("sym")
    d[col] = to_long(e[::-1].rolling(h, min_periods=h).sum()[::-1].shift(-1) / sig, d.index)
    return d


def scoring_target(d, h, delay=1, clip=5.0):
    # what a signal is scored against: the hedged move over the h bars after a one-bar delay (the first
    # bar a desk can act on), in units of trailing vol x sqrt(h), clipped. nothing is centred on the day
    col = f"s{h}"
    if col not in d:
        e, sig = d["e"].unstack("sym"), d["sigma_e"].unstack("sym")
        y = e[::-1].rolling(h, min_periods=h).sum()[::-1].shift(-1 - delay) / (sig * np.sqrt(h))
        d[col] = to_long(y.clip(-clip, clip), d.index)
    return col


def causal_ic(x, y, dates, min_obs=30):
    # daily correlation with nothing centred on the day itself: sum(xy) / sqrt(sum(x^2) sum(y^2)).
    # the within-day spearman subtracts each day's own means, and for a trailing sum scored against a
    # forward sum that alone leaves about sqrt(a*h)/1440 a day with nothing to forecast: the audit's
    # sign-flipped world gave gap60 +0.025 pooled and +0.05 per coin at h=60. here x must already be
    # standardized on past data and y scaled by past vol, so the null expectation is zero
    df = pd.DataFrame({"x": np.asarray(x, dtype=float), "y": np.asarray(y, dtype=float), "d": np.asarray(dates)}).dropna()
    df["xy"], df["xx"], df["yy"] = df.x * df.y, df.x**2, df.y**2
    a = df.groupby("d").agg(n=("xy", "size"), xy=("xy", "sum"), xx=("xx", "sum"), yy=("yy", "sum"))
    a = a[a.n >= min_obs]
    ic = a.xy / np.sqrt(a.xx * a.yy)
    ic.name = "ic"
    return ic.dropna()


def cap_shares(w, cap):
    # nonnegative shares that sum to 1, none above cap: clip, hand the excess to the rest, repeat
    w = np.clip(np.asarray(w, dtype=float), 0, None)
    s = w / w.sum() if w.sum() > 0 else np.full(len(w), 1 / len(w))
    for _ in range(len(s)):
        over = s > cap + 1e-12
        if not over.any():
            break
        excess = (s[over] - cap).sum()
        s[over] = cap
        free = s < cap - 1e-12
        s[free] += excess * (s[free] / s[free].sum() if s[free].sum() > 0 else 1 / free.sum())
    return s


def ridge_pos(x, y, lam):
    # ridge with every weight held to its registered sign (x already sign-adjusted): nnls on the
    # cholesky factor of x'x + lam, which is the same quadratic
    g = x.T @ x + lam * np.eye(x.shape[1])
    c = x.T @ (y - y.mean())
    L = np.linalg.cholesky(g)
    b, _ = nnls(L.T, np.linalg.solve(L, c))
    return b


VARIANTS = ["ridge", "ridge_pos", "capped", "equal"]


def walk_forward_multi(d, features, target, start, end, signs=SIGNS, window_days=60, test_days=7, purge_bars=None,
                       alpha=1.0, target_clip=5.0, shrink=0.5, cap_mult=1.5, holdout=False):
    # the d8 walk-forward with four ways of setting the weights on the same standardized features:
    #   ridge      free weekly refit (the model as it stands)
    #   ridge_pos  same refit, a weight can never take the wrong sign
    #   capped     ridge weights averaged over every refit so far, floored at 0, pulled halfway to
    #              equal, no feature above cap_mult x an equal share (the jpm capstone rule)
    #   equal      registered signs only, nothing fitted
    # the fit target is clipped at +/-5 trailing sd. at h=5 that trims a few crash minutes; at h=60 it
    # binds on about a third of rows and acts as a robust loss (the audit found the forecast unchanged
    # with a clip scaled by sqrt(h), and worse with none)
    h = int(target[1:])
    purge_bars = h if purge_bars is None else purge_bars
    if purge_bars < h:
        raise ValueError("purge must cover the target horizon")
    ts = d.index.get_level_values("ts_end")
    start, end = pd.Timestamp(start), pd.Timestamp(end) + pd.Timedelta(days=1)
    if end > HOLDOUT_START + pd.Timedelta(minutes=1) and not (holdout and os.environ.get("NOTSET_HOLDOUT") == "1"):
        raise PermissionError("2025 is the holdout: it needs holdout=True and NOTSET_HOLDOUT=1, once, after the spec is frozen")
    sg = np.array([signs[f] for f in features], dtype=float)
    k = len(features)
    out, wrows, hist = [], [], []
    t0 = start
    while t0 < end:
        t1 = min(t0 + pd.Timedelta(days=test_days), end)
        fit = (ts >= t0 - pd.Timedelta(days=window_days)) & (ts < t0 - pd.Timedelta(minutes=purge_bars))
        tr = d.loc[fit, features + [target]].dropna()
        te = d.loc[(ts >= t0) & (ts < t1), features]
        if len(tr) < BARS_PER_DAY or te.empty:
            t0 = t1
            continue
        xtr, xte = standardize(tr[features], te)
        ytr = (tr[target].clip(-target_clip, target_clip) if target_clip else tr[target]).values
        m = Ridge(alpha=alpha * len(xtr)).fit(xtr.values, ytr)
        bpos = ridge_pos(xtr.values * sg, ytr, alpha * len(xtr))
        hist.append(m.coef_ * sg)  # sign-adjusted: positive means the registered direction
        avg = cap_shares(np.mean(hist, axis=0), 1.0)
        capped = cap_shares(shrink / k + (1 - shrink) * avg, cap_mult / k)
        x = xte.fillna(0).values
        f = pd.DataFrame({"ridge": m.predict(x), "ridge_pos": x @ (sg * bpos), "capped": x @ (sg * capped),
                          "equal": x @ (sg / k)}, index=te.index)
        f[xte.isna().any(axis=1).values] = np.nan  # a missing feature means no forecast
        out.append(f)
        for name, w in [("ridge", m.coef_ * sg), ("ridge_pos", bpos), ("capped", capped)]:
            wrows.append({"refit": t0, "variant": name, **dict(zip(features, w))})
        t0 = t1
    return pd.concat(out), pd.DataFrame(wrows)


def weight_shares(w, features):
    # each refit's weights as shares of the total absolute weight, and how far they move per refit
    a = w[features].abs()
    s = a.div(a.sum(axis=1), axis=0)
    wrong = (w[features] < -1e-12).mean()
    return s.mean(), s.diff().abs().mean(), wrong


def wide_grid(x):
    # a (ts_end, sym) series on the full minute grid, one column per coin
    w = x.unstack("sym")
    return w.reindex(pd.date_range(w.index.min(), w.index.max(), freq="1min", name="ts_end"))


def zscore(f, days=7, min_obs=BARS_PER_DAY, demean=True):
    # how unusual the forecast is against its own trailing week, per coin, from bars up to t-1.
    # the mean comes off because a longer-horizon forecast carries a slow level (the intercept and
    # btc_vol): without it z sat below -2 a quarter of the time at h=60 and the signal was a standing short
    w = wide_grid(f)
    roll = w.rolling(days * BARS_PER_DAY, min_periods=min_obs)
    sd = roll.std().shift(1)
    return (w - (roll.mean().shift(1) if demean else 0.0)) / sd.where(sd > 0)


def trailing_z(x, clip=5.0, shift_days=0):
    # a (ts_end, sym) series against its own trailing week, clipped, back on its own rows.
    # shift_days moves the signal later by whole days: the placebo, which should score nothing
    z = zscore(x.dropna()).clip(-clip, clip)
    if shift_days:
        z = z.shift(shift_days * BARS_PER_DAY)
    return to_long(z, x.index)


def pooled_ic(f, d, col, shift_days=0):
    # daily causal ic of a signal against the scoring target, the three coins pooled
    f = f.dropna()
    return causal_ic(trailing_z(f, shift_days=shift_days), d.loc[f.index, col], d.loc[f.index, "date"])


def rank_ic(f, d, target):
    # the earlier headline metric (spearman inside each day), kept beside the causal one for continuity
    f = f.dropna()
    return daily_rank_ic(f, d.loc[f.index, target], d.loc[f.index, "date"])


def fwd_bps(e, h, delay=1):
    # hedged move in bps over the h bars after a one-bar delay: t+1+delay .. t+delay+h.
    # NaN if any bar in the window is masked, so nothing straddles a stale run
    return 1e4 * e[::-1].rolling(h, min_periods=h).sum()[::-1].shift(-1 - delay)
