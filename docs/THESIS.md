# Thesis: BTC-relative SOL return prediction

Updated December 14, 2026. Hank selected [Checkpoint31](../research/notebooks/Checkpoint31.ipynb) for presentation after rejecting Checkpoint32's lower entry thresholds. The selected configuration is [sol_relative_btc_long_only_v1.yaml](../config/sol_relative_btc_long_only_v1.yaml). No further tuning is requested.

## Research question

Do BTC momentum, SOL/BTC relative gaps and trading flow improve forecasts of SOL's future BTC-adjusted return beyond SOL's own momentum and flow?

A positive answer requires incremental predictive evidence against the matched own-history model. Contemporaneous correlation, a positive unhedged PnL, or the presence of BTC inputs alone does not establish causal BTC leadership.

## Exact target

Let r_SOL(t) and r_BTC(t) be one-minute log mid-price returns on the shared minute grid, with stale and post-stale bars masked.

```text
beta(t) = trailing 7-day OLS return slope, shifted 1 minute
residual(t) = r_SOL(t) - beta(t) * r_BTC(t)
sigma_e(t) = sqrt(EWMA(residual^2)), 1-day half-life
y5(t) = sum(residual(t+1), ..., residual(t+5)) / sigma_e(t)
```

The beta estimate uses pairwise valid returns, at least max(window/4, 60) observations, and data through t−1. Residual volatility uses information through t and requires 360 observations. The target subtracts the return slope times BTC return, **not the fitted regression intercept**. Each future residual uses that minute's lagged beta; it is not a decision-time fixed-beta trade payoff. All five future residuals must be available.

This target is neither raw SOL return, a SOL/BTC price ratio, nor evidence of price-level cointegration. Cointegration features were discussed and left out. One-minute describes the source bars, not the selected prediction horizon.

## Selected model

Checkpoint15 fitted separate SOL-only Ridge models. Checkpoint31 retains the historical saved forecasts. The current presentation pipeline refits the same model specification on all valid seven-input observations.

| Feature | Definition |
|---|---|
| `btc_ema3_15` | BTC one-minute return EMA(span 3) minus EMA(span 15) |
| `gap15` | Sum of the past 15 one-minute BTC-adjusted SOL residuals |
| `gap60` | Sum of the past 60 residuals |
| `own_ema3` | SOL one-minute return EMA(span 3) |
| `tib` | SOL buy/sell volume imbalance smoothed with EMA(span 5) |
| `tib_diff` | SOL smoothed imbalance minus BTC smoothed imbalance |
| `btc_vol` | Log of BTC trailing return RMS volatility |

Use 60 calendar days of training, seven-day test blocks, a five-minute purge, training-only feature standardization and clipping to ±5. Fit targets are clipped to ±5; evaluation labels are not clipped. Ridge penalty is alpha = number of training rows (alpha-per-row 1.0), with the fitted model intercept retained. This fitted prediction intercept is distinct from subtracting an intercept in the target.

The selected model requires its seven actual inputs. The own-history control uses SOL momentum and SOL flow on the same target and eligible rows. Quote liveness, valid returns, trailing-state warm-up and completed training labels remain required. Current results and sources are in the [project report](../reports/final/HEX_project_report.pdf).

## Secondary application: long SOL alone

```text
score(t) = forecast(t) / prior 7-day forecast standard deviation
weight(t) = clip((score(t) - 3) / 1.5, 0, 1)
SOL quantity = $100,000 * weight(t) / entry mid
```

Score scaling is shifted one minute, requires 1,440 observations, and does not subtract a trailing mean. Check every five minutes on the UTC grid, enter one minute later, and hold ten minutes. Buy at observed ask, sell at observed bid, and charge 5 bps per side on actual fill notional. Skip invalid entries; delay invalid exits to the first valid SOL quote before year-end. No overlap; paid close/reopen at the same timestamp is allowed.

There is **no BTC position**. Relative-target forecasts do not hedge the SOL position. The five-minute target and delayed ten-minute holding payoff intentionally remain different; the selected method does not claim exact target/payoff alignment.

## Evidence and limits

The [current project report](../reports/final/HEX_project_report.pdf) reports median daily IC 0.0524 versus 0.0229 for own-history, $14,357.16 net secondary PnL and positive PnL in both calendar halves. Incremental ranking evidence is clearer than magnitude calibration or profitability inference. PnL is concentrated in five winners, and all headline results use repeatedly inspected 2024 development data.

The original execution/TWAP application, subsequent next-minute raw-return proposal and mandatory traded BTC-hedge branch are historical. Their definitions remain in [the decision log](DECISIONS.md), original notebooks and submitted reports. Current evaluation rules: [EVALUATION.md](EVALUATION.md).
