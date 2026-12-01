# data/ (local only)

This is the only tracked file in `data/`. Everything else here is gitignored.

```
data/
├── raw/fordham/   # course 1-min archive, as delivered
├── raw/tick/      # Hank's tick capture
└── hdb/           # built by q/load/ from raw/
```

See [`../docs/DATA.md`](../docs/DATA.md).

Current use (November 30, 2026): historical one-minute bars support the selected five-minute BTC-relative SOL forecast and secondary unhedged long-only application. The 2025 evaluation archive and reserved ticks remain separately protected; documentation and presentation selection authorize no performance access. See [the evaluation protocol](../docs/EVALUATION.md).
