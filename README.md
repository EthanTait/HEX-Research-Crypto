# HEX Research: BTC-relative SOL forecasting

To reproduce the presented research from market data, run the [four consolidated notebooks](python/notebooks/presentation/README.md): build inputs, fit forecasts, generate trades, and evaluate results. Change the data source and dates in `config/presentation.yaml`; historical saved predictions are not required.

**Ethan Tait and Hank Rugg · Fordham MSQF · Blockchain, Cryptocurrency and Algorithmic Trading · Fall 2026**

Updated December 14, 2026. **The selected specification now uses all valid seven-input observations.** We forecast SOL's five-minute BTC-adjusted return and illustrate the signal with an unhedged, long-only SOL strategy. Predicting a BTC-relative return does not hedge the traded position.

## Start here

- [Paper reproduction notebooks](python/notebooks/presentation/README.md) and [run configuration](config/presentation.yaml).
- [Archived checkpoint research](research/notebooks/README.md).
- [Current project report](reports/final/HEX_project_report.pdf) and [report build guide](reports/final/README.md).
- [Target, features and hypothesis](docs/THESIS.md), [evaluation](docs/EVALUATION.md), and [remaining work](docs/PREDICTION_PLAN.md).
- [Architecture](docs/ARCHITECTURE.md), [data conventions](docs/DATA.md), and [setup](docs/SETUP.md).

## Selected specification

| Item | Checkpoint31 |
|---|---|
| Instruments | Binance USD-M perpetuals; SOLUSDT forecast, BTCUSDT reference |
| Data frequency | One-minute bars; forecast horizon is five minutes |
| Target | Sum of five future SOL-minus-lagged-beta-BTC log returns, divided by decision-time residual volatility; no intercept subtraction |
| Forecast source | SOL-only Ridge; 60-day training, weekly refit, five-minute purge |
| Features | BTC momentum, residual gaps, own momentum, own/relative trade imbalance, BTC volatility |
| Position | Long SOL only; no BTC position |
| Entry | Score > 3, ramp 1.5; checks every five minutes, entry one minute later |
| Holding period | Ten minutes; one position at a time |
| Sizing | Fixed $100k SOL entry-notional cap; no compounding |
| Costs | Observed SOL ask/bid and 5 bps on each actual fill notional |
| Evaluation period | January–December 2024, repeatedly inspected development |
| Status | Refit and evaluated on the full seven-input sample; model and trading parameters unchanged |

## Saved development results

| Metric | Relative seven-feature model | Relative own-history control |
|---|---:|---:|
| Median daily rank IC | 0.0524 | 0.0229 |
| Days with positive IC | 81.3% | 69.0% |
| Trades | 234 | 110 |
| Gross PnL | $24,334.92 | $14,314.18 |
| Net PnL after modeled costs | **$14,357.16** | $10,263.34 |
| January–June net | $6,598.38 | $11,103.16 |
| July–December net | $7,758.77 | −$839.83 |
| Daily marked maximum drawdown | $8,194.79 | $2,080.83 |

Paired daily IC improvement over own-history is 0.0269, with a seven-day block 95% interval [0.0186, 0.0364]. Squared-error improvement over own-history is small and its interval includes zero. Trading PnL intervals also include zero. The five best trades contribute $19,912.78; excluding them leaves −$5,555.62. These remain inspected development findings. The complete December 2025–October 2026 holdout retains stronger ranking (IC 0.0614 versus 0.0294) but loses $16,175.41 after modeled costs, with Sharpe −2.87 and daily marked drawdown $16,628.98.

The updated fixed participation comparisons at thresholds 2.5 and 2.0 produce $3,983.31 and −$19,579.98 net, versus $14,357.16 at 3.0. The selected threshold remains unchanged; see [the report](reports/final/HEX_project_report.pdf).

## Scope and interpretation

The original parent-order/TWAP proposal evolved into prediction research because minute aggregates cannot substantiate intraminute event order, queue position or fills. A transparent taker-style PnL illustration remains secondary to forecast evidence. The selected target is five-minute BTC-relative return, not the superseded next-minute raw-return proposal or Checkpoint30's delayed ten-minute fixed-beta payoff.

The position retains SOL and broad crypto exposure. Funding, market impact, margin and liquidation are not modeled; daily marks can miss intraday drawdown. Dollar PnL uses a fixed reference notional cap and is not a compounded portfolio return. The five-minute forecast and delayed ten-minute trade remain different horizons.

2023 supplied survey/setup evidence; 2024 informed repeated development and selection. The completed later evaluation covers December 2025–October 2026. Reserved tick data remain outside the current report. Neither chronological fitting nor a new date range removes research-selection risk.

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
