import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from notset.eval.beta import daily_ticket_marks, factor_alpha, block_mean_interval


def test_cross_midnight_marks_and_missing_valuation():
    clock = pd.date_range('2024-01-01 23:59', periods=4, freq='min')
    prices = pd.Series([100., 102., 103., 104.], index=clock)
    tickets = pd.DataFrame([dict(entry_time=clock[0], exit_time=clock[-1], quantity=2.,
        entry_spread_cost=.1, exit_spread_cost=.2, entry_fee=.3, exit_fee=.4,
        gross_pnl=8., net_pnl=7.)])
    calendar = pd.date_range('2024-01-01', periods=2)
    ok = pd.Series(True, index=clock)
    daily = daily_ticket_marks(tickets, prices, ok, calendar)
    assert np.allclose(daily.gross, [4., 4.])
    assert np.allclose(daily.net, [3.6, 3.4])
    ok.iloc[1] = False
    stale = daily_ticket_marks(tickets, prices, ok, calendar)
    assert np.allclose(stale.gross, [0., 8.])
    assert np.isclose(stale.net.sum(), 7.)


def test_beta_only_has_zero_alpha():
    rng = np.random.default_rng(42)
    factors = pd.DataFrame({'SOL': rng.normal(0, .03, 366)})
    result = factor_alpha(.25 * factors.SOL, factors)
    assert abs(result['daily_alpha_bps']) < 1e-10
    assert np.isclose(result['beta_SOL'], .25)
    estimate = block_mean_interval(np.ones(366))
    assert estimate['low95_usd'] == estimate['high95_usd'] == 1.


if __name__ == '__main__':
    test_cross_midnight_marks_and_missing_valuation()
    test_beta_only_has_zero_alpha()
    print('beta accounting and regression checks passed')
