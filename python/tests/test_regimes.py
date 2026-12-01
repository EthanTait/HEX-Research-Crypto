import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from notset.eval.regimes import daily_market_regimes, conditional_block_interval


def test_regime_is_known_at_midnight_and_missing_endpoints_stay_unknown():
    clock = pd.date_range('2023-10-01', '2023-12-01', freq='min')
    mid = pd.DataFrame({'SOLUSDT': np.linspace(100, 200, len(clock)),
                        'BTCUSDT': np.linspace(200, 100, len(clock))}, index=clock)
    carry = pd.DataFrame(0, index=clock, columns=mid.columns)
    regimes = daily_market_regimes(mid, carry)
    assert regimes.loc['2023-11-15', 'joint_regime'] == 'SOL_up_BTC_down'
    changed = mid.copy()
    changed.loc['2023-11-15 00:01':, 'SOLUSDT'] *= .01
    later = daily_market_regimes(changed, carry)
    pd.testing.assert_series_equal(regimes.loc['2023-11-15'], later.loc['2023-11-15'])
    missing = mid.copy()
    missing.loc['2023-10-16', 'SOLUSDT'] = np.nan
    missing_regimes = daily_market_regimes(missing, carry)
    assert missing_regimes.loc['2023-11-15', 'SOL_regime'] == 'unknown'
    assert missing_regimes.loc['2023-11-15', 'joint_regime'] == 'unknown'


def test_conditional_uncertainty_and_sparse_groups():
    days = pd.date_range('2024-01-01', periods=70)
    values = pd.Series(3., index=days)
    labels = pd.Series(np.where(np.arange(70) % 2 == 0, 'up', 'down'), index=days)
    result = conditional_block_interval(values, labels, 'down', samples=100)
    assert result['days'] == 35 and result['estimate'] == 3.
    assert result['low95'] == result['high95'] == 3.
    labels.iloc[:2] = 'rare'
    sparse = conditional_block_interval(values, labels, 'rare', samples=100)
    assert sparse['days'] == 2 and np.isnan(sparse['low95'])


if __name__ == '__main__':
    test_regime_is_known_at_midnight_and_missing_endpoints_stay_unknown()
    test_conditional_uncertainty_and_sparse_groups()
    print('regime timing, missing endpoints, calendar blocks and sparse-group checks passed')
