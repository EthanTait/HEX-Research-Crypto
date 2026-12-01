# Experiment records

Updated November 30, 2026. `registry.jsonl` is an append-only record of research runs, written by `python/notset/eval/registry.py`. Preserve all existing lines, including negative results and historical definitions. Candidate selection belongs in [DECISIONS.md](../docs/DECISIONS.md); never edit an old verdict or metric to match a later decision.

## Selected evidence

| Source | Role |
|---|---|
| `checkpoint15_20261123T231613Z_dc827fb9` | Fitted SOL-only relative/raw forecasts and controls |
| `checkpoint31_20261130T205843Z_afe6cfc2` | Selected application and forecast evaluation; arm `relative_seven` |
| `checkpoint32_20261130T210709Z_f7588d67` | Rejected lower-threshold participation extension |
| `checkpoint22_20261124T000313Z_444d42a1` | Frozen raw-return comparison; not the selected target |

The selected scope is five-minute BTC-relative prediction plus secondary unhedged, long-only SOL PnL. See [results](../reports/checkpoint31.md). Run counts include controls, cash and repeated references; they are not counts of independent hypotheses or new fitted models.

## Record contract

The registry is heterogeneous because the project evolved. Current checkpoint records include:

| Field | Meaning |
|---|---|
| `run_id`, `experiment`, `notebook`, `arm` | Exact experiment and comparison identity |
| `settings` | Target, instruments, timing, costs, sizing and access settings |
| `dates`, `split` | Reporting interval and its development/holdout interpretation |
| `metrics` | Metrics for that arm; forecast tables may live in separate artifacts |
| `artifact_dir` | Actual saved path; Checkpoints31/32 use `output/checkpointN/<run_id>/` |
| `reference_hashes`, `source_hashes`, `notebook_source_sha256` | Provenance for saved inputs and implementation |
| `git_hash`, `dirty`, `versions` | Code/environment context; dirty scope can differ by caller |
| `status`, `verdict`, `disclosure` | Run-time outcome and interpretation, not later presentation selection |

Historical runners may instead use `config`, `followers`, `horizon_bars`, nested forecast/PnL metrics or other fields. Do not invent missing fields or relabel historical five-minute/hedged runs as the selected application. Existing run status/settings may reflect creation-time wording; do not infer that saved results are unexecuted from a config's `prepared` string alone.

## Splits and artifacts

2023 is survey/setup; 2024 is repeatedly inspected development. Newer records explicitly say `previously_inspected_2024_development`; older `walk_forward` labels do not restore independence. The separate 2025 holdout and reserved ticks require their guarded protocols and disclosure of prior exposure.

Artifacts remain local under the record's actual `artifact_dir`, commonly `output/`. The earlier example path `experiments/runs/` is not a universal artifact location. Do not publish market-data extracts, forecast pickles or trade ledgers merely to make a README link work. Include chosen aggregate tables and figures in reports when appropriate.

No registry records are appended for documentation edits. Hank runs research; preparation and presentation selection do not authorize fitting, backtests, tests, protected-data evaluation, commit or push.
