# Selected result: BTC-relative SOL prediction and long-only application

Hank selected Checkpoint31 on November 30, 2026 after reviewing the lower-threshold Checkpoint32 comparison. No further tuning was requested. This is a presentation candidate selected on inspected 2024 development data, not a formal checksum freeze or independently validated strategy.

## Source and method

- Notebook: [Checkpoint31.ipynb](../research/notebooks/Checkpoint31.ipynb).
- Configuration: [sol_relative_btc_long_only_v1.yaml](../config/sol_relative_btc_long_only_v1.yaml).
- Forecast source: `checkpoint15_20261123T231613Z_dc827fb9`.
- Selected evaluation: `checkpoint31_20261130T205843Z_afe6cfc2`; arm `relative_seven`.
- Local artifacts: `output/checkpoint31/checkpoint31_20261130T205843Z_afe6cfc2/`.
- Period: January 1–December 31, 2024; 515,024 scored forecast rows, 364 days with defined IC.

The target sums the next five one-minute SOL-minus-lagged-beta-BTC log residuals and divides by current residual RMS volatility. No fitted intercept is subtracted. The seven-feature Ridge uses trailing 60-day training, weekly refits, five-minute purging and training-only preprocessing. Checkpoint31 reuses saved forecasts; it does not fit a new model. Exact definitions: [THESIS.md](../docs/THESIS.md).

The trading application buys SOL alone at next-minute ask, holds ten minutes and sells at bid, with 5 bps fees each side. Threshold3/ramp1.5 and a fixed $100k SOL entry-notional cap determine quantity. No BTC hedge, compounding or overlapping positions. The five-minute target differs from the delayed ten-minute SOL holding return.

## Forecast evidence

| Metric | Seven features | Own-history | Zero forecast |
|---|---:|---:|---:|
| Median daily rank IC | 0.052184 | 0.022854 | Undefined |
| Positive-IC days | 81.32% | 68.96% | Undefined |
| Scaled RMSE | 2.129413 | 2.129817 | 2.130051 |
| Scaled MAE | 1.513165 | 1.513939 | 1.514462 |
| Residual RMSE, bps | 19.890837 | 19.896638 | 19.896842 |

| Paired daily comparison | Estimate | Seven-day block 95% interval |
|---|---:|---|
| Median IC gain versus own-history | 0.026712 | [0.018523, 0.035978] |
| Mean scaled MSE reduction versus own-history | 0.001726 | [−0.000409, 0.003545] |
| Mean scaled MSE reduction versus zero | 0.002614 | [0.000207, 0.004916] |

Intervals use 2,000 resamples and seed 42; they describe inspected development and are not selection-adjusted. Incremental ranking is clearer than calibrated magnitude improvement. The paired median IC gain is a different statistic from subtracting the two headline median ICs. Features are associated with incremental forecast value, not proof that BTC causes SOL movements.

## Secondary trading evidence

| Metric | Relative seven | Relative own-history | Raw seven control | Raw own-history control |
|---|---:|---:|---:|---:|
| Trades | 233 | 110 | 628 | 593 |
| Gross PnL | $24,278.35 | $14,327.29 | $48,266.10 | $28,829.02 |
| Spreads | $655.78 | $340.31 | $988.18 | $860.22 |
| Fees | $9,215.88 | $3,707.95 | $21,486.14 | $17,386.88 |
| Net PnL | **$14,406.70** | $10,279.03 | $25,791.78 | $10,581.92 |
| January–June net | $6,647.37 | $11,117.71 | $12,890.94 | $10,872.26 |
| July–December net | $7,759.33 | −$838.68 | $12,900.84 | −$290.34 |
| Daily marked maximum drawdown | $8,146.90 | $2,076.55 | $9,302.29 | $5,500.92 |
| Worst marked daily net | −$3,846.85 | −$1,544.34 | −$4,173.42 | −$3,015.32 |

The selected strategy's five best trades contribute $19,912.78; removing them leaves **−$5,506.08**. This sensitivity shows concentration, not an unbiased estimate after winner removal. Seven-day paired daily PnL intervals include zero both versus cash and versus own-history. The selected net advantage over own-history is $4,127.67, but it is not established as reliable incremental trading profit.

Extra slippage of 0.5/1/2 bps on each transaction leaves $13,485.11 / $12,563.53 / $10,720.35 net. These stresses do not include funding, nonlinear impact, margin, liquidation or a capital-depletion stop. Daily marks may miss intraday drawdown. Dollar PnL is based on a fixed notional budget rather than a compounded account.

Saved-score parity, frozen raw-control reproduction and SOL accounting checks passed in the saved run. A separate audit of the large winners' source quotes and paths has not been completed by those checks.

## Rejected participation extension

Source: [Checkpoint32](../research/notebooks/Checkpoint32.ipynb), run `checkpoint32_20261130T210709Z_f7588d67`. Same forecasts and above3 sizing; newly eligible scores below3 used one-third positions. All schedules were independently rebuilt, including displacement.

| Seven-feature policy | Gate3 | Gate2.5 | Gate2 |
|---|---:|---:|---:|
| Trades | 233 | 549 | 1,302 |
| Gross PnL | $24,278.35 | $26,268.50 | $26,062.41 |
| Net PnL | $14,406.70 | $5,561.08 | −$19,858.86 |
| Daily marked maximum drawdown | $8,146.90 | $9,282.03 | $21,606.23 |
| Net excluding five best trades | −$5,506.08 | −$14,351.70 | −$39,645.18 |

At gate2.5, the executed 2.5–3 band earned $1,555.83 gross but lost $9,917.10 net after modeled costs. Broader participation increased costs without enough additional edge. Both lower-gate paired daily differences versus gate3 had negative 95% block intervals on this development sample. Hank retained Checkpoint31; no threshold optimization beyond these recorded policies is implied.

## Presentation conclusion

BTC-relative and flow features improve the ranking of future SOL residual returns relative to own-history on inspected 2024 data. A selective, unhedged long-only application earns positive modeled net PnL in both calendar halves, but profitability is statistically uncertain and concentrated in a few trades. Predicting relative return does not remove market exposure. Independent evaluation remains pending; the 2025 holdout and reserved ticks are not opened by this selection.
