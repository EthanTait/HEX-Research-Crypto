# does the headline survive the audit's point about the daily rank ic? the selected model is sol only,
# five minutes, seven features against the two-feature baseline. refit both here with the shared
# walk-forward on 2024 and score each two ways: the within-day spearman the report uses, and the
# causal ic that takes nothing from the day being scored. also a second, independent reproduction of
# the report's 2024 numbers (0.0524 against 0.0229) from the raw files.
# usage: python python/scripts/robust_sol_check.py
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from notset.config import paths  # noqa: E402
from notset.eval import registry  # noqa: E402
from notset.eval.robust import SIGNS, ic_stats, pooled_ic, rank_ic, scoring_target, walk_forward_multi  # noqa: E402
from notset.features import build as fb  # noqa: E402

SEVEN = list(SIGNS)
BASE = ["own_ema3", "tib"]


def main():
    d = fb.dataset("features", "2023-11-01", "2024-12-31", beta_days=7, hedge="btc", horizons=(5, 15, 60))
    d = d.xs("SOLUSDT", level="sym", drop_level=False).copy()
    col = scoring_target(d, 5)
    rows = []
    for name, feats in [("seven features", SEVEN), ("sol-only baseline", BASE)]:
        f = walk_forward_multi(d, feats, "y5", "2024-01-01", "2024-12-31")[0]["ridge"]
        rk, ca = rank_ic(f, d, "y5"), pooled_ic(f, d, col)
        rows.append({"model": name, "rank_ic_median": rk.median(), "rank_ic_mean": rk.mean(), "rank_pos_days": (rk > 0).mean(),
                     "causal_ic_mean": ca.mean(), "causal_t": ic_stats(ca)["t"], "causal_pos_days": (ca > 0).mean(),
                     "placebo_causal": pooled_ic(f, d, col, shift_days=1).mean(), "days": len(rk)})
    t = pd.DataFrame(rows).set_index("model")
    ratio = {"rank": t.rank_ic_median.iloc[0] / t.rank_ic_median.iloc[1], "causal": t.causal_ic_mean.iloc[0] / t.causal_ic_mean.iloc[1]}
    out = paths()["output"] / "tables"
    out.mkdir(parents=True, exist_ok=True)
    t.to_csv(out / "robust_sol_check.csv")
    registry.append({"run_id": registry.new_id("robust_sol_check_2024_h5"), "experiment": "robust_sol_check",
                     "split": "previously_inspected_2024_development", "dates": {"start": "2024-01-01", "end": "2024-12-31"},
                     "followers": ["SOLUSDT"], "horizon_bars": 5, "features": {"seven": SEVEN, "baseline": BASE},
                     "metrics": {**{k: t[k].to_dict() for k in t.columns}, "model_over_baseline": ratio},
                     "status": "ok", "verdict": "n/a", "notes": "sol-only refit with the shared walk-forward; rank ic vs causal ic for the headline comparison"})
    pd.set_option("display.width", 200)
    print(t.round(4).to_string())
    print("model over baseline:", {k: round(v, 2) for k, v in ratio.items()})


if __name__ == "__main__":
    main()
