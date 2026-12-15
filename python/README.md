# Python research layer

The reproduction entry point is [four consolidated notebooks](notebooks/presentation/README.md): build data/inputs, fit forecasts, generate trades, and evaluate results. They compute a fresh result from market data in order. Configure dates, input source and run name in [presentation.yaml](../config/presentation.yaml). Historical checkpoints and saved outputs are not required to run the pipeline.

Shared mechanics are in [notset/presentation.py](notset/presentation.py). The default is the selected five-minute BTC-relative SOL forecast and unhedged long-SOL application. q remains the course-data path; a documented Parquet adapter supports external validation. New runs retain their configuration, code/data fingerprints, library versions and stage artifacts. Each metric-producing stage appends a new registry record; existing selected outputs are preserved.

The active pipeline uses all valid seven-input observations for the selected model and baseline. The updated 2024 reproduction is sol_relative_2024_v2. Sixteen focused checks passed, including independence from absent book data, causal features and purged training. The earlier q-based reproduction remains a historical result; the portable Parquet integration was not rerun.

## Historical reference

The selected run is `checkpoint31_20261130T205843Z_afe6cfc2`, supplied by forecasts from Checkpoint15. Checkpoint32's lower-cutoff policies were rejected. Those original outputs remain preserved as research history. The active notebooks evaluate the current run rather than requiring equality with superseded results.

## Package map

| Location | Role |
|---|---|
| `notset/presentation.py` | Configurable market-data adapters, causal inputs, fresh fitting, forecast evaluation, trading and run provenance |
| `notset/io.py` | q/PyKX panels, common grids, caches, historical holdout guard |
| `notset/features/` | Causal momentum/flow/gap inputs, lagged beta, residual and alternative targets |
| `notset/eval/walkforward.py` | Earlier generic/pooled fitting; original SOL-specific fitting is in Checkpoint15; the core presentation reproduction is in `presentation.py` |
| `notset/eval/metrics.py`, `regimes.py` | Daily IC and paired conditional block inference |
| `notset/eval/single_asset.py` | Selected SOL-only fixed-quantity accounting |
| `notset/eval/tickets.py` | Historical two-leg tickets and leg attribution |
| `notset/eval/beta.py` | Daily marks, PnL block intervals, HAC factor diagnostics |
| `notset/eval/registry.py` | Append-only experiment records |
| `scripts/` | Historical research/report entry points; not all reproduce the selected candidate |
| `tests/` | Timing, alignment and accounting checks; run only when authorized |

The original research reads through q/PyKX. The presentation pipeline also accepts three explicitly documented Parquet market-data tables for evaluator portability. `scripts/coverage.py` is a raw-file audit exception. See [architecture](../docs/ARCHITECTURE.md) and [setup](../docs/SETUP.md).

## Notebook map

All checkpoint notebooks listed below are now in [research/notebooks](../research/notebooks/README.md). The active paper reproduction remains in `python/notebooks/presentation/`.

This is a research history, not a required sequential run list. Checkpoint titles/creation-time instructions retain their original scope; no claim is made here that every historical notebook has completed successfully.

| Checkpoints | Subject | Current role |
|---|---|---|
| 1–2 | Original execution timing and model comparison | Historical; TWAP application retired |
| 3–4 | Original forecast reproduction and matched cross-asset comparisons | Forecast reference |
| 5–7 | Hedged PnL, interactions and bounded trading rules | Historical development |
| 8–9 | Random forest and logistic trade filter | Alternative-model experiments |
| 10–13 | Longer holds, score strength, sizing and threshold selection | Historical trading experiments |
| 14–15 | Lagged book imbalance and SOL-only feature/target comparisons | Checkpoint15 supplies selected forecasts |
| 16–19 | Raw SOL PnL, entry rules, long-only restriction and decision frequency | Raw-target development |
| 20–24 | Cross-coin checks, exit horizons, full-year raw SOL, exposure and regimes | Historical comparisons; Checkpoint22 raw result frozen separately |
| 25–28 | Actual BTC hedge, trade directions, regimes and stricter gates | Historical hedged comparisons |
| 29–30 | Reversed BTC/SOL roles and aligned delayed fixed-beta payoff | Diagnostics; neither changes the selected target |
| **31** | **Five-minute BTC-relative forecast, long SOL only** | **Selected presentation candidate** |
| 32 | Broader participation at gates3/2.5/2 | Run and rejected; retain as evidence |

`EDA.ipynb` describes a 2025 sample; review actual exposure before calling a future test untouched. `walkthrough.ipynb` explains an older spread pipeline, not the exact selected application.

## Reporting constraints

A BTC-relative label does not create a hedge. The five-minute rolling-beta label differs from the delayed ten-minute SOL holding return. Report forecast IC/loss separately from unhedged dollar PnL, market exposure, costs and concentration. 2024 was repeatedly inspected; 2025 and ticks remain separately guarded/reserved. Preserve notebooks, source identities, configs and registry entries when preparing the presentation. No additional tuning, automatic freeze or protected-data evaluation is requested.
