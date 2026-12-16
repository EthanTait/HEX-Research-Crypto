# Research presentation

## Final deck, light style (Ethan, 15 December 2026)

[HEX_Final_Deck.pptx](HEX_Final_Deck.pptx) ([PDF](HEX_Final_Deck.pdf)) is a 14-slide, roughly 12-minute results deck with a 4-slide appendix and speaker notes, built for the class presentation on 16 December. It leads with the holdout result and keeps method to three slides; the Google Slides deck below remains the technical backup.

- Every reported figure comes from `reports/final/HEX_project_report.tex` as pushed on 15 December (the rerun 2024 numbers: 234 trades, $14,357.16). 40 figures were checked against the report.
- Derived on the slides, not in the report: the 2.1x accuracy ratio, the 3 bps earned against 11 bps paid per round trip, and the fee-tier chart with its 1.1 bps break-even (slide 12). All three are arithmetic on the report's holdout totals. The VIP fee rates on slide 12 are not confirmed; see `reports/robustness/README.md`.
- Slide 13 and appendix A3-A4 summarise the in-sample robustness pass in `reports/robustness/`.
- `generator/build_deck.js` and `generator/numbers.json` generated the file. Small changes can be made in PowerPoint, but mirror them in the generator or the next rebuild drops them.
- [HEX_Final_Deck_script.md](HEX_Final_Deck_script.md) is the talk script: the speaker notes word for word, a run of show with timings and likely questions with the slide to point to. Ethan speaks slides 1-4 and 11-14, Hank 5-10; Ethan's sections define each term they use and give the arithmetic behind each number, so the script is about 12 minutes at 130 words a minute.
- Changed on the evening of 15 December: the title slide has no subtitle (removed by hand, generator updated to match), and the third point on slide 14 is now "Who could still use it": a desk already buying Solana pays the fees anyway, and entry timing earned about 3 bps a trade before costs. That line is an implication, not a result, and says so. `python/scripts/gross_interval.py` puts the report's block-bootstrap interval on that 3 bps from the saved holdout run; it has not been run yet (the saved runs are on Hank's machine).

## Google Slides deck (Hank)

Native Google Slides: [HEX Research | BTC-Relative SOL Forecasting](https://docs.google.com/presentation/d/15k487FnVGdkkOw0j9sdqUXw90DyzqaLPMq0h-ZEqe8I/edit).

The deck has 22 slides with native speaker notes: 20 main slides ending in the holdout conclusion, followed by two unnumbered appendices. It follows the navy/teal design of the existing portfolio-management reference, copied without changing that example. It is stored in the ChatGPT Drive folder. The pre-existing blank “Crytpo” deck was left intact.

The narrative covers the question, data/target timing, seven inputs, dependence, chronological Ridge fitting, inspected 2024 development results, unhedged long SOL economics, concentration, the unsuccessful test of more frequent trading, and the new December 2025–October 2026 holdout. No checkpoint labels appear in visible slide text.

`slide-plan.json` records narrative roles, native template exemplars, object/media mappings and speaker text. The original chart PNGs in `figures/` visualize saved 2024 results. The new holdout slides and conclusion use native editable tables, including a reconciliation from gross PnL through spreads and fees to net PnL. No models or backtests were rerun while editing the slides. All media slots in selected exemplars were replaced, and unused copied template slides removed.

`HEX_BTC_Relative_SOL.pdf` is the visually checked native-deck export. Structural readback verified all 22 slides in order. The local issue checker reported no issues before visual QA. The consolidated repair fixed a clipped note, a crowded appendix sidebar and metric-unit labeling; the complete deck was exported/rendered again.

Sources: `output/checkpoint15/checkpoint15_20261123T231613Z_dc827fb9/` for saved feature correlations, coefficients and feature-group comparisons; `output/checkpoint31/checkpoint31_20261130T205843Z_afe6cfc2/` for predictive/PnL tables; `output/checkpoint32/checkpoint32_20261130T210709Z_f7588d67/` for participation results. The revised LaTeX report remains the detailed methodology reference.

## Clarity revision

See [clarity-review.md](clarity-review.md) for the critique and applied improvements. The live deck retains the same URL, 18 slides and dark theme. Relative-target intuition and IC interpretation are now explicit; the uncertainty panels use separate axes; the main PnL plot focuses on the matched SOL-only baseline comparison. Notes retain technical details. The PDF snapshot and slide plan were refreshed after visual QA.

## Course-guidance review

See [guidelines-review.md](guidelines-review.md) for the source-by-source coverage and remaining research gaps. The conclusion slide contains the forecast-information metric, comparison, uncertainty and net-PnL plot. Use case, expected feature ranges and the pre-evaluation correlation threshold are explicit. All 18 slides passed structural checks and were visually reviewed after this revision; the PDF and plan match the native deck. No experiments were run.

## Plain-language revision

Simplified the live deck, speaker notes, chart labels and report. The two-input comparison is consistently called the SOL-only baseline and defined as SOL momentum plus trading flow; its target remains BTC-adjusted. Profit, loss and trading-frequency descriptions use plain language, while necessary statistical terms are explained. The methods, saved results and limitations are preserved. The rebuilt nine-page report and 18-slide deck were visually checked, and the deck snapshot and plan were refreshed. No research files or saved outputs changed.

## Text-formatting review (December 1, 2026)

Corrected partial-word accent colors on the training-method slide and standardized the complete label before each colon in the four narrative bullet slides. Other font sizes, text, charts and positions are preserved. Native shape/table text was checked for color changes within words; none remain. All 18 slides were rendered and visually reviewed, and the local PDF snapshot was refreshed.

## Read-aloud speaker notes (December 1, 2026)

All 18 slides now have complete, natural speaking bullets in their native notes. The script explains the target, inputs, comparisons and results in presentation order, with transitions and limitations included. A local copy is in [speaker-notes.md](speaker-notes.md). Readback verified every note and its native bullet formatting. Visible slide text and geometry are unchanged.

## Feature–target heatmap

Slide 9 includes the seven inputs and the five-minute BTC-adjusted target in one Spearman correlation matrix. The target row/column is outlined. The complete common sample has 84,747 pre-evaluation minutes, and every forward label finishes before January 2024. These pooled correlations differ from daily fitted-model IC. The figure and its values/sample metadata are in `figures/feature_target_correlations.png` and `feature-target-correlations.json`. The first reproduction notebook contains a standalone cell that recreates and logs the diagnostic without refitting or rerunning trades. Source: the completed reproduction’s saved `inputs.pkl`.

## Feature and baseline clarification (December 1, 2026)

The current 20-slide deck adds a complete numbered seven-feature table (slide 5) and a dedicated SOL-only baseline explanation (slide 6). The baseline uses only SOL momentum and SOL trading flow; it predicts the same BTC-adjusted target with the same training protocol and sample. Both trading examples buy SOL without a BTC hedge. Feature details and plot captions identify the inputs, abbreviations, sample and reproduction-notebook sources. The quantitative conclusion is slide 18, immediately before the two appendices. Read-aloud notes, the slide plan and PDF match the live deck. All 20 slides were rendered and visually checked; a caption overlap on the feature overview was corrected. No models or trading experiments were rerun.

## Sliding training and test windows (December 1, 2026)

Slide 10 explicitly describes the fixed 60-calendar-day training window, five-minute exclusion, frozen model and feature scaling for the next seven-day test block, and weekly shift. Completed test weeks may enter subsequent training windows after their outcomes are known. Read-aloud notes include the first two dated windows and distinguish chronological predictions from an untouched independent holdout. The PDF, notes and plan were refreshed after render review. No fitting or backtests were run.

## Net Sharpe (December 1, 2026)

The conclusion reports annualized net Sharpe 1.14. Calculation: square root of 365 times mean daily net return divided by its sample standard deviation. Daily net return is marked-to-market P&L after spreads and fees divided by fixed $100,000 capital, with a zero risk-free-rate assumption and all 366 calendar days included. The saved daily results were summarized without rerunning models or trades. `sharpe.json` records the source, sample, convention and unrounded values. Notes, plan and PDF match the updated conclusion.

The conclusion also reports maximum daily marked-to-market drawdown of $8,147 (8.15% of fixed $100,000 capital). It measures the largest decline in cumulative daily net P&L, including the starting zero-profit level, and can understate intraday drawdowns. Both Sharpe and drawdown are included in the paper conclusion with matching conventions.

The main-slide counters end at 18 / 18 on the conclusion. The two appendix slides are excluded from the total and have no visible slide counters.


## New-archive holdout (December 8, 2026)

Slides 18–19 add the completed [holdout notebook](../../python/notebooks/presentation/05_holdout_evaluation.ipynb) results alongside the 2024 development comparison. Both holdouts begin December 1, 2025. The original common-book rule ends July 15, 2026 and produces net PnL −$13,441.74, daily annualized Sharpe −3.321 and daily marked drawdown $13,664.45. The full seven-input sample removes the unused book-data eligibility filter, ends October 30, 2026 and produces net PnL −$16,175.41, Sharpe −2.870 and drawdown $16,628.98. Full-period median daily IC is 0.0614 versus 0.0294 for the SOL-only baseline. Model parameters, weekly refits and trading settings remain fixed.

The conclusion is slide 20, before the appendices, and now separates retained forecast ranking from losses under the selected trading rule. Its editable table reconciles full-period gross PnL of $6,726.71, spreads of $2,316.95 and fees of $20,585.18 to net PnL of −$16,175.41. The period, relaxed book eligibility and fixed $100,000 budget are visible. Existing result-slide titles explicitly identify 2024 development results.

The live deck, refreshed PDF, slide plan and speaker notes match. All 22 slides were rendered and reviewed; a consolidated repair removed a wrapped conclusion metric and moved the table emphasis to the full holdout sample. Main-slide counters end at 20 / 20 and appendices remain unnumbered. Exact figures and source paths are recorded in [holdout-results.json](holdout-results.json).


## Visual explanations

The five bullet-only content slides now use native editable graphics:

| Slide | Explanation |
|---|---|
| 2 | BTC/SOL information feeds the forecast and the long-SOL application |
| 4 | Proportional bars show the illustrative BTC adjustment, followed by the five-minute target equation |
| 6 | Numbered feature circles compare two shared SOL inputs with the full seven-input model |
| 10 | Two dated, sliding training/test windows show the fixed 60-day history, enlarged five-minute purge and weekly shift |
| 13 | A decision diagram shows the score threshold, sizing cap, delayed entry, holding period and costs |

Speaker notes follow the graphics. The navy/teal theme, 22-slide order, all research results, main-slide count and unnumbered appendices remain intact. The live deck, PDF, notes and slide plan match. [graphics-plan.json](graphics-plan.json) records the native source-slide and object mappings. All slides were rendered and reviewed, including a consolidated label-fit repair. No research was rerun.
