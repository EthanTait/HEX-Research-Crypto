# Frozen SOL long-only strategy: version 1

Frozen at Hank's request on November 24, 2026. This preserves the fixed **10-minute hold** and its existing full-year 2024 development results. It does not select the adaptive holding-period rule or authorize access to protected data.

## Frozen rules

The seven-feature SOL Ridge model predicts a volatility-scaled **five-minute raw SOL return** using BTC and SOL information. Training uses the existing 60-day window, weekly refits, five-minute purge and training-only preprocessing. Freezing the strategy preserves this refitting procedure; it does not mean freezing one fitted coefficient vector forever.

Features: `btc_ema3_15`, `gap15`, `gap60`, `own_ema3`, `tib`, `tib_diff`, `btc_vol`. Retain Checkpoint15's matched book-valid eligibility mask; book imbalance is not an input to this model.

Check entries every five minutes on the UTC grid. Divide each forecast by its trailing seven-day forecast standard deviation, shifted one minute, requiring 1,440 observations. Trade long only when this score exceeds 3. Weight is `clip((score - 3) / 1.5, 0, 1)`. Enter one minute after the decision and hold ten minutes. No overlapping positions, BTC hedge, adaptive holding-period selector or compounding. The fixed sizing budget is $100,000; quantity uses entry mid-price.

Buy at observed ask and sell at observed bid, charging 5 bps on each actual fill notional. Skip invalid entries; delay invalid exits to the first subsequent valid quote. Preserve paid same-timestamp close/reopen and the original year-end entry restriction. Funding, market impact and a capital-depletion stop are not modeled.

The machine-readable specification is [frozen_sol_long_10m_v1.yaml](../../config/frozen_sol_long_10m_v1.yaml). The archived source is authoritative for detailed feature and simulator semantics.

## Recorded results

Source run: `checkpoint22_20261124T000313Z_444d42a1`; arm: `sol_seven_hold10`. Dates: January 1–December 31, 2024.

| Metric | Saved result |
|---|---:|
| Trades | 628 |
| Gross PnL | $48,266.10 |
| Observed spread costs | $988.18 |
| Fees | $21,486.14 |
| Net PnL | **$25,791.78** |
| January–June net PnL | $12,890.94 |
| July–December net PnL | $12,900.84 |
| Net PnL with 2 extra bps per transaction | $17,197.32 |
| Own-history control, fixed 10-minute hold | $10,581.92 |
| Existing seven-feature 5-minute baseline | $18,217.77 |
| Five largest winners combined | $24,780.20 |
| Net PnL excluding five largest winners | $1,011.58 |

These dollar figures use a fixed reference sizing budget, not a compounded portfolio return. The asset, long-only restriction, threshold and holding period were selected after inspecting development results. The five largest winners account for approximately 96% of net PnL. This freeze preserves a development candidate, not an independently validated claim of profitability. No confidence interval for the 10-minute arm was produced by Checkpoint22's paired-comparison table.

## Preserved evidence and change policy

The snapshot is in `output/frozen/sol_long_10m_v1/`. It includes every Checkpoint22 result and comparator, the original full forecast file and settings, relevant notebooks/configs, and the Python research package. It is gitignored because it contains forecast and trade artifacts. Source results and registry entries remain unchanged.

The [checksum manifest](sol_long_10m_v1_manifest.json) records the original and snapshot paths, sizes and SHA-256 hashes of 75 files. Files were copied and their hashes checked; no forecasting or backtest code was executed to create this freeze. The report and specification can be versioned without publishing the underlying artifacts.

Do not overwrite this snapshot, specification or recorded results. Changes to features, training, entry/exit rules, sizing, costs or eligibility require a new named version and a separate experiment. Preserve cash, own-history and five-minute baseline comparisons and report negative outcomes. Before interpreting future performance, audit the major winning trades and declare the evaluation period and success criteria. This freeze does not open the protected 2025 archive or reserved tick capture.
