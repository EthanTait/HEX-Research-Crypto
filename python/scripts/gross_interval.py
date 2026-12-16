# what the selected trade earned before costs, with the same seven-day block bootstrap the report uses for
# the net figure. the deck says "3 bps earned per round trip" for the holdout with no interval on it; this
# puts one there. reads saved tables only (daily_mtm, paired_pnl, tickets): no fit, no trade simulation.
# it first recomputes the reported net interval and stops if that does not match paired_pnl.csv.
# usage: python python/scripts/gross_interval.py                      the two saved runs
#        python python/scripts/gross_interval.py --run <dir> --label x   any other saved run, not logged
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from notset.config import ROOT, paths  # noqa: E402
from notset.eval import registry  # noqa: E402
from notset.eval.beta import block_mean_interval  # noqa: E402

RUNS = {"2024 development": "output/presentation/sol_relative_2024_v2",
        "holdout": "output/holdout/binance2_20251201_20261030_v2/full_seven_inputs"}
SPLIT = {"2024 development": "previously_inspected_2024_development", "holdout": "holdout_2025-12_to_2026-10"}
ARM = "relative_seven"
SEED, SAMPLES, BLOCK = 42, 2000, 7     # config/presentation.yaml and reports/final/holdout_v2_settings.json
FEE = 5e-4                             # taker fee per fill; fees / (2 * FEE) is the position value traded
KEYS = ["mean_daily_usd", "low95_usd", "high95_usd"]


def ratio_interval(num, den):
    # same block draws as block_mean_interval, ratio of sums in place of a mean
    wn, wd = (np.lib.stride_tricks.sliding_window_view(np.asarray(v, dtype=float), BLOCK) for v in (num, den))
    rng = np.random.default_rng(SEED)
    out = np.empty(SAMPLES)
    for i in range(SAMPLES):
        k = rng.integers(len(wn), size=int(np.ceil(len(num) / BLOCK)))
        out[i] = wn[k].ravel()[:len(num)].sum() / wd[k].ravel()[:len(num)].sum()
    return np.quantile(out, [.025, .975])


def one(label, path):
    path = Path(path) if Path(path).is_absolute() else ROOT / path
    d = pd.read_csv(path / "daily_mtm.csv", float_precision="round_trip")
    d = d.loc[d.arm.eq(ARM)].assign(day=lambda x: pd.to_datetime(x.day)).sort_values("day").set_index("day")
    ref = pd.read_csv(path / "paired_pnl.csv", float_precision="round_trip")
    ref = ref.loc[ref.candidate.eq(ARM) & ref.baseline.eq("cash")].iloc[0]
    series = {"net": d.net, "gross (before spread and fees)": d.gross, "gross less spread (before fees)": d.gross - d.spread}
    rows = {k: block_mean_interval(v, seed=SEED, samples=SAMPLES, block=BLOCK) for k, v in series.items()}
    if not np.allclose([rows["net"][k] for k in KEYS], [ref[k] for k in KEYS], rtol=1e-9, atol=1e-6):
        raise SystemExit(f"{label}: net interval {rows['net']} does not reproduce paired_pnl.csv {ref[KEYS].to_dict()}")
    t = pd.DataFrame(rows).T
    t["total_usd"] = [v.sum() for v in series.values()]
    t["excludes_zero"] = (t.low95_usd > 0) | (t.high95_usd < 0)
    traded = d.fees / (2 * FEE)
    lo, hi = ratio_interval(d.gross, traded) * 1e4
    tk = pd.read_csv(path / f"{ARM}_tickets.csv", float_precision="round_trip")
    top5 = tk.gross_pnl.nlargest(5).sum()
    extra = {"dates": {"start": str(d.index[0].date()), "end": str(d.index[-1].date())}, "days": len(d), "trades": len(tk), "gross_bps_per_round_trip": d.gross.sum() / traded.sum() * 1e4,
             "gross_bps_low95": lo, "gross_bps_high95": hi, "trades_gross_positive_pct": 100 * tk.gross_pnl.gt(0).mean(),
             "median_trade_gross_bps": (tk.gross_pnl / tk.entry_gross_notional).median() * 1e4,
             "gross_top5_trades_usd": top5, "gross_without_top5_usd": tk.gross_pnl.sum() - top5}
    monthly = d.gross.resample("MS").sum()
    print(f"\n{label}  ({path.relative_to(ROOT) if path.is_relative_to(ROOT) else path})")
    print("net interval reproduces paired_pnl.csv")
    print(t[KEYS + ["total_usd", "excludes_zero"]].round(2).to_string())
    print(f"gross per round trip: {extra['gross_bps_per_round_trip']:.2f} bps  [{lo:.2f}, {hi:.2f}]")
    print(f"trades {extra['trades']}, gross positive on {extra['trades_gross_positive_pct']:.1f}%, median trade "
          f"{extra['median_trade_gross_bps']:.2f} bps; five best trades ${top5:,.0f}, the rest ${extra['gross_without_top5_usd']:,.0f}")
    print("gross by month: " + "  ".join(f"{m:%b %y} {v:,.0f}" for m, v in monthly.items()))
    return t, extra, monthly


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run")
    ap.add_argument("--label", default="custom")
    a = ap.parse_args()
    runs = {a.label: a.run} if a.run else RUNS
    out = paths()["output"] / "tables"
    out.mkdir(parents=True, exist_ok=True)
    frames = []
    for label, path in runs.items():
        t, extra, monthly = one(label, path)
        frames.append(t.assign(sample=label).rename_axis("series").reset_index().assign(**{k: v for k, v in extra.items() if k != "dates"}))
        if not a.run:
            registry.append({"run_id": registry.new_id("gross_interval_" + label.split()[0]), "experiment": "gross_interval",
                             "arm": ARM, "split": SPLIT[label], "artifact_dir": path,
                             "dates": extra["dates"],
                             "settings": {"block_days": BLOCK, "bootstrap_samples": SAMPLES, "bootstrap_seed": SEED, "taker_fee": FEE},
                             "metrics": {**{k: t[k].to_dict() for k in KEYS + ["total_usd"]}, **extra,
                                         "gross_by_month": {str(m.date()): v for m, v in monthly.items()}},
                             "status": "ok", "verdict": "n/a",
                             "notes": "block-bootstrap interval on saved daily gross p&l; no fit or simulation; reported net interval reproduced first"})
    pd.concat(frames).to_csv(out / "gross_interval.csv", index=False)
    print(f"\nwrote {out / 'gross_interval.csv'}")


if __name__ == "__main__":
    main()
