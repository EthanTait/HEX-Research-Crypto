# Reserved ticks: optional forward evaluation

Updated November 30, 2026. The selected presentation candidate is [Checkpoint31](../../research/notebooks/Checkpoint31.ipynb): five-minute BTC-relative SOL forecasts with a secondary unhedged long-only application. Tick work is not required to present it. All collected ticks remain reserved; this document authorizes no performance inspection, fitting or replay.

Hank previously reported approximately 32 GB compressed over five weeks. Exact venue, symbols, dates, fields and coverage remain to be documented. This capture is separate from the guarded 2025 historical holdout.

## Future evaluation contract

Use compatible one-minute aggregates to evaluate the same **five-minute residual target**, own-history control and fixed selected rules, rather than silently returning to a next-minute raw-return target. Preserve the source timestamp, stale-data, beta and scale conventions. Any secondary SOL PnL must retain its unhedged interpretation and explicitly reconcile venue-specific spreads, fees and funding availability. Minute aggregates still do not validate queue/fill realism or a parent-order/TWAP application.

No portion of the reserved capture is available for choosing features, windows, lags, targets or thresholds by default. Resolve the training/refit gap between the historical archive and capture without silently training on reserved ticks. Five weeks of ticks provide roughly five weeks of day-level evidence, not billions of independent outcomes.

## Before any future performance access

- [ ] Document venue, symbols, boundaries, timestamp semantics, duplicates, gaps and reconnects through operational checks without signal/performance exploration.
- [ ] Resolve compatibility and verify aggregation on synthetic or separate non-holdout fixtures.
- [ ] Specify/freeze the evaluation, baselines, fitting/refit policy, selected application rules, metrics and acceptance criteria.
- [ ] Implement tick-specific access enforcement; the historical date guard alone does not protect tick data.
- [ ] Disclose prior exposure and obtain explicit authorization for the declared evaluation.
- [ ] Save all declared results, including negative transfer, with config/revision and `split: tick_holdout`.

Tick schema/loading/aggregation/access enforcement remain deferred. No tick replay engine has been implemented for the current study. Hank owns the capture integration slot. Current delivery plan: [PREDICTION_PLAN.md](../../docs/PREDICTION_PLAN.md).
