import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from notset.features.trade_target import delayed_hedged_payoff
from notset.eval.tickets import fixed_hedged_tickets


def test_target_matches_delayed_fixed_beta_ticket_and_actual_label_availability():
    clock = pd.date_range('2024-01-01', periods=10, freq='min')
    mid = pd.DataFrame({'SOLUSDT': np.arange(10.) + 100,
                        'BTCUSDT': np.arange(10.) + 200}, index=clock)
    valid = pd.DataFrame(True, index=clock, columns=mid.columns)
    valid.loc[clock[3], 'BTCUSDT'] = False
    beta = pd.Series(1.3, index=clock)
    labels = delayed_hedged_payoff(mid, valid, beta, '2024-01-02', 1, 2)
    assert labels.label_end.iloc[0] == clock[4]
    assert labels.exit_delay_minutes.iloc[0] == 1
    changed_beta = beta.copy()
    changed_beta.iloc[1:] = 9.
    changed = delayed_hedged_payoff(mid, valid, changed_beta, '2024-01-02', 1, 2)
    assert changed.gross_per_SOL_notional.iloc[0] == labels.gross_per_SOL_notional.iloc[0]
    settings = {'end': '2024-01-01', 'capital_usd': 100000., 'entry_delay_minutes': 1,
                'hold_minutes': 2, 'taker_fee_bps': 5.}
    for sign in [-1., 1.]:
        weights = pd.DataFrame({'SOLUSDT': sign}, index=clock)
        tickets, _ = fixed_hedged_tickets(weights, weights * 5, beta.to_frame('SOLUSDT'),
            mid, mid - .01, mid + .02, valid, [0], ['SOLUSDT'], settings)
        assert np.isclose(sign * tickets.entry_gross_notional.iloc[0] * labels.gross_per_combined_notional.iloc[0],
                          tickets.gross_pnl.iloc[0])
    assert not (labels.label_end.iloc[0] < clock[4])
    missing_entry = valid.copy()
    missing_entry.loc[clock[1], 'SOLUSDT'] = False
    invalid = delayed_hedged_payoff(mid, missing_entry, beta, '2024-01-02', 1, 2)
    assert np.isnan(invalid.gross_per_SOL_notional.iloc[0])


if __name__ == '__main__':
    test_target_matches_delayed_fixed_beta_ticket_and_actual_label_availability()
    print('trade-target timing, fixed beta, both signs, stale exits and invalid entries passed')
