import numpy as np
import pandas as pd
import statsmodels.api as sm


def daily_ticket_marks(tickets, mid, quote_ok, calendar):
    # value open quantities across midnight rather than attributing all gains to exit day
    daily = pd.DataFrame(0.0, index=calendar, columns=['gross', 'spread', 'fees'])
    valuation_mid = mid.where(quote_ok).ffill()
    for row in tickets.itertuples():
        entry, exit = pd.Timestamp(row.entry_time), pd.Timestamp(row.exit_time)
        previous = float(mid.loc[entry])
        boundary = entry.normalize() + pd.Timedelta(days=1)
        while boundary <= exit:
            # last observed quote values an open position; it never supplies a simulated fill
            price = float(valuation_mid.loc[boundary])
            if not np.isfinite(price):
                raise ValueError(f'No prior valuation quote: {boundary}')
            daily.loc[boundary - pd.Timedelta(days=1), 'gross'] += row.quantity * (price - previous)
            previous = price
            boundary += pd.Timedelta(days=1)
        # a fill at midnight belongs to the new day; zero holding increments are harmless
        daily.loc[exit.normalize(), 'gross'] += row.quantity * (float(mid.loc[exit]) - previous)
        daily.loc[entry.normalize(), 'spread'] += row.entry_spread_cost
        daily.loc[exit.normalize(), 'spread'] += row.exit_spread_cost
        daily.loc[entry.normalize(), 'fees'] += row.entry_fee
        daily.loc[exit.normalize(), 'fees'] += row.exit_fee
    daily['net'] = daily.gross - daily.spread - daily.fees
    if not np.isclose(daily.gross.sum(), tickets.gross_pnl.sum()):
        raise AssertionError('Gross mark reconciliation failed')
    if not np.isclose(daily.net.sum(), tickets.net_pnl.sum()):
        raise AssertionError('Net mark reconciliation failed')
    return daily


def exposure_minutes(tickets):
    return float((tickets.entry_gross_notional * tickets.holding_minutes).sum())


def block_mean_interval(values, seed=42, samples=2000, block=7):
    values = np.asarray(values, dtype=float)
    if not np.isfinite(values).all() or len(values) < block:
        raise ValueError('Need complete chronological daily observations')
    windows = np.lib.stride_tricks.sliding_window_view(values, block)
    rng = np.random.default_rng(seed)
    out = np.empty(samples)
    for i in range(samples):
        draw = windows[rng.integers(len(windows), size=int(np.ceil(len(values) / block)))].ravel()[:len(values)]
        out[i] = draw.mean()
    lo, hi = np.quantile(out, [.025, .975])
    return {'mean_daily_usd': values.mean(), 'low95_usd': lo, 'high95_usd': hi}


def factor_alpha(daily_return, factors, lags=7):
    frame = pd.concat([daily_return.rename('strategy'), factors], axis=1).dropna()
    fit = sm.OLS(frame.strategy, sm.add_constant(frame[factors.columns], has_constant='add')).fit(
        cov_type='HAC', cov_kwds={'maxlags': lags})
    ci = fit.conf_int().loc['const']
    result = {'days': len(frame), 'daily_alpha_bps': fit.params['const'] * 10000,
              'alpha_low95_bps': ci.iloc[0] * 10000, 'alpha_high95_bps': ci.iloc[1] * 10000,
              'alpha_pvalue_HAC': fit.pvalues['const'], 'R_squared': fit.rsquared}
    result.update({'beta_' + k: fit.params[k] for k in factors})
    return result
