# CLAUDE.md

Guidance for Claude Code sessions in this repo. Read this, then `research/LEARNINGS.md` and the last ~10 lines of `experiments/registry.jsonl`, before proposing anything.

## What this is

HEX Research (Ethan Tait, Hank Rugg), Fordham MSQF crypto / algo trading project. Selected presentation candidate: Checkpoint31 (Hank retained it after rejecting Checkpoint32 lower thresholds; no further tuning requested), saved five-minute BTC-relative SOL forecasts applied to long-only SOL without a BTC position. Hank explicitly selected the existing five-minute residual target. This supersedes mandatory BTC trading for this experiment. Gate3/ramp1.5, five-minute decisions, one-minute delay, ten-minute hold and $100k SOL entry-notional cap remain fixed. Forecast evidence is primary; unhedged PnL retains market exposure. See config/sol_relative_btc_long_only_v1.yaml and docs/DECISIONS.md. Preserve historical hedged results and frozen raw-return artifacts. Hank runs research; no execution/backtest or protected-data access during preparation. TWAP and Java replay remain outside scope.


## How Ethan works (follow this)

- **Hank runs research code.** Prepare notebooks and perform static source checks only. Do not execute notebook cells, model fitting, backtests or research diagnostics unless Hank explicitly asks you to run them. Agreement to prepare the next experiment is not execution permission.

- **Ethan makes the decisions.** For every open choice (the `D#` items in the plan, or anything new), give 2-3 options with a recommendation and the trade-off, ask him (AskUserQuestion when available), and log the answer in `docs/DECISIONS.md` before building on it. Don't pick silently.
- Current work is documenting/presenting Checkpoint31, not resuming historical research steps. Keep `docs/PREDICTION_PLAN.md` accurate; do not check off paper/slides, winner audit or holdout work merely because documentation changed.
- Equations in plain ASCII (`e_j(t) = r_j(t) - beta_j(t) * r_BTC(t)`); LaTeX doesn't render for him.
- Tie methodology back to his MSQF coursework and the lectures by name: IS/OOS and factor models (Quant Methods), PCA / Kalman / VAR (Time Series Econometrics), backtesting logic (Risk Management), Lecture 4/5/9 slides.
- Code comments: terse, lowercase, why not what. **No docstrings** (he strips them). No essay-style markdown in notebooks.
- **q is Ethan's.** Don't write q unless he asks; you can propose interfaces and review his q. Hank owns wiring his tick capture into the data slot.
- Don't commit or push unless asked. Ethan usually commits himself.

## Delegation

Project subagents live in `.claude/agents/`. Use them when the work fits; keep conclusions, not file dumps.

| Agent | Use it for |
|---|---|
| `data-auditor` | coverage, carryover, gaps, grid alignment; fills the data-chapter table |
| `feature-surveyor` | the feature-quality and collinearity survey (distributions, corr matrix, corr with target, lag profile) |
| `leakage-auditor` | fresh-eyes review of any diff that touches features, targets, normalizers, splits or the backtest. Give it the code, not your conclusion |
| `experiment-runner` | run one config through the walk-forward, append to the registry, report vs baselines |
| `research-critic` | read the registry + LEARNINGS, count trials, flag overfitting, propose the next 2-3 changes |

Skills in `.claude/skills/`: `/m1-step` (next plan step), `/iterate` (one improvement-loop iteration), `/retro` (distill new runs into LEARNINGS), `/holdout` (guarded, logged opening of the clean OOS).

## How the project learns from its own runs

- Every run that produces a metric appends one JSON line to `experiments/registry.jsonl` (schema in `experiments/README.md`), from code, including rejected and failed runs. Never edit or delete lines.
- `research/LEARNINGS.md` holds the distilled lessons. Lines get added through `/retro` or `/iterate`, and Ethan confirms each one.
- Before proposing a change, check both: don't re-run something already rejected unless the reason it failed has changed, and say how many trials have been run so far (multiple-testing risk).
- New data gotchas found during a run get added to the gotchas list below, with Ethan's OK.

## Repo map

- `docs/`: THESIS, DATA (data chapter), EVALUATION (current forecast protocol; earlier registrations in the decision log), ARCHITECTURE (active q -> Python forecasting contract), PREDICTION_PLAN (current work), DECISIONS (log), SETUP
- `python/notset/`: package (io, features, models, eval); `python/scripts/`: one entry point per figure or result; `python/tests/`: alignment and look-ahead asserts
- `q/`: data layer (Ethan). `java/`: deferred replay proposal (not needed for the current deliverable)
- `config/*.yaml`: one per experiment; `config/local.yaml` (gitignored) has machine paths
- `output/` (gitignored): figures and run artifacts. Chosen figures are copied into `reports/.../figures/`
- `data/` (gitignored): course archive in `data/raw/fordham`, ticks in `data/raw/tick`, HDB in `data/hdb`

## Research rules (from Lecture 9 and `docs/EVALUATION.md`)

- Splits: 2023 selection and survey, 2024 sliding-window walk-forward (the improvement loop lives here), **2025-01 to 2025-11 protected holdout, only via `/holdout`**. Disclose any prior EDA/performance access before calling it untouched.
- Every normalizer is trailing: z-scores, winsor bounds, betas, vol. No full-sample statistics in anything that feeds a forecast.
- The selected target is five-minute, so preserve the five-minute purge and overlapping-label dependence. Use daily metrics and paired seven-day block uncertainty. The delayed ten-minute target in Checkpoint30 has different completion/purge requirements and is not selected.
- Linear (ridge) first. Use zero-return and own-history baselines plus matched cross-asset ablations. Keep the feature/lag menu small and log every trial.
- Correlations above ~5% with a 1-5 min forward target are suspicious: check for look-ahead first.
- Primary evidence is relative-target forecast IC and incremental prediction loss; selected secondary evidence is unhedged SOL PnL with costs, exposure, concentration and uncertainty. TWAP/desk execution is historical. Do not describe the application as hedged, cointegrated or independently validated.
- Annualize with 525,600 minutes per year (24/7 market).

## Data gotchas (verified in the homeworks; keep this list current)

- `carryover >= 1`: the bin repeats the previous one (fake zero return), and the next bar carries the whole gap. `carryover == -1`: fields NaN. Mask the stale bar **and the bar after**. **Never forward-fill returns** across these runs (the course's sample script does, and it biased BTC-SOL EMA correlation from 0.72 to 0.63).
- `ts_end` is epoch ms UTC at the **end** of the bin; a naive group-by-date puts the last bar on the next day.
- Put all names on **one common 1-min grid** before shifting; per-symbol shifts turn missing days into fake multi-day returns.
- Book rows are snapshots just after `ts_end`: shift book features 1 bar.
- EMAs hold their value through stale runs; mask derived features where the name isn't live.
- The course's `ret_ema_N` example lags the N-min return an extra N bars, which destroys the signal. Build return EMAs from 1-min returns.
- Known missing days: all datasets 2025-11-26..28; `level1_1min` ETH+SOL 2024-01-13..14, SOL+XRP 2025-11-24.

Added from the full-archive audit (2026-11-05, details in `docs/DATA.md`):

- **Join on `ts_end`, never on `bin_id`.** A level1/trade file dated D holds `ts_end` D 00:01 .. D+1 00:00; a book file holds D 00:00 .. D 23:59. Same `bin_id`, book `ts_end` is 60 s earlier. A bar's day is the file date (the HDB `date`), not `date$ts_end`.
- `carryover >= 1` is a run counter (1, 2, 3, ...); `-1` is a constant flag with NaN prices, and whole-day `-1` outages exist (BTC, ETH, DOGE on 2025-01-27). Mask on `carryover != 0`.
- Trade stale bars: XRP and DOGE have a NaN `close_price` (not a repeat) on most of them, and the flag can start one bar late (2024-11-30). Mask on `trade_count == 0` or NaN price as well.
- Level1 staleness is mostly not simultaneous: 91% of stale minutes hit only some of the 5 names, clustered in 2024-25, and trade and book are live in 99% of them. Price source on those bars is decision D12.

## Environment

WSL2 or macOS, conda env `notset` (Python 3.12, numpy, pandas, scipy, statsmodels, scikit-learn, matplotlib, pyyaml, pykx), KDB-X Community. Java/OpenJDK is optional for a deferred layer. See `docs/SETUP.md`. Data paths come from `config/local.yaml`, never hardcoded.
