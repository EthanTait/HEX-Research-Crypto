# q data layer

Updated November 30, 2026. The historical minute HDB supplies Python's five-minute BTC-relative SOL research and secondary unhedged SOL accounting. q is the data/query layer; no live signal service or Java replay integration is required. Current method: [THESIS.md](../docs/THESIS.md); interfaces: [ARCHITECTURE.md](../docs/ARCHITECTURE.md).

Ethan owns q. Propose/review changes here; do not modify q implementation without an explicit request.

| Location | Role |
|---|---|
| `schema/bars.q` | Course-column definitions for `l1bar`, `tradebar`, `bookbar` |
| `load/bars.q` | Raw compressed archive ingestion into partitioned HDB |
| `lib/bars.q` | `bars[tbl; syms; d0; d1; cols]`, `coverage[tbl; d0; d1]` |
| `lib/cfg.q` | Existing path configuration reader |
| `init.q` | HDB/query initialization for q and PyKX |

Historical ingestion and query coverage were recorded as passing on November 6, 2026. This documentation update does not rerun ingestion or audit the HDB. Initialize from the repo root; mounting the HDB can move the process working directory, so subsequent research paths should be absolute.

Preserve source-file partition dates, query on `ts_end`, and maintain a common minute grid. Python masks stale/post-stale returns and shifts book features one minute. See [DATA.md](../docs/DATA.md). Checkpoint31 loads saved forecasts and queries permitted development quotes; it does not need another raw-file research backend.

Paths come from gitignored `config/local.yaml`. Never write into raw source data or commit market data/licenses. Loading a historical archive is distinct from authorization to inspect protected performance. The 2025 research guard and reserved ticks remain in force.

Tick schema/loading/aggregation remain deferred. The [tick plan](../reports/tick-study/README.md) requires venue/schema compatibility and access controls before any future evaluation; no tick or q work is needed to present the selected candidate.
