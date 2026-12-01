# Historical execution research plan (superseded)

> **Historical execution proposal, superseded.** The selected deliverable is [Checkpoint31](../research/notebooks/Checkpoint31.ipynb): five-minute BTC-relative SOL prediction and secondary unhedged long-only SOL PnL. Parent orders, TWAP, guaranteed completion and a hedge on unexecuted quantity are not part of it. The November 17 proposal below is preserved for history; use [PREDICTION_PLAN.md](PREDICTION_PLAN.md) for current work.

Review note prepared 2026-11-17 for review on November 18. This records the agreed direction; the new execution comparison has not been implemented or run.

## Research question

Can a BTC-hedged return forecast improve execution relative to TWAP, after fees, spreads and delays?

Use Ethan's existing q/Python infrastructure as the foundation. Bring the paired execution experiment from `research/notebooks/Checkpoint1.ipynb` into that framework rather than maintaining a second research pipeline. Keep the market-making desk simulation as a secondary extension and retain its historical results unchanged.

## What carries forward

- q loading and database access, shared minute grids, stale-data handling and timestamp conventions.
- Python feature and target construction, rolling model training, configuration files and experiment registry.
- Checkpoint 1's controlled comparison: identical parent orders executed by TWAP and by a forecast-guided schedule, including BTC hedge costs.
- Separate reporting of prediction quality and execution improvement. A higher rank IC does not establish better execution.

## Forecast candidates

| Candidate | Inputs | Role |
|---|---|---|
| Simple model | BTC return EMA, own return EMA, own trade imbalance | Checkpoint 1 reference |
| Richer model | `btc_ema3_15`, `gap15`, `gap60`, `own_ema3`, `tib`, `tib_diff`, `btc_vol` | Ethan's seven-feature candidate |
| Simple gap signal | Negative trailing BTC-hedged return gap | Low-complexity forecast baseline |
| TWAP | No forecast | Execution baseline |

Neither model is declared the winner. The notebook predicts one-minute hedged returns in bps with per-coin models; Ethan's main model predicts five-minute volatility-scaled hedged returns with a pooled model. Beta windows, smoothing, training windows, refit schedules and regularization also differ. Establish a common target, horizon, score units and fitting protocol for the feature comparison. If the original configurations are also compared as complete systems, label that comparison separately so gains are not attributed solely to features. In particular, the two implementations scale the Ridge penalty differently.

## Paired execution experiment

Use the same symbols, parent orders, arrival times, sides, order sizes, completion deadlines, valid observations, hedge convention and cost assumptions for every candidate. Start with the common followers SOL, XRP and DOGE; any ETH robustness check should be specified separately.

The notebook's $10,000 orders, 30-minute completion window, seeded arrival sampling, next-minute bid/ask fills and 5 bps transaction fees provide a reference specification, not newly selected optimal settings. Freeze the development specification before comparing results. Convert volatility-scaled forecasts to compatible return units before applying a shared scheduling rule; otherwise position-size differences could masquerade as model improvements.

Primary economic comparison: paired hedged execution-cost improvement over TWAP, positive when the signal schedule is cheaper. Preserve the notebook's median daily average improvement as the starting summary, with day-level uncertainty. Report target-fill improvement, BTC hedge contribution and fee differences separately, plus order completion, coverage, results by symbol and side, and dependence on a few days. Report daily rank IC as supporting forecast evidence. These are execution-cost comparisons, not compounded portfolio returns.

## Data roles

- 2023 historical minute data: survey and initial selection.
- 2024 historical minute data: walk-forward development and comparison; it has already informed research choices.
- 2025 historical minute data: existing separate holdout remains protected. This plan does not open it or make it development data.
- All of Hank's collected ticks: final forward holdout, currently reported as about 32 GB compressed over five weeks. No portion is allocated to feature or strategy development. See `../reports/tick-study/README.md`.

Freeze model settings, fitted-model/refit policy, execution rules, baselines, metrics and replay assumptions before inspecting tick performance. Aggregate ticks to minute bars for forecasts and use underlying quotes/trades to assess execution. Develop and verify replay using synthetic or separate non-holdout samples. Do not develop second-level signals on the reserved capture.

## Next work, in order

- [ ] Review this direction and the candidate comparison specification.
- [ ] Verify the existing research environment and tests; the current local Python lacks pytest, and this review did not reproduce the saved results.
- [ ] Specify the common horizon, target units, beta convention, smoothing, training/refit rules, regularization and gap baseline using minute development data only.
- [ ] Add the paired execution evaluator to the existing Python package, with a script/config and registry output. Reuse the notebook's logic while checking timing, hedge accounting and identical-order comparisons.
- [ ] Run the candidate comparison on historical minute development data; log every tested configuration and choose using execution evidence.
- [ ] Document the tick capture's venue, symbols, boundaries, fields and operational quality without exploring performance.
- [ ] Implement holdout access controls, aggregation and replay; freeze the final evaluation and evaluate once.

## Questions still open

The model/horizon to select, final common fitting protocol, exact execution specification, and tick venue/schema compatibility remain implementation decisions. A policy is also needed for training a model for the 2026 capture given the historical archive ends in November 2025: do not silently train on holdout ticks to bridge that gap. No new result or profitability claim follows from this plan.
