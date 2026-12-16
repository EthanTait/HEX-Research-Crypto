# Decision log

Newest entries at the top. One entry per decision: what was decided, why, and what was ruled out. If a decision is reversed, add a new entry rather than editing the old one.

---

### 2026-12-16: Independent checks of the final report; the report itself is not changed

- **Asked (Ethan):** walk through the final report and add verification checks. Hank's report, saved runs and figures are left as they are; findings go to Hank.
- **Added:** `reports/final/verify_report.py` (no market data: arithmetic between printed figures, agreement with `plot_audit.json`, the registry, the slides' holdout summary, both settings files and `sources.json`, LaTeX references; plus 41 holdout figures against the saved holdout tables on a machine that has them) and `python/scripts/verify_report_2024.py` (reruns 2024 from the raw files through `presentation.py` and compares the 120 figures the report prints for 2024).
- **Result:** all 120 of the 2024 figures reproduce on a second machine from the course CSV files; the headline IC equals the saved run's to the last digit (0.05235630302633056). 98 of 99 static checks pass. The compiled PDF carries every number in the `.tex`. The four figures agree with the text.
- **Not verifiable here:** the holdout figures can only be matched to records in the repo (net, gross, total costs, Sharpe, drawdown, trades, ICs, IC-gain interval, row counts all match). The spread/fee split, positive-IC share, error table, P&L intervals, concentration and slippage rows for the holdout need Hank's saved tables: `verify_report.py` checks them when run there. "Sixteen focused regression checks passed" was not rerun (no pytest on this machine).
- **Findings for the report (Hank's call):** two reference-list entries, `contracts` and `holdoutmethods`, are never cited. The data-period table does not say that September-November 2025 supplies the warm-up and first training windows of the holdout fits (`data_start: 2025-09-01` in `holdout_v2_settings.json`); no results exist for that period, but a reader of the 60-day training rule will ask.
- **Correction to my own notes:** the talk script said January-November 2025 was "never opened by either of us". That was wrong as written for the reason above; the script and `reports/robustness/README.md` now say no results were computed on it and its last three months were read as training history. The 2026-12-14 and 2026-12-15 entries below ("no 2025 row was read") describe the robustness pass only.
- **Methods against code (independent read of the report beside `presentation.py`, `features/base.py`, the evaluation modules, `holdout.py` and both settings files; 65 statements):** no method statement is contradicted by the code. Three things the report does not say: (1) the holdout run of 8 December declared two samples, and the report presents the one its settings call `secondary_sample` (all seven inputs, to 30 October 2026); the `primary_sample` (order-book eligibility also required, to 15 July 2026) is not mentioned. It gives the same conclusion (IC 0.064 against 0.032, net -$13,442, 269 trades) but its gross P&L is -$959, against +$6,727 on the full sample. (2) The 2024 figures were regenerated on 14 December under the same relaxed rule, after the holdout had been run (233 to 234 trades, $14,407 to $14,357); no model or trading setting changed. Both are recorded in the 2026-12-14 entry below but not in the paper. (3) September-November 2025 trains the first nine holdout fits. Smaller wording points: the residual scale uses the current minute, not only past data (line 82); the first 2024 fit's usable rows start about 3 November, not 2 November (line 590); the holdout reads raw files directly, not through q (line 559).
- **Talk (Ethan, 16 December):** Ethan speaks slides 1-4 and 11-14, Hank 5-10. Ethan's eight sections were rewritten to define every term they use and give the arithmetic behind each number; the slides are unchanged except one word on slide 12 ("far below any VIP threshold" is now "below", because the VIP thresholds and rates are still unconfirmed). The notes are 1,568 words, about 12 minutes at 130 words a minute.
- **Also:** `python/scripts/gross_interval.py` ran for the first time on real tables (the 2024 rerun, saved in the run layout): it reproduces the reported net interval, and gives 2024 gross of $66.49 a day [0.69, 172.84], 26.1 bps a round trip [0.2, 66.2], with five trades making $20,756 of the $24,335 and April alone $15,657. The holdout version still needs Hank's run.

### 2026-12-15: The headline stays; "a desk already trading" is the closing implication, not a result

- **Asked (Ethan):** should the headline be an excess return, pitched as "if you are trading the coin anyway, this is how to execute it", or does that change the scope too much.
- **Decided (Ethan agreed to the wording change):** the headline is unchanged: on the holdout the forecast ranks about 2.1 times as well as the SOL-only baseline, and the trade loses $16,175. The forecast half of that is already an excess-return result, since the target is SOL's return beyond its BTC component. The "trading anyway" pitch becomes the third point on the final slide, worded as an implication and labelled untested.
- **Why it is not the headline:** (1) the holdout gross, $6,727 or about 3 bps a round trip, has no interval on it; (2) it is the profit of a buy-then-sell rule, not shortfall saved against an execution benchmark, the report says the P&L does not isolate timing skill, and desk execution is outside the selected scope; (3) the rule trades about 1.4 times a day, and on 2024 lowering the threshold from 3 to 2 added 1,067 trades and $2,071 of gross, so the edge sits in rare extreme signals; (4) 2024's gross of $24,335 is carried by five trades.
- **Follow-up:** `python/scripts/gross_interval.py` puts the report's seven-day block bootstrap on the saved daily gross series for both runs. It reads saved tables only (no fit, no trade simulation) and reproduces the reported net interval before printing anything. It needs Hank's saved runs and has not been run. If the holdout interval excludes zero, the 3 bps can be stated as a finding; otherwise it is a point estimate.
- **Also:** the title-slide subtitle was removed by hand (Ethan); the generator was updated to match. Talk script added at `reports/slides/HEX_Final_Deck_script.md`.

### 2026-12-15: Present the original strategy; the robustness pass is supporting evidence and 2025 stays closed

- **Decided (Ethan):** stick with the selected model and results Hank finalized (five-minute BTC-relative SOL forecast, long-only application, one 2024 development year and the December 2025-October 2026 holdout). "Our results are not that bad and aren't much better when doing a lot more."
- **Why:** the robustness pass reached the same conclusion by another route. On three coins, hedged, at 60 minutes, the forecast is stable and one feature (the hour-long gap against Bitcoin) carries it; a standalone hedged trade loses at every taker fee tier in 2023 and all but the top tier in 2024; the only positive use is one-sided (waiting when the coin has fallen behind) and thin on 2023. None of it has an out-of-sample test, and the presentation is on 2026-12-16.
- **Consequence:** the frozen-design-then-2025 plan of 2026-12-14 is not carried out. No 2025 row was read; that period remains unopened. The robustness code, summary and figures are on branch `final-ethan` (`reports/robustness/`) as backup material for the deck and the paper.
- **From the code audit (kept, because it touches the headline metric):** a within-day rank IC is biased upward for trailing-sum features scored against a forward sum, by roughly sqrt(a*h)/1440 a day. At five minutes that is a few percent of the reported IC; at 60-120 minutes it was a fifth to a half, which is why `python/notset/eval/robust.py` now scores with `causal_ic`. The trading-side numbers do not have this problem.
- **Deck:** about twelve minutes of results, in the light style of Ethan's JPM capstone deck, built as a PowerPoint (`reports/slides/HEX_Final_Deck.pptx`, generator in `reports/slides/generator/`) beside Hank's Google Slides, which become the technical backup.

### 2026-12-14: Research runs on Windows from the course files; q stays as the original path (changes D4 for this machine)

- **Decided (Ethan):** move the robustness work out of WSL. Everything now runs from PowerShell in the Windows clone with plain `python`.
- **How:** `notset.io.bars` gained a second backend, chosen by a top-level `backend:` line in `config/local.yaml`. `q` (default, unchanged) reads the HDB through PyKX; `csv` reads the course's `.csv.gz` files directly, one file per (file date, symbol), the same unit the q loader appends. Nothing else in the package changed.
- **Parity, checked before any result was used:** the 2023 and the 2023-11 to 2024-12 feature panels built through `csv` on Windows match the q-built panels from WSL on every one of 29 columns: identical non-missing counts, sums equal to within 2e-11 relative (`output/wsl_reference/panel_summary.json`).
- **Reverses for this machine:** D4 of 2026-11-05 ("no CSV backend, one code path"). The reason then was that the q -> Python claim should hold from the first figure; that claim is now backed by the parity check instead, and Hank's holdout notebook already reads the raw files directly.
- **Where:** branch `final-ethan`. The WSL worktree used for the first run is retired; its results were kept only as the reference for the parity check.

### 2026-12-14: Robustness pass before the presentation; scope widened back to three coins and a hedge

- **Decided (Ethan), five answers on 2026-12-14:** (1) universe is SOL, XRP and DOGE hedged with BTC, not SOL alone; (2) lengthen the horizon, profiled at 5/15/60/120 minutes and picked on 2023 only; (3) headline application is a timing aid for a desk already holding hedged alt inventory, provided a real-life case with clear intuition can be shown, with the standalone hedged trade reported as the cost diagnosis; (4) freeze the design, open January-November 2025 once, then ask Hank to rerun the frozen spec on his December 2025-October 2026 archive; (5) Ethan runs research code in his own sessions.
- **Also asked for:** results under several Binance fee tiers in one chart, the tier we would actually pay drawn as the result, the other tiers noted (`config/fees_binance_usdm.yaml`; only the regular tier and the BNB discount were confirmed that day).
- **Method, taken from the JPM capstone's five feature checks:** direction and reason registered before measuring; mean daily rank IC; stability read off the cumulative-IC line (slope = mean IC, straightness = stability) by year, coin and month; distinctness; with/without. Pass or fail uses 2023, 2024 is the check. Weights compared four ways (free weekly ridge, sign-constrained ridge, averaged-shrunk-capped, equal). IC stays the fitting metric (Lecture 9: continuous target, threshold at the end); quintile landing is a diagnostic.
- **Why:** the SOL-only long trade lost on the later archive while the forecast held; Lecture 9 says to lengthen the horizon when fees are high and to prefer BTC-hedged returns for alts; the saved 2024 tables show the hedged move growing from 1.5 bps at 5 minutes to 9 bps at two hours on strong signals.
- **Ruled out:** the market-making desk as a headline (Lecture 9: minute bars cannot simulate fills); optimising on quintile landing; tuning anything on the later archive, which has already been looked at.
- **Status:** in-sample checks on branch `final-ethan` (`python/scripts/robust_features.py`, `robust_strategy.py`, `python/notset/eval/robust.py`). Nothing is frozen and no 2025 row has been read. Hank's deck, report and `main` are untouched.

### 2026-12-14: Use only the selected model's required inputs

- **Requested by Hank:** remove the obsolete data requirement from the selected code path and remove the two-sample discussion from the report. Hank explicitly authorized rerunning the 2024 evaluation and updating its results.
- **Implementation:** the selected model and matched baseline use all valid seven-input observations. Quotes, stale-data controls, common-grid alignment, causal scaling, purged labels and trading settings remain unchanged. Richer feature variants are optional.
- **Evaluation:** refit 2024 and rebuild its trading schedules from the complete saved input grid under sol_relative_2024_v2. Use the completed December 2025–October 2026 holdout. Earlier runs remain unchanged; no parameter search is introduced.
- **Completed results:** 515,933 scored residual outcomes, 234 selected-model trades, net P&L $14,357.16, daily Sharpe 1.1361 and daily marked drawdown $8,194.79. Sixteen focused checks passed.
- **Reporting:** present one development period and one complete holdout, refresh the figures, and verify them against saved numerical sources.

### 2026-11-30: Edit the report as a concise research document

- **Requested by Hank:** remove checkpoint references from the report, use terse informative research prose, and provide adequate feature explanation/exploration.
- **Content:** define each input's economic role, units, ranges and availability; distinguish EMA spans from half-lives; discuss tail behavior and training-only scaling. Add saved pre-evaluation feature correlations, first-fit scale examples, weekly coefficient summaries/sign stability and matched feature-group results. Label coefficient standard deviations as variation rather than confidence intervals; group comparisons do not identify each feature's contribution.
- **Provenance and preservation:** exact checkpoint/run identities remain in the repository report guide and registry, outside the paper narrative. Figures use existing saved aggregate summaries. No fitting, backtest, new statistical test, protected-data access or change to research outputs/configs/notebooks/registry; rebuild and visually inspect the report PDF only.

### 2026-11-30: Revise and rebuild the report for Checkpoint31

- **Requested by Hank:** update the report with the selected model and correct results. Revise `reports/milestones/milestone-1/checkpoint1-writeup/main.tex` and rebuild `main.pdf`.
- **Content:** replace the earlier pooled three-follower headline with SOL-only Checkpoint31; exact five-minute relative label, seven features, training/sample, matched own-history/zero forecast evidence, unhedged long-only application, raw controls, costs, uncertainty and concentration. Include the rejected Checkpoint32 participation comparison. Retain the original descriptive survey as a clearly historical appendix.
- **Preservation:** use existing saved tables and figure only; no new fitting/backtest/diagnostic or protected-data access. Preserve original `checkpoint1-writeup.pdf`, milestone Markdown/HTML, frozen files, code, configs, notebooks and registry. Report build and visual checks do not count as research execution.

### 2026-11-30: Consolidate documentation around selected Checkpoint31

- **Requested by Hank:** update repository READMEs and supporting documentation after selecting Checkpoint31. Replace contradictory active next-minute/raw-return and mandatory-hedge scope sections with the five-minute relative target and unhedged long-only SOL application.
- **Documentation:** align thesis, evaluation, architecture, work plan, data/setup scope, directory guides and reporting guidance; add a source-linked selected-result summary. Mark original plans and milestone material as historical rather than presenting them as current instructions. Populate Hank's former proposal placeholder with a summary explicitly attributed to the proposal supplied in conversation, not a recovered submission.
- **Preservation:** no change to source code, notebooks, YAML settings, saved outputs, registry lines, frozen report/specification/manifests or course instructions; no PDF/HTML/slide rebuild. Historical decisions below remain as written. This is documentation work only, without research execution or protected-data access, commit or push.

### 2026-11-30: Select Checkpoint31 for the presentation; retain gate3

- **Decided by Hank:** keep Checkpoint31 as the presentation candidate after reviewing Checkpoint32. Retain the existing five-minute BTC-relative SOL target, seven-feature Ridge forecasts, long SOL only without a BTC position, threshold3/ramp1.5, five-minute decisions, one-minute delay, ten-minute hold and $100k SOL entry-notional cap. Stop the lower-threshold extension; no new feature or parameter search requested.
- **Evidence:** Checkpoint31 run `checkpoint31_20261130T205843Z_afe6cfc2`, arm `relative_seven`: 233 trades, $14,406.70 net under modeled costs, median daily residual IC 0.052184, $6,647.37/$7,759.33 half-year net, $8,146.90 daily marked drawdown. Keep the own-history, raw-return and cash comparisons.
- **Rejected extension:** Checkpoint32 run `checkpoint32_20261130T210709Z_f7588d67`; gate2.5/gate2 net $5,561.08/−$19,858.86 with weaker concentration and downside. Preserve these results as development evidence supporting selectivity.
- **Interpretation:** selected on repeatedly inspected 2024 development, not independently validated. BTC-relative prediction does not hedge the SOL position. Five best trades contribute $19,912.78; net excluding them is −$5,506.08. Funding/impact remain omitted; the five-minute forecast/ten-minute hold mismatch remains disclosed.
- **Action:** update presentation-candidate documentation only. Preserve notebook/config definitions, all saved results and registry entries. No research execution, protected-data access, formal checksum freeze, commit or push is implied.

### 2026-11-30: Prepare broader participation in relative-target long SOL

- **Requested by Hank:** compare entry thresholds 3.0, 2.5 and 2.0 to test whether broader participation reduces dependence on a few winners. Keep the five-minute relative target, ten-minute hold and other rules fixed. Hank runs research.
- **Implementation:** Checkpoint32 and `config/sol_relative_btc_participation_v1.yaml`, using saved Checkpoint31 scores. Seven-feature and own-history arms at each threshold plus cash; no fitting or raw-target search.
- **Sizing detail:** preserve `clip((score-3)/1.5,0,1)` for scores >=3, including zero at exactly3. Newly eligible threshold <= score <3 receives a fixed one-third weight. This is an explicit discontinuity, not a smooth extension: positive monotone sizing below3 cannot preserve the original zero at3. One-third is a fixed implementation choice, not an optimized result. Shared new-band scores have identical proposed sizes across thresholds.
- **Evaluation:** threshold3 reproduces both Checkpoint31 schedules exactly. Independently rebuild nonoverlapping schedules; report lower-score net edge, displaced baseline trades, newly scheduled high-score trades and reconciled policy differences. Include exposure, turnover, costs, both calendar halves, daily downside, top-five concentration, paired uncertainty, factor exposure and slippage.
- **Status:** prepared and statically validated only. No notebook cells, tests, diagnostics, fitting or backtests executed; no registry writes, protected-data access, freeze, commit or changes to Checkpoint31 results.

### 2026-11-30: Prepare long-only SOL with the existing five-minute BTC-relative target

- **Requested by Hank:** finish with BTC-relative prediction and a long-only SOL application. This supersedes the mandatory traded BTC hedge for the next experiment. Hank selected the existing five-minute residual target rather than next-minute or delayed ten-minute payoff labels.
- **Implementation:** `python/notebooks/Checkpoint31.ipynb`, `config/sol_relative_btc_long_only_v1.yaml`. Reuse Checkpoint15 saved residual forecasts and labels; no refitting. Target sums five future one-minute log residuals, using each minute's lagged seven-day beta, scaled by decision-time residual volatility. Preserve the existing no-intercept-subtraction definition.
- **Fixed strategy:** long SOL only; $100k SOL entry-notional cap, gate 3, ramp 1.5, five-minute decisions, one-minute delay, ten-minute hold, SOL ask/bid fills and 5 bps per side. Preserve the five-minute forecast/ten-minute hold mismatch; no threshold search or automatic freeze. BTC quotes do not gate unhedged fills.
- **Controls/reporting:** own-history relative model, raw-return seven-feature and own-history controls, and cash; exact score parity and frozen raw-control reproduction. Daily relative-target IC/loss and paired block uncertainty; secondary unhedged PnL, halves, concentration, downside, factor exposures and slippage. Relative labels do not hedge market exposure.
- **Status:** prepared and checked statically only. No cells, models, backtests, research diagnostics or tests run; no registry writes, protected data, or changes to frozen files.

### 2026-11-30: Prepare a target aligned with the actual delayed fixed-beta trade

- **Requested by Hank:** predict the ten-minute SOL-minus-BTC payoff beginning after the existing one-minute entry delay, with decision-time beta frozen throughout the trade. Hank executes research; this instruction authorizes preparation, not execution.
- **Implementation:** Checkpoint30, `config/sol_btc_aligned_payoff_v1.yaml` and `python/notset/features/trade_target.py`. For decision t, entry e=t+1, actual exit x is the first jointly valid SOL/BTC quote at or after e+10, before year-end. Unscaled per-SOL-notional target is `[SOL(x)/SOL(e)-1] - beta(t)*[BTC(x)/BTC(e)-1]`. Use simple returns to reproduce fixed-quantity ticket gross PnL, rather than a future sum of rolling-beta log residuals. Scale by the existing sigma_e(t), and retain +/-5 training clipping; save clipping frequency and unclipped evaluation errors. Combined-gross payoff divides by `1+abs(beta(t))`.
- **Leakage controls:** raise the static purge from five to eleven minutes and additionally require actual label completion strictly before each refit; stale exits can extend beyond eleven minutes. Missing future entry/exit quotes affect label availability only, not forecast eligibility or a decision-time filter.
- **Controls:** fit the old five-minute target and new payoff on identical training rows/purge/scalers, with own-history and unchanged seven-feature inputs. Saved legacy five-minute forecasts isolate historical sampling/purge effects and must reproduce all eighteen Checkpoint28 trade references. Preserve all existing gates, directions, sizing, fixed-beta hedge and execution costs. Costs remain in evaluation, not the gross forecast label. No new feature, cost gate, hold or hedge-fraction search.
- **Status:** prepared and statically checked only. Included standalone target-accounting tests are left for Hank to run. No model fitting, backtest, notebook cell, research diagnostic or test executed; no registry writes, protected-data access or new frozen strategy.

### 2026-11-30: Prepare reciprocal BTC/SOL raw-return model experiment

- **Requested by Hank:** use the same model but switch BTC and SOL roles, following discussion of whether the original raw-SOL method generalizes. Prepare code only; Hank runs it.
- **Implementation:** Checkpoint29 and `config/btc_sol_role_reversal_v1.yaml`; new generic helper `python/notset/features/raw_pair.py` rebuilds leader momentum/volatility, target-minus-leader flow, target EMA and target-relative gap features. Estimate the reversed BTC-on-SOL beta directly, shifted one minute; do not use reciprocal forward beta or BTC as its own leader.
- **Fixed comparison:** reproduce the original raw-SOL setup with BTC leader, then predict raw BTC with SOL leader. Own-history, own-plus-leader momentum and seven-feature Ridge groups use matched eligibility within each direction. Original training-only transforms, 60-day/weekly/five-minute-purged Ridge procedure, target volatility scale, threshold 3/ramp 1.5, five-minute checks, one-minute delay, ten-minute long-only holds, $100k target notional and observed touch plus 5 bps costs remain fixed. Require forward SOL forecast and existing trading-reference reproduction.
- **Interpretation:** this is an explicitly unhedged standalone target-asset diagnostic mirroring the original raw-SOL application, not a change to the project's mandatory hedged-strategy requirement or a partial-hedge experiment. Include cash, own-history and average-exposure-matched target holding, both halves, fixed joint regimes, costs, uncertainty and concentration. No target/gate/hedge selection or combined portfolio claim.
- **Status:** source prepared and statically checked only. No cells, fitting, backtests or research diagnostics executed. No protected-data access, source artifact overwrite, registry writes or new freeze.

### 2026-11-30: Prepare stronger entry gates; Hank executes research

- **Requested by Hank:** prepare the next experiment using fixed absolute forecast-score gates 3, 4 and 5, retaining the mandatory BTC hedge. Hank explicitly reminded the assistant to let him run research code; preparing an experiment does not authorize execution.
- **Implementation:** Checkpoint28 and `config/sol_btc_selectivity_v1.yaml`. Saved BTC-relative seven-feature and own-history forecasts; existing long-only, short-only and two-sided policies. Change only the eligibility gate. Accepted weights retain the original threshold-3/ramp-1.5 sizing, so a score of 4 keeps its original two-thirds size at gate 4; do not shift the ramp to the new gate.
- **Fixed:** lagged seven-day beta, $100k combined SOL/BTC entry-gross cap, five-minute decision grid, one-minute entry delay, ten-minute hold, observed touch spreads and 5 bps per transaction on both legs. Independently rebuild schedules, require all six gate-3 Checkpoint26 references to reproduce, and verify identical quantities for accepted decisions shared across gates.
- **Evaluation:** all 18 model/policy/gate arms plus cash; gross edge per transaction dollar, cost hurdle, net PnL, trade count/exposure, actual direction attribution, halves, top-winner sensitivity, paired calendar-day intervals, fixed regime breakdowns and extra-cost stress. Regime labels are reused from Checkpoint27 without filtering trades. No new regime or asymmetric threshold selection.
- **Status:** source prepared and statically checked only. No notebook, forecast, model, backtest or research diagnostic executed; no experiment records added. Existing source artifacts, protected data and frozen strategy remain unchanged. Every outcome will be saved when Hank runs the final notebook cell; no winner is promoted automatically.

### 2026-11-30: Diagnose training and testing by causal SOL/BTC market regimes

- **Approved by Hank:** implement the preceding regime plan. At each UTC midnight, independently classify SOL and BTC using the sign of the prior 30-calendar-day endpoint mid-price return. Keep flat and invalid-endpoint/unknown labels. Both-up/both-down/divergent trends are descriptive labels, not definitive secular bull/bear-market classifications.
- **Implementation:** Checkpoint27 and `config/sol_btc_regime_audit_v1.yaml`. Reuse saved BTC-relative own-history, own-plus-BTC and seven-feature forecasts from Checkpoint15 and the unchanged BTC-hedged Checkpoint26 ledgers. Read October 2023 history to label earliest training rows. Reconstruct exact historical feature/book eligibility, target masks, 60-day windows and five-minute purges; require saved train/test row-count parity without fitting.
- **Evaluation:** training-row/day composition, training-dominant-to-test trend transitions, matched forecast IC/errors and paired cross-asset increments, daily-marked and entry-regime trading PnL. Bootstrap complete chronological daily observations and regime labels jointly, then condition; minimum ten observations for an interval. Retain missing/sparse/negative groups and sample sizes.
- **Scope:** diagnostic only. No new feature, trade gate, training reweighting, model fit, protected-data access or frozen winner. The affirmative instruction authorizes this existing-2024 regime diagnostic; historical strategies and frozen records remain intact.

### 2026-11-30: Test both directions of BTC-relative SOL trading

- **Explicitly requested by Hank:** try long and short SOL with the offsetting BTC hedge, to evaluate whether both directions can cover costs.
- **Implementation:** Checkpoint26 and `config/sol_btc_two_sided_v1.yaml`. Saved five-minute BTC-relative seven-feature and own-history forecasts; long-only, short-only and two-sided policies. Preserve absolute threshold 3, ramp 1.5, five-minute decisions, one-minute delay, ten-minute hold, combined $100k gross cap, saved lagged seven-day beta and both-leg touch/5 bps fees.
- **Evaluation:** independently rebuild all schedules; reproduce Checkpoint25's long-only references exactly. Attribute the actual combined policy by direction; retain each standalone policy, cash, own-history controls, half-year results, concentration, daily downside, paired intervals and fixed extra-cost stresses. No forecasting refit or strategy selection. Hank's instruction to try this comparison authorizes this 2024 development run; no protected-data access.
- **Preservation:** historical records and frozen artifacts remain unchanged. No positive result is automatically frozen or treated as independent confirmation.

### 2026-11-30: Restore mandatory BTC hedging

- **Explicitly required by Hank:** BTC hedging is central to the project. A model using BTC predictors is insufficient; strategy positions must include the offsetting BTC leg.
- **Current implementation:** Checkpoint25 and `config/sol_btc_hedged_v1.yaml`; compare saved raw and BTC-relative seven-feature forecasts with own-history controls, no new fitting. Historical lagged seven-day beta is frozen per ticket; ten-minute hold and existing entry policy remain fixed. $100k is combined absolute SOL/BTC entry notional, not $100k SOL plus an extra hedge.
- **Costs and attribution:** observed touch and 5 bps per side on each leg, joint entry/exit quote validity, paired SOL-only leg controls and cash. Preserve the old unhedged frozen result, specifications and append-only registry; do not present $25.8k as hedged performance.
- **Direction:** overrides the unhedged strategy branch and earlier one-minute forecast-only scope where they conflict. Active plan: `docs/HEDGED_SOL_PLAN.md`. This is an implementation comparison, not selection of a new winning strategy or permission to inspect protected data. Hank runs the new notebook; no model/backtest executed during preparation.

### 2026-11-24: Freeze SOL long-only ten-minute development candidate and results

- **Requested by Hank:** freeze the profitable full-year 2024 result from Checkpoint22.
- **Frozen:** `config/frozen_sol_long_10m_v1.yaml`; seven-feature raw five-minute SOL Ridge forecast, original refit/preprocessing and matched eligibility, long-only threshold 3/ramp 1.5, five-minute decision grid, one-minute entry delay, **fixed ten-minute hold**, $100k reference sizing and observed touch plus 5 bps per transaction. The adaptive selector is not the chosen strategy. Preserve the earlier cross-coin frozen specification.
- **Recorded result:** `checkpoint22_20261124T000313Z_444d42a1`, arm `sol_seven_hold10`: 628 trades, $48,266.10 gross, $25,791.78 net; $12,890.94 and $12,900.84 net in the two calendar halves. Five largest winners contribute $24,780.20. These are previously inspected development results, not independent validation or compounded returns.
- **Evidence:** `reports/frozen/sol_long_10m_v1.md` and checksum manifest; copied original reports, all comparators/ledgers, full forecasts, notebooks/configs and Python sources to `output/frozen/sol_long_10m_v1/`. Existing outputs and registry records are untouched. No model/backtest execution or holdout access.
- **Change policy:** future changes require a new version/experiment; do not overwrite this freeze. Audit large winners and predeclare evaluation before opening new performance data. The 2025 archive and reserved tick capture remain protected.


### 2026-11-23: next-minute prediction and lead-lag replace execution deliverable
- **Decided (Hank):** use the existing signals and q/Python research infrastructure to predict the next minute's price change and test whether cross-asset lead-lag information improves the forecast. Do not simulate execution strategies for the current deliverable on the minute-only archive.
- **Forecast specification:** use next-minute log mid-return as the primary price-prediction target, with implied prices for presentation and one-minute BTC-relative returns as supporting analysis. Compare matched own-history controls with additions of BTC and ETH features; existing three-versus-seven-feature comparisons alone do not isolate cross-asset information.
- **Evaluation:** forecast IC, RMSE/MAE and paired incremental IC/loss evidence, with daily uncertainty, per-follower results, lag diagnostics and placebos. Execution-cost improvement, TWAP, desk PnL, fills and Java replay are outside the current deliverable.
- **Supersedes:** November 17 execution plan and the earlier five-minute target/economic judging metrics for future deliverables. Preserve historical decisions, experiment records and submitted reports as originally defined; this is not a retroactive change to their results or registration.
- **Data roles:** retain 2023 survey, 2024 development, protected 2025 holdout and all collected ticks reserved as a later forward forecast check after minute aggregation. No holdout access is authorized by this scope change.
- **Status:** documentation only; target/config, matched baselines and forecast-only notebook/script migration remain to be implemented. See `docs/PREDICTION_PLAN.md`, `docs/THESIS.md` and `docs/EVALUATION.md`.

---

### 2026-11-17: build execution-versus-TWAP research on Ethan's infrastructure
- **Decided (Hank):** continue using Ethan's q/Python infrastructure and build on it. Integrate the paired parent-order execution experiment from Checkpoint 1 into the shared framework. Compare the simple three-feature forecast, seven-feature forecast and a simple gap baseline under identical execution conditions, with TWAP as the execution baseline.
- **Purpose:** establish whether richer forecasts improve execution after costs and delays. Keep the market-making simulation as a secondary extension; preserve the historical Milestone 1 results and decisions as the record of that work.
- **Status:** planning only; common target/horizon, fitting protocol, execution specification and final model selection remain open. Use historical minute development data; all collected ticks remain the final forward holdout and the 2025 holdout stays protected.
- **Review:** `docs/EXECUTION_PLAN.md`; no new comparison has been implemented or run.

---

### 2026-11-17: historical minute data for development; entire tick capture reserved as holdout
- **Decided (Hank):** develop the strategy using the existing historical 1-minute data and reserve all collected tick data (currently reported as approximately 32 GB compressed over five weeks) for the final forward holdout. Do not split the capture into development and test subsets.
- **Evaluation:** freeze the model/refit policy, features, horizons, trading rules, execution assumptions and metrics before inspecting tick-based performance. Aggregate ticks to matching minute bars to test forecast transfer, and use quotes/trades for the predeclared execution assessment. Operational data-quality checks are permitted without signal or performance exploration.
- **Supersedes:** the exploratory event-time pathway in the 2026-11-09 tick-study decision. Developing tick-level features or selecting second-level horizons on this capture would consume the holdout; that work is deferred to separate development data. The existing 2025 holdout remains protected.
- **Plan:** `reports/tick-study/README.md`. Tick-specific configuration, access enforcement and replay are still implementation tasks. Report the holdout result regardless of sign.

---

### 2026-11-09: tick data is a separate study, decided after Milestone 1; extra deliverable only if it holds
- **Decided (Ethan):** wait until Hank describes the capture, then run it as a **separate pathway** (`reports/tick-study/README.md`): (1) a forward test of the frozen 1-minute model on ticks aggregated to 1-minute bars, opened once like the 2025 holdout; (2) an event-time version, quote by quote, since that is how the desk we pitched to would run it. It must not interfere with the 1-minute thesis; if it does not hold, the 1-minute result stands.
- **Ruled out for now:** adding the capture as a second pre-registered holdout today (venue, symbols and format are not known yet); folding tick features into the current loop.

---

### 2026-11-08: desk v2 after the three-lens review; v1 numbers withdrawn
- **Decided:** the mock desk's first version was reviewed by three independent agents (timing, economics/overfitting, independent re-implementation) before its number went into the report. It implemented its spec exactly and had no look-ahead, but: fills were booked at the close mid (hiding intra-bar adverse selection: same-bar corr(taker sell-buy, r_j) = -0.66); fills and the limit stretch were uncapped (a 2024-01-03 flash crash let the desk absorb $2.2M in a minute and reach 5.45 N0 against a stated limit of 3, one day being a quarter of a two-month sample's value); z carried a week-long lean that earned through the BTC hedge leg; fills continued through stale level1 runs at a frozen mid; and the value scaled with the unsearched risk budget. Version 2 fixes all of these (taker-side VWAP fill prices, $200k per-side per-minute cap, stretch <= 1.5 L, fills masked on stale bars, trailing-demeaned z, per-leg attribution, per-limit unit, delay profile, ex-top-5 |delta| days).
- **Result (2024 OOS, parameters re-chosen on 2023: k 0.25, s_max 0.8, z_in 1.5, tilt 0):** +0.0057 N0/day = +0.52 bps of fills = +6.3 bps/day per N0 of limit, CI [+0.0011, +0.0097], 64% of days, placebos +0.01 / -0.13 bps, ex-top-5 |delta| days +0.0074, alt leg +0.0084 vs hedge leg +0.0006, value flat for a forecast up to 15 min old and gone at 240 min; L = 2/3/5 gives 5.0/6.3/5.6 bps per N0 of limit; h60 forecast +0.61 bps (placebo -0.01). The v1 figures (+0.80 / +0.96 / +1.43 bps) are withdrawn; the v1 runs stay in the registry marked superseded.
- **What the report now says:** the desk metric is exploratory and post hoc; the pre-registered standalone result (fails at costs) leads the section; the value is small, real, hour-scale, proportional to the risk budget, and rests on 2024 (selection year positive at every grid point but not significant).

### 2026-11-07: scope change: the model retrained at h = 15 and h = 60; headline stays h = 5
- **Decided (Ethan: "don't stop looking and minorly changing the scope"):** the seven-feature ridge was retrained on y(t,15) and y(t,60) with purge = h. Median daily rank IC 2023 / 2024: h5 0.038 / 0.047, h15 0.061 / 0.058, h60 0.070 / 0.069. Through the corrected desk (v2, see 2026-11-08) on 2024 the h60 forecast is worth +0.61 bps of fills vs +0.52 for h5, both with clean placebos once z is demeaned (the v1 desk's +0.60 bps h60 placebo was the undemeaned lean).
- **Headline stays h = 5** because it was pre-registered and the longer horizons were run after the 2024 h5 results were seen. The selection year on its own picks h = 60; that is the recommendation for the rest of the project, subject to the 2025 holdout.
- **Also tried:** one BTC hedge for the three-name book (+0.82 vs +0.80 bps, 67 vs 72 hedge trades a day): kept as a sensitivity, not as the headline.

### 2026-11-07: judging metric changed: value of the forecast to a desk with a book (reverses the 2026-11-05 "cumulative net PnL of the hedged position")
- **Decided (Ethan):** "mock an execution or broker / mm desk that has a book, where hedging isn't always new." The economic value of the forecast is the net PnL of a mock market-making desk that uses the forecast to shade its quotes minus the same desk without it, on the same observed taker flow (`python/notset/eval/desk.py`).
- **Why:** the standalone hedged position earned +8,275 bps mid-to-mid on 2024 and lost 146,869 bps after fees because it round-trips four fills every five minutes against a 1-2 bps edge; 90-97% of the cost is fees (`output/tables/diag_cost_decomposition.csv`). The signal is real but small and slow (the catch-up accrues for ~2 h while the forecast decays in ~10 min), so its buyer is a desk that trades anyway. This is a change to the pre-registered judging metric (`docs/EVALUATION.md` section 6) and is reported as such; the standalone result stays in the report as the diagnosis (section 6.1).
- **Desk design, fixed before any run:** f = 2% of taker flow, N0 = $1M, inventory limit L = 3, hedge band T = 0.25, inventory skew 0.5, skew cap 0.8; only (k, s_max, z_in, tilt) chosen on 2023 (24-point grid, all logged). Fees: maker 1 bps, taker 3.5 bps (Ethan: "a VIP tier"), retail 2/5 reported as sensitivity.
- **Ruled out:** trading the extremes with 1-2 h holds as a standalone strategy (positive only under maker-fill assumptions on the alt leg); keeping the negative standalone plot as the headline; reframing without a new number.
- **Result:** the first version's 2024 number (+0.80 bps of fills) was withdrawn after review; the corrected desk gives +0.52 bps of fills = 6.3 bps/day per N0 of limit (see 2026-11-08 and the report section 6.4).

### 2026-11-07: D11 the 2025 holdout stays closed for Milestone 1
- **Decided (Ethan):** Milestone 1 reports the 2024 walk-forward only. `notset.io.guard` raises on any 2025 read unless `NOTSET_HOLDOUT=1`, which only `/holdout` sets. `python/scripts/coverage.py` read 2025 for row and carryover counts only (no prices or returns), for the data chapter.

### 2026-11-07: D10 loop rule applied; verdicts live in a separate registry line
- **Decided:** keep a change only if median daily rank IC improves by more than its bootstrap s.e. and net PnL after delay is not worse; an execution-only change (no effect on the IC by construction) is judged on net PnL alone. Because registry lines are never edited and the verdict is known only after the run, verdicts are appended as their own line (`..._retro_loop1`).
- **Outcome:** 4 iterations approved by Ethan in advance, 2 kept (clip target at +/-5; 1.5 sd no-trade band), 2 rejected (drop btc_vol; ETH-minus-BTC feature). Final Milestone 1 model: `config/spread_v3.yaml`.

### 2026-11-07: D3b outcome: BTC-only hedge stays the target
- **Result:** on the 2024 walk-forward the two-factor target (BTC + leave-one-out alt index) had median daily rank IC 0.037 vs 0.040 for BTC-only, and lower mid-to-mid PnL, before paying for the extra legs. The pre-registered target stands.

### 2026-11-07: D9 outcome: alpha = 1
- **Result:** 2023 walk-forward, alpha 0.1 / 1 / 10: median daily rank IC 0.035 / 0.038 / 0.036. Note: the first implementation scaled the penalty so small that the grid was effectively OLS (found by the leakage audit); fixed to per-row units before the selection runs.

### 2026-11-07: D4 consequence: Ethan asked Claude to write the Python research layer
- **Decided (Ethan):** "let's go into python research"; `python/notset/` (io, features, target, eval) and the scripts were written by Claude with the leakage-auditor review applied before any result went into the report. Ethan reviews the report and confirms the LEARNINGS lines.

### 2026-11-06: D7 tails: trailing z-score on the fit window, clipped at +/-5
- **Decided:** every feature is standardized with the fit window's mean and std (nothing from the test block) and clipped at 5 standard deviations. One rule for all features.
- **Ruled out for now:** cube-root transform (candidate loop iteration), trailing percentile winsorization (noisy on a 60-day window).

### 2026-11-06: D6 first feature set: 7 features
- **Decided:** `btc_ema3_15`, `gap15`, `gap60`, `own_ema3`, `tib`, `tib_diff`, `btc_vol`. Max pairwise |corr| 0.62 on 2023.
- **Why:** 2023 evidence (`output/tables/feature_target_corr.csv`): gap15/gap60 median daily rank IC -0.05 to -0.06, own_ema3 and tib -0.03, tib_diff -0.02, btc_ema3_15 +0.02 for XRP and DOGE, btc_vol +0.02. ETH EMAs are 0.83 correlated with the BTC ones; `bib` and `relvol` show no signal.
- **Loop candidates:** eth-minus-btc EMA difference, bib, relvol, cbrt tails, trade-close fill (D12), alt-index-minus-BTC feature.

### 2026-11-06: beta window W = 7 days
- **Decided:** from the 2023 exposure test (`output/tables/exposure_test.csv`): 1-day betas move 0.25-0.33 per day, 7-day 0.06, 30-day 0.02; residual cross-correlation 0.270 / 0.277 / 0.284. 7 days is within 0.007 of the best tracking with a hedge ratio that is cheap to maintain.

### 2026-11-06: D3b hedge: compare the two hedges on the 2024 walk-forward, don't pick a priori
- **Decided (Ethan):** "have multiple suggestions and compare performance, this should be the first thought". Both targets run through the same walk-forward and cost stages: (1) BTC-only, e_j = r_j - beta_j r_BTC, two legs; (2) BTC + leave-one-out alt index, e_j = r_j - b1 r_BTC - b2 r_IDX(-j), traded with all legs. Each is a logged run; the comparison is a reported result, and the pre-registered target (1) stays the headline unless (2) wins on both median daily rank IC and net PnL.
- **Evidence that motivated it:** on 2023 the BTC-only residuals of SOL/XRP/DOGE have pairwise correlation 0.27 (first-PC share 0.52); the second leg removes it (-0.03, 0.37) and adds 0.05-0.10 of R^2, but the alts then load 0.6-1.0 on the index and only 0.25-0.6 on BTC.

### 2026-11-06: D9 ridge penalty picked on 2023 only, from {0.1, 1, 10}
- **Decided:** run the 2023 walk-forward with alpha in {0.1, 1, 10} on standardized features, keep the best median daily rank IC, freeze it for 2024. Logged in the registry as three `select` trials.
- **Ruled out:** a fixed a-priori alpha (no protection if features stay collinear); nested selection at every refit (slower, moving penalty hides weight instability).

### 2026-11-06: D8 walk-forward is 60-day fit, 7-day test, refit weekly, purge h bars
- **Decided:** fit on the trailing 60 days, purge 5 bars, forecast the next 7 days, slide by 7 days; about 52 refits over 2024. Inside the Lecture 9 range (7-90 days, 6-168 h).
- **Why:** HW3 found longer windows more stable up to 90 days; 60 keeps the first 2024 test week fit on Nov-Dec 2023 rather than a quarter-old regime.
- **Ruled out:** 90-day (first test week fit on Oct 2023); 30-day with daily refit (HW3 instability, 335 refits).

### 2026-11-06: target parameters: beta window chosen by the 2023 survey among 1, 7, 30 days; vol scale is a 1-day EWMA
- **Decided (Ethan):** do not fix the beta window a priori. The 2023 hedge exposure test runs beta_j with W = 1, 7, 30 days (1440, 10080, 43200 bars, bars up to t-1) and the window with the lowest residual cross-correlation and the most stable beta is frozen for 2024. sigma_e_j(t) is an EWMA of e_j^2 with a 1-day half-life, trailing (my reading of the choice; the question offered the 1-day half-life with every option).
- **Why:** betas moved a lot in 2024; the selection year should show which window tracks them without going noisy.
- **Consequence:** the target code takes W as a parameter; `config/*.yaml` records the chosen W.

### 2026-11-06: D12 stale level1 bars are masked, not filled
- **Decided:** r_j(t) is NaN on any bar with `carryover != 0` or a NaN mid, and on the bar after. The 99%-live trade and book rows are not used to fill them for Milestone 1.
- **Why:** simplest, matches the gotchas, and the audit measured a 0.002-0.006 effect on correlations. Filling from trade `close_price` adds bid-ask bounce and another look-ahead surface.
- **Later:** the trade-close fill can be tried as one improvement-loop iteration, so its effect is measured.

### 2026-11-06: Ethan asked Claude to finish the q data layer
- **Decided (Ethan):** "fix everything data stage related". Claude completed `q/schema/bars.q` (column lists generated from the real headers), `q/load/bars.q`, `q/init.q`, fixed the split delimiter in `q/lib/cfg.q`, normalised line endings to LF, and ran the full load. The q layer stays Ethan's to extend.

### 2026-11-05: HDB `date` partition = source file date
- **Decided:** in `l1bar`, `tradebar` and `bookbar`, `date` is the date in the raw file name. One raw file becomes one (date, sym) slice.
- **Why:** the loader is a per-file append and row counts reconcile 1:1 with the raw-file coverage audit (`python/scripts/coverage.py`). For level1 and trade, the file date is the day the bar starts in, which is the right day for daily IC and PnL.
- **Consequence:** a level1/trade file dated D holds `ts_end` D 00:01 .. D+1 00:00, a book file dated D holds D 00:00 .. D 23:59. So `date` is not `date$ts_end` on the midnight bar, and one book row per day joins to a level1 bar in the previous partition. `bars[]` has to select on `ts_end` as well as `date`, and research code takes the day from `date`, never from `ts_end`.
- **Ruled out:** partitioning on the calendar date of `ts_end` (loader has to move a row per file across partitions; daily grouping puts the last return of each day on the next day).

### 2026-11-05: D4 Python waits for PyKX on the HDB; no temporary CSV reader
- **Decided:** `notset.io` reads bars only through PyKX from the HDB built by Ethan's q loader. No interim CSV backend.
- **Why (Ethan):** one code path, and the q -> Python claim holds from the first figure.
- **Consequence:** step 3 onward starts when the HDB loads. The q loader is the critical path for the Monday deadline.
- **Not covered by this:** `python/scripts/coverage.py` reads the raw files directly. It audits the archive as delivered and is the reference the loader's row counts are checked against; it is not a research data path.

### 2026-11-05: D3b second hedge (volume-weighted index) not decided yet; decide on evidence
- **Deferred (Ethan):** the hedge shouldn't be chosen before the exposure is measured. "The whole point of a hedge or limited exposure trade is to understand the true exposure first then decide."
- **Next:** an exposure test on 2023 (selection period) goes into the step 3 survey, and D3b is decided from its output. The test design is put to Ethan at the start of step 3.

### 2026-11-05: D3a ETH is a leader; one untuned ETH-as-follower check is reported
- **Decided:** followers in the fit and the improvement loop stay SOL, XRP, DOGE. ETH-as-follower is run once with the settings chosen on those three and reported as a robustness row.
- **Why:** keeps the trial count down and ETH's return EMA a clean leader feature, while still showing the result on the most liquid, cheapest spread.
- **Ruled out:** ETH as a fourth follower inside the fit (the lead is likely weakest there and it would dilute the median daily rank IC); dropping ETH as a follower entirely.

### 2026-11-05: Milestone 1 runs on the full stack; set it up this week
- **Decided:** follow `docs/SETUP.md` end to end (WSL2, KDB-X, Miniforge + PyKX, Java) before step 2, rather than running Milestone 1 on Windows Python with q deferred.
- **Why (Ethan):** Milestone 1 should show the whole q -> Python -> Java pipeline runs end to end. That is the credibility check before tick data gets wired into the same slots.
- **Ruled out:** a Windows-only shortcut for the milestone. D4 (Python access while the q loader is written) stays open until q is installed and is settled at step 2.

### 2026-11-05: D1 combined document is markdown in `reports/milestones/milestone-1/`, exported at submission
- **Decided:** the milestone document is markdown in the repo; figures are linked from `reports/milestones/milestone-1/figures/`, each produced by a script in `python/scripts/`. Export to Word or PDF with pandoc on submission day.
- **Why:** the document can't drift from the code; a rerun of a script updates the figure in place.
- **Ruled out:** a Word document as for the homeworks (hand-pasted figures, binary outside git diffs).

### 2026-11-05: D5 no outside data requested before Milestone 1
- **Decided:** nothing requested from the course this week.
- **Why (Ethan):** keep the four days on the core result. Funding rates (needed for the last backtest stage in `EVALUATION.md`) and a second venue are revisited after Milestone 1, once Hank's capture is described.
- **Ruled out for now:** funding rates, open interest, Hyperliquid, Bybit/OKX.

### 2026-11-05: Milestone 1 due Mon Nov 9; plan in `reports/milestones/milestone-1/PLAN.md`
- **Decided:** one step per VS Code session; open choices are numbered D1-D11 in the plan and logged here when Ethan decides them.

### 2026-11-05: Target is the BTC-hedged spread, not the raw return
- **Decided:** forecast the follower's forward move net of beta * BTC, vol-scaled, h = 5 min primary (1 and 15 reported). Followers SOL, XRP, DOGE; leaders BTC, ETH. Definitions in `THESIS.md`.
- **Why (Ethan):** the signal has to be interpretable and pitchable to a desk. Raw short-horizon returns are close to unpredictable; a spread or difference forecast with an execution strategy on top is a view a desk can take. If it carries over to raw returns, that's a bonus.
- **Ruled out for now:** cross-venue basis and perp-spot basis (no data yet; revisit once Hank's tick capture is described).

### 2026-11-05: TWAP execution metric and simulated parent orders retired
- **Decided:** reverses the 2026-10-01 execution-desk pitch. No synthetic parent orders.
- **Why (Ethan):** simulated orders carry a lot of bias and assume a distribution of order activity. Feature distributions matter more.
- **Removed:** `ideas/02-execution-timing-signal.md`, `ideas/README.md`, `ideas/_TEMPLATE.md`, `docs/RESEARCH_PLAN_TEMPLATE.md` (all in git history). `ideas/01` became `docs/THESIS.md`.

### 2026-11-05: Metric and final plots
- **Decided:** fit and run the improvement loop on **median daily rank IC**; judge on **cumulative net PnL** of the hedged position (costs on both legs, staged as in Lecture 9).
- **Final plots:** cumulative OOS net PnL over time vs a baseline is required; feature distributions alongside.

### 2026-11-05: Stack laid out in full now; q is Ethan's
- **Decided:** q -> Python -> Java framework stays, even without tick data yet. Ethan writes the q layer himself, so Claude proposes and reviews q but doesn't write it unless asked. Hank's tick capture (3-4 weeks so far) gets an empty slot in `DATA.md` and the q schema, wired up later.
- **Also:** all project code lives in this repo. Homework notebooks aren't imported; their lessons are rebuilt here (gotchas carried into `CLAUDE.md`).

### 2026-11-05: Group and roles
- **Decided:** group name HEX Research. Ethan Tait CRO/COO, Hank Rugg CTO/COO (course group-formation sheet).

### 2026-11-05: Claude Code setup for the research loop
- **Decided:** `CLAUDE.md` + project subagents (`.claude/agents/`) + skills (`.claude/skills/`). Every run appends to `experiments/registry.jsonl`; lessons go in `research/LEARNINGS.md`. Both are read at the start of each session, which is how later sessions learn from earlier runs.

### 2026-10-01: Live signal computed in q, in the same pass as data processing
- **Decided:** in production, data is received and processed in q and the signal is computed in that same pass, then pushed to the Java engine.
- **Why (Ethan, from a q → Python → Java desk stack):** the long part is market-data latency; computing the signal is quick by comparison. We measure q compute time per update to back this up.

### 2026-10-01: Benchmarks reported side by side
- **Decided:** report execution improvement against arrival price (implementation shortfall, primary), the baseline TWAP schedule, and interval VWAP.
- **Why (Ethan):** in practice the benchmark is client-dependent; there's no single standard.

### 2026-10-01: Pitch the signal to an execution desk; ideas narrowed to 01 + 02
- **Decided:** keep `ideas/01` (cross-asset leadership, the signal engine) and add `ideas/02` (execution-timing application). Ideas 02-06 from 2026-09-24 removed (still in git history), including the parked adverse-selection file.
- **Why:** the Signal Research Plan asks for a use case, a buyer and a final deliverable metric. An execution desk is the best-fit buyer: it pays spread and fees anyway, so the signal only has to improve timing, and success (slippage saved vs benchmark on simulated parent orders) is verifiable with market data alone, without client data.
- **Also:** scope toned down: the 5 homework symbols (+HYPE if available), trades + BBO, no L2, taker-only fills in the core.
- **Not observed in practice (Ethan):** exactly how an execution algo consumes a short-horizon signal. Schedule tilt is our design choice and is stated as such.

### 2026-09-24: Stack fixed: kdb+/q → Python → Java
- **Decided:** q for tick storage and querying, Python for research, Java for event-driven execution simulation.
- **Why:** tick data needs event-time joins at scale, which is q's strength. The split mirrors a production trading-desk stack, which is part of what we want to learn.
- **Condition on Java:** it enters once a strategy needs state, latency or an order lifecycle. Vectorized mid-to-mid tests stay in Python/q.
- **Licensing:** KDB-X Community Edition (free, per-person licence), OpenJDK 21, conda Python.

### 2026-09-24: Repo is public
- **Consequence:** no data, no licence files, no credentials in git, ever (see `CONTRIBUTING.md`).

### 2026-09-24: Evaluation protocol before thesis
- **Decided:** success metrics are shared across ideas and fixed before looking at OOS results (`EVALUATION.md`).
- **Why:** avoids the event trap and stops the thesis drifting toward whatever the data shows.

### 2026-09-24: Adverse-selection / protective-skew framing parked
- **Why:** success can't be verified without client or fill data, and it turns the project into a maker-desk simulation built on many assumptions. See `ideas/06-adverse-selection-protective-skew.md` (removed 2026-10-01, still in git history).

---

## Historical open questions

These belong to earlier plans. Current implementation tasks are in [PREDICTION_PLAN.md](PREDICTION_PLAN.md).

- [ ] What Hank's tick capture contains: venues, symbols, tables, date range, format
- [ ] Milestone 1 decisions D1-D11 (`reports/milestones/milestone-1/PLAN.md`)
- [ ] Common event grid for tick data: fixed interval (100ms / 250ms / 1s) vs refresh-time
- [ ] Maven vs Gradle for `java/`

### 2026-11-23: Freeze raw-return long-only specification for cross-coin development checks

- **Requested by Hank:** freeze the current SOL specification and apply it unchanged to XRP, DOGE and ETH.
- **Frozen artifact:** `config/frozen_raw_long_v1.yaml`; implementation in `python/notebooks/Checkpoint20.ipynb`. Changes require a newly named specification and experiment.
- **Fixed:** per-coin raw five-minute scaled-return Ridge, original seven BTC/follower features, 60-day/weekly/five-minute-purged fitting, original clipping/penalty; long-only score threshold 3, ramp 1.5, five-minute decisions and holds, one-minute delayed entry, observed touch spreads and 5 bps per transaction.
- **Controls:** own-history model and cash per coin; SOL forecast and PnL parity against prior runs. Preserve the original matched book-valid eligibility mask without adding it as an input. ETH is a follower only in the new helper/study; historical follower/leader meanings remain unchanged.
- **Interpretation:** each coin is an independent $100k-reference experiment, not a combined portfolio. July–December 2024 remains development data; keep every result, including failures, and do not tune by coin. No project code is executed by the assistant without Hank's explicit request.

### 2026-11-23: Separate SOL exit-timing development experiment

- **Requested by Hank:** focus on SOL and continue optimization after the frozen cross-coin comparison.
- **Implemented scope:** `config/sol_exit_optimization_v1.yaml` and Checkpoint21; compare fixed 3/5/10/15-minute holds, keeping the original five-minute raw forecast and long-only entry specification unchanged. The cross-coin frozen spec is preserved.
- **Selection:** preceding 60 calendar days of completed shadow tickets, minimum 30, weekly net-PnL selection, cash wins ties; independent own-history control. Open trades retain their decision-time exit horizons.
- **Checks:** original five-minute forecast application/PnL parity; constant decision-time horizon equivalence; fixed extra slippage stresses of 0/0.5/1/2 bps per transaction. July–December 2024 remains development, not independent validation. No notebook/backtest execution during creation.

### 2026-11-30: Align the research presentation with course guidance

- Reviewed Lecture 5, Lecture 9 and the historical Milestone 1 instructions against the selected research report and native Google Slides.
- Made the user/use case, feature ranges, pre-evaluation correlation criterion and prediction-versus-economics distinction explicit. The physical last slide now contains the tangible forecast-information result and net-PnL plot; supplementary evidence precedes it.
- Recorded incomplete empirical feature-distribution diagnostics, selected-model standalone/passive controls and independent evaluation in `reports/slides/guidelines-review.md`. Existing evidence does not justify claiming full rubric completion or market-independent trading alpha.
- Preserved the selected model and saved results; no models, backtests or new statistical diagnostics were run. Updated the local deck snapshot and plan after structural and visual review.

### 2026-11-30: Consolidate the presentation notebook path

- **Requested by Hank:** consolidate checkpoint notebooks around the work being presented and make the code clearer.
- **Implemented:** four notebooks under `python/notebooks/presentation/`: data/inputs, forecasts, fixed long-SOL trading rules, and results. Shared mechanics are in `python/notset/presentation.py`; `sources.json` pins 34 existing artifacts/configs by SHA-256. The selected target, fitting sample, model scaling and trading policy are retained.
- **Default behavior:** read pinned saved results and draw reporting plots. Optional switches rebuild inputs, refit the three core relative models, or replay the four selected/control schedules. Refit/replay branches require parity before saving unique reproduction artifacts and appending a registry record; they do not replace selected outputs. Notebook 4 reads the saved unsuccessful lower-cutoff and extra-input results.
- **Preserved:** original checkpoint files at their original paths, historical modules, configs, selected/frozen outputs and all 324 existing registry records. This is a presentation consolidation, not another experiment or new model selection.
- **Validation:** notebook JSON/cell structure, Python syntax, empty execution state, pinned-file hashes, identical training-scaler AST, protected-source hashes and whitespace checks. No notebook cells, fitting, backtests, diagnostics, tests or protected-data access were executed. Runtime parity remains for Hank to verify manually.

### 2026-11-30: Replace the presentation walkthrough with a fresh-data reproduction pipeline

- **Clarified by Hank:** the professor must be able to reproduce the results and validate the method on different data. Loading pinned historical results by default does not satisfy this goal. This supersedes the preceding saved-results presentation design.
- **Implemented:** notebooks 1–4 now build inputs from market data, fit all five model variants for BTC-relative and raw targets, evaluate new forecasts, generate new main/control and lower-cutoff trade schedules, and display this run's results. Their normal path has no dependency on historical predictions, scores or tickets.
- **Configuration:** `config/presentation.yaml` sets input source/location, dates, follower, fixed model/trading parameters and output run name. q/PyKX remains the original data path; an explicit three-table Parquet contract supports external evaluators without q. Both paths retain the original protected-period guard and use the same causal features, common sample and accounting.
- **Provenance:** each new run records configuration, implementation/notebook hashes, software versions and constructed-data fingerprints. Stages save new hashed artifacts and append success/failure records without modifying selected results. Later notebooks verify the run they consume. Notebook 4's optional historical comparison checks full forecast and trade tables only on the original sample.
- **Validation:** Python/notebook syntax, unexecuted notebook state, stage contracts, absence of historical-source dependencies in the core pipeline, retained feature-interval procedure, protected-source hashes and whitespace checks. Added synthetic regression checks for feature causality, training purge and artifact integrity; they were not executed. No notebook cells, fitting, backtests, diagnostics or protected-data access were run. Exact numerical parity remains unverified until Hank executes the pipeline.

### 2026-11-30: Move checkpoint history out of the active notebook directory

- **Requested by Hank:** put checkpoint notebooks in research so the paper reproduction notebooks are easier to find.
- Moved all 32 `Checkpoint*.ipynb` files from `python/notebooks/` to `research/notebooks/`. Verified every destination file against its pre-move SHA-256; notebook source, saved outputs and metadata are unchanged.
- Updated active documentation links and root navigation. `python/notebooks/presentation/` remains the supported four-stage paper reproduction path.
- Kept historical embedded self-paths, registry records, frozen manifests and recorded configuration paths as originally written. The archive README explains the old-to-new location mapping. No model/backtest execution, notebook-content rewrite, commit or push was performed.
