from pathlib import Path
import hashlib
import json
import sys
import uuid

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'python'))
from notset import io
from notset.features.base import live
from notset.eval.single_asset import fixed_single_asset_tickets
from notset.eval.beta import daily_ticket_marks, exposure_minutes, block_mean_interval, factor_alpha
from notset.eval.registry import append


def run():
    settings = {'symbol': 'SOLUSDT', 'start': '2024-01-01', 'end': '2024-12-31',
                'capital_usd': 100000., 'hold_minutes': 10, 'entry_delay_minutes': 1,
                'taker_fee_bps': 5., 'block_days': 7, 'seed': 42,
                'day_shifts': list(range(7, 358, 7))}
    spec_path = ROOT / 'config/frozen_sol_long_10m_v1.yaml'
    manifest = json.loads((ROOT / 'reports/frozen/sol_long_10m_v1_manifest.json').read_text())
    assert hashlib.sha256(spec_path.read_bytes()).hexdigest() == manifest['spec_sha256']
    # read the verified snapshot, not subsequently edited development artifacts
    archive = ROOT / 'output/frozen/sol_long_10m_v1'
    for record in manifest['files']:
        assert hashlib.sha256((ROOT / record['snapshot_path']).read_bytes()).hexdigest() == record['sha256']
    run22 = archive / 'output/checkpoint22/checkpoint22_20261124T000313Z_444d42a1'
    run15 = archive / 'output/checkpoint15/checkpoint15_20261123T231613Z_dc827fb9'
    original = pd.read_pickle(run22 / 'sol_seven_hold10_tickets.pkl')
    own = pd.read_pickle(run22 / 'own_history_hold10_tickets.pkl')
    forecast = pd.read_pickle(run15 / 'raw_sol_y5_full_predictions.pkl').xs('SOLUSDT', level='sym')['sol_seven']
    assert original.entry_time.min() >= pd.Timestamp('2024-01-01')
    assert original.exit_time.max() < pd.Timestamp('2025-01-01')
    # q reads file dates through december 31 only; its final midnight is that file's bar end
    quotes = io.panel('l1bar', ['SOLUSDT', 'BTCUSDT'], '2023-11-01', settings['end'],
                      ['close_mid', 'close_bid', 'close_ask'])
    mid, bid, ask = (quotes[c]['SOLUSDT'] for c in ['close_mid', 'close_bid', 'close_ask'])
    valid = live(quotes['close_mid'], quotes['carryover'])
    ok = valid.SOLUSDT & np.isfinite(mid) & np.isfinite(bid) & np.isfinite(ask)
    ok &= mid.gt(0) & bid.gt(0) & ask.ge(bid) & mid.ge(bid) & mid.le(ask)
    clock = mid.index
    assert clock.to_series().diff().dropna().eq(pd.Timedelta(minutes=1)).all()
    start, end = pd.Timestamp('2024-01-01'), pd.Timestamp('2025-01-01')
    year = clock[(clock >= start) & (clock < end)]
    calendar = pd.date_range(start, end - pd.Timedelta(days=1), freq='D', name='day')
    signals = forecast.reindex(clock)
    score = signals / signals.rolling(7 * 1440, min_periods=1440).std().shift(1)
    weights = ((score - 3.) / 1.5).clip(0, 1)
    indices = np.flatnonzero((clock >= start) & (clock + pd.Timedelta(minutes=11) < end)
                             & ((clock.hour * 60 + clock.minute) % 5 == 0))
    reproduced, _ = fixed_single_asset_tickets(weights, score, mid, bid, ask, ok, indices, settings)
    assert reproduced.entry_time.equals(original.entry_time)
    assert reproduced.exit_time.equals(original.exit_time)
    assert np.allclose(reproduced.net_pnl, original.net_pnl)
    assert np.isclose(original.net_pnl.sum(), 25791.77903685715)
    actual = daily_ticket_marks(original, mid, ok, calendar)
    control = daily_ticket_marks(own, mid, ok, calendar)
    target_exposure = exposure_minutes(original)
    # reference exposure is entry dollars times held minutes, identical to the frozen convention
    avg_weight = target_exposure / (settings['capital_usd'] * len(year))
    benchmark_start, benchmark_end = year[0], year[-1]
    assert ok.loc[benchmark_start] and ok.loc[benchmark_end]
    # fixed buy-and-hold quantity matches average entry-notional exposure over the calendar
    quantity = settings['capital_usd'] * avg_weight / mid.loc[benchmark_start]
    boundaries = pd.date_range(start, end, freq='D')
    boundary_mid = quotes['close_mid'].reindex(boundaries)
    boundary_ok = valid.reindex(boundaries)
    factors = boundary_mid.pct_change(fill_method=None).iloc[1:].copy()
    factors = factors.where((boundary_ok & boundary_ok.shift(1, fill_value=False)).iloc[1:])
    factors.index = calendar
    factors.columns = ['SOL', 'BTC']
    bh = pd.DataFrame(0., index=calendar, columns=['gross', 'spread', 'fees'])
    # both benchmark endpoints are inside 2024; first/last day use these exact fills
    prices = mid.where(ok).ffill().reindex(boundaries).copy()
    prices.iloc[-1] = mid.loc[benchmark_end]
    bh['gross'] = quantity * np.diff(prices.to_numpy())
    bh.iloc[0, bh.columns.get_loc('spread')] = quantity * (ask.loc[benchmark_start] - mid.loc[benchmark_start])
    bh.iloc[-1, bh.columns.get_loc('spread')] = quantity * (mid.loc[benchmark_end] - bid.loc[benchmark_end])
    bh.iloc[0, bh.columns.get_loc('fees')] = quantity * ask.loc[benchmark_start] * .0005
    bh.iloc[-1, bh.columns.get_loc('fees')] = quantity * bid.loc[benchmark_end] * .0005
    bh['net'] = bh.gross - bh.spread - bh.fees
    daily = pd.concat({'frozen': actual, 'own_history': control, 'exposure_matched_hold': bh}, names=['arm', 'day'])
    summary = daily.groupby('arm').sum()
    summary['net_pct_fixed_budget'] = 100 * summary.net / settings['capital_usd']
    alpha_rows = []
    for stage in ['gross', 'net']:
        for names in [['SOL'], ['BTC'], ['SOL', 'BTC']]:
            alpha_rows.append({'stage': stage, 'factors': '+'.join(names),
                               **factor_alpha(actual[stage] / settings['capital_usd'], factors[names])})
    alphas = pd.DataFrame(alpha_rows)
    paired = pd.DataFrame([
        {'baseline': name, 'stage': stage, **block_mean_interval(actual[stage] - frame[stage])}
        for name, frame in [('own_history', control), ('exposure_matched_hold', bh)]
        for stage in ['gross', 'net']])
    # fixed weekly shifts preserve minute-of-day and weekday structure, but move signals to other weeks
    # circular wrap and whole-year exposure normalization make these retrospective placebos only
    null_rows = []
    null_daily = {}
    for shift in settings['day_shifts']:
        shifted_score = pd.Series(np.roll(score.reindex(year).to_numpy(), shift * 1440), index=year).reindex(clock)
        shifted_weight = ((shifted_score - 3.) / 1.5).clip(0, 1)
        tickets, _ = fixed_single_asset_tickets(shifted_weight, shifted_score, mid, bid, ask, ok, indices, settings)
        exposure = exposure_minutes(tickets)
        assert exposure > 0
        scale = target_exposure / exposure
        marks = daily_ticket_marks(tickets, mid, ok, calendar)
        null_daily[shift] = marks * scale
        null_rows.append({'shift_days': shift, 'tickets': len(tickets), 'exposure_scale': scale,
                          'max_scaled_entry_weight': tickets.weight.max() * scale,
                          'unscaled_net_usd': tickets.net_pnl.sum(),
                          'matched_gross_usd': marks.gross.sum() * scale,
                          'matched_net_usd': marks.net.sum() * scale,
                          'entry_notional_minutes': exposure,
                          'matched_transaction_notional': tickets.transaction_notional.sum() * scale})
    nulls = pd.DataFrame(null_rows)
    null_summary = pd.DataFrame([
        {'stage': stage, 'actual_usd': actual[stage].sum(),
         'shift_median_usd': nulls['matched_' + stage + '_usd'].median(),
         'shift_2_5pct_usd': nulls['matched_' + stage + '_usd'].quantile(.025),
         'shift_97_5pct_usd': nulls['matched_' + stage + '_usd'].quantile(.975),
         'fraction_shifts_ge_actual': (nulls['matched_' + stage + '_usd'] >= actual[stage].sum()).mean()}
        for stage in ['gross', 'net']])
    # lagged market state is available before the day's trades; no tuned regime thresholds
    historical_daily = quotes['close_mid'].SOLUSDT.where(valid.SOLUSDT).resample('D').asfreq()
    prior7 = historical_daily.pct_change(7, fill_method=None).reindex(calendar)
    regime = pd.Series(np.where(prior7 >= 0, 'prior_7d_up', 'prior_7d_down'), index=calendar)
    regime[prior7.isna()] = 'insufficient_history'
    regime_table = actual.assign(regime=regime).groupby('regime').agg(
        days=('net', 'size'), gross_usd=('gross', 'sum'), net_usd=('net', 'sum'))
    regime_table['mean_daily_net_usd'] = regime_table.net_usd / regime_table.days
    concentration = original.nlargest(5, 'net_pnl')[['entry_time', 'exit_time', 'weight', 'gross_pnl', 'net_pnl']]
    removed = original.drop(concentration.index)
    no_top5 = daily_ticket_marks(removed, mid, ok, calendar)
    sensitivity = pd.DataFrame([{'scope': 'exclude_top5', 'net_usd': no_top5.net.sum(),
                                 **factor_alpha(no_top5.net / settings['capital_usd'], factors[['SOL', 'BTC']])}])
    run_id = 'checkpoint23_' + pd.Timestamp.now(tz='UTC').strftime('%Y%m%dT%H%M%SZ') + '_' + uuid.uuid4().hex[:8]
    output = ROOT / 'output/checkpoint23' / run_id
    output.mkdir(parents=True, exist_ok=False)
    tables = {'summary': summary, 'daily_mtm': daily, 'factor_returns': factors, 'factor_alpha': alphas,
              'paired_daily': paired, 'day_shift_placebos': nulls, 'placebo_summary': null_summary,
              'regimes': regime_table, 'top5_trades': concentration, 'top5_sensitivity': sensitivity,
              'placebo_daily': pd.concat(null_daily, names=['shift_days', 'day']),
              'boundary_coverage': boundary_ok,
              'regime_daily': pd.DataFrame({'prior7_return': prior7, 'regime': regime})}
    for name, table in tables.items():
        table.to_csv(output / (name + '.csv'))
    fig, axes = plt.subplots(1, 2, figsize=(12, 4), constrained_layout=True)
    for arm in summary.index:
        daily.xs(arm).net.cumsum().plot(ax=axes[0], label=arm)
    axes[0].set(title='Daily marked net PnL', ylabel='USD')
    axes[0].legend()
    axes[1].hist(nulls.matched_net_usd, bins=15, label='Exposure-normalized weekly shifts')
    axes[1].axvline(actual.net.sum(), color='red', label='Frozen strategy')
    axes[1].set(title='Timing placebo distribution', xlabel='Net USD')
    axes[1].legend()
    fig.savefig(output / 'beta_diagnostics.png', dpi=160)
    plt.close(fig)
    provenance = {'settings': settings, 'average_reference_weight': avg_weight,
                  'spec_sha256': manifest['spec_sha256'],
                  'source_script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  'beta_helper_sha256': hashlib.sha256((ROOT / 'python/notset/eval/beta.py').read_bytes()).hexdigest(),
                  'source_tickets_sha256': hashlib.sha256((run22 / 'sol_seven_hold10_tickets.pkl').read_bytes()).hexdigest(),
                  'versions': {'numpy': np.__version__, 'pandas': pd.__version__},
                  'disclosure': 'Previously inspected 2024 development. No selection-adjusted significance or causal alpha claim. Funding/impact omitted. Null scales may exceed capital cap; diagnostics only. Ordinary factor regressions do not fully control dynamic market exposure.'}
    (output / 'settings.json').write_text(json.dumps(provenance, indent=2))
    # one record retains all fixed comparisons and every placebo, without selecting a new strategy
    append({'run_id': run_id, 'experiment': 'checkpoint23_frozen_sol_beta_diagnostics',
            'dates': {'start': settings['start'], 'end': settings['end']},
            'split': 'previously_inspected_2024_development', 'settings': settings,
            'metrics': {'actual_net_usd': float(actual.net.sum()),
                        'average_reference_weight': float(avg_weight)},
            'factor_alpha': alphas.to_dict('records'), 'placebos': nulls.to_dict('records'),
            'paired_daily': paired.to_dict('records'), 'regimes': regime_table.reset_index().to_dict('records'),
            'artifact_dir': str(output.relative_to(ROOT)), 'provenance': provenance,
            'status': 'ok', 'verdict': 'diagnostic_no_reselection'})
    return output, tables


if __name__ == '__main__':
    directory, results = run()
    for name in ['summary', 'factor_alpha', 'paired_daily', 'placebo_summary', 'regimes', 'top5_sensitivity']:
        print('\n' + name)
        print(results[name].to_string())
    print('\nSaved:', directory)
