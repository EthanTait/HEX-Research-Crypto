# Reports and presentation

The current [project report](final/HEX_project_report.pdf), dated December 14, 2026, uses the updated 2024 evaluation and the complete December 2025–October 2026 holdout. Both periods use all valid observations for the seven required inputs.

The report explains the forecast target, baseline, model fitting, trading rules, costs, concentration and limitations. Forecast ranking improves over the SOL-only baseline, while the later trading application loses after modeled costs. The [report source and build guide](final/README.md) includes verified vector plots and a numerical audit.

## Current results

| Result | 2024 development | Holdout |
| --- | ---: | ---: |
| Seven-feature median daily IC | 0.05236 | 0.06140 |
| SOL-only baseline median daily IC | 0.02285 | 0.02941 |
| Selected trades | 234 | 468 |
| Net P&L | $14,357.16 | −$16,175.41 |
| Annualized daily net Sharpe | 1.14 | −2.87 |
| Daily marked maximum drawdown | $8,194.79 | $16,628.98 |

Development source: output/presentation/sol_relative_2024_v2. Holdout source: output/holdout/binance2_20251201_20261030_v2/full_seven_inputs. Saved historical runs remain unchanged.

## Historical materials

- [Original selected-result summary](checkpoint31.md), retained with its original values and provenance.
- [Earlier LaTeX report](milestones/milestone-1/checkpoint1-writeup/main.tex) and [PDF](milestones/milestone-1/checkpoint1-writeup/main.pdf).
- [Original proposal records](research-plan/README.md) and [course milestone](milestones/milestone-1/PLAN.md).
- [Frozen raw-target result](frozen/sol_long_10m_v1.md).
- [Presentation history](slides/README.md) and [reserved tick-study plan](tick-study/README.md).

The new report is the current source for the revised development results. Earlier slides, milestone files, frozen artifacts and dated decisions retain their original definitions. No commit, push, publication or course submission is implied.
