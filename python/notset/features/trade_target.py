import numpy as np
import pandas as pd


def delayed_hedged_payoff(mid, quote_ok, beta, end_exclusive,
                          entry_delay_minutes=1, hold_minutes=10):
    # labels may use future prices; callers must purge using the actual completion timestamp
    clock = mid.index
    assert quote_ok.index.equals(clock) and beta.index.equals(clock)
    assert clock.is_unique and clock.is_monotonic_increasing
    assert clock.to_series().diff().dropna().eq(pd.Timedelta(minutes=1)).all()
    assert entry_delay_minutes >= 1 and hold_minutes >= 1
    joint = quote_ok[['SOLUSDT', 'BTCUSDT']].all(axis=1).to_numpy(dtype=bool)
    end = pd.Timestamp(end_exclusive)
    n = len(clock)
    decision = np.arange(n)
    entry = decision + entry_delay_minutes
    scheduled = entry + hold_minutes
    valid_exits = np.flatnonzero(joint & (clock < end))
    slots = np.searchsorted(valid_exits, scheduled)
    reachable = (entry < n) & (scheduled < n) & (slots < len(valid_exits))
    reachable &= clock + pd.Timedelta(minutes=entry_delay_minutes + hold_minutes) < end
    eligible = np.flatnonzero(reachable)
    eligible = eligible[joint[entry[eligible]] & np.isfinite(beta.iloc[eligible].to_numpy(dtype=float))]
    exits = valid_exits[slots[eligible]]
    entries = entry[eligible]
    sol = mid.SOLUSDT.to_numpy(dtype=float)
    btc = mid.BTCUSDT.to_numpy(dtype=float)
    b = beta.iloc[eligible].to_numpy(dtype=float)
    assert (sol[entries] > 0).all() and (btc[entries] > 0).all()
    assert np.isfinite(sol[exits]).all() and np.isfinite(btc[exits]).all()
    # simple returns exactly match fixed-quantity ticket PnL; do not sum rolling-beta log residuals
    gross = sol[exits] / sol[entries] - 1 - b * (btc[exits] / btc[entries] - 1)
    result = pd.DataFrame(index=clock)
    result['gross_per_SOL_notional'] = np.nan
    result['gross_per_combined_notional'] = np.nan
    result.loc[clock[eligible], 'gross_per_SOL_notional'] = gross
    result.loc[clock[eligible], 'gross_per_combined_notional'] = gross / (1 + np.abs(b))
    timestamp_values = clock.to_numpy(dtype='datetime64[ns]')
    for name, positions in [('entry_time', entries), ('scheduled_exit', scheduled[eligible]), ('label_end', exits)]:
        values = np.full(n, np.datetime64('NaT'), dtype='datetime64[ns]')
        values[eligible] = timestamp_values[positions]
        result[name] = values
    result['exit_delay_minutes'] = np.nan
    result.loc[clock[eligible], 'exit_delay_minutes'] = exits - scheduled[eligible]
    result['beta_at_decision'] = beta
    assert (result.label_end.dropna() < end).all()
    return result
