# HEX Research: BTC-relative SOL forecasting

To reproduce the presented research from market data, run the [four consolidated notebooks](python/notebooks/presentation/README.md): build inputs, fit forecasts, generate trades, and evaluate results. Change the data source and dates in `config/presentation.yaml`; historical saved predictions are not required.

**Ethan Tait and Hank Rugg · Fordham MSQF · Blockchain, Cryptocurrency and Algorithmic Trading · Fall 2026**

Updated November 30, 2026. **Checkpoint31 is the selected presentation candidate.** We forecast SOL's five-minute BTC-adjusted return and illustrate the signal with an unhedged, long-only SOL strategy. Predicting a BTC-relative return does not hedge the traded position.

## Start here

- [Paper reproduction notebooks](python/notebooks/presentation/README.md) and [run configuration](config/presentation.yaml).
- [Archived checkpoint research](research/notebooks/README.md).
- [Results and interpretation](reports/checkpoint31.md).
- [Target, features and hypothesis](docs/THESIS.md), [evaluation](docs/EVALUATION.md), and [remaining work](docs/PREDICTION_PLAN.md).
- [Architecture](docs/ARCHITECTURE.md), [data conventions](docs/DATA.md), and [setup](docs/SETUP.md).

## Selected specification

| Item | Checkpoint31 |
|---|---|
| Instruments | Binance USD-M perpetuals; SOLUSDT forecast, BTCUSDT reference |
| Data frequency | One-minute bars; forecast horizon is five minutes |
| Target | Sum of five future SOL-minus-lagged-beta-BTC log returns, divided by decision-time residual volatility; no intercept subtraction |
| Forecast source | Checkpoint15 SOL-only Ridge; 60-day training, weekly refit, five-minute purge |
| Features | BTC momentum, residual gaps, own momentum, own/relative trade imbalance, BTC volatility |
| Position | Long SOL only; no BTC position |
| Entry | Score > 3, ramp 1.5; checks every five minutes, entry one minute later |
| Holding period | Ten minutes; one position at a time |
| Sizing | Fixed $100k SOL entry-notional cap; no compounding |
| Costs | Observed SOL ask/bid and 5 bps on each actual fill notional |
| Evaluation period | January–December 2024, repeatedly inspected development |
| Status | Run, reviewed and selected by Hank; no further tuning requested |

## Saved development results

| Metric | Relative seven-feature model | Relative own-history control |
|---|---:|---:|
| Median daily rank IC | 0.0522 | 0.0229 |
| Days with positive IC | 81.3% | 69.0% |
| Trades | 233 | 110 |
| Gross PnL | $24,278.35 | $14,327.29 |
| Net PnL after modeled costs | **$14,406.70** | $10,279.03 |
| January–June net | $6,647.37 | $11,117.71 |
| July–December net | $7,759.33 | −$838.68 |
| Daily marked maximum drawdown | $8,146.90 | $2,076.55 |

Paired daily IC improvement over own-history is 0.0267, with a seven-day block 95% interval [0.0185, 0.0360]. Squared-error improvement over own-history is small and its interval includes zero. Trading PnL intervals also include zero. The five best trades contribute $19,912.78; excluding them leaves −$5,506.08. These are development findings, not independently validated profitability or causal BTC leadership.

Checkpoint32 tested more participation. Thresholds 2.5 and 2.0 produced $5,561.08 and −$19,858.86 net, respectively, versus $14,406.70 at 3.0. Hank retained Checkpoint31. See [the comparison](reports/checkpoint31.md#rejected-participation-extension).

## Scope and interpretation

The original parent-order/TWAP proposal evolved into prediction research because minute aggregates cannot substantiate intraminute event order, queue position or fills. A transparent taker-style PnL illustration remains secondary to forecast evidence. The selected target is five-minute BTC-relative return, not the superseded next-minute raw-return proposal or Checkpoint30's delayed ten-minute fixed-beta payoff.

The position retains SOL and broad crypto exposure. Funding, market impact, margin and liquidation are not modeled; daily marks can miss intraday drawdown. Dollar PnL uses a fixed reference notional cap and is not a compounded portfolio return. The five-minute forecast and delayed ten-minute trade remain different horizons.

2023 supplied survey/setup evidence; 2024 informed repeated development and selection. The separate 2025 holdout and reserved ticks are not opened by this documentation. Prior EDA exposure must be disclosed before calling any evaluation untouched.

## Repository

| Directory | Role |
|---|---|
| `docs/` | Current methodology, evaluation, data, architecture and decision history |
| `python/` | Forecasts, accounting helpers, notebooks and checks |
| `q/` | Historical minute ingestion and queries; research access through PyKX |
| `config/` | Versioned experiment settings and local path configuration |
| `experiments/` | Append-only run registry; records include controls and repeated references |
| `research/` | Lessons with source runs |
| `reports/` | Selected-result summary, original plans and submitted milestones |
| `java/` | Deferred proposal; no replay engine required |
| `data/`, `output/` | Local market data and generated artifacts; do not publish data |

Original notebook results, the frozen $25,791.78 raw-return candidate, submitted milestones and dated decisions retain their original definitions. Research runs are performed by Hank. Do not commit or push without an explicit request. See [contribution rules](CONTRIBUTING.md).

## Course deliverables

The repository's course schedule lists slides due December 2, presentations December 9 or 16, and the paper December 16, 2026. See the [report guide](reports/README.md). Do not infer submission or completion from this schedule.
