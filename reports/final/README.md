# Project report

[Read the report](HEX_project_report.pdf) or edit its [LaTeX source](HEX_project_report.tex).

The December 14, 2026 report presents the selected seven-feature BTC-relative SOL model, inspected 2024 development results, the original-eligibility subsequent-period test, and the secondary extended sample through October 2026. It distinguishes retained ranking improvement from negative net trading P&L on both later samples.

The revised main text follows the research question, target, model, trading rule, and later evaluation. A worked example explains the BTC adjustment. Detailed feature diagnostics, sensitivity checks, and implementation conventions are in the appendices.

The report uses completed saved results. No fitting, trade simulation, raw-market-data access, or parameter search is performed by the report build.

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
