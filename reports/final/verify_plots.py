from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEV = ROOT / 'output/presentation/sol_relative_2024'
HOLDOUT = ROOT / 'output/holdout/binance2_20251201_20261030_v2'
FULL = HOLDOUT / 'full_seven_inputs'
ARCHIVE = ROOT / 'output/checkpoint15/checkpoint15_20261123T231613Z_dc827fb9'
FEATURES = ['btc_ema3_15', 'gap15', 'gap60', 'own_ema3', 'tib', 'tib_diff', 'btc_vol']
MODELS = {'relative_seven': 'sol_seven', 'relative_own_history': 'own_history'}


def verify():
    sources = set()

    def read(path, **kwargs):
        sources.add(path)
        return pd.read_csv(path, float_precision='round_trip', **kwargs)

    def read_json(path):
        sources.add(path)
        return json.loads(path.read_text())

    def compare(actual, expected, tolerance, label):
        a, b = np.asarray(actual, dtype=float), np.asarray(expected, dtype=float)
        if a.shape != b.shape or not np.array_equal(np.isnan(a), np.isnan(b)):
            raise AssertionError(f'{label}: shape or missing-value mismatch')
        if np.isinf(a).any() or np.isinf(b).any():
            raise AssertionError(f'{label}: infinite value')
        valid = np.isfinite(a) & np.isfinite(b)
        error = float(np.max(np.abs(a[valid] - b[valid]))) if valid.any() else 0.0
        if error > tolerance:
            raise AssertionError(f'{label}: maximum difference {error} > {tolerance}')
        return error

    def load_inputs(path, columns):
        frame = read(path, usecols=['ts_end', 'sym', 'date', *columns])
        frame['ts_end'] = pd.to_datetime(frame.ts_end)
        frame['date'] = pd.to_datetime(frame.date)
        if not frame.sym.eq('SOLUSDT').all():
            raise AssertionError('Unexpected instrument in saved SOL inputs')
        return frame.set_index('ts_end').sort_index()

    def check_pnl(directory, quotes_path, start, end):
        calendar = pd.date_range(start, end, freq='D')
        daily = read(directory / 'daily_mtm.csv', parse_dates=['day'])
        summary = read(directory / 'pnl_summary.csv').set_index('arm')
        quotes = read(quotes_path, parse_dates=['ts_end']).set_index('ts_end').sort_index()
        if not quotes.index.is_unique or not pd.api.types.is_bool_dtype(quotes.ok):
            raise AssertionError('Invalid saved quote index or liveness flag')
        marks = quotes.mid.where(quotes.ok).ffill()
        result = {}
        for arm in MODELS:
            saved = daily.loc[daily.arm.eq(arm)].set_index('day').sort_index()
            if not saved.index.equals(calendar) or saved.isna().any().any():
                raise AssertionError(f'{arm}: incomplete daily calendar')
            tickets = read(directory / (arm + '_tickets.csv'),
                           parse_dates=['entry_time', 'exit_time'])
            entry = pd.DatetimeIndex(tickets.entry_time)
            exit = pd.DatetimeIndex(tickets.exit_time)
            if len(tickets) != int(summary.loc[arm, 'tickets']):
                raise AssertionError('Saved ticket count differs from summary')
            q = tickets.quantity.to_numpy()
            entry_mid, exit_mid = quotes.mid.loc[entry].to_numpy(), quotes.mid.loc[exit].to_numpy()
            entry_ask, exit_bid = quotes.ask.loc[entry].to_numpy(), quotes.bid.loc[exit].to_numpy()
            ticket_errors = {
                'gross': compare(q * (exit_mid - entry_mid), tickets.gross_pnl, 1e-7, 'ticket gross'),
                'entry_spread': compare(q * (entry_ask - entry_mid), tickets.entry_spread_cost, 1e-7, 'entry spread'),
                'exit_spread': compare(q * (exit_mid - exit_bid), tickets.exit_spread_cost, 1e-7, 'exit spread'),
                'entry_fee': compare(q * entry_ask * .0005, tickets.entry_fee, 1e-7, 'entry fee'),
                'exit_fee': compare(q * exit_bid * .0005, tickets.exit_fee, 1e-7, 'exit fee'),
            }
            rebuilt = pd.DataFrame(0.0, index=calendar, columns=['gross', 'spread', 'fees'])
            for row in tickets.itertuples():
                boundaries = pd.date_range(row.entry_time.normalize() + pd.Timedelta(days=1),
                                           row.exit_time.normalize(), freq='D')
                prices = [quotes.mid.loc[row.entry_time],
                          *[marks.loc[t] for t in boundaries], quotes.mid.loc[row.exit_time]]
                for i, boundary in enumerate(boundaries):
                    rebuilt.loc[boundary - pd.Timedelta(days=1), 'gross'] += row.quantity * (prices[i + 1] - prices[i])
                rebuilt.loc[row.exit_time.normalize(), 'gross'] += row.quantity * (prices[-1] - prices[-2])
                rebuilt.loc[row.entry_time.normalize(), 'spread'] += row.entry_spread_cost
                rebuilt.loc[row.exit_time.normalize(), 'spread'] += row.exit_spread_cost
                rebuilt.loc[row.entry_time.normalize(), 'fees'] += row.entry_fee
                rebuilt.loc[row.exit_time.normalize(), 'fees'] += row.exit_fee
            rebuilt['net'] = rebuilt.gross - rebuilt.spread - rebuilt.fees
            error = compare(rebuilt, saved[rebuilt.columns], 1e-7, 'daily marked accounting')
            cumulative_error = compare(rebuilt.net.cumsum(), saved.net.cumsum(), 1e-7, 'cumulative P&L')
            compare(saved.net.sum(), summary.loc[arm, 'net_usd'], 1e-7, 'endpoint')
            curve = saved.net.cumsum()
            drawdown = float((curve.cummax().clip(lower=0) - curve).max())
            compare(drawdown, summary.loc[arm, 'max_daily_marked_drawdown_usd'], 1e-7, 'drawdown')
            result[arm] = {
                'calendar_days': len(calendar), 'first_day': start, 'last_day': end,
                'tickets': len(tickets), 'net_endpoint_usd': float(curve.iloc[-1]),
                'max_daily_marked_drawdown_usd': drawdown,
                'max_ticket_component_error_usd': max(ticket_errors.values()),
                'max_daily_accounting_error_usd': error,
                'max_cumulative_curve_error_usd': cumulative_error,
            }
        return result

    def check_ic(directory, inputs, start, end):
        predictions = read(directory / 'residual_y5_full_predictions.csv', parse_dates=['ts_end'])
        if not predictions.sym.eq('SOLUSDT').all():
            raise AssertionError('Unexpected forecast instrument')
        predictions = predictions.drop(columns='sym').set_index('ts_end').sort_index()
        frame = inputs.loc[predictions.index, ['date', 'y5', 'sigma_e']].join(predictions)
        eligible = predictions.notna().all(axis=1) & frame.y5.notna() & frame.sigma_e.gt(0)
        eligible &= frame.date.between(start, end)
        frame = frame.loc[eligible]
        calendar = pd.date_range(start, end, freq='D', name='day')
        rebuilt = pd.DataFrame(np.nan, index=calendar, columns=list(MODELS.values()))
        for day, group in frame.groupby('date'):
            if len(group) >= 30:
                for model in rebuilt:
                    rebuilt.loc[day, model] = spearmanr(group[model], group.y5).statistic
        saved = read(directory / 'residual_y5_daily_ic.csv', parse_dates=['day']).set_index('day')
        if not saved.index.equals(calendar):
            raise AssertionError('Daily IC does not cover the complete calendar')
        quality = read(directory / 'forecast_quality.csv')
        result = {'scored_rows': len(frame), 'models': {}}
        for model in rebuilt:
            error = compare(rebuilt[model], saved[model], 1e-10, 'independent daily Spearman IC')
            row = quality.loc[quality.target.eq('residual_y5') & quality.model.eq(model)].iloc[0]
            compare(saved[model].median(), row.median_daily_IC, 1e-12, 'median daily IC')
            compare(saved[model].count(), row.IC_days, 0, 'IC day count')
            rolling = saved[model].rolling('30D', min_periods=20).median()
            by_rows = saved[model].rolling(30, min_periods=20).median()
            compare(rolling, by_rows, 1e-12, '30 calendar days versus 30 rows')
            result['models'][model] = {
                'defined_days': int(saved[model].count()), 'median_daily_IC': float(saved[model].median()),
                'max_daily_IC_difference': error, 'rolling_min': float(rolling.min()),
                'rolling_max': float(rolling.max()), 'rolling_last': float(rolling.dropna().iloc[-1]),
            }
        return result

    development_inputs = load_inputs(DEV / 'inputs.csv', FEATURES + ['y5', 'sigma_e', 'book_imbalance_lag1'])
    holdout_inputs = load_inputs(HOLDOUT / 'inputs.csv', ['y5', 'sigma_e'])
    output = {
        'status': 'passed',
        'scope': 'Saved forecasts, labels, quotes, and tickets only; no model fitting, trade generation, or raw-market-data loading.',
        'development_PnL': check_pnl(DEV, DEV / 'quotes.csv', '2024-01-01', '2024-12-31'),
        'holdout_PnL': check_pnl(FULL, HOLDOUT / 'quotes.csv', '2025-12-01', '2026-10-30'),
        'development_IC': check_ic(DEV, development_inputs, '2024-01-01', '2024-12-31'),
        'holdout_IC': check_ic(FULL, holdout_inputs, '2025-12-01', '2026-10-30'),
    }
    diagnostic = read_json(ROOT / 'reports/slides/feature-target-correlations.json')
    clock = development_inputs.index
    complete = development_inputs[FEATURES + ['book_imbalance_lag1']].notna().all(axis=1)
    complete &= development_inputs.sigma_e.gt(0)
    complete &= clock + pd.Timedelta(minutes=5) < pd.Timestamp('2024-01-01')
    sample = development_inputs.loc[complete, FEATURES + ['y5']].replace([np.inf, -np.inf], np.nan).dropna()
    correlation = sample.rank(method='average').corr(method='pearson')
    reference = pd.DataFrame(diagnostic['correlations']).loc[correlation.index, correlation.columns]
    error = compare(correlation, reference, 1e-9, 'heatmap cells')
    if len(sample) != diagnostic['sample']['observations']:
        raise AssertionError('Heatmap observation count changed')
    if str(sample.index.min()) != diagnostic['sample']['first_decision'] or str(sample.index.max()) != diagnostic['sample']['last_decision']:
        raise AssertionError('Heatmap date bounds changed')
    output['heatmap'] = {
        'observations': len(sample), 'first_decision': str(sample.index.min()),
        'last_decision': str(sample.index.max()), 'last_label_end': str(sample.index.max() + pd.Timedelta(minutes=5)),
        'max_cell_difference_from_saved_json': error,
        'features_and_target': FEATURES + ['y5'],
        'matrix': correlation.to_dict(),
    }
    coefficients = read(DEV / 'coefficients.csv')
    selected = coefficients.loc[coefficients.target.eq('residual_y5') & coefficients.model.eq('sol_seven')]
    if selected.duplicated(['refit_date', 'feature']).any() or set(selected.feature) != set(FEATURES):
        raise AssertionError('Coefficient feature or refit mismatch')
    grouped = selected.groupby('feature').coefficient
    summary = grouped.agg(['mean', 'std', 'count']).loc[FEATURES]
    archive = read(ARCHIVE / 'coefficient_summary.csv')
    archive = archive.loc[archive.target.eq('residual_y5') & archive.model.eq('sol_seven')].set_index('feature').loc[FEATURES]
    error = compare(summary[['mean', 'std']], archive[['mean', 'std']], 1e-12, 'coefficient means and SDs')
    if not summary['count'].eq(53).all():
        raise AssertionError('Expected 53 coefficient estimates per feature')
    output['coefficients'] = {
        'target': 'residual_y5', 'model': 'sol_seven', 'refits_per_feature': 53,
        'error_bars': 'sample standard deviation across refits (ddof=1), not confidence intervals',
        'max_summary_difference': error,
        'values': summary.to_dict(orient='index'),
    }
    output['source_sha256'] = {
        str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(sources)
    }
    (HERE / 'plot_audit.json').write_text(json.dumps(output, indent=2, allow_nan=False) + '\n')
    return output


if __name__ == '__main__':
    result = verify()
    print(json.dumps({k: v for k, v in result.items() if k != 'source_sha256'}, indent=2))
