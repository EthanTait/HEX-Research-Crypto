# Selected SOL candidate and historical hedge comparisons

Updated November 30, 2026. The filename is retained for existing links. **Current selection: Checkpoint31, long SOL only from a BTC-relative forecast, without a BTC position.** The earlier mandatory traded BTC hedge was superseded by Hank's explicit selection. [THESIS.md](THESIS.md), [EVALUATION.md](EVALUATION.md) and [PREDICTION_PLAN.md](PREDICTION_PLAN.md) govern current work.

## Selected candidate

[Checkpoint31](../research/notebooks/Checkpoint31.ipynb) reuses Checkpoint15's five-minute residual-return forecasts. It preserves gate3/ramp1.5, five-minute checks, one-minute delayed entry, ten-minute hold, $100k SOL entry-notional cap and SOL ask/bid plus 5 bps each side. Seven-feature and own-history relative forecasts are compared with raw-target controls and cash. Predictive performance is the primary evidence; unhedged PnL remains market exposed.

Run `checkpoint31_20261130T205843Z_afe6cfc2`, arm `relative_seven`, records 233 trades, $14,406.70 net and median daily residual IC 0.0522. It is the presentation candidate, not a formal checksum-frozen or independently validated strategy. Full comparisons and limits: [selected-result summary](../reports/checkpoint31.md).

## Rejected participation extension

Checkpoint32 compared gates 3/2.5/2 using the same relative forecasts. Existing sizes above3 were preserved; newly admitted lower scores received one-third positions. Schedules were independent and reconciled against displaced baseline trades. Net PnL was $14,406.70 / $5,561.08 / −$19,858.86, with worsening concentration and drawdown. Hank retained Checkpoint31; no further tuning was requested.

## Historical development branches

| Checkpoint | Question | Role now |
|---|---|---|
| 22 | Raw-SOL long-only forecast with ten-minute hold | Frozen $25,791.78 raw-target reference; different from selected relative target |
| 25 | Raw versus residual forecasts with actual BTC hedge | Historical two-leg economics and matched-SOL attribution |
| 26 | Long-only, short-only and two-sided hedged policies | Direction comparison |
| 27 | Trailing regimes and unchanged hedged forecasts/trades | Development diagnostic; not proof of universal regime stability |
| 28 | Stronger hedged entry gates | Historical selectivity comparison |
| 29 | Reverse BTC/SOL forecasting roles | Reciprocal-input diagnostic; not causal proof of leadership |
| 30 | Delayed ten-minute fixed-beta relative payoff | Target-alignment experiment; not the selected rolling-beta five-minute label |
| 31 | Relative forecast, unhedged long SOL | Selected presentation candidate |
| 32 | Lower unhedged entry thresholds | Rejected extension |

The historical hedge uses a decision-time lagged return beta and fixed ticket quantities, with combined SOL/BTC gross entry notional capped at $100k. Checkpoint31 instead assigns up to $100k to SOL alone. Therefore two-leg results and matched-SOL attribution are not interchangeable with selected full-budget unhedged PnL. All original configs, ledgers, frozen files and registry entries retain their definitions.

No protected 2025/tick access, research execution, automatic selection or formal freeze is authorized by this document. Decisions and scope changes are recorded in [DECISIONS.md](DECISIONS.md).
