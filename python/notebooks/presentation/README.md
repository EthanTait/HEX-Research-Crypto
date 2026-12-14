# Reproduce the research

Run these notebooks in order. They build a fresh result from market data; historical forecasts, models, tickets and checkpoint output folders are not required.

| Order | Notebook | Computes |
| --- | --- | --- |
| 1 | [Data and inputs](01_data_and_features.ipynb) | Market-data alignment, lagged beta, five-minute targets, seven inputs, input-distribution and correlation checks |
| 2 | [Forecasts](02_forecasts.ipynb) | Weekly Ridge fits, SOL-only/BTC/book/combined-input comparisons, both relative and raw targets, prediction errors and confidence intervals |
| 3 | [Trading rules](03_trading_rules.ipynb) | Scores from the newly fitted forecasts, four main/control schedules, lower-cutoff schedules, costs, daily accounts and uncertainty |
| 4 | [Results](04_results.ipynb) | Tables and plots from this run, including large winners, costs and calendar halves |

## New-archive holdout

[Notebook 5](05_holdout_evaluation.ipynb) independently loads the selected SOL/BTC model from the settings in [holdout_binance2.yaml](../../../config/holdout_binance2.yaml). Run it directly; notebooks 1–4 are not prerequisites. It reads the older raw archive for September–November 2025 initialization/training and `data/binance 2` for December 1, 2025–October 30, 2026 evaluation. It uses locally generated pandas pickle market tables with the same schema, grid checks and access guard as the Parquet reader, without requiring q or Parquet dependencies. Only load pickle tables generated locally from trusted data.

Two declared samples are reported separately: the original common-book eligibility through July 15, 2026, and seven-input eligibility through October 30, 2026. The latter removes an unused book-data eligibility filter and can change training rows; it is not an exact reproduction of the original sample rule. Model parameters, weekly refits and trading settings stay fixed, and no lower-threshold experiment is run. The original-eligibility forecasts are checked against the unchanged fitting routine. All raw source hashes, stage outputs, forecast comparisons, daily marked PnL, Sharpe, drawdown, monthly results and concentration checks are saved under a separate `output/holdout/` run. Reopening a completed run verifies and reloads its artifacts. Use a new run name and matching input directory for an intentional rerun; partial failed runs are retained rather than overwritten.

## Run with the original data

1. Open the repository in the existing `notset` Python environment. The completed reproduction recorded Python 3.11.5, NumPy 1.26.4, pandas 2.2.3 and scikit-learn 1.9.0. Other required packages are Matplotlib, PyYAML, SciPy, statsmodels, IPython and Jupyter. The q path additionally needs PyKX, a licensed q installation, the project HDB and `config/local.yaml`; see [setup](../../../docs/SETUP.md).
2. Review [config/presentation.yaml](../../../config/presentation.yaml). Defaults specify SOL/BTC, November 2023 warm-up and January–December 2024 evaluation. This intentionally matches the original data boundaries; changing the warm-up can change EMA/volatility state and predictions.
3. Give `run_name` a name not already present under `output_root`. Run all cells of notebook 1, then 2, then 3, then 4. A fresh kernel per notebook is supported. No rebuild or refit switch is needed: these are the default actions.
4. Inspect the newly computed results. There are no hardcoded IC or profit totals in the notebooks.

Hank completed all four notebooks using the original q data. Comparing their saved outputs confirms exact matches for all five forecast models on both targets and matching main trade tables, scores and daily accounts. No stored notebook errors remain. The synthetic tests and portable Parquet input path remain unverified. Original checkpoints and selected outputs remain intact for comparison.

## Validate with different data

Change the configuration's `data_start`, `start`, `end`, `run_name`, `backend` and data location. Keep the model/trading settings fixed to test the presented specification. Provide at least 60 days before the evaluation start; more warm-up is useful for fresh-data validation but differs from exact original reproduction. The first-week trading-score warm-up is preserved: scores require 1,440 valid prior predictions.

- **q:** keep `backend: q` and point `config/local.yaml` at the desired compatible HDB. Data are queried fresh through the existing interface; this pipeline does not use the historical feature or forecast caches.
- **Portable files:** set `backend: parquet` and `input_directory` to a directory with the three tables below. This avoids a q dependency for another evaluator. Install a pandas Parquet engine, such as `pyarrow`, in addition to the modeling dependencies. Paths are relative to the repository unless absolute.

The original repository's 2025-and-later performance-access guard remains active for both backends. Reading that period requires the existing explicitly enabled `NOTSET_HOLDOUT=1` process. This revision neither enables it nor claims that a new period is an untouched holdout. Set `evaluation_label` to an accurate description of the new experiment.

The `symbol` can identify another non-BTC follower if all three tables contain it; BTCUSDT remains the reference. Internal column names retain the historical SOL/BTC naming for comparability. Display labels use the configured follower. This is a validation option, not a new research result.

## Portable market-data schema

Each table is in long format, with one row per `(ts_end, sym)`. `ts_end` must be a datetime timestamp in UTC; timezone-aware timestamps are converted to UTC, while timezone-free values are interpreted as UTC. Numeric epochs and duplicate keys are rejected. Values must be numeric, and all prices/volumes must use consistent exchange units. No predictions or engineered features are supplied.

| File | Required columns beyond `ts_end`, `sym`, `carryover` | Timestamp convention |
| --- | --- | --- |
| `level1.parquet` | `close_mid`, `close_bid`, `close_ask` | End of minute; file day D spans D 00:01 through D+1 00:00 |
| `trades.parquet` | `buy_volume`, `sell_volume` | Same minute-end grid as quotes; both volumes use the same units |
| `book.parquet` | `bid_size`, `ask_size` | Original course snapshot grid, D 00:00 through D 23:59; the pipeline shifts snapshots one minute before use |

Quote and trade files must include the follower and BTC. Book data need the follower. `carryover == 0` marks a live observation; nonzero or missing values are invalid. Missing grid rows stay missing. Carried quote bars and the following return are excluded. Trade-flow masking retains the original quote-liveness convention. All seven inputs plus valid lagged book data are required for the common fitting sample, even when book imbalance is not a predictor.

An exporter with a different book-timestamp convention must convert timestamps to this contract before use; otherwise lagged-book eligibility will change. Do not forward-fill missing quotes or remove missing minutes before exporting.

## Run artifacts and provenance

Notebook 1 creates `output_root/run_name/run.json` with the full configuration, code/notebook hashes and library versions. It fingerprints the constructed input and quote tables. Stages write their computed tables as PKL and CSV, save file hashes in `data.json`, `forecasts.json` or `trading.json`, and append new stage records to the experiment registry. Failures are logged as failures. Later stages verify their configuration, implementation and consumed artifact hashes.

Existing stage outputs are not overwritten. If a stage fails after partially saving files, use a new run name. Changing data/configuration or implementation also requires a new run. Notebook 4 can be reopened to inspect the same completed run.

`sources.json` is used only by notebook 4's optional `CHECK_HISTORICAL` comparison. Leave it false for different data or a clone without original outputs. On the original sample, it compares full newly fitted forecast tables and newly generated main/control trade tables against the historical run. Passing a few headline constants is not substituted for this check.

## Scope

The default model forecasts five-minute BTC-adjusted SOL returns. The application buys SOL alone, with a one-minute delay and ten-minute hold. It has no BTC hedge, compounding, funding, market-impact, margin or liquidation model. Lower cutoffs and richer inputs are evaluated without automatically replacing the selected specification. Original 2024 results are inspected development evidence; independent validation is a separate claim.

Shared implementation: [presentation.py](../../notset/presentation.py). Original derivations: [the archived research notebooks](../../../research/notebooks/README.md).

Synthetic regression checks are in `python/tests/test_presentation_pipeline.py`: future prices cannot change past inputs, weekly fits respect the training purge, and changed stage files are rejected. These checks were prepared but not run during this revision. They can be run manually with `PYTHONPATH=python pytest python/tests/test_presentation_pipeline.py` from the repository root.

Notebook 1 also plots the seven inputs together with their forward target in a labeled Spearman heatmap. Its complete-label sample ends before evaluation. To add the plot to an already completed run, execute only the new “Inputs and the forward target” cell after loading the notebook setup; no model or trade stages need to be rerun. Each diagnostic is saved separately and logged without changing stage artifacts.
