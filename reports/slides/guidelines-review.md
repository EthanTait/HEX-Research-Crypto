# Course-guidance review

Reviewed 2026-11-30 against the live 18-slide Google presentation and the current report. The deck meets the core presentation structure, but the available results do not establish full completion of every research exercise. No experiments or statistical diagnostics were run for this review.

## Sources and scope

- [Lecture 5: Research Project](</Users/hankrugg/Fordham/Fall26/Crypto/Lecture5 Research Project Fall 2026.pdf>), PDF pages 8–13: motivation, practical user, exact data/target/features, optimization/testing, deployment concept and tangible result on the last slide.
- [Lecture 9: Signal Research](</Users/hankrugg/Fordham/Fall26/Crypto/Lecture9  Signal Research.pdf>), PDF pages 9, 11–16, 21–28: measured feature distributions, continuous targets, baselines, collinearity, chronological evaluation, costs, exposure controls and a small MVP.
- [Milestone 1 instructions](../milestones/milestone-1/INSTRUCTIONS.md): feature-quality survey, combined signal versus best standalone feature, iterative improvement and final result plot. The distribution-moment and multi-instrument exercises are under suggested study directions; they are not a separately located final-presentation rubric.
- Lecture 4 was also inspected for signal-research context. No separate final-deck grading rubric, presentation time limit or slide-count requirement was found among these materials.

## Coverage

| Guideline | Assessment | Evidence / limitation |
| --- | --- | --- |
| Motivation, practical use and participants | Covered | Slide 2 names directional crypto traders timing SOL entry. Forecasting relative returns and taking unhedged SOL exposure are distinguished. |
| Exact instruments, frequency, sample and target | Covered | Slides 3–4 identify Binance SOL/BTC perpetuals, one-minute inputs, 2023 setup, 2024 development, lagged beta and a five-minute volatility-scaled residual target. Report supplies detailed timing conventions. |
| Small, explicit feature set and economic reasoning | Covered | Slides 5–6 define seven inputs and expected ranges; report details normalization, clipping and missing-value treatment. |
| Measured feature distributions | Partial | Expected bounds and preprocessing are explained. Selected-model per-feature histograms and measured mean, standard deviation, skewness and kurtosis are not demonstrated by the saved evidence reviewed. A return histogram is not a substitute for feature diagnostics. |
| Collinearity below 0.7; overlapping windows | Partial | Slide 7 shows maximum absolute pre-evaluation Spearman correlation 0.648 on Nov–Dec 2023. This is not a full-period stability check. Gap windows overlap; individual-drop tests remain pending. Ridge is not presented as proof of independent feature value. |
| Linear model and chronological fitting | Covered | Slide 8: 60-day training, weekly prediction/refit, five-minute purge, training-only scaling/clipping. Detailed report specifies Ridge penalty and trailing normalizers. |
| Clear predictive and economic metrics | Covered | Daily rank IC is the main information metric; error magnitude is shown separately. Net PnL judges the illustrative application. Positive-IC days are explicitly distinguished from trade hit rate. |
| Naive / standalone baseline | Partial | Own-history momentum-and-flow and zero-forecast error controls exist. The deck uses the matched two-feature own-history model. This does not prove that the combination beats the best individual feature under the selected SOL protocol. Earlier pooled studies cannot substitute for that matched comparison. |
| Demonstrate feature-group improvement | Covered for development | Slide 9 uses identical target, sample and fitting across own-history, added BTC momentum and seven features. Appendix reports unsuccessful book/interactions extensions. These are group comparisons, not individual attribution. |
| Document iterative research improvements | Partial | Feature-group comparisons and the unsuccessful participation extension show the research loop. An explicit iteration-by-iteration metric curve requested in the historical milestone is not supplied for this selected specification. |
| Costs and latency | Covered with omissions | Slides 11–13 include bid/ask fills, five bps per side, one-minute entry delay and extra-slippage sensitivity. Funding, impact, margin and liquidation are omitted and disclosed; do not call the simulation fully realistic. |
| Broad market / exposure control | Partial | Target is BTC-adjusted, while the traded position remains long SOL without BTC hedge. Own-history is a signal control, not a passive matched-exposure benchmark. No selected-model equal-exposure holding control is demonstrated; positive PnL alone cannot establish market-independent alpha. |
| OOS discipline and uncertainty | Partial | Chronological predictions and daily block intervals address timing and some dependence. Repeatedly inspected 2024 data are labeled development. Intervals do not account for research selection. Independent 2025 model testing remains pending, with prior EDA exposure disclosed in the report. |
| Trading application / deployment plan | Covered conceptually | Slide 11 specifies threshold, bounded sizing, decision grid, delay and hold. Speaker notes identify live minute quotes/flow, trailing beta/volatility and scheduled fitting; this is not a live deployment claim. |
| Tangible metric and plot on physical last slide | Covered after revision | Slide 18 shows IC 0.0522 versus 0.0229, paired median daily IC gain 0.0267 with interval [0.0185, 0.0360], and cumulative net-PnL plot / $14,407 result. It labels 2024 development and uncertainty. |

## Applied presentation changes

1. Added a specific participant and use case.
2. Restored expected flow, return-gap and log-volatility ranges.
3. Made the 0.7 correlation criterion, pre-evaluation sample and outstanding individual-drop checks explicit.
4. Clarified the distinction between predictive ranking and after-cost economics.
5. Moved supplementary evidence before a quantitative closing slide, satisfying the literal last-slide requirement without ending on an appendix.
6. Updated speaker notes, numbering, slide plan and PDF snapshot. Structural checks found no issues; all 18 rendered slides were visually reviewed.

## Remaining work before claiming full research coverage

The highest-priority evidence gaps are measured feature distributions, a matched best-single-feature baseline, an equal-exposure passive control, and an independent evaluation under a frozen protocol. Individual-drop / correlation-stability checks and funding sensitivity would strengthen the interpretation. These require additional analysis; slide edits cannot supply missing evidence. The selected specification was preserved and the limitations were retained rather than implying these checks were completed.
