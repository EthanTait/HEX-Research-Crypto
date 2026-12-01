import numpy as np
import pandas as pd

from ..features.base import live


def daily_market_regimes(mid, carryover, lookback_days=30):
    assert lookback_days == 30
    assert mid.index.equals(carryover.index) and mid.columns.equals(carryover.columns)
    assert mid.index.is_unique and mid.index.is_monotonic_increasing
    prices = mid.where(live(mid, carryover) & np.isfinite(mid) & mid.gt(0)).resample('D').asfreq()
    returns = prices / prices.shift(lookback_days) - 1
    result = pd.DataFrame(index=prices.index)
    for symbol, name in [('SOLUSDT', 'SOL'), ('BTCUSDT', 'BTC')]:
        r = returns[symbol]
        result[name + '_return_30d'] = r
        result[name + '_regime'] = np.select(
            [r.gt(0), r.lt(0), r.eq(0)], ['up', 'down', 'flat'], default='unknown')
    result['joint_regime'] = 'SOL_' + result.SOL_regime + '_BTC_' + result.BTC_regime
    result.loc[result.SOL_regime.eq('unknown') | result.BTC_regime.eq('unknown'), 'joint_regime'] = 'unknown'
    result['asof'] = result.index
    result['return_start'] = result.index - pd.Timedelta(days=lookback_days)
    return result


def conditional_block_interval(series, labels, group, statistic='mean', block_days=7,
                               samples=2000, seed=42, minimum_days=10):
    # resample the full calendar and its labels together; never join disjoint regime days
    assert series.index.equals(labels.index) and series.index.is_unique
    assert statistic in ['mean', 'median']
    frame = pd.DataFrame({'value': series, 'label': labels}).sort_index()
    frame = frame.reindex(pd.date_range(frame.index.min(), frame.index.max(), freq='D'))
    values = frame.value.to_numpy(dtype=float)
    selected = frame.label.eq(group).to_numpy() & np.isfinite(values)
    reducer = np.mean if statistic == 'mean' else np.median
    count = int(selected.sum())
    estimate = float(reducer(values[selected])) if count else np.nan
    result = {'estimate': estimate, 'low95': np.nan, 'high95': np.nan, 'days': count}
    if count < minimum_days or len(frame) < block_days:
        return result
    rng = np.random.default_rng(seed)
    offsets = np.arange(block_days)
    draws = []
    for _ in range(samples):
        starts = rng.integers(len(frame) - block_days + 1, size=int(np.ceil(len(frame) / block_days)))
        indices = (starts[:, None] + offsets).ravel()[:len(frame)]
        mask = selected[indices]
        if mask.any():
            draws.append(reducer(values[indices][mask]))
    if len(draws) >= .95 * samples:
        result['low95'], result['high95'] = map(float, np.quantile(draws, [.025, .975]))
    return result
