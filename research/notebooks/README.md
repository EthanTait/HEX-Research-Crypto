# Archived checkpoint research

`Checkpoint1.ipynb` through `Checkpoint32.ipynb` are the original experiment history, moved from `python/notebooks/` without changing their contents or saved outputs.

For the paper reproduction, run the [four presentation notebooks](../../python/notebooks/presentation/README.md). They rebuild inputs, fit models, generate trades and evaluate results using [presentation.yaml](../../config/presentation.yaml).

Key historical sources:

- [Checkpoint15](Checkpoint15.ipynb): SOL-specific forecast and input comparisons.
- [Checkpoint31](Checkpoint31.ipynb): selected BTC-relative forecasts and unhedged long-SOL application.
- [Checkpoint32](Checkpoint32.ipynb): rejected lower-entry-cutoff comparison.

The [historical notebook map](../../python/README.md#notebook-map) describes all 32 experiments.

These files preserve the exact source and output bytes used in the research history. Embedded self-paths and original paths in registry records, configurations and frozen manifests remain as recorded; they refer to the former `python/notebooks/` location. The archive is for inspection and provenance, not the supported rerun sequence. Use the presentation pipeline for fresh reproduction. No experiment artifacts or registry entries were moved or rewritten.
