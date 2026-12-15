# Evaluation: BTC-relative SOL forecasts

Updated December 14, 2026. The current specification uses the seven price/flow inputs and a matched SOL-only baseline. [The thesis](THESIS.md) defines the target; [the current report](../reports/final/HEX_project_report.pdf) gives results and limitations.

## Samples

| Period | Role |
| --- | --- |
| November–December 2023 | Input survey, warm-up and initial development training |
| January–December 2024 | Inspected walk-forward development, refit under the current seven-input rule |
| September–November 2025 | Initial history for the later evaluation |
| December 2025–October 2026 | Completed holdout evaluation |
| Reserved tick data | Outside the current evaluation |

Both scored periods require the same seven inputs. Preserve the common minute grid, stale/post-stale return masks, causal rolling state and valid trading quotes. Missing future labels exclude training/scoring rows, not otherwise usable forecasts. No shuffled splits or full-sample transformations.

Models train on trailing 60-calendar-day windows, exclude decisions within five minutes of each test start, and forecast the next seven days. Completed test outcomes can enter later training windows. Scaling and clipping use training data only.

## Forecast comparisons

The selected target sums the next five lagged-beta BTC-adjusted SOL residuals and divides by current residual RMS volatility. The SOL-only baseline uses SOL momentum and flow on the same target and rows. A three-input model adds BTC momentum; the seven-input model adds the remaining relative-gap, flow and volatility inputs.

Report median daily Spearman IC, positive-IC days, scaled RMSE/MAE, residual-bps error, and paired daily IC/MSE differences. A zero forecast has defined prediction loss but undefined rank IC. Main confidence intervals use seven-day calendar blocks, 2,000 resamples and seed 42; feature-extension comparisons use 1,000 resamples. These intervals do not adjust for repeated research choices.

Forecast dates follow source files, so the midnight-ending bar belongs to the preceding date. Trading marks follow actual calendar timestamps.

## Trading application

Buy SOL alone above score 3, using the unchanged ramp 1.5 and fixed $100,000 mid-based entry-notional cap. Check every five minutes, enter one minute later, hold ten minutes, and allow one position at a time. Use observed ask/bid quotes and 5 bps on each fill notional.

Report gross P&L, spreads, fees, net P&L, calendar halves/months, daily Sharpe, daily marked drawdown, concentration and fixed slippage sensitivities. Sharpe includes zero-P&L days and uses sqrt(365). Dollar P&L uses a fixed reference budget without compounding.

The target and traded payoff differ in exposure and timing. Funding, market impact, latency, margin and liquidation are not modeled. A relative forecast does not hedge the position or establish market-independent alpha.

## Interpretation and preservation

All 2024 results remain inspected development evidence. Hank authorized the December 14 rerun to apply the selected input requirements consistently, not to search new parameters. The complete later evaluation already uses the same rule. Keep saved historical outputs and registry records unchanged; new runs receive new identities. Report changes and plot verification are separate from research execution.
