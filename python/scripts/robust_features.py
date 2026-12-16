# the five feature checks, the horizon profile and four weight rules. in sample only:
# 2023 is where choices are made, 2024 is where they are checked. 2025 is never read here.
# every ic is the causal one (eval/robust.py causal_ic): the signal against its own trailing week, the
# hedged move after a one-bar delay in trailing-vol units, nothing centred on the day. the within-day
# rank ic used before is biased up at long horizons and is kept only as a side column for the forecast
# usage: python python/scripts/robust_features.py [--horizons 5 15 60 120] [--no-drop-one] [--smoke]
import argparse
import json
import sys
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from notset import plot  # noqa: E402
from notset.config import FOLLOWERS, paths  # noqa: E402
from notset.eval import registry  # noqa: E402
from notset.eval.robust import (REASON, SIGNS, VARIANTS, add_target, causal_ic, ic_stats, pooled_ic, rank_ic,  # noqa: E402
                                scoring_target, trailing_z, walk_forward_multi, weight_shares)
from notset.features import build as fb  # noqa: E402

SPLITS = {"select": {"data": ("2023-01-01", "2023-12-31"), "test": ("2023-03-02", "2023-12-31"), "lo": "2023-01-01"},
          "walk_forward": {"data": ("2023-11-01", "2024-12-31"), "test": ("2024-01-01", "2024-12-31"), "lo": "2024-01-01"}}
FEATURES = list(SIGNS)
WF = {"window_days": 60, "test_days": 7, "alpha": 1.0, "target_clip": 5.0, "shrink": 0.5, "cap_mult": 1.5}
# horizon is ordered, so one blue ramp light -> dark, not four hues
RAMP = {5: "#84b9f3", 15: "#519ced", 30: "#3b8be6", 60: "#257de0", 120: "#0e3d7e"}
INK, MUTED = "#191919", "#666666"


def out_dir(kind):
    p = paths()["output"] / kind
    p.mkdir(parents=True, exist_ok=True)
    return p


def feature_ics(d, horizons, lo):
    # checks 2 and 3: daily causal ic of each signed feature, per coin and pooled, per horizon
    keep = (d["date"] >= pd.Timestamp(lo).date()).to_numpy()
    sym = d.index.get_level_values("sym")
    masks = {"all": keep, **{j: keep & (sym == j) for j in FOLLOWERS}}
    z = {f: trailing_z(SIGNS[f] * d[f]).to_numpy() for f in FEATURES}  # the whole panel, so the first days have a past
    dates = d["date"].to_numpy()
    rows, series = [], {}
    for h in horizons:
        y = d[scoring_target(d, h)].to_numpy()
        for name, m in masks.items():
            for f in FEATURES:
                ic = causal_ic(z[f][m], y[m], dates[m])
                series[(h, f, name)] = ic
                rows.append({"h": h, "feature": f, "sym": name, **ic_stats(ic)})
    # check 4: is it distinct. pooled rank correlation on every 7th bar (bars a few minutes apart repeat)
    corr = d.loc[keep, FEATURES].dropna().iloc[::7].corr(method="spearman")
    return pd.DataFrame(rows), series, corr


def weights_stage(d, split, horizons, drop_one):
    # horizon profile and the four weight rules on the same walk-forward; forecasts kept for the strategy script
    sp = SPLITS[split]
    rows, wrows, drops, series = [], [], [], {}
    for h in horizons:
        t0 = time.time()
        col = scoring_target(d, h)
        f, w = walk_forward_multi(d, FEATURES, f"y{h}", *sp["test"], **WF)
        f.to_pickle(out_dir("robust") / f"fc_{split}_h{h}.pkl")
        (out_dir("robust") / f"fc_{split}_h{h}.json").write_text(json.dumps({"features": FEATURES, "h": h, **WF}))
        w.to_csv(out_dir("tables") / f"robust_weights_{split}_h{h}.csv", index=False)
        for v in VARIANTS:
            ic = pooled_ic(f[v], d, col)
            series[(h, v)] = ic
            row = {"split": split, "h": h, "variant": v, **ic_stats(ic)}
            row["placebo_ic_mean"] = float(pooled_ic(f[v], d, col, shift_days=1).mean())  # the same signal a day late
            row["rank_ic_median"] = float(rank_ic(f[v], d, f"y{h}").median())  # the old headline metric
            for j in FOLLOWERS:
                fj = f[v].xs(j, level="sym", drop_level=False)
                row[f"ic_mean_{j[:-4]}"] = float(pooled_ic(fj, d, col).mean())
            rows.append(row)
            if v != "equal":
                share, move, wrong = weight_shares(w[w.variant == v], FEATURES)
                for k in FEATURES:
                    wrows.append({"split": split, "h": h, "variant": v, "feature": k, "share": share[k],
                                  "move_per_refit": move[k], "wrong_sign_refits": wrong[k]})
        print(f"  {split} h={h}: {time.time() - t0:.0f}s", flush=True)
        if drop_one:
            # check 5: does it complement the rest. the free ridge without each feature in turn
            base = series[(h, "ridge")]
            for k in FEATURES:
                fk, _ = walk_forward_multi(d, [x for x in FEATURES if x != k], f"y{h}", *sp["test"], **WF)
                ick = pooled_ic(fk["ridge"], d, col)
                st = ic_stats((base - ick).dropna())
                drops.append({"split": split, "h": h, "dropped": k, "ic_without": float(ick.mean()),
                              "ic_with": float(base.mean()), "mean_daily_gain": st["ic_mean"], "t": st["t"]})
    return pd.DataFrame(rows), pd.DataFrame(wrows), pd.DataFrame(drops), series


def end_labels(ax, ends, fmt):
    # direct labels at the line ends, pushed apart so they never sit on each other
    lo, hi = ax.get_ylim()
    gap = 0.055 * (hi - lo)
    ys = []
    for key, (x, y) in sorted(ends.items(), key=lambda kv: kv[1][1]):
        y2 = y if not ys or y - ys[-1] >= gap else ys[-1] + gap
        ys.append(y2)
        ax.annotate(fmt(key), (x, y2), xytext=(4, 0), textcoords="offset points", va="center", fontsize=7, color=INK)


def fig_cum_ic(feat, model, horizons):
    # the stability picture: cumulative daily ic. the slope is the mean ic; a kink is a change of regime
    plot.style()
    fig, axes = plt.subplots(2, 4, figsize=(14, 6.4), sharex=True)
    names = FEATURES + ["model"]
    for ax, name in zip(axes.ravel(), names):
        ends = {}
        for h in horizons:
            parts = [(model[s][(h, "ridge")] if name == "model" else feat[s][(h, name, "all")]) for s in SPLITS]
            ic = pd.concat(parts).sort_index()
            cum = ic.cumsum()
            x = pd.to_datetime(pd.Series(cum.index)).values
            ax.plot(x, cum.values, color=RAMP[h], lw=1.6)
            ends[h] = (x[-1], cum.values[-1])
        ax.axvline(pd.Timestamp("2024-01-01"), color=MUTED, lw=0.8, ls=(0, (3, 3)))
        ax.axhline(0, color=MUTED, lw=0.6)
        end_labels(ax, ends, lambda h: f"{h} min")
        sign = "" if name == "model" else ("  (+)" if SIGNS[name] > 0 else "  (-)")
        ax.set_title(("seven-feature forecast" if name == "model" else name) + sign, loc="left", color=INK)
        ax.margins(x=0.16)
        ax.tick_params(labelsize=7)
        for lab in ax.get_xticklabels():
            lab.set_rotation(30)
    axes[0, 0].text(pd.Timestamp("2023-12-20"), axes[0, 0].get_ylim()[1], "chosen on 2023 ", ha="right", va="top", fontsize=7, color=MUTED)
    axes[0, 0].text(pd.Timestamp("2024-01-12"), axes[0, 0].get_ylim()[1], " checked on 2024", ha="left", va="top", fontsize=7, color=MUTED)
    fig.suptitle("Cumulative daily IC by forecast horizon: each feature in its registered direction, three coins pooled",
                 x=0.01, ha="left", fontsize=11, color=INK)
    fig.supylabel("cumulative daily IC (causal)", fontsize=9, color=INK)
    fig.tight_layout(rect=(0.01, 0, 1, 0.96))
    return plot.save(fig, "robust_cum_ic")


def fig_cum_ic_one(feat, model, h):
    # the slide version: one horizon, seven features plus the forecast, labelled at the line ends
    plot.style()
    fig, ax = plt.subplots(figsize=(9.5, 5))
    ends = {}
    for k, name in enumerate(FEATURES):
        ic = pd.concat([feat[s][(h, name, "all")] for s in SPLITS]).sort_index()
        cum = ic.cumsum()
        x = pd.to_datetime(pd.Series(cum.index)).values
        ax.plot(x, cum.values, color=plot.SERIES[k], lw=1.6)
        ends[name] = (x[-1], cum.values[-1])
    ic = pd.concat([model[s][(h, "ridge")] for s in SPLITS]).sort_index()
    x = pd.to_datetime(pd.Series(ic.index)).values
    ax.plot(x, ic.cumsum().values, color=INK, lw=2.2)
    ends["combined forecast"] = (x[-1], ic.cumsum().values[-1])
    ax.axvline(pd.Timestamp("2024-01-01"), color=MUTED, lw=0.8, ls=(0, (3, 3)))
    ax.axhline(0, color=MUTED, lw=0.6)
    ax.margins(x=0.2)
    end_labels(ax, ends, lambda n: n)
    top = ax.get_ylim()[1]
    ax.text(pd.Timestamp("2023-12-20"), top, "chosen on 2023 ", ha="right", va="top", fontsize=8, color=MUTED)
    ax.text(pd.Timestamp("2024-01-12"), top, " checked on 2024", ha="left", va="top", fontsize=8, color=MUTED)
    ax.set_ylabel("cumulative daily IC (causal)")
    ax.set_title(f"A steady slope is a stable signal: cumulative daily IC, {h}-minute horizon, three coins pooled", loc="left", color=INK)
    return plot.save(fig, f"robust_cum_ic_h{h}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--horizons", type=int, nargs="+", default=[5, 15, 60, 120])
    ap.add_argument("--no-drop-one", action="store_true")
    ap.add_argument("--smoke", action="store_true")  # a code check: nothing appended to the registry
    a = ap.parse_args()
    tab = out_dir("tables")
    feat, model, tabs = {}, {}, {k: [] for k in ["ic", "variants", "weights", "drops"]}
    for split, sp in SPLITS.items():
        t0 = time.time()
        d = fb.dataset("features", *sp["data"], beta_days=7, hedge="btc", horizons=(5, 15, 60))
        for h in a.horizons:
            add_target(d, h)
        ft, feat[split], corr = feature_ics(d, a.horizons, sp["lo"])
        ft.insert(0, "split", split)
        tabs["ic"].append(ft)
        corr.to_csv(tab / f"robust_feature_corr_{split}.csv")
        print(f"{split}: feature ics {time.time() - t0:.0f}s", flush=True)
        v, w, dr, model[split] = weights_stage(d, split, a.horizons, drop_one=(not a.no_drop_one and split == "select"))
        tabs["variants"].append(v)
        tabs["weights"].append(w)
        tabs["drops"].append(dr)
        pd.to_pickle({"feat": feat[split], "model": model[split]}, out_dir("robust") / f"daily_ic_{split}.pkl")
        for h in ([] if a.smoke else a.horizons):
            r = v[v.h == h].set_index("variant")
            registry.append({"run_id": registry.new_id(f"robust_weights_{split}_h{h}_causal"), "experiment": "robust_feature_checks",
                             "split": "select" if split == "select" else "previously_inspected_2024_development",
                             "dates": {"start": sp["test"][0], "end": sp["test"][1]}, "followers": FOLLOWERS, "horizon_bars": h,
                             "features": FEATURES, "signs": SIGNS, "settings": WF,
                             "metrics": {k: {"causal_ic_mean_daily": float(r.loc[k, "ic_mean"]), "t": float(r.loc[k, "t"]),
                                             "placebo_ic_mean": float(r.loc[k, "placebo_ic_mean"]),
                                             "rank_ic_median_daily": float(r.loc[k, "rank_ic_median"])} for k in VARIANTS},
                             "status": "ok", "verdict": "n/a",
                             "notes": "four weight rules on one walk-forward, scored with the causal ic after the 2026-12-14 audit; no 2025 rows read"})
        del d
    out = {k: pd.concat(v, ignore_index=True) for k, v in tabs.items()}
    out["ic"].to_csv(tab / "robust_feature_ic.csv", index=False)
    out["variants"].to_csv(tab / "robust_weight_rules.csv", index=False)
    out["weights"].to_csv(tab / "robust_weight_shares.csv", index=False)
    out["drops"].to_csv(tab / "robust_drop_one.csv", index=False)
    (tab / "robust_feature_reasons.json").write_text(json.dumps({k: {"sign": SIGNS[k], "reason": REASON[k]} for k in FEATURES}, indent=1))
    print(fig_cum_ic(feat, model, a.horizons))
    for h in a.horizons:
        print(fig_cum_ic_one(feat, model, h))

    pd.set_option("display.width", 230)
    ic = out["ic"]
    pooled = ic[ic.sym == "all"]
    print("\n== checks 2-3: mean daily causal ic (t) per feature, pooled, by year and horizon")
    print(pooled.assign(cell=pooled.ic_mean.map("{:+.3f}".format) + " (" + pooled.t.map("{:.1f}".format) + ")")
          .pivot_table(index="feature", columns=["split", "h"], values="cell", aggfunc="first").reindex(FEATURES).to_string())
    print("\n== check 3: coins with the registered sign (of 3), and first half / second half of each year")
    coins = ic[ic.sym != "all"].assign(ok=lambda x: x.ic_mean > 0).pivot_table(index="feature", columns=["split", "h"], values="ok", aggfunc="sum")
    print(coins.reindex(FEATURES).astype(int).to_string())
    print(pooled.assign(cell=pooled.first_half.map("{:+.3f}".format) + " / " + pooled.second_half.map("{:+.3f}".format))
          .pivot_table(index="feature", columns=["split", "h"], values="cell", aggfunc="first").reindex(FEATURES).to_string())
    v = out["variants"]
    print("\n== horizon profile and weight rules: mean daily causal ic of the forecast (t), then the day-late placebo and the old rank ic")
    print(v.assign(cell=v.ic_mean.map("{:.4f}".format) + " (" + v.t.map("{:.1f}".format) + ")")
          .pivot_table(index="variant", columns=["split", "h"], values="cell", aggfunc="first").reindex(VARIANTS).to_string())
    print(v.pivot_table(index="variant", columns=["split", "h"], values="placebo_ic_mean").reindex(VARIANTS).round(4).to_string())
    print(v.pivot_table(index="variant", columns=["split", "h"], values="rank_ic_median").reindex(VARIANTS).round(4).to_string())
    print("\n== weight shares (mean), ridge vs capped")
    print(out["weights"].pivot_table(index="feature", columns=["split", "h", "variant"], values="share").reindex(FEATURES).round(2).to_string())
    if len(out["drops"]):
        print("\n== check 5: daily ic gained by having each feature (2023 only), t in brackets")
        dr = out["drops"]
        print(dr.assign(cell=dr.mean_daily_gain.map("{:+.4f}".format) + " (" + dr.t.map("{:.1f}".format) + ")")
              .pivot_table(index="dropped", columns="h", values="cell", aggfunc="first").reindex(FEATURES).to_string())


if __name__ == "__main__":
    main()
