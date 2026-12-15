# the selected models on a separate raw archive; original research stages stay unchanged
from io import BytesIO
from pathlib import Path
import hashlib

import numpy as np
import pandas as pd

from . import io, presentation as study
from .config import ROOT
from .eval.metrics import daily_rank_ic
from .eval.regimes import conditional_block_interval


SELECTED_MODELS = {name: study.MODELS[name] for name in ['own_history', 'sol_seven']}
MARKETS = {
    'l1bar': ('level1_1min', 'level1', 'level1.parquet', ['close_mid', 'close_bid', 'close_ask']),
    'tradebar': ('trade_1min', 'trade', 'trades.parquet', ['buy_volume', 'sell_volume']),
    'bookbar': ('book_1min', 'book', 'book.parquet', ['bid_size', 'ask_size']),
}


def prepare_market(settings):
    io.guard(settings['end'])
    destination = ROOT / settings['input_directory']
    destination.mkdir(parents=True, exist_ok=False)
    sources = []
    for table, (dataset, suffix, filename, columns) in MARKETS.items():
        if table == 'bookbar' and study.BOOK not in study.model_features(settings):
            continue
        frames = []
        symbols = [settings['symbol']] if table == 'bookbar' else [settings['symbol'], settings['leader']]
        for day in pd.date_range(settings['data_start'], settings['end']):
            key = 'history_directory' if day < pd.Timestamp(settings['start']) else 'holdout_directory'
            root = ROOT / settings[key]
            stamp = day.strftime('%Y%m%d')
            for symbol in symbols:
                path = root / dataset / stamp / f'{symbol}.{stamp}.{suffix}.1min.csv.gz'
                row = {'table': table, 'date': day, 'sym': symbol,
                       'path': str(path.relative_to(ROOT)), 'present': path.is_file()}
                if not path.is_file():
                    sources.append({**row, 'rows': 0})
                    continue
                raw = path.read_bytes()
                frame = pd.read_csv(BytesIO(raw), compression='gzip',
                                    usecols=['ts_end', 'carryover'] + columns)
                stamp_ms = pd.to_numeric(frame['ts_end'], errors='raise')
                if stamp_ms.isna().any() or not stamp_ms.eq(np.floor(stamp_ms)).all():
                    raise ValueError(f'Invalid epoch milliseconds: {path}')
                frame['ts_end'] = pd.to_datetime(stamp_ms.astype('int64'), unit='ms')
                expected = io.grid(table, day, day)
                if not frame.ts_end.isin(expected).all() or frame.ts_end.duplicated().any():
                    raise ValueError(f'Timestamp convention or duplicate error: {path}')
                frame['sym'] = symbol
                for column in ['carryover'] + columns:
                    frame[column] = pd.to_numeric(frame[column], errors='raise')
                frames.append(frame)
                sources.append({**row, 'rows': len(frame), 'stale_rows': int(frame.carryover.ne(0).sum()),
                                'first_timestamp': frame.ts_end.min(), 'last_timestamp': frame.ts_end.max(),
                                'sha256': hashlib.sha256(raw).hexdigest()})
        if not frames:
            raise ValueError(f'No source files for {table}')
        market = pd.concat(frames, ignore_index=True).sort_values(['ts_end', 'sym'])
        if market.duplicated(['ts_end', 'sym']).any():
            raise ValueError(f'Duplicate timestamp/symbol: {table}')
        market.to_pickle(destination / Path(filename).with_suffix('.pkl'))
        print(f'{table}: {len(market):,} rows; {market.ts_end.min()} to {market.ts_end.max()}', flush=True)
    return pd.DataFrame(sources)


def fit_selected(inputs, settings):
    return study.fit_weekly(inputs, {**settings, 'forecast_models': list(SELECTED_MODELS)})


def evaluate(inputs, fitted, settings):
    calendar = pd.date_range(settings['start'], settings['end'], name='day')
    quality, paired, coverage = [], [], []
    result = {}
    for target, (column, scale_column) in study.TARGETS.items():
        full = fitted[target + '_full_predictions']
        data = inputs.loc[full.index]
        date = pd.to_datetime(data.date)
        ok = full.notna().all(axis=1) & data[column].notna() & data[scale_column].gt(0)
        ok &= date.between(settings['start'], settings['end'])
        predictions = full.loc[ok].copy()
        predictions['zero'] = 0.
        actual, sigma, dates = data.loc[ok, column], data.loc[ok, scale_column], date.loc[ok]
        errors = predictions.sub(actual, axis=0)
        ic = pd.DataFrame({name: daily_rank_ic(predictions[name], actual, dates)
                           for name in predictions}).reindex(calendar)
        mse = errors.pow(2).groupby(dates.to_numpy()).mean().reindex(calendar)
        for name in predictions:
            e = errors[name]
            quality.append({'target': target, 'model': name, 'rows': len(e),
                            'IC_days': int(ic[name].notna().sum()), 'median_daily_IC': ic[name].median(),
                            'positive_IC_days_pct': 100 * ic[name].dropna().gt(0).mean(),
                            'RMSE_scaled': np.sqrt(e.pow(2).mean()), 'MAE_scaled': e.abs().mean(),
                            'RMSE_return_bps': np.sqrt((e * sigma * 10000).pow(2).mean())})
        labels = pd.Series('all', index=calendar)
        for baseline in ['own_history', 'zero']:
            measures = [('MSE_reduction', mse[baseline] - mse.sol_seven, 'mean')]
            if baseline != 'zero':
                measures.append(('IC_gain', ic.sol_seven - ic[baseline], 'median'))
            for metric, values, statistic in measures:
                interval = conditional_block_interval(values, labels, 'all', statistic=statistic,
                    block_days=settings['block_days'], samples=settings['bootstrap_samples'],
                    seed=settings['bootstrap_seed'])
                paired.append({'target': target, 'candidate': 'sol_seven', 'baseline': baseline,
                               'metric': metric, **interval})
        coverage.append({'target': target, 'forecast_rows': len(full), 'scored_rows': len(predictions),
                         'IC_days': int(ic.sol_seven.notna().sum())})
        result[target + '_daily_ic'], result[target + '_daily_mse'] = ic, mse
    residual = fitted['residual_y5_full_predictions'].xs(settings['symbol'], level='sym')
    raw = fitted['raw_sol_y5_full_predictions'].xs(settings['symbol'], level='sym')
    result['application_predictions'] = pd.DataFrame({'relative_seven': residual.sol_seven,
        'relative_own_history': residual.own_history, 'raw_seven_control': raw.sol_seven,
        'raw_own_history_control': raw.own_history})
    result.update(forecast_quality=pd.DataFrame(quality), paired_forecasts=pd.DataFrame(paired),
                  forecast_coverage=pd.DataFrame(coverage))
    return result


def enrich_trading(trading, settings):
    daily = trading['daily_mtm'].net.unstack('arm')
    rows = []
    for arm in trading['pnl_summary'].arm:
        net = daily[arm]
        standard_deviation = net.std(ddof=1)
        rows.append({'arm': arm, 'calendar_days': len(net), 'active_days': int(net.ne(0).sum()),
                     'annualized_daily_Sharpe': np.sqrt(365) * net.mean() / standard_deviation
                         if standard_deviation > 0 else np.nan,
                     'net_pct_of_fixed_budget': net.sum() / settings['capital_usd'] * 100,
                     'max_daily_marked_drawdown_pct': trading['pnl_summary'].set_index('arm').loc[
                         arm, 'max_daily_marked_drawdown_usd'] / settings['capital_usd'] * 100})
    trading['pnl_summary'] = trading['pnl_summary'].merge(pd.DataFrame(rows), on='arm', validate='one_to_one')
    trading['monthly_net'] = daily.resample('MS').sum()
    for arm in trading['pnl_summary'].arm:
        tickets = trading[arm + '_tickets']
        assert tickets.quantity.gt(0).all()
        assert tickets.entry_gross_notional.le(settings['capital_usd'] * (1 + 1e-10)).all()
        assert tickets.entry_time.ge(pd.Timestamp(settings['start'])).all()
        assert tickets.exit_time.lt(pd.Timestamp(settings['end']) + pd.Timedelta(days=1)).all()
        assert np.isclose(tickets.net_pnl.sum(), daily[arm].sum())
    return trading
