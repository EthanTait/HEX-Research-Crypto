# Reproduce the research

The selected pipeline uses SOL/BTC quotes and trading volumes. It includes every observation with the seven required inputs, while retaining the existing stale-price, missing-data, quote-validity and training-purge checks.

| Order | Notebook | Computes |
| --- | --- | --- |
| 1 | [Data and inputs](01_data_and_features.ipynb) | Common-grid data, residual targets, seven inputs and pre-evaluation diagnostics |
| 2 | [Forecasts](02_forecasts.ipynb) | Weekly Ridge fits for the SOL-only baseline, baseline plus BTC momentum, and seven-feature model |
| 3 | [Trading rules](03_trading_rules.ipynb) | Delayed long-only trades, costs, marked daily accounts and fixed sensitivity comparisons |
| 4 | [Results](04_results.ipynb) | Current-run forecasting, P&L, uncertainty and concentration results |
| 5 | [Holdout](05_holdout_evaluation.ipynb) | Selected model and baseline on December 1, 2025–October 30, 2026 |

## Development

Review [presentation.yaml](../../../config/presentation.yaml), choose a new run name, then run notebooks 1–4 in order. The default evaluates January–December 2024 with November–December 2023 initialization. It fits the configured price/flow models on the same valid seven-input sample, with both relative and raw-return targets.

The updated 2024 run is sol_relative_2024_v2. It refits and regenerates trades from the complete saved input grid using the current sample rule. [rerun_presentation.py](../../scripts/rerun_presentation.py) verifies the source artifacts and input-construction settings before reusing that grid. A fresh market-data reproduction through notebooks 1–4 uses the same calculations. Historical runs remain unchanged.

## Holdout

Notebook 5 uses [holdout_binance2.yaml](../../../config/holdout_binance2.yaml). It evaluates the complete December 2025–October 2026 period using the same seven-input rule. September–November 2025 supplies initial training history. The selected inputs, model parameters, weekly refits and trading settings stay fixed; there is no threshold search.

The notebook can run independently of notebooks 1–4. It loads quotes and trades from the two raw archives into local validated tables. It preserves source hashes, stage outputs, forecast comparisons, daily P&L, Sharpe, drawdown and concentration. Completed stages are verified and reloaded rather than silently overwritten.

## Market-data inputs

Use the project environment with NumPy, pandas, scikit-learn, SciPy, statsmodels, Matplotlib, PyYAML, IPython and Jupyter. The q backend additionally requires PyKX and the configured HDB. A Parquet backend requires an appropriate pandas engine.

| File | Required fields beyond ts_end, sym, carryover |
| --- | --- |
| level1.parquet | close_mid, close_bid, close_ask |
| trades.parquet | buy_volume, sell_volume |

Both tables contain the follower and BTCUSDT on the common one-minute UTC grid. Numeric timestamp epochs, duplicate keys and off-grid rows are rejected. A nonzero or missing carryover flag is invalid. Missing minutes remain missing; never forward-fill return inputs.

Additional model variants can be selected explicitly in forecast_models. A variant using book features additionally requires book.parquet with bid_size and ask_size on the documented snapshot grid; those features are lagged one minute. This optional comparison does not affect the default pipeline.

## Provenance and checks

Each run records configuration, code/notebook hashes, package versions and input fingerprints. Stages save PKL/CSV artifacts, hash them and append experiment records. Use a new run name after changing settings or code. Original checkpoint outputs and frozen records retain their original definitions.

The focused regression checks cover feature causality, training purges, missing-book independence of the selected models, matched optional feature comparisons and saved-artifact integrity. The 16 relevant checks passed during this update. The full q/Parquet integration paths were not rerun.

All 2024 results remain inspected development evidence. The existing protected-period access guard remains active; changing dates does not establish an untouched holdout. A relative target does not hedge the long SOL position.
