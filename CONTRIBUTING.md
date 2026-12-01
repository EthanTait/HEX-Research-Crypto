# Contributing

Two-person public repository. Current scope is the [selected Checkpoint31 candidate](reports/checkpoint31.md): five-minute BTC-relative SOL prediction and secondary unhedged long-only SOL PnL. Preserve historical results and configs. Claude Code sessions follow the same rules (see [CLAUDE.md](CLAUDE.md)).

Hank runs research code. A request to prepare code or update documentation does not authorize notebook execution, fitting, backtests, tests, protected-data access, commit or push. No further model/parameter tuning is currently requested. Do not commit or push unless explicitly asked.

## Never commit

- **Market data** in any form: raw `.csv.gz`, HDB partitions, parquet, pickles, or CSV extracts. The course data is not ours to redistribute. `data/` is gitignored; keep it that way.
- **The kdb license** (`kc.lic`, `k4.lic`, anything under `~/.kx`). It is tied to one person's KX account.
- **Credentials**: API keys, tokens, `.env` files.
- **Large generated output**: figures go in `output/` (gitignored). Only figures chosen for a report get copied into `reports/`.
- **Notebook outputs.** Clear outputs before committing, or install `nbstripout` so it happens automatically (see below).

## Branching

- `main` should always run. Don't push half-finished work to it.
- Do the work on short-lived branches named `<name>/<topic>`, e.g. `ethan/hdb-loader` or `<teammate>/leadership-var`.
- Open a pull request into `main`; the other person reviews and merges. Direct documentation pushes still require an explicit user request; nothing is committed or pushed automatically.

```bash
git switch main && git pull
git switch -c ethan/hdb-loader
# ...work...
git add -p                      # stage hunk by hunk and read what you're committing
git commit -m "q: loader for trade/quote csv.gz via named pipe"
git push -u origin ethan/hdb-loader
# then open a PR on GitHub
```

## Commit messages

Prefix with the layer or area, then use the imperative mood:

```
q: add refresh-time grid function
py: residualize returns on rolling PC1
java: replay engine reads merged event stream from q
docs: record decision on 250ms grid
ideas: update 01 with VAR option
```

One logical change per commit. If the message needs "and", it is probably two commits.

## Where code goes

| Kind of work | Location |
|---|---|
| Anything that touches raw ticks or needs event-time joins | `q/` |
| Features, models, evaluation, plots | `python/notset/` (package) |
| Exploration | `python/notebooks/`. Once logic is reused, move it into the package |
| Current approximate SOL accounting | `python/notset/eval/single_asset.py` |
| Deferred event-driven execution proposal | `java/`; outside the selected deliverable |
| Parameters (windows, horizons, symbols, dates) | New experiments use `config/*.yaml`; preserve historical embedded notebook settings |
| Decisions and why | `docs/DECISIONS.md` |
| One line per run with a metric | `experiments/registry.jsonl` (appended by code, never edited by hand) |
| What a run taught us | `research/LEARNINGS.md` |

## Line endings

`.gitattributes` forces LF. If you're on Windows outside WSL, also run:

```bash
git config --global core.autocrlf input
```

## Notebook hygiene

```bash
pip install nbstripout
nbstripout --install        # run once inside the repo
```

## Documentation and historical records

Use [THESIS.md](docs/THESIS.md), [EVALUATION.md](docs/EVALUATION.md) and [the selected-result summary](reports/checkpoint31.md) as the current method/evidence. Label submitted milestones and original proposals as historical rather than rewriting their claims. Frozen snapshots and manifests are immutable. The $25,791.78 frozen raw-target result differs from the selected $14,406.70 relative-target application. Describe BTC-relative labels and actual BTC positions separately.
