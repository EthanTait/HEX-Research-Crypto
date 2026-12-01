# Java: deferred execution proposal

Updated November 30, 2026. The selected deliverable is five-minute BTC-relative SOL forecasting with a secondary unhedged long-only application in Python. **No Java engine, replay, parent-order scheduling or TWAP simulation is required.** See [the current plan](../docs/PREDICTION_PLAN.md).

This directory represents an earlier proposed event-driven execution layer. No Maven replay engine is implemented. A future execution study would need a separate specification and suitable event-level development data; the reserved tick capture is not implicitly available for that purpose. The current approximate taker accounting lives in `python/notset/eval/single_asset.py` and does not validate intraminute fills or order routing.
