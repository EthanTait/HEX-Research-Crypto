# Individual research plans and scope history

Updated November 30, 2026. The selected deliverable is [Checkpoint31](../../research/notebooks/Checkpoint31.ipynb): five-minute BTC-relative SOL prediction with a secondary unhedged long-only application. See [the thesis](../../docs/THESIS.md), [results](../checkpoint31.md) and [decision history](../../docs/DECISIONS.md).

- [ethan.md](ethan.md) preserves Ethan's original plan; its execution use case and broader asset menu are historical.
- [hank.md](hank.md) summarizes the original proposal Hank supplied in conversation on November 30. The earlier placeholder contained no submitted text, so this is not labeled a recovered submission.

The original proposal asked whether BTC-relative forecasts could improve completion-constrained execution against TWAP while hedging unexecuted quantity. The execution application was retired because minute data do not establish intraminute ordering and fills. Later next-minute raw-return and mandatory two-leg directions were also superseded. The selected five-minute target is an explicit horizon change from the original one-minute proposal; current trading has no BTC position.

Do not retrofit the final result into original proposals or claim that the selected specification was preregistered. Original submitted milestones retain their definitions.
