# Evaluation: selected BTC-relative SOL forecast

Updated November 30, 2026. This describes the existing [Checkpoint31](../research/notebooks/Checkpoint31.ipynb) evaluation selected by Hank, not a retroactive preregistration. [THESIS.md](THESIS.md) defines the target; [the saved-result summary](../reports/checkpoint31.md) gives the evidence. Checkpoint32's participation extension was rejected. No new search is authorized by this protocol.

## Data and chronology

| Period | Role |
|---|---|
| 2023 | Historical survey/setup; Nov–Dec supplies initial 2024 training history |
| Jan–Dec 2024 | Repeatedly inspected walk-forward development and candidate selection |
| Jan–Nov 2025 | Separate guarded holdout; disclose any prior EDA/performance exposure before claiming it untouched |
| Later tick capture | Reserved forward evaluation; compatibility, training gap and access controls remain unresolved |

No shuffled splits. Saved forecasts come from 60-day training windows, weekly test blocks, five-minute purging and training-only scaling/clipping. The target uses five future residual bars, so overlapping minute observations are dependent. Checkpoint31 evaluates existing forecasts rather than fitting again.

## Forecast comparisons

Primary target is the five-minute volatility-scaled BTC-relative SOL log-return sum, with lagged seven-day return beta and no regression-intercept subtraction. Match seven-feature and own-history forecasts on identical rows, dates and units. Zero is a prediction-loss baseline; a constant forecast has no defined rank IC.

| Metric | Interpretation |
|---|---|
| Median daily Spearman IC | Ranking of forecasts against residual returns within each day |
| Positive-IC day percentage | Fraction among days with defined IC; report eligible day count |
| Paired daily IC gain | Median of daily seven-feature-minus-own-history IC differences |
| RMSE/MAE | Magnitude error on unclipped evaluation labels; show scaled units and residual bps |
| Paired MSE reduction | Mean daily baseline loss minus candidate loss; positive favors candidate |
| Coverage | Valid labels, predictions, reporting dates and exclusions |

Convert scaled prediction errors to residual bps using decision-time sigma_e. Those units are residual log-return bps, not unhedged SOL trading returns. Do not score raw-target forecasts directly against residual labels or compare native ICs as though targets were identical.

Forecast metrics preserve Checkpoint15's source-file reporting dates: the midnight bar belongs to the preceding day. PnL uses actual calendar entry/exit times and daily marks. Consequently, these daily groupings serve different purposes and should not be silently substituted.

Checkpoint31 uses seven-calendar-day paired block intervals, 2,000 resamples and seed 42. Missing forecast days remain on the calendar for conditional resampling. Paired daily IC gain is not the difference between two headline median ICs. IC gains do not establish loss gains, accurate expected-return calibration, cointegration, or causal BTC leadership.

## Secondary trading comparison

| Arm | Purpose |
|---|---|
| `relative_seven` | Selected long-only SOL application of seven-feature relative forecasts |
| `relative_own_history` | Same target and trading policy with own-history inputs |
| `raw_seven_control` | Same policy applied to raw SOL forecasts; reproduce frozen $25,791.78 reference |
| `raw_own_history_control` | Own-history raw-target comparison |
| Cash | Zero position and PnL |

All tradable arms use a fixed $100k SOL entry-notional cap, score threshold3/ramp1.5, five-minute decisions, one-minute delay and ten-minute hold. Schedules are independent: different forecasts can enter at different times. There is no traded BTC hedge. Require saved-score parity, exact frozen raw-control reproduction, positive long quantities, notional limits and reconciliation of gross PnL, spreads, fees and daily marks.

Charge observed ask/bid spreads and 5 bps on each actual fill notional. Only valid SOL quotes gate fills; BTC availability remains part of inherited feature construction. Skip invalid entries and delay invalid exits to the first valid SOL quote. Do not invent intraminute fills. Preserve year-end restrictions, nonoverlap and paid same-timestamp close/reopen.

Report gross/net dollars, turnover, costs, January–June and July–December, worst marked day, daily marked maximum drawdown, top-five winners and PnL excluding them, and 0/0.5/1/2 extra bps per transaction. Daily mark bootstrap comparisons include zero-trade days. Missing factor endpoints are excluded from SOL/BTC HAC regressions; factor diagnostics do not create a hedge or selection-adjusted alpha.

## Rejected participation extension

Checkpoint32 reused the same forecasts at thresholds 3/2.5/2. Original sizing above3 remained unchanged; newly eligible lower-score trades used a fixed one-third weight. This discontinuous rule was explicit and not optimized. Each schedule was rebuilt independently. Band attribution and retained/displaced baseline tickets reconcile overall policy changes.

The seven-feature net results were $14,406.70 / $5,561.08 / −$19,858.86. Both lower gates worsened concentration and downside; Hank retained Checkpoint31. This rejects these policies under the recorded assumptions, not every possible higher-frequency strategy.

## Reporting and final evaluation

- Distinguish the primary predictive result from secondary, unhedged directional PnL.
- Disclose repeated development, asset/side/threshold/holding selection and all comparisons; block intervals are not multiple-testing adjusted.
- The baseline five best trades contribute $19,912.78; removing them leaves −$5,506.08. Removal is a sensitivity check, not an unbiased return estimate.
- Dollar PnL is not a compounded account return. The model omits funding, impact, margin, liquidation and capital depletion; daily drawdown can miss intraday losses.
- No protected-data evaluation or formal checksum freeze has been completed by selecting the presentation candidate. Before a future holdout, specify baselines, fitting/refit policy, metrics and acceptance criteria and disclose prior exposure. Hank must explicitly authorize the guarded evaluation.
- Preserve original registry entries, frozen artifacts and negative results. Record new metrics only when research is actually run.
