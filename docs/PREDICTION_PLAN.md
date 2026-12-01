# Current work plan: present Checkpoint31

Updated November 30, 2026. Hank chose the existing five-minute BTC-relative SOL model and long-only, unhedged SOL application. The earlier next-minute raw-return migration and execution/TWAP plans are superseded. No further model or trading-parameter search is requested.

## Completed development

- [x] Establish the SOL-only seven-feature and own-history relative forecasts in Checkpoint15.
- [x] Prepare, run and review Checkpoint31 using those saved forecasts.
- [x] Reproduce saved score calculations and the frozen raw-return control; reconcile SOL PnL and costs.
- [x] Compare daily forecast IC/loss, halves, concentration, drawdown, costs and market exposure.
- [x] Test broader participation in Checkpoint32; preserve the negative findings.
- [x] Retain Checkpoint31 at threshold3 for presentation.
- [x] Align the active documentation with the selected candidate and historical comparisons.

Selected specification: [configuration](../config/sol_relative_btc_long_only_v1.yaml). Exact target/features: [THESIS.md](THESIS.md). Source results: [reports/checkpoint31.md](../reports/checkpoint31.md).

## Presentation code

The [four consolidated notebooks](../python/notebooks/presentation/README.md) now run a connected reproduction pipeline from market data: inputs, fresh model fits, fresh trade schedules and evaluation. Configure source/dates in `config/presentation.yaml`. The q and portable Parquet paths share the same feature/target logic. Original checkpoint outputs are an optional final comparison only. Hank completed the q-based reproduction; the full forecast tables, main trade tables, scores and daily accounts match the original outputs. Synthetic tests and the Parquet path remain unverified. This supersedes the initial saved-results walkthrough.

## Remaining delivery work

- [ ] Review the largest winning trades' timestamps, quotes and price paths before making stronger economic claims; no completed audit is implied by accounting parity.
- [x] Update the existing LaTeX report/PDF around relative-return forecasting, matched own-history evidence and secondary unhedged PnL.
- [x] Create the native Google Slides presentation to match the revised report; 16 main slides, two appendices, speaker notes and visual QA. Final submission readiness remains for user review.
- [ ] Include cumulative net PnL, daily IC and subperiod tables, own-history/raw/cash controls, cost sensitivity and concentration disclosures.
- [ ] State that the selected five-minute target differs from the original proposal's next-minute target and the ten-minute trading hold.
- [ ] If independent evaluation is pursued, specify/freeze its protocol and obtain explicit authorization before guarded 2025 or reserved-tick performance access. Do not present this optional work as completed or required to describe development results.

## Keep fixed

Seven features; existing five-minute residual target without intercept subtraction; saved 60-day/weekly/five-minute-purged Ridge forecasts; score3/ramp1.5; five-minute decisions; one-minute delay; ten-minute hold; $100k SOL notional cap; SOL-only long exposure; observed ask/bid and 5 bps per side. Preserve matched lagged-book eligibility inherited from forecast fitting.

Checkpoint32 remains a rejected experiment, not a new candidate. Cointegration features remain excluded. The raw-return $25,791.78 frozen candidate and earlier hedged/two-sided/regime experiments remain historical comparisons, not replacement headline strategies.

Hank runs research code. This checklist authorizes no notebook execution, fitting, tests, holdout access, commit or push. Use [EVALUATION.md](EVALUATION.md) for reporting discipline and [DECISIONS.md](DECISIONS.md) for the historical sequence.
