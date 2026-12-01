import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from notset.eval.tickets import fixed_hedged_tickets, hedged_leg_ledgers
from notset.eval.beta import daily_ticket_marks


def test_beta_hedge_offsets_market_move_and_reconciles_costs():
    clock = pd.date_range('2024-01-01', periods=5, freq='min')
    mid = pd.DataFrame({'SOLUSDT': [100., 100., 102., 104., 104.],
                        'BTCUSDT': [200., 200., 202., 204., 204.]}, index=clock)
    bid, ask = mid - .01, mid + .02
    weights = pd.DataFrame({'SOLUSDT': 1.}, index=clock)
    scores, betas = weights * 4.5, weights * 2.
    ok = pd.DataFrame(True, index=clock, columns=mid.columns)
    settings = {'end': '2024-01-01', 'entry_delay_minutes': 1, 'hold_minutes': 2,
                'capital_usd': 100000., 'taker_fee_bps': 5.}
    tickets, _ = fixed_hedged_tickets(weights, scores, betas, mid, bid, ask, ok, [0], ['SOLUSDT'], settings)
    assert np.isclose(tickets.gross_pnl.iloc[0], 0.)
    assert np.isclose(tickets.entry_gross_notional.iloc[0], 100000.)
    assert tickets.alt_quantity.iloc[0] > 0 and tickets.btc_quantity.iloc[0] < 0
    legs = hedged_leg_ledgers(tickets, mid, bid, ask, 5.)
    calendar = pd.date_range('2024-01-01', periods=1)
    marks = sum((daily_ticket_marks(legs[leg], mid[symbol], ok[symbol], calendar)
                 for leg, symbol in [('sol', 'SOLUSDT'), ('btc', 'BTCUSDT')]))
    assert np.isclose(marks.net.sum(), tickets.net_pnl.sum())
    assert marks.net.sum() < 0
    # missing hedge entry must skip the entire ticket
    bad = ok.copy()
    bad.loc[clock[1], 'BTCUSDT'] = False
    skipped, _ = fixed_hedged_tickets(weights, scores, betas, mid, bid, ask, bad, [0], ['SOLUSDT'], settings)
    assert skipped.empty
    empty_legs = hedged_leg_ledgers(skipped, mid, bid, ask, 5.)
    assert empty_legs['sol'].empty and empty_legs['btc'].empty
    empty_marks = daily_ticket_marks(empty_legs['sol'], mid.SOLUSDT, ok.SOLUSDT, calendar)
    assert empty_marks.net.sum() == 0


def test_short_SOL_long_BTC_uses_correct_fills_and_blocks_overlap():
    clock = pd.date_range('2024-01-01', periods=8, freq='min')
    mid = pd.DataFrame({'SOLUSDT': [100., 100., 102., 104., 104., 102., 100., 100.],
                        'BTCUSDT': [200., 200., 202., 204., 204., 202., 200., 200.]}, index=clock)
    bid, ask = mid - .01, mid + .02
    weights = pd.DataFrame({'SOLUSDT': [1., -1., 0., -1., 0., 0., 0., 0.]}, index=clock)
    scores = weights * 4.5
    betas = pd.DataFrame({'SOLUSDT': 2.}, index=clock)
    ok = pd.DataFrame(True, index=clock, columns=mid.columns)
    settings = {'end': '2024-01-01', 'entry_delay_minutes': 1, 'hold_minutes': 2,
                'capital_usd': 100000., 'taker_fee_bps': 5.}
    tickets, decisions = fixed_hedged_tickets(weights, scores, betas, mid, bid, ask, ok,
                                             [0, 1, 3], ['SOLUSDT'], settings)
    assert len(tickets) == 2 and decisions.status.iloc[1] == 'previous_ticket_open'
    row = tickets.iloc[1]
    assert row.alt_quantity < 0 and row.btc_quantity > 0
    expected = (row.alt_quantity * (ask.loc[row.exit_time, 'SOLUSDT'] - bid.loc[row.entry_time, 'SOLUSDT'])
                + row.btc_quantity * (bid.loc[row.exit_time, 'BTCUSDT'] - ask.loc[row.entry_time, 'BTCUSDT']))
    assert np.isclose(row.after_spread_pnl, expected)
    legs = hedged_leg_ledgers(tickets, mid, bid, ask, 5.)
    assert np.isclose(legs['sol'].net_pnl.sum() + legs['btc'].net_pnl.sum(), tickets.net_pnl.sum())
    assert tickets.entry_gross_notional.le(100000. * (1 + 1e-10)).all()


if __name__ == '__main__':
    test_beta_hedge_offsets_market_move_and_reconciles_costs()
    test_short_SOL_long_BTC_uses_correct_fills_and_blocks_overlap()
    print('hedge sizing, long/short fills, nonoverlap, costs, joint validity and daily marks passed')
