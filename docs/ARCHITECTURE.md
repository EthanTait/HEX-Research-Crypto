# Architecture: q data, Python forecasts and SOL accounting

Updated December 14, 2026. The selected deliverable is [Checkpoint31](../research/notebooks/Checkpoint31.ipynb): five-minute BTC-relative SOL prediction, with a secondary unhedged long-only application. Java, parent orders, TWAP and market making are outside the active scope.

## Data path

The historical Binance minute files are ingested into a date-partitioned q HDB. `q/lib/bars.q` exposes queries; PyKX supplies common-grid panels to Python. Python constructs causal features and targets, fits chronological forecasts, and evaluates daily prediction metrics and approximate SOL taker tickets.

| Component | Responsibility |
|---|---|
| `q/schema/bars.q`, `q/load/bars.q` | Historical `l1bar`, `tradebar`, `bookbar` ingestion |
| `q/lib/bars.q`, `q/init.q` | Query contract and HDB initialization |
| `python/notset/io.py` | PyKX access, common grids, cache and historical holdout guard |
| `python/notset/features/base.py` | Liveness, log returns, EMAs, RMS volatility and rolling return beta |
| `python/notset/features/build.py`, `target.py` | Historical features and rolling-beta residual labels |
| `research/notebooks/Checkpoint15.ipynb` | Actual SOL-only Ridge fitting source for the selected forecasts |
| `research/notebooks/Checkpoint31.ipynb` | Saved relative/raw forecasts, prediction metrics and selected SOL-only accounting |
| `python/notset/eval/single_asset.py` | Fixed-quantity, delayed, nonoverlapping SOL tickets |
| `python/notset/eval/beta.py` | Daily marks, PnL block intervals and HAC factor diagnostics |
| `python/notset/eval/metrics.py`, `regimes.py` | Daily rank IC and conditional block inference |
| `python/notset/eval/registry.py` | Append-only run records and git metadata |
| `research/notebooks/Checkpoint32.ipynb` | Rejected lower-threshold participation study |

The generic walk-forward module supports earlier pooled studies. Do not assume calling its historical defaults reproduces Checkpoint15's SOL-only fitted sample or penalty conventions.

## Historical reproduction contract

Checkpoint31 pins source hashes, loads Checkpoint15's full and scored forecasts/targets and uses the preserved raw-return snapshot for parity. It queries development-period quotes through q/PyKX and independently rebuilds four SOL-only schedules. Threshold3 score and raw-control ledger checks must pass before interpretation.

Checkpoint31's final cell saves tables, predictions, scores, trade/decision ledgers, a figure, config and provenance under `output/checkpoint31/<run_id>/`, then appends one registry record per application/control including cash. Forecast quality tables are saved separately from trading metrics. Original records retain creation-time fields such as `status: prepared_for_Hank_to_run`; completed runs are established by their saved artifacts and append records, not by rewriting historical settings.

## q and timing contract

Research calls `bars[tbl; syms; d0; d1; cols]` and `coverage[tbl; d0; d1]`. q is Ethan's layer; changes require an explicit request. Machine paths live in `config/local.yaml`; HDB initialization can change the working directory, so Python resolves repository-root paths.

Maintain one shared minute grid before shifts. Partition dates follow source files; book snapshots are shifted one minute before feature use. Mask stale and post-stale return bars. Preserve future-label missingness instead of filtering forecast eligibility on future data. Details and known gaps: [DATA.md](DATA.md).

Model standardization/clipping uses training data only. Beta is a seven-day return slope shifted one minute. The selected label sums five future residuals using each minute's lagged beta, scaled by current residual volatility. The traded SOL position has no BTC leg and is not a fixed-beta residual payoff.

## Historical and deferred layers

The two-leg ticket helper, delayed-payoff target, regime helpers, desk modules and previous notebooks retain their meanings. They support historical comparisons rather than a mandatory hedge or production execution service. `java/` contains a deferred proposal, not an implemented replay engine. Tick schemas, loading, minute aggregation and tick-specific holdout enforcement remain future work; [the tick-study plan](../reports/tick-study/README.md) does not authorize reserved-data access.

## Current presentation pipeline

Run the [four presentation notebooks](../python/notebooks/presentation/README.md) in order. `config/presentation.yaml` controls the data source, dates, fixed model/trading parameters and output run name. `python/notset/presentation.py` implements the source adapters, shared causal inputs, weekly Ridge fits, forecast evaluation and existing fixed-quantity SOL accounting. Market data come from q/PyKX or the documented portable Parquet tables; no saved predictions enter model fitting or trading.

Each stage persists newly computed artifacts under the named run, records hashes/provenance and logs metrics. Later stages consume and verify those artifacts. Historical comparisons remain separate from the selected pipeline. Existing checkpoint files and results retain their provenance role. Hank completed the q-based end-to-end run; comparison of saved outputs verified the original forecast and trading results. Sixteen focused checks passed for the current implementation. The full q and portable Parquet integrations were not rerun in this revision.

The selected pipeline reads quotes and trades, retains all valid seven-input observations, and fits the configured models on matched rows. Book inputs are loaded only for an explicitly selected variant that uses them. The updated 2024 run and complete December 2025–October 2026 evaluation are presented in [the project report](../reports/final/HEX_project_report.pdf).
