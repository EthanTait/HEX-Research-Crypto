# Hank Rugg: original proposal and subsequent scope

This is a summary of the original proposal Hank supplied in conversation on November 30, 2026. The previous file was a placeholder; this is not represented as a recovered submitted document. Current methodology is in [THESIS.md](../../docs/THESIS.md).

## Original proposal: Bitcoin-Led Cross-Asset Signals for Cryptocurrency Execution Timing

Given a buy or sell parent order in a non-BTC cryptocurrency, maintain a BTC hedge against the market exposure of the unexecuted quantity, and use a one-minute forecast of the asset's BTC-adjusted return to accelerate or delay child orders relative to TWAP while guaranteeing completion by the deadline.

| Component | Original proposal |
|---|---|
| Instruments | Binance futures; BTCUSDT proxy, ETHUSDT/SOLUSDT/XRPUSDT/DOGEUSDT followers |
| History | January 2023–November2025 minute bars; optional later tick extension |
| Target | Follower forward return minus estimated intercept and beta times BTC forward return |
| Features | BTC returns/lags, own and smoothed flow, rolling beta/residual gaps, book imbalance, spreads, volatility and activity |
| Model | Separate linear/Ridge models, chronological rolling training/validation/test and final holdout |
| Execution comparison | Same randomized parent orders, sizes and deadlines; bounded signal-aware slices versus fixed TWAP |
| Hedge | BTC position on unexecuted notional, beta frozen at arrival, reduced proportionally with child fills |
| Primary metric | Median daily net hedged implementation-shortfall improvement in bps, with costs and uncertainty |

Proposed controls addressed contemporaneous correlation, stale/carried prices, bid-ask bounce, market-side bias, extreme days and changing beta. Forecasts use only information available at the decision; source returns use mids; carryover bars are excluded; model preprocessing uses training data. Tick data was an optional way to inspect sub-minute structure.

## Selected final scope

Hank retired the execution simulator and ultimately selected [Checkpoint31](../../research/notebooks/Checkpoint31.ipynb). It predicts **five-minute** BTC-relative SOL residual returns and reports daily forecast quality against own-history/zero controls. Unlike the original target, the implemented label does not subtract the estimated return-regression intercept. It uses each future minute's lagged return beta, rather than a parent-arrival frozen hedge ratio.

A secondary illustration trades SOL long only, without a BTC hedge, at score3 with a one-minute delay and ten-minute hold. There are no parent orders, randomized order sides, TWAP completion requirements or execution-improvement claims in the selected deliverable. Relative-target prediction does not hedge actual SOL exposure. See [the selected results](../checkpoint31.md) and [the decision log](../../docs/DECISIONS.md).
