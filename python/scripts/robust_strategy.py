# what the forecast is worth, three ways, for one horizon and one weight rule:
#   1. the cutoff view: forward hedged move by signal strength (the lecture's sorted-signal curve)
#   2. a standalone btc-hedged trade, both legs at the touch, under every binance fee tier
#   3. a timing aid: a desk already holding hedged alt inventory waits h minutes instead of unwinding now
# usage: python python/scripts/robust_strategy.py --h 60 --variant ridge --cutoff 2 [--split select walk_forward]
#        [--features gap60 gap15 own_ema3 --tag core]   a reduced feature set, kept under its own tag
#        the 2025 holdout needs --split holdout and NOTSET_HOLDOUT=1, once, after the spec is frozen
import argparse
import json
import os
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from notset import io, plot  # noqa: E402
from notset.config import FOLLOWERS, ROOT, paths  # noqa: E402
from notset.eval import registry  # noqa: E402
from notset.eval.robust import SIGNS, add_target, fwd_bps, ic_stats, pooled_ic, scoring_target, walk_forward_multi, zscore  # noqa: E402
from notset.eval.tickets import fixed_hedged_tickets  # noqa: E402
from notset.features import build as fb  # noqa: E402
from notset.features.base import live  # noqa: E402

BTC = "BTCUSDT"
SPLITS = {"select": {"data": ("2023-01-01", "2023-12-31"), "test": ("2023-03-02", "2023-12-31")},
          "walk_forward": {"data": ("2023-11-01", "2024-12-31"), "test": ("2024-01-01", "2024-12-31")},
          "holdout": {"data": ("2024-11-01", "2025-11-25"), "test": ("2025-01-01", "2025-11-25")}}
LABEL = {"select": "2023 (chosen on)", "walk_forward": "2024 (checked on)", "holdout": "2025 (held out)"}
CUTS = [0, 0.5, 1, 1.5, 2, 2.5, 3, 4]
FEATURES = list(SIGNS)
WF = {"window_days": 60, "test_days": 7, "alpha": 1.0, "target_clip": 5.0, "shrink": 0.5, "cap_mult": 1.5}
INK, MUTED = "#191919", "#666666"
LONG, SHORT = "#257de0", "#f47230"
CAPITAL = 100_000.0


def out_dir(kind):
    p = paths()["output"] / kind
    p.mkdir(parents=True, exist_ok=True)
    return p


def quotes(d0, d1):
    # touch quotes for the three alts and btc, and where they are usable (live bar, ordered book)
    l1 = io.panel("l1bar", FOLLOWERS + [BTC], d0, d1, ["close_mid", "close_bid", "close_ask"])
    mid, bid, ask = l1["close_mid"], l1["close_bid"], l1["close_ask"]
    ok = live(mid, l1["carryover"]) & np.isfinite(mid) & np.isfinite(bid) & np.isfinite(ask)
    ok &= (bid > 0) & (ask >= bid) & (mid >= bid) & (mid <= ask)
    return mid, bid, ask, ok


def day_ratio_ci(v, days, n=2000, seed=42, block=7):
    # mean over signalled decisions; whole days are resampled in blocks, so a busy day counts once
    g = pd.DataFrame({"v": np.asarray(v, dtype=float), "d": np.asarray(days)}).dropna().groupby("d")["v"].agg(["sum", "count"])
    if len(g) < 2 * block:
        return np.nan, np.nan, np.nan
    s, c = g["sum"].to_numpy(), g["count"].to_numpy()
    idx = np.lib.stride_tricks.sliding_window_view(np.arange(len(g)), block)
    rng = np.random.default_rng(seed)
    pick = idx[rng.integers(0, len(idx), size=(n, int(np.ceil(len(g) / block))))].reshape(n, -1)[:, :len(g)]
    boot = s[pick].sum(axis=1) / c[pick].sum(axis=1)
    return float(boot.std()), float(np.quantile(boot, 0.025)), float(np.quantile(boot, 0.975))


def summarize(v, days, total):
    v = pd.Series(np.asarray(v, dtype=float))
    ok = v.notna().to_numpy()
    v, days = v[ok], np.asarray(days)[ok]
    if len(v) < 30:
        return {"n": len(v)}
    se, lo, hi = day_ratio_ci(v, days)
    return {"n": len(v), "share_of_decisions": len(v) / total, "per_day": len(v) / max(len(np.unique(days)), 1),
            "mean_bps": v.mean(), "median_bps": v.median(), "sd_bps": v.std(), "hit": (v > 0).mean(),
            "se": se, "lo": lo, "hi": hi, "t": v.mean() / se if se else np.nan}


def wait_values(mid, bid, ask, ok, beta, j, h, delay=1):
    # a desk long the alt and short beta x btc unwinds by selling the alt at the bid and buying btc at the ask.
    # value of doing that h minutes later instead of now, bps of alt notional. fees are paid either way
    def at(x, k):
        return x.shift(-k)
    good = (ok[j] & ok[BTC])
    good = good.shift(-delay, fill_value=False) & good.shift(-delay - h, fill_value=False)
    a0, b0 = at(mid[j], delay), at(mid[BTC], delay)
    wl = (at(bid[j], delay + h) - at(bid[j], delay)) / a0 - beta[j] * (at(ask[BTC], delay + h) - at(ask[BTC], delay)) / b0
    ws = -(at(ask[j], delay + h) - at(ask[j], delay)) / a0 + beta[j] * (at(bid[BTC], delay + h) - at(bid[BTC], delay)) / b0
    return 1e4 * wl.where(good), 1e4 * ws.where(good)


def run_split(split, h, variant, cutoff, fees, features, tag):
    sp = SPLITS[split]
    hold = split == "holdout"
    if hold and os.environ.get("NOTSET_HOLDOUT") != "1":
        raise PermissionError("the 2025 holdout is opened once, on purpose, after the spec is frozen")
    d = fb.dataset("features", *sp["data"], beta_days=7, hedge="btc", horizons=(5, 15, 60))
    add_target(d, h)
    fcp = out_dir("robust") / f"fc_{split}_h{h}{tag}.pkl"
    spec = {"features": list(features), "h": h, **WF}
    if fcp.exists():
        side = fcp.with_suffix(".json")
        if side.exists() and json.loads(side.read_text()) != spec:
            raise ValueError(f"{fcp.name} was built with a different spec: use another --tag")
        f = pd.read_pickle(fcp)[variant]
    else:
        f = walk_forward_multi(d, features, f"y{h}", *sp["test"], holdout=hold, **WF)[0]
        f.to_pickle(fcp)
        fcp.with_suffix(".json").write_text(json.dumps(spec))
        f = f[variant]
    # the forecast scored the same way as the trade is timed: against the move after a one-bar delay,
    # nothing centred on the day (causal ic), with the same signal a day late as the placebo
    col = scoring_target(d, h)
    fic = ic_stats(pooled_ic(f, d, col))
    fic["placebo"] = float(pooled_ic(f, d, col, shift_days=1).mean())
    mid, bid, ask, ok = quotes(*sp["data"])
    clock = mid.index
    z = zscore(f.dropna()).reindex(clock)
    e = d["e"].unstack("sym").reindex(clock)
    ebook = d["e_book"].unstack("sym").reindex(clock)
    beta = d["beta"].unstack("sym").reindex(clock)
    t0, t1 = pd.Timestamp(sp["test"][0]), pd.Timestamp(sp["test"][1]) + pd.Timedelta(days=1)
    grid = (clock >= t0) & (clock + pd.Timedelta(minutes=1 + h) < t1) & (clock.minute % 5 == 0)
    days = np.asarray((clock - pd.Timedelta(minutes=1)).date)
    half = np.where(pd.DatetimeIndex(clock - pd.Timedelta(minutes=1)).month <= 6, "H1", "H2")
    pay = fwd_bps(e, h, delay=1)

    # 1. cutoff view, mid to mid: the forward hedged move, signed by the forecast, by |z| threshold
    edge, raw = [], []
    for j in FOLLOWERS + ["all"]:
        cols = FOLLOWERS if j == "all" else [j]
        zz = np.concatenate([z[c].to_numpy()[grid] for c in cols])
        pp = np.concatenate([pay[c].to_numpy()[grid] for c in cols])
        dd = np.concatenate([days[grid] for _ in cols])
        hh = np.concatenate([half[grid] for _ in cols])
        use = np.isfinite(zz) & np.isfinite(pp)
        zz, pp, dd, hh = zz[use], pp[use], dd[use], hh[use]
        if j == "all":
            raw = pd.DataFrame({"z": zz, "pay": pp, "day": dd, "half": hh})
        for part in ["year", "H1", "H2"]:
            m0 = np.ones(len(zz), bool) if part == "year" else hh == part
            for c in CUTS:
                for side, m, sgn in [("long", zz >= c, 1.0), ("short", (zz <= -c) if c else (zz < 0), -1.0),
                                     ("both", np.abs(zz) >= c, np.sign(zz))]:
                    mm = m & m0
                    v = (sgn * pp)[mm]
                    edge.append({"split": split, "sym": j, "part": part, "side": side, "cutoff": c, **summarize(v, dd[mm], m0.sum())})
    edge = pd.DataFrame(edge)

    # quintile landing, the capstone's second and third objectives, as a diagnostic only
    q = raw.assign(pq=pd.qcut(raw.z, 5, labels=False), rq=pd.qcut(raw["pay"], 5, labels=False))
    land = pd.crosstab(q.pq, q.rq, normalize="index")
    landing = {"top_lands_top": land.loc[4, 4], "top_lands_bottom": land.loc[4, 0], "bottom_lands_bottom": land.loc[0, 0],
               "bottom_lands_top": land.loc[0, 4], "travel": float((q.pq - q.rq).abs().mean()), "travel_by_chance": 1.6}
    bins = raw.assign(b=pd.qcut(raw.z, 20, labels=False)).groupby("b").agg(z=("z", "mean"), bps=("pay", "mean"), n=("pay", "size"))

    # 2. standalone hedged trade, each side as its own schedule so one never blocks the other:
    #    enter one bar after the decision at the touch on both legs, hold h minutes, one ticket per coin
    settings = {"end": sp["test"][1], "entry_delay_minutes": 1, "hold_minutes": h, "capital_usd": CAPITAL, "taker_fee_bps": 5.0}
    cal = pd.date_range(t0, t1 - pd.Timedelta(days=1), freq="D").date
    zz = z[FOLLOWERS]
    tiers, daily, tickets, be = [], {}, {}, {}
    for side in ["long", "short"]:
        w = ((zz >= cutoff) * 1.0 if side == "long" else (zz <= -cutoff) * -1.0).where(zz.notna())
        tk, _ = fixed_hedged_tickets(w, zz, beta[FOLLOWERS], mid, bid, ask, ok, np.flatnonzero(grid), FOLLOWERS, settings)
        tk["alt_notional"] = tk.entry_gross_notional / (1 + tk.beta.abs())
        tk["day"] = (tk.exit_time - pd.Timedelta(minutes=1)).dt.date
        tickets[side] = tk
        # fee per side at which this side breaks even: net is linear in the fee
        be[side] = 1e4 * tk.after_spread_pnl.sum() / tk.transaction_notional.sum() if len(tk) else np.nan
        for name, fee in [("no fees", 0.0)] + [(t["name"], t["taker_bps"]) for t in fees["tiers"]]:
            net = tk.after_spread_pnl - fee * 1e-4 * tk.transaction_notional
            dn = net.groupby(tk.day).sum().reindex(cal, fill_value=0.0)
            daily[(side, name)] = dn
            curve = dn.cumsum()
            tiers.append({"split": split, "side": side, "tier": name, "taker_bps": fee, "trades": len(tk), "gross_usd": tk.gross_pnl.sum(),
                          "spread_usd": (tk.entry_spread_cost + tk.exit_spread_cost).sum(), "fees_usd": (fee * 1e-4 * tk.transaction_notional).sum(),
                          "net_usd": net.sum(), "sharpe": np.sqrt(365) * dn.mean() / dn.std() if dn.std() > 0 else np.nan,
                          "max_drawdown_usd": (curve.cummax().clip(lower=0) - curve).max(),
                          "gross_bps_per_trip": 1e4 * tk.gross_pnl.sum() / tk.alt_notional.sum(),
                          "net_bps_per_trip": 1e4 * net.sum() / tk.alt_notional.sum(), "win_rate": (net > 0).mean(),
                          "turnover_30d_usd": tk.transaction_notional.sum() / len(cal) * 30})
    tiers = pd.DataFrame(tiers)
    tk = tickets["long"]

    # 3. timing aid, at the touch: wait h minutes when the forecast says the spread will move the desk's way
    timing, events = [], {}
    for j in FOLLOWERS:
        wl, ws = wait_values(mid, bid, ask, ok, beta, j, h)
        zj = z[j].to_numpy()
        for side, v, m in [("long inventory", wl.to_numpy(), zj >= cutoff), ("short inventory", ws.to_numpy(), zj <= -cutoff)]:
            for part in ["year", "H1", "H2"]:
                p = grid & (True if part == "year" else half == part)
                sig = summarize(v[p & m], days[p & m], np.isfinite(v[p]).sum())
                base = np.nanmean(v[p])
                timing.append({"split": split, "sym": j, "part": part, "side": side, "cutoff": cutoff, "wait_always_bps": base, **sig})
            events[(j, side)] = np.flatnonzero(grid & m & np.isfinite(v))
    timing = pd.DataFrame(timing)
    # pooled over the three coins, both sides: every signalled decision counts once
    pooled = []
    for side in ["long inventory", "short inventory"]:
        vs, ds = [], []
        for j in FOLLOWERS:
            wl, ws = wait_values(mid, bid, ask, ok, beta, j, h)
            v = (wl if side.startswith("long") else ws).to_numpy()
            m = grid & ((z[j].to_numpy() >= cutoff) if side.startswith("long") else (z[j].to_numpy() <= -cutoff))
            vs.append(v[m]); ds.append(days[m])
        pooled.append({"split": split, "sym": "all", "part": "year", "side": side, "cutoff": cutoff,
                       **summarize(np.concatenate(vs), np.concatenate(ds), 3 * grid.sum())})
    timing = pd.concat([timing, pd.DataFrame(pooled)], ignore_index=True)

    # the average path of the hedged spread around a signal, relative to the bar the desk would act on
    ks = np.arange(-60, h + 61, 5)
    study = []
    for side in ["long inventory", "short inventory"]:
        paths_, evd = [], []
        for j in FOLLOWERS:
            c = ebook[j].fillna(0).cumsum().to_numpy()
            ev = events[(j, side)]
            ev = ev[(ev + ks.min() + 1 >= 0) & (ev + ks.max() + 1 < len(c))]
            paths_.append(1e4 * (c[ev[:, None] + 1 + ks[None, :]] - c[ev + 1][:, None]))
            evd.append(days[ev])
        pm, evd = np.vstack(paths_), np.concatenate(evd)
        se = [day_ratio_ci(pm[:, i], evd)[0] if ks[i] else 0.0 for i in range(len(ks))]
        study.append(pd.DataFrame({"split": split, "side": side, "k": ks, "mean_bps": pm.mean(axis=0), "se_bps": se,
                                   "events": len(pm), "event_days": len(np.unique(evd))}))
    study = pd.concat(study, ignore_index=True)

    registry.append({"run_id": registry.new_id(f"robust_strategy_{split}_h{h}{tag}_{variant}_c{cutoff:g}"), "experiment": "robust_strategy",
                     "split": {"select": "select", "walk_forward": "previously_inspected_2024_development", "holdout": "holdout"}[split],
                     "dates": {"start": sp["test"][0], "end": sp["test"][1]}, "followers": FOLLOWERS, "horizon_bars": h,
                     "features": features,
                     "settings": {"variant": variant, "cutoff": cutoff, "hold_minutes": h, "entry_delay_minutes": 1,
                                  "decision_interval_minutes": 5, "capital_usd": CAPITAL, "hedge": "btc beta at decision, fixed",
                                  "zscore": "forecast minus trailing 7d mean, over trailing 7d sd, one bar lag"},
                     "metrics": {"forecast_causal_ic": {k: fic[k] for k in ["ic_mean", "t", "pos_days", "first_half", "second_half", "placebo"]},
                                 "standalone_regular": {sd: tiers[(tiers.side == sd) & (tiers.tier == fees["typical"])].iloc[0][["trades", "gross_usd", "net_usd", "sharpe", "net_bps_per_trip"]].to_dict() for sd in ["long", "short"]},
                                 "breakeven_fee_bps_per_side": be,
                                 "timing_pooled": {r.side: {"mean_bps": r.mean_bps, "lo": r.lo, "hi": r.hi, "t": r.t, "hit": r.hit, "n": r.n}
                                                   for r in timing[timing.sym == "all"].itertuples()},
                                 "edge_at_cutoff": {r.side: {"mean_bps": r.mean_bps, "t": r.t, "n": r.n} for r in
                                                    edge[(edge.sym == "all") & (edge.part == "year") & (edge.cutoff == cutoff)].itertuples()},
                                 "landing": landing},
                     "status": "ok", "verdict": "n/a", "notes": "mid-to-mid edge table, touch-fill tickets, touch-fill wait values; day-block intervals run about 10% narrow (audit)"})
    return {"ic": fic, "edge": edge, "bins": bins.assign(split=split).reset_index(), "landing": landing, "tiers": tiers, "daily": daily,
            "breakeven": be, "timing": timing, "study": study, "raw": raw, "tickets": tk}


def fig_sorted(res, name):
    # the lecture's chart: sort by signal, add up what followed. flat stretches earn nothing
    plot.style()
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ramp = ["#84b9f3", "#519ced", "#1757ac", "#0e3d7e", "#f47230", "#b8501a"]
    k = 0
    for split, r in res.items():
        for hf in ["H1", "H2"]:
            s = r["raw"][r["raw"].half == hf].sort_values("z")
            y = s["pay"].cumsum().to_numpy() / len(s)
            step = max(len(s) // 4000, 1)
            ax.plot(s.z.to_numpy()[::step], y[::step], color=ramp[k], lw=1.5)
            ax.annotate(f"{LABEL[split][:4]} {hf}", (s.z.to_numpy()[-1], y[-1]), xytext=(4, 0), textcoords="offset points",
                        va="center", fontsize=7, color=INK)
            k += 1
    ax.axhline(0, color=MUTED, lw=0.6)
    ax.set_xlim(-6, 6.9)
    ax.set_xlabel("forecast strength z (forecast over its own trailing 7-day sd)")
    ax.set_ylabel("running sum of the next move, bps per decision")
    h = name.split("_")[0]
    ax.set_title(f"Sorted by signal: where the {h}-minute hedged move comes from (three coins pooled)", loc="left", color=INK)
    return plot.save(fig, f"robust_sorted_signal_h{name}")


def fig_edge(res, name, fees, cutoff, h):
    # edge by cutoff against what a round trip costs: the gap is why the trade cannot stand alone
    plot.style()
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    for split, r in res.items():
        e = r["edge"][(r["edge"].sym == "all") & (r["edge"].part == "year")]
        for side, col in [("long", LONG), ("short", SHORT)]:
            s = e[e.side == side].sort_values("cutoff")
            ls = "-" if split == "select" else (0, (4, 2))
            ax.plot(s.cutoff, s.mean_bps, color=col, lw=1.8, ls=ls, marker="o", ms=4)
            ax.annotate(f"{side} side, {LABEL[split][:4]}", (s.cutoff.iloc[-1], s.mean_bps.iloc[-1]), xytext=(5, 0),
                        textcoords="offset points", va="center", fontsize=7, color=INK)
    tk = pd.concat([r["tickets"] for r in res.values()])
    typ = next(t for t in fees["tiers"] if t["name"] == fees["typical"])
    if len(tk):
        spread = 1e4 * (tk.entry_spread_cost + tk.exit_spread_cost).sum() / tk.alt_notional.sum()
        trip = 1e4 * tk.transaction_notional.sum() / tk.alt_notional.sum()  # dollars traded per dollar of alt, both legs, in and out
        for t in fees["tiers"]:
            cost = spread + t["taker_bps"] * 1e-4 * trip
            ax.axhline(cost, color=INK if t is typ else MUTED, lw=1.4 if t is typ else 0.5, alpha=1 if t is typ else 0.45)
        ax.text(0.02, spread + typ["taker_bps"] * 1e-4 * trip, f" round-trip cost, {typ['name']} tier ({typ['taker_bps']:g} bps a side, both legs) ",
                va="bottom", fontsize=7.5, color=INK)
        lowest = fees["tiers"][-1]
        ax.text(0.02, spread + lowest["taker_bps"] * 1e-4 * trip, f" {lowest['name']} ({lowest['taker_bps']:g} bps) ", va="top", fontsize=7, color=MUTED)
    ax.axhline(0, color=MUTED, lw=0.6)
    ax.axvline(cutoff, color=MUTED, lw=0.8, ls=(0, (3, 3)))
    ax.margins(x=0.14)
    ax.set_xlabel("cutoff: act only when |z| is at least this")
    ax.set_ylabel(f"mean hedged move over the next {h} min, bps")
    ax.set_title(f"What a signal earns before costs, by cutoff, against what a round trip costs ({h}-minute hold)", loc="left", color=INK)
    return plot.save(fig, f"robust_edge_by_cutoff_h{name}")


def fig_fees(res, tag, fees, cutoff, h):
    # one curve per fee tier, the tier we would actually pay drawn as the result
    plot.style()
    fig, ax = plt.subplots(figsize=(9.5, 5))
    names = ["no fees"] + [t["name"] for t in fees["tiers"]]
    ends, x_all = {}, None
    for name in names:
        s = pd.concat([r["daily"][("long", name)] for r in res.values()])
        curve = s.cumsum()
        x = pd.to_datetime(pd.Series(curve.index)).values
        typ = name == fees["typical"]
        ax.plot(x, curve.values, color=INK if typ else ("#84b9f3" if name != "no fees" else MUTED), lw=2.4 if typ else 0.9,
                ls=(0, (4, 2)) if name == "no fees" else "-", zorder=3 if typ else 2)
        ends[name] = (x[-1], curve.values[-1])
    lo, hi = ax.get_ylim()
    gap, last = 0.045 * (hi - lo), None
    for name, (x, y) in sorted(ends.items(), key=lambda kv: kv[1][1]):
        y2 = y if last is None or y - last >= gap else last + gap
        last = y2
        fee = 0.0 if name == "no fees" else next(t["taker_bps"] for t in fees["tiers"] if t["name"] == name)
        lab = "before fees" if name == "no fees" else f"{name}, {fee:g} bps"
        ax.annotate(lab + ("  <- the tier we would pay" if name == fees["typical"] else ""), (x, y2), xytext=(5, 0),
                    textcoords="offset points", va="center", fontsize=7.5, color=INK,
                    fontweight="bold" if name == fees["typical"] else "normal")
    for split in list(res)[1:]:
        ax.axvline(pd.Timestamp(SPLITS[split]["test"][0]), color=MUTED, lw=0.8, ls=(0, (3, 3)))
    ax.axhline(0, color=MUTED, lw=0.6)
    ax.margins(x=0.24)
    ax.set_ylabel(f"cumulative P&L after spreads and fees, USD on ${CAPITAL:,.0f}")
    ax.set_title(f"Buy the laggard, hedge with BTC: P&L under each Binance futures fee tier ({h}-minute hold, z >= {cutoff:g})", loc="left", color=INK)
    return plot.save(fig, f"robust_fee_tiers_h{tag}")


def fig_study(res, name, cutoff, h):
    # the intuition picture: the average hedged spread before and after a signal
    plot.style()
    n = len(res)
    fig, axes = plt.subplots(1, n, figsize=(5.2 * n, 4.4), sharey=True, squeeze=False)
    for ax, (split, r) in zip(axes[0], res.items()):
        for side, col, lab in [("long inventory", LONG, "alt fell behind BTC (z >= cutoff)"), ("short inventory", SHORT, "alt ran ahead of BTC (z <= -cutoff)")]:
            s = r["study"][r["study"].side == side]
            ax.plot(s.k, s.mean_bps, color=col, lw=1.8, label=lab)
            ax.fill_between(s.k, s.mean_bps - 2 * s.se_bps, s.mean_bps + 2 * s.se_bps, color=col, alpha=0.15, lw=0)
        ax.axvline(0, color=MUTED, lw=0.8, ls=(0, (3, 3)))
        ax.axvline(h, color=MUTED, lw=0.8, ls=(0, (3, 3)))
        ax.axhline(0, color=MUTED, lw=0.6)
        ax.set_title(LABEL[split], loc="left", color=INK)
        ax.set_xlabel("minutes from the bar the desk can act on")
    axes[0, 0].legend(loc="lower right", fontsize=8)  # the two paths end too close together to label at the line ends
    axes[0, 0].set_ylabel("alt minus beta x BTC, bps, relative to the signal")
    fig.suptitle(f"The alt's move against Bitcoin before and after a signal (|z| >= {cutoff:g}, three coins, band = 2 s.e. from day blocks)",
                 x=0.01, ha="left", fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    return plot.save(fig, f"robust_event_study_h{name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--h", type=int, default=60)
    ap.add_argument("--variant", default="ridge")
    ap.add_argument("--cutoff", type=float, default=2.0)
    ap.add_argument("--split", nargs="+", default=["select", "walk_forward"], choices=list(SPLITS))
    ap.add_argument("--features", nargs="+", default=FEATURES, choices=FEATURES)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    if "holdout" in a.split and os.environ.get("NOTSET_HOLDOUT") != "1":
        raise PermissionError("the 2025 holdout is opened once, on purpose, after the spec is frozen")
    fees = yaml.safe_load((ROOT / "config" / "fees_binance_usdm.yaml").read_text())
    if (a.features == FEATURES) != (a.tag == ""):
        raise ValueError("a reduced feature set needs a --tag, the full set must not have one")
    ftag = f"_{a.tag}" if a.tag else ""
    res = {s: run_split(s, a.h, a.variant, a.cutoff, fees, a.features, ftag) for s in a.split}
    tab, tag = out_dir("tables"), f"h{a.h}{ftag}_{a.variant}_c{a.cutoff:g}" + ("_holdout" if "holdout" in a.split else "")
    for key in ["edge", "bins", "tiers", "timing", "study"]:
        pd.concat([r[key] for r in res.values()], ignore_index=True).to_csv(tab / f"robust_{key}_{tag}.csv", index=False)
    pd.DataFrame({s: r["landing"] for s, r in res.items()}).to_csv(tab / f"robust_landing_{tag}.csv")
    name = f"{a.h}{ftag}"
    for f in [fig_sorted(res, name), fig_edge(res, name, fees, a.cutoff, a.h), fig_fees(res, name, fees, a.cutoff, a.h), fig_study(res, name, a.cutoff, a.h)]:
        print(f)

    pd.set_option("display.width", 230)
    for s, r in res.items():
        e = r["edge"][(r["edge"].part == "year")]
        print(f"\n== {LABEL[s]}: forecast causal ic mean {r['ic']['ic_mean']:.4f} t {r['ic']['t']:.1f} days>0 {r['ic']['pos_days']:.2f} "
              f"halves {r['ic']['first_half']:.4f}/{r['ic']['second_half']:.4f} placebo {r['ic']['placebo']:+.4f}   features: {' '.join(a.features)}")
        print(f"\n== {LABEL[s]}: mean hedged move over {a.h} min by cutoff, bps (mid to mid). rows side/cutoff, cols coin")
        print(e.pivot_table(index=["side", "cutoff"], columns="sym", values="mean_bps").round(2).to_string())
        print("   t, pooled:", e[e.sym == "all"].set_index(["side", "cutoff"]).t.round(1).to_dict())
        hf = r["edge"][(r["edge"].sym == "all") & (r["edge"].cutoff == a.cutoff)]
        print("   by half-year at the cutoff:", hf.set_index(["side", "part"]).mean_bps.round(2).to_dict())
        print(f"   quintile landing: {({k: round(v, 3) for k, v in r['landing'].items()})}")
        for sd in ["long", "short"]:
            t = r["tiers"][r["tiers"].side == sd].set_index("tier")
            print(f"\n   standalone hedged trade, {sd} side, |z| >= {a.cutoff:g}: break-even fee {r['breakeven'][sd]:.2f} bps a side; "
                  f"30-day volume ${t.turnover_30d_usd.iloc[0]:,.0f} on ${CAPITAL:,.0f}")
            show = t if sd == "long" else t.loc[["no fees", fees["typical"]]]
            print(show[["taker_bps", "trades", "gross_usd", "spread_usd", "fees_usd", "net_usd", "sharpe", "max_drawdown_usd", "gross_bps_per_trip", "net_bps_per_trip", "win_rate"]].round(2).to_string())
        tm = r["timing"][r["timing"].part == "year"]
        print(f"\n   timing aid: value of waiting {a.h} min when signalled, bps of alt notional, at the touch")
        print(tm[["sym", "side", "n", "share_of_decisions", "mean_bps", "lo", "hi", "t", "hit", "sd_bps", "wait_always_bps"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
