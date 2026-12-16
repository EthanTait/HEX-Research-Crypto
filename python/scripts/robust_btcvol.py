# btc_vol has no directional story (check 1), yet its ic is large and steady. is it a clock?
# trailing vol peaks late in the us session every day, so inside one day its rank is mostly time of day.
# compare three versions against y_h, same daily rank ic: the feature, its minute-of-day profile alone,
# and the feature with that profile taken out. the profile is estimated on 2023 only.
# usage: python python/scripts/robust_btcvol.py [--h 60]
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from notset.config import paths  # noqa: E402
from notset.eval.metrics import daily_rank_ic  # noqa: E402
from notset.eval.robust import add_target, ic_stats  # noqa: E402
from notset.features import build as fb  # noqa: E402

DATA = {"select": ("2023-01-01", "2023-12-31", "2023-01-01"), "walk_forward": ("2023-11-01", "2024-12-31", "2024-01-01")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--h", type=int, default=60)
    a = ap.parse_args()
    rows, prof = [], None
    for split, (d0, d1, lo) in DATA.items():
        d = fb.dataset("features", d0, d1, beta_days=7, hedge="btc", horizons=(5, 15, 60))
        add_target(d, a.h)
        d = d[d["date"] >= pd.Timestamp(lo).date()]
        ts = d.index.get_level_values("ts_end")
        mod = np.asarray(ts.hour * 60 + ts.minute)
        if prof is None:
            prof = pd.Series(d["btc_vol"].to_numpy()).groupby(mod).mean()  # 2023 only
        clock = prof.reindex(mod).to_numpy()
        y = d[f"y{a.h}"]
        # the target's own time-of-day mean, to see whether the alt-minus-btc move has a daily pattern
        by_hour = pd.Series(y.to_numpy()).groupby(mod // 60).mean()
        for name, x in [("btc_vol", d["btc_vol"].to_numpy()), ("minute-of-day profile only", clock),
                        ("btc_vol minus profile", d["btc_vol"].to_numpy() - clock)]:
            st = ic_stats(daily_rank_ic(x, y, d["date"]))
            rows.append({"split": split, "h": a.h, "version": name, **{k: st[k] for k in ["ic_mean", "t", "pos_days", "months_right", "cum_r2"]}})
        rows.append({"split": split, "h": a.h, "version": "target mean by utc hour: min / max (vol-scaled units)",
                     "ic_mean": by_hour.min(), "t": by_hour.max()})
    t = pd.DataFrame(rows)
    out = paths()["output"] / "tables"
    out.mkdir(parents=True, exist_ok=True)
    t.to_csv(out / f"robust_btcvol_h{a.h}.csv", index=False)
    pd.set_option("display.width", 200)
    print(t.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
