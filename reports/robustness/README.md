# Robustness pass (Ethan, 14-15 December 2026)

Hank: this is everything on branch `final-ethan` that is not the deck. The short version is that the extra tests agree with your report, nothing here replaces it, and two things in it touch your numbers and code, so please read the "For your review" section.

## Status

- In sample only: 2023 to choose, 2024 to check. **No holdout was opened.** This pass read no 2025 row and ran nothing on the December 2025-October 2026 archive. (Hank's holdout run does read September-November 2025, as training history for its first fits; no results exist for that period.)
- The presentation and paper keep your selected model and results (decision logged in `docs/DECISIONS.md`, 2026-12-15).
- All numbers below come from `python/scripts/robust_features.py`, `robust_strategy.py` and `robust_sol_check.py`. Every run is in `experiments/registry.jsonl`.

## What was tested

Three coins (SOL, XRP, DOGE) hedged with BTC, the same seven features, horizons of 5, 15, 60 and 120 minutes, using the method from my JPM capstone: a direction and reason for each feature before measuring, accuracy, stability across coins and half-years, distinctness, and a with/without test.

## What it found

| Finding | 2023 | 2024 |
|---|---|---|
| Forecast accuracy, seven features, 60 minutes | 0.039 | 0.045 |
| The 60-minute gap alone, 60 minutes | 0.045 | 0.039 |
| Hedged move in the next hour after a strong "fell behind" signal | +6.5 bps (0.3 to 11.9) | +12.7 bps (7.2 to 18.2) |
| Earned by the opposite trade after a strong "ran ahead" signal | -1.6 bps | -0.4 bps |
| Buy the laggard, short BTC: earned per round trip before fees | +4.9 bps | +8.4 bps |
| Same trade after fees at the regular tier | -16.7 bps | -13.4 bps |
| Taker fee per side at which that trade breaks even | 0.9 bps | 1.8 bps |

Accuracy is the mean daily IC under the stricter measure described below. Intervals are 95%, from seven-day blocks, and run about 10% narrow according to the audit.

- **One feature carries the signal.** At an hour, the 60-minute gap alone forecasts about as well as all seven features.
- **Three features fail the checks.** Trading flow and relative flow make the model slightly worse when included (t of -2.9 and -2.8 on 2023). BTC volatility scores well alone but adds nothing reliable to the others (t 0.6) and has no directional reason. BTC momentum has no standalone signal beyond five minutes.
- **The effect is one-sided.** Coins that fall behind BTC recover part of it; coins that run ahead do not give it back.
- **A hedged standalone trade still loses to fees**, in both years, at every taker tier except the very lowest in 2024.

Figures are in [figures/](figures/): cumulative IC by feature, edge by cutoff against round-trip cost, P&L by fee tier, and the average path before and after a signal.

## For your review

1. **The daily rank IC is biased upward for our kind of feature.** Ranking inside a day subtracts that day's own averages. For a feature built from past returns scored against future returns, that alone gives a positive number of roughly `sqrt(a*h)/1440` a day, where `a` is the feature's window and `h` the horizon. A code audit confirmed it with a sign-flipped null world. At five minutes it is a few percent; at one to two hours it was a fifth of the model's figure and up to half for a single feature.
2. **Your headline survives it.** I refit SOL only, five minutes, 2024, with the shared walk-forward (`robust_sol_check.py`):

   | | Seven features | SOL-only baseline |
   |---|---|---|
   | Median daily rank IC (your measure) | 0.0524 | 0.0233 |
   | Share of days positive | 81.3% | 69.2% |
   | Stricter measure, mean daily | 0.0247 (t 6.5) | 0.0133 (t 4.3) |

   The first row reproduces your 0.0524 exactly and your 0.0229 baseline to within 0.0004, from the raw files with different code. Under the stricter measure the model beats the baseline by 1.9 times instead of 2.3. The stricter measure takes nothing from the day being scored and starts the outcome one minute later, so it is lower for two reasons, not one.
3. **Shared code I changed** (all small, please check they do not break your runs):
   - `python/notset/io.py`, `config.py`: a second data backend. `backend: csv` in `config/local.yaml` reads the course `.csv.gz` files directly; the default is still `q`. Panels built this way match the q-built ones on all 29 columns to 2e-11.
   - `python/notset/features/build.py`: `dataset()` now calls `io.guard` before the cache lookup, so a cached 2025 panel cannot be returned without the holdout flag.
   - `python/notset/eval/registry.py`: appends with LF line endings on Windows.
   - `.gitignore`: `_local/`.
4. **Fee tiers.** `config/fees_binance_usdm.yaml` has the regular tier (2.0 / 5.0 bps) and the 10% BNB discount confirmed from Binance's fee FAQ. The VIP rows are the published schedule as I recall it and are **not confirmed**. They appear on deck slide 12; please check them against `binance.com/en/fee/futureFee` before we present.

## Checks on this work

- An independent recomputation from the raw files, sharing none of this code, matched 21 per-coin accuracy figures to 4e-7.
- An independent code audit found no look-ahead in any feature, fit window or payoff window. Its findings on the accuracy measure, the event-study band, the 2025 gate and the cache key are fixed in this branch.

## How to run

```bash
python python/scripts/robust_features.py                      # five checks, horizons, weight rules (about 40 min)
python python/scripts/robust_strategy.py --h 60 --cutoff 2    # cutoff curve, fee tiers, timing value
python python/scripts/robust_sol_check.py                     # the headline under both accuracy measures
```

Outputs go to `output/tables` and `output/figures`, which are not in git.
