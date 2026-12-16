# Project report

[Read the report](HEX_project_report.pdf) or edit its [LaTeX source](HEX_project_report.tex).

The December 14, 2026 report presents the selected seven-feature BTC-relative SOL model, inspected 2024 development results, the complete holdout through October 2026, with both periods using the same seven-input availability rule. It distinguishes retained ranking improvement from negative net trading P&L in the holdout.

The data-split table distinguishes November 2023–December 2024 training/development, the January–November 2025 intermediate archive, and the December 2025–October 2026 final holdout. No separate performance evaluation is reported for the intermediate archive. The methodology describes the 60-day training windows, weekly refits and preprocessing. Median daily IC is the primary metric; forecast-error diagnostics are in Appendix D.

Each feature subsection includes explicit equations and economic intuition. Trading rules specify signal scaling, sizing, fills and costs. The appendix starts on a separate page. The report distinguishes predictive ranking improvement from trading profitability and causal interpretation.

The reported holdout results are from **v2**, not the newer working v3 configuration. [holdout_v2_settings.json](holdout_v2_settings.json) preserves the exact effective settings extracted from `output/holdout/binance2_20251201_20261030_v2/full_seven_inputs/run.json`. That saved run record contains the original code hashes. `config/holdout_binance2.yaml` currently targets v3; use the saved settings and matching recorded code when reproducing the reported v2 experiment. The snapshot does not claim compatibility with later code revisions.

The report uses the updated 2024 run and completed full-period holdout. Its figure/document build reads saved results; research execution is recorded separately under each run.

To verify and rebuild all four plots from their saved numerical sources, run from the repository root:

```bash
python reports/final/build_figures.py
```

Before rendering, the builder independently reconstructs daily P&L from saved tickets and quotes, recalculates daily Spearman IC from saved forecasts and labels, checks the correlation matrix, and recalculates coefficient means and sample standard deviations across 53 refits. It also checks complete calendars, sample boundaries, endpoint totals, and drawdowns. Results are saved in [plot_audit.json](plot_audit.json).

The scripts use saved research artifacts and produce a source fingerprint manifest. They do not fit models, generate trades, load raw market data, or append experiment records. NumPy, pandas, SciPy, and Matplotlib are required.

For verification without rebuilding the images:

```bash
python reports/final/verify_plots.py
```

To build the PDF from this directory:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error HEX_project_report.tex
```

The earlier report under reports/milestones/ remains preserved.

## Independent checks of the report (Ethan, December 16, 2026)

Two scripts check the report's numbers. Neither changes the report, the saved runs or the figures.

```bash
python reports/final/verify_report.py
python python/scripts/verify_report_2024.py
```

`verify_report.py` needs no market data. It checks arithmetic that must hold between printed figures (gross less costs equals net, half-years sum to the year, the slippage rows follow from fees, appendix values round to the body's), the same figures in the machine-written records kept in the repository (`plot_audit.json`, the experiment registry, the slides' holdout summary, both settings files, `sources.json`), and the LaTeX references. Every figure is quoted as printed and must still be in the `.tex`, so a later edit shows up as a failed quote. On a machine that has the saved holdout run it also checks 41 holdout figures against the saved tables; elsewhere that part is skipped and says so. Results: [report_audit.json](report_audit.json).

`verify_report_2024.py` reruns 2024 from the raw files through `presentation.py` (inputs, weekly fits, forecast evaluation, trades) without reading any saved forecast or ticket, then compares the 120 figures the report prints for 2024. Results: [report_rerun_2024.json](report_rerun_2024.json).

Result on December 16: all 120 of the 2024 figures reproduce on a second machine, from the course CSV files instead of the q database; the headline IC agrees with the saved run to the last digit. 98 of 99 static checks pass. The one failure is two entries in the reference list, `contracts` and `holdoutmethods`, that the text never cites. The holdout figures could be checked here only against the repository's records, not recomputed: that archive is on one machine.
