# Experiment configurations

Updated November 30, 2026. The selected candidate is [sol_relative_btc_long_only_v1.yaml](sol_relative_btc_long_only_v1.yaml), used by [Checkpoint31](../research/notebooks/Checkpoint31.ipynb). Its forecast is five-minute BTC-relative SOL return; its position is long SOL only, without a BTC leg. Exact methodology: [THESIS.md](../docs/THESIS.md).

## Current and historical specifications

| Configuration | Meaning |
|---|---|
| `sol_relative_btc_long_only_v1.yaml` | Selected Checkpoint31: saved relative forecasts, gate3/ramp1.5, five-minute checks, one-minute delay, ten-minute hold, $100k SOL notional cap |
| `sol_relative_btc_participation_v1.yaml` | Rejected Checkpoint32: gates3/2.5/2, unchanged above3 sizing and fixed one-third weight below3 |
| `spread_v3.yaml` | Historical feature/model parameters inherited by Checkpoint15; two-leg cost fields are not Checkpoint31 trading settings |
| Other `spread_v*.yaml` | Historical forecast/hedge/horizon variants; retain target and cost meanings |
| `frozen_sol_long_10m_v1.yaml` | Frozen Checkpoint22 raw-SOL candidate, $25,791.78 development net; not the selected relative target |
| `frozen_raw_long_v1.yaml` | Earlier cross-coin raw-return specification |
| `sol_exit_optimization_v1.yaml` | Historical raw-SOL holding-period experiment |
| `sol_btc_hedged_v1.yaml`, `sol_btc_two_sided_v1.yaml` | Historical actual-BTC-position comparisons |
| `sol_btc_regime_audit_v1.yaml`, `sol_btc_selectivity_v1.yaml` | Historical hedged regime/selectivity diagnostics |
| `btc_sol_role_reversal_v1.yaml` | Reciprocal BTC/SOL forecast diagnostic |
| `sol_btc_aligned_payoff_v1.yaml` | Delayed ten-minute fixed-beta target; distinct from selected five-minute rolling-beta target |

Each notebook reads its own settings; these files do not share a universal interchangeable schema. Existing settings can retain creation-time status text even after a run. Completed run artifacts and the append-only registry establish execution history; documentation selection does not rewrite historical configs or create a formal checksum freeze.

## Local paths

Machine paths belong in gitignored `local.yaml`, for example:

```yaml
paths:
  raw_fordham: data/raw/fordham
  hdb: data/hdb
  output: output
```

`q/lib/cfg.q` consumes the existing flat path mapping; preserve its supported format. Do not commit credentials, licenses or data. Record config identity, source hashes, code revision, split, units and all outcomes when research is actually run. Protected-data access requires separate authorization; selected configurations do not authorize it. See [experiment records](../experiments/README.md).

## Presentation reproduction

[`presentation.yaml`](presentation.yaml) controls the four-notebook market-data-to-results pipeline. Change backend/input location, date range and run name for another dataset. Keep model and trading parameters fixed when validating the presented specification. The q path uses `local.yaml`; the Parquet schema and run instructions are in [the notebook guide](../python/notebooks/presentation/README.md). Saved historical forecasts are not required.

The active default in presentation.yaml fits the SOL-only baseline, the BTC-momentum extension and the seven-feature model using the seven required inputs. holdout_binance2.yaml evaluates the complete December 2025–October 2026 period with the selected model and baseline. Source requirements follow the configured models; the selected price/flow models need only quotes and trades.
