# reproducible research stages; no saved forecast is needed to produce a new result
from pathlib import Path
import hashlib
import json
import platform

import numpy as np
import pandas as pd
import sklearn
import yaml
from sklearn.linear_model import Ridge

from .config import ROOT, BARS_PER_DAY
from . import io
from .features.base import ema, ewm_vol, fwd_sum, live, log_ret, rolling_beta
from .eval.metrics import daily_rank_ic
from .eval.single_asset import fixed_single_asset_tickets
from .eval.beta import daily_ticket_marks, block_mean_interval
from .eval.regimes import conditional_block_interval
from .eval.registry import append

FEATURES = ['btc_ema3_15', 'gap15', 'gap60', 'own_ema3', 'tib', 'tib_diff', 'btc_vol']
BOOK = 'book_imbalance_lag1'
INTERACTIONS = {'gap15_x_tib': ['gap15', 'tib'], 'gap15_x_btc_vol': ['gap15', 'btc_vol']}
MODELS = {
    'own_history': ['own_ema3', 'tib'],
    'own_plus_btc': ['own_ema3', 'tib', 'btc_ema3_15'],
    'sol_seven': FEATURES,
    'sol_plus_book': FEATURES + [BOOK],
    'sol_all_worked_features': FEATURES + [BOOK] + list(INTERACTIONS),
}
DEFAULT_MODELS = ['own_history', 'own_plus_btc', 'sol_seven']
TARGETS = {'residual_y5': ('y5', 'sigma_e'), 'raw_sol_y5': ('raw_sol_y5', 'sigma_sol')}
LABELS = {'own_history': 'SOL-only baseline', 'own_plus_btc': 'Baseline + BTC momentum',
          'sol_seven': 'Seven-input model', 'sol_plus_book': '+ book imbalance',
          'sol_all_worked_features': '+ combined inputs', 'relative_seven': 'BTC-relative model',
          'relative_own_history': 'SOL-only baseline', 'raw_seven_control': 'Unadjusted-return model',
          'raw_own_history_control': 'Unadjusted-return baseline', 'zero': 'Zero forecast', 'cash': 'Cash'}


def active_models(settings):
    names = settings.get('forecast_models', DEFAULT_MODELS)
    if not isinstance(names, list) or len(names) != len(set(names)) or set(names) - set(MODELS):
        raise ValueError('forecast_models must contain unique supported model names.')
    if not {'own_history', 'sol_seven'}.issubset(names):
        raise ValueError('Include own_history and sol_seven for the matched comparison.')
    return {name: MODELS[name] for name in names}


def model_features(settings):
    models = active_models(settings)
    return FEATURES + ([BOOK] if any(BOOK in features for features in models.values()) else [])


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_settings(path):
    settings = yaml.safe_load(Path(path).read_text())
    active_models(settings)
    start, end, data_start = (pd.Timestamp(settings[k]) for k in ['start', 'end', 'data_start'])
    for key in ['start', 'end', 'data_start']:
        settings[key] = str(settings[key])
    if any(t.tz is not None or t != t.normalize() for t in [start, end, data_start]):
        raise ValueError('Use timezone-free calendar dates; all market timestamps are interpreted in UTC.')
    if not data_start < start <= end:
        raise ValueError('Require data_start < start <= end.')
    if start - data_start < pd.Timedelta(days=settings['training_days']):
        raise ValueError('Provide at least training_days of history before start.')
    if settings['forecast_horizon_minutes'] != 5 or settings['purge_minutes'] < 5:
        raise ValueError('This specification uses a five-minute target and at least five-minute purge.')
    if settings['leader'] != 'BTCUSDT' or settings['symbol'] == settings['leader']:
        raise ValueError('Use a non-BTC follower and BTCUSDT as leader.')
    integer_fields = ['training_days', 'refit_days', 'beta_window_days', 'forecast_horizon_minutes',
                      'purge_minutes', 'entry_delay_minutes', 'hold_minutes', 'decision_interval_minutes',
                      'forecast_scale_days', 'minimum_scale_observations', 'block_days', 'bootstrap_samples',
                      'feature_bootstrap_samples', 'bootstrap_seed']
    if any(not isinstance(settings[k], int) or isinstance(settings[k], bool) for k in integer_fields):
        raise ValueError('Window lengths, minute offsets and resampling counts must be integers.')
    if settings['backend'] not in ['q', 'parquet', 'pickle']:
        raise ValueError('backend must be q, parquet or pickle.')
    if settings['run_name'] in ['', '.', '..'] or Path(settings['run_name']).name != settings['run_name']:
        raise ValueError('run_name must be one directory name.')
    for key in ['training_days', 'refit_days', 'beta_window_days', 'entry_delay_minutes',
                'hold_minutes', 'decision_interval_minutes', 'capital_usd', 'ramp_width',
                'bootstrap_samples', 'block_days', 'minimum_scale_observations']:
        if settings[key] <= 0:
            raise ValueError(f'{key} must be positive.')
    if not 0 < settings['new_band_weight'] <= 1 or settings['taker_fee_bps'] < 0:
        raise ValueError('Require 0 < new_band_weight <= 1 and nonnegative fees.')
    if any(v < 0 or v > settings['entry_threshold'] for v in settings['entry_thresholds']):
        raise ValueError('Participation cutoffs must be between zero and the selected cutoff.')
    for key in ['feature_clip', 'target_clip', 'ridge_penalty_per_row', 'forecast_scale_days', 'feature_bootstrap_samples']:
        if settings[key] <= 0:
            raise ValueError(f'{key} must be positive.')
    if (end.normalize() - start.normalize()).days + 1 < settings['block_days']:
        raise ValueError('The evaluation period must cover at least block_days.')
    return settings


def run_directory(settings):
    return (ROOT / settings['output_root'] / settings['run_name']).resolve()


def settings_hash(settings):
    return hashlib.sha256(json.dumps(settings, sort_keys=True).encode()).hexdigest()


def _read_market(table, symbols, settings, columns):
    # guard the original protected period on either input path
    io.guard(settings['end'])
    if settings['backend'] == 'q':
        return io.panel(table, symbols, settings['data_start'], settings['end'], columns)
    filename = {'l1bar': 'level1.parquet', 'tradebar': 'trades.parquet', 'bookbar': 'book.parquet'}[table]
    path = ROOT / settings['input_directory'] / filename
    # pickle is for locally generated tables, with the same validation as parquet
    if settings['backend'] == 'pickle':
        path = path.with_suffix('.pkl')
        frame = pd.read_pickle(path)
    else:
        frame = pd.read_parquet(path)
    required = ['ts_end', 'sym', 'carryover'] + columns
    missing = set(required) - set(frame.columns)
    if missing:
        raise ValueError(f'{path}: missing columns {sorted(missing)}')
    if pd.api.types.is_numeric_dtype(frame.ts_end):
        raise ValueError('ts_end must be a UTC timestamp, not an ambiguous numeric epoch.')
    frame['ts_end'] = pd.to_datetime(frame.ts_end, utc=True).dt.tz_localize(None)
    frame['sym'] = frame.sym.astype(str)
    for column in ['carryover'] + columns:
        frame[column] = pd.to_numeric(frame[column], errors='raise')
    frame = frame.loc[frame.sym.isin(symbols)]
    if frame.duplicated(['ts_end', 'sym']).any():
        raise ValueError(f'{path}: duplicate timestamp/symbol rows')
    if set(symbols) - set(frame.sym):
        raise ValueError(f'{path}: one or more requested symbols are absent')
    clock = io.grid(table, settings['data_start'], settings['end'])
    selected = frame.loc[frame.ts_end.between(clock[0], clock[-1])]
    if not selected.ts_end.isin(clock).all():
        raise ValueError(f'{path}: observations must lie on the one-minute UTC grid')
    return {c: selected.pivot(index='ts_end', columns='sym', values=c).reindex(index=clock, columns=symbols)
            for c in ['carryover'] + columns}


def build_inputs(settings):
    symbol, leader = settings['symbol'], settings['leader']
    symbols = [symbol, leader]
    l1 = _read_market('l1bar', symbols, settings, ['close_mid', 'close_bid', 'close_ask'])
    trades = _read_market('tradebar', symbols, settings, ['buy_volume', 'sell_volume'])
    clock = l1['close_mid'].index
    raw_features = model_features(settings)
    if BOOK in raw_features:
        book = _read_market('bookbar', [symbol], settings, ['bid_size', 'ask_size'])
        if not (book['bid_size'].index + pd.Timedelta(minutes=1)).equals(clock):
            raise ValueError('Book timestamps must use the documented unshifted snapshot grid.')
        lagged = {c: frame.shift(1, freq='1min').reindex(clock)[symbol] for c, frame in book.items()}
    if not all(frame.index.equals(clock) for frame in trades.values()):
        raise ValueError('Trade and quote grids differ.')
    returns = log_ret(l1['close_mid'], l1['carryover'])
    valid = live(l1['close_mid'], l1['carryover'])
    own, btc = returns[symbol], returns[leader]
    beta = rolling_beta(own, btc, settings['beta_window_days'] * BARS_PER_DAY).shift(1)
    residual = own - beta * btc
    sigma = ewm_vol(residual)
    denominator = trades['buy_volume'] + trades['sell_volume']
    flow = ((trades['buy_volume'] - trades['sell_volume']) / denominator).where(denominator > 0)
    flow = flow.apply(ema, span=5)
    inputs = pd.DataFrame(index=clock)
    inputs['date'] = (clock - pd.Timedelta(minutes=1)).date
    inputs['ret'], inputs['beta'], inputs['e'], inputs['sigma_e'] = own, beta, residual, sigma
    inputs['y5'] = fwd_sum(residual, 5) / sigma
    inputs['sigma_sol'] = ewm_vol(own)
    inputs['raw_sol_y5'] = fwd_sum(own, 5) / inputs.sigma_sol
    inputs['btc_ema3_15'] = (ema(btc, 3) - ema(btc, 15)).where(valid[leader])
    inputs['btc_vol'] = np.log(ewm_vol(btc)).where(valid[leader])
    inputs['gap15'] = residual.rolling(15, min_periods=15).sum().where(valid[symbol])
    inputs['gap60'] = residual.rolling(60, min_periods=60).sum().where(valid[symbol])
    inputs['own_ema3'] = ema(own, 3).where(valid[symbol])
    inputs['tib'] = flow[symbol].where(valid[symbol])
    inputs['tib_diff'] = (flow[symbol] - flow[leader].where(valid[leader])).where(valid[symbol])
    if BOOK in raw_features:
        sizes = lagged['bid_size'] + lagged['ask_size']
        book_ok = lagged['carryover'].eq(0) & np.isfinite(lagged['bid_size']) & np.isfinite(lagged['ask_size'])
        book_ok &= lagged['bid_size'].ge(0) & lagged['ask_size'].ge(0) & sizes.gt(0) & np.isfinite(sizes)
        inputs[BOOK] = ((lagged['bid_size'] - lagged['ask_size']) / sizes.where(sizes > 0)).where(book_ok)
    inputs = inputs.replace([np.inf, -np.inf], np.nan)
    inputs['sym'] = symbol
    inputs = inputs.reset_index().set_index(['ts_end', 'sym'])
    mid, bid, ask = (l1[c][symbol] for c in ['close_mid', 'close_bid', 'close_ask'])
    quote_ok = valid[symbol] & np.isfinite(mid) & np.isfinite(bid) & np.isfinite(ask)
    quote_ok &= mid.gt(0) & bid.gt(0) & ask.ge(bid) & mid.ge(bid) & mid.le(ask)
    quotes = pd.DataFrame({'mid': mid, 'bid': bid, 'ask': ask, 'ok': quote_ok})
    model_data = inputs.loc[inputs[raw_features].notna().all(axis=1)]
    if model_data.empty:
        raise ValueError('No usable common sample; check coverage and warm-up.')
    before_start = model_data.index.get_level_values('ts_end') < pd.Timestamp(settings['start'])
    survey = model_data.loc[before_start, raw_features]
    distributions = survey.agg(['count', 'mean', 'std', 'min', 'max', 'skew', 'kurt']).T
    tables = {'inputs': inputs, 'quotes': quotes, 'feature_correlations': survey.corr(method='spearman'),
              'feature_distributions': distributions, 'feature_quantiles': survey.quantile([.01, .05, .5, .95, .99])}
    # fingerprints identify actual data, rather than a historical prediction directory
    fingerprints = {name: hashlib.sha256(pd.util.hash_pandas_object(frame, index=True).values.tobytes()).hexdigest()
                    for name, frame in [('inputs', inputs), ('quotes', quotes)]}
    return tables, fingerprints


def scale_raw(train, test, clip=5):
    mu, sd = train.mean(), train.std()
    usable = sd.notna() & sd.gt(0)
    safe = sd.where(usable, 1.0)
    x_train, x_test = ((train - mu) / safe).clip(-clip, clip), ((test - mu) / safe).clip(-clip, clip)
    for feature in train.columns[~usable]:
        x_train[feature], x_test[feature] = 0.0, 0.0
    return x_train, x_test, mu, sd


def add_interactions(base_train, base_test, clip):
    a = pd.DataFrame({name: base_train[left] * base_train[right] for name, (left, right) in INTERACTIONS.items()})
    b = pd.DataFrame({name: base_test[left] * base_test[right] for name, (left, right) in INTERACTIONS.items()})
    a, b, mu, sd = scale_raw(a, b, clip)
    return pd.concat([base_train, a], axis=1), pd.concat([base_test, b], axis=1), mu, sd


def fit_weekly(inputs, settings):
    models = active_models(settings)
    raw_features = model_features(settings)
    data = inputs.loc[inputs[raw_features].notna().all(axis=1)]
    interactions = any(set(features) & set(INTERACTIONS) for features in models.values())
    blocks = {target: {model: [] for model in models} for target in TARGETS}
    coefficients, preprocessing, fit_rows = [], [], []
    clock = data.index.get_level_values('ts_end')
    start, end = pd.Timestamp(settings['start']), pd.Timestamp(settings['end']) + pd.Timedelta(days=1)
    while start < end:
        stop = min(start + pd.Timedelta(days=settings['refit_days']), end)
        training = (clock >= start - pd.Timedelta(days=settings['training_days']))
        training &= clock < start - pd.Timedelta(minutes=settings['purge_minutes'])
        testing = (clock >= start) & (clock < stop)
        test = data.loc[testing, raw_features]
        for target, (column, _) in TARGETS.items():
            train = data.loc[training, raw_features + [column]].dropna()
            if len(train) < BARS_PER_DAY or test.empty:
                raise ValueError(f'Insufficient data for {target} at {start}: train={len(train)}, test={len(test)}')
            x_train, x_test, mu, sd = scale_raw(train[raw_features], test, settings['feature_clip'])
            if interactions:
                a, b, product_mu, product_sd = add_interactions(x_train, x_test, settings['feature_clip'])
            else:
                a, b = x_train, x_test
                product_mu = product_sd = pd.Series(dtype=float)
            y = train[column].clip(-settings['target_clip'], settings['target_clip'])
            for model_name, features in models.items():
                model = Ridge(alpha=settings['ridge_penalty_per_row'] * len(train))
                model.fit(a[features].to_numpy(), y.to_numpy())
                blocks[target][model_name].append(pd.Series(model.predict(b[features].to_numpy()), index=test.index))
                coefficients.extend({'target': target, 'model': model_name, 'refit_date': start, 'feature': f,
                                     'coefficient': weight, 'intercept': model.intercept_}
                                    for f, weight in zip(features, model.coef_))
            for stage, means, scales in [('raw', mu, sd), ('interaction', product_mu, product_sd)]:
                preprocessing.extend({'target': target, 'refit_date': start, 'stage': stage,
                                      'feature': f, 'mean': means[f], 'std': scales[f]} for f in means.index)
            last_training = train.index.get_level_values('ts_end').max()
            assert last_training + pd.Timedelta(minutes=5) < start
            fit_rows.append({'target': target, 'refit_date': start, 'training_rows': len(train),
                             'last_training_decision': last_training, 'forecast_rows': len(test)})
        start = stop
    result = {target + '_full_predictions': pd.DataFrame({model: pd.concat(parts) for model, parts in models.items()})
              for target, models in blocks.items()}
    result.update(coefficients=pd.DataFrame(coefficients), preprocessing=pd.DataFrame(preprocessing), fit_summary=pd.DataFrame(fit_rows))
    return result


def feature_interval(series, statistic, block_days, samples, seed):
    series = series.dropna().copy()
    series.index = pd.to_datetime(series.index)
    series = series.sort_index()
    assert series.index.is_unique
    values = series.to_numpy(dtype=float)
    if len(values) < max(2, block_days):
        return np.nan, np.nan, np.nan, len(values)
    reducer = np.median if statistic == "median" else np.mean
    estimate = float(reducer(values))
    if block_days == 1:
        blocks = values[:, None]
    else:
        calendar = series.reindex(pd.date_range(series.index.min(), series.index.max(), freq="D"))
        windows = np.lib.stride_tricks.sliding_window_view(calendar.to_numpy(dtype=float), block_days)
        blocks = windows[np.isfinite(windows).all(axis=1)]
        if not len(blocks):
            return estimate, np.nan, np.nan, len(values)
    rng = np.random.default_rng(seed)
    boot = np.empty(samples)
    n_blocks = int(np.ceil(len(values) / block_days))
    for i in range(len(boot)):
        sample = blocks[rng.integers(0, len(blocks), size=n_blocks)].reshape(-1)[:len(values)]
        boot[i] = reducer(sample)
    lo, hi = np.quantile(boot, [0.025, 0.975])
    return estimate, float(lo), float(hi), len(values)


def evaluate_forecasts(inputs, fitted, settings):
    calendar = pd.date_range(settings['start'], settings['end'], freq='D', name='day')
    quality, halves, pairs, coverage = [], [], [], []
    result = {}
    for target, (column, scale_column) in TARGETS.items():
        full = fitted[target + '_full_predictions']
        data = inputs.loc[full.index]
        dates = pd.to_datetime(data.date)
        ok = full.notna().all(axis=1) & data[column].notna() & data[scale_column].gt(0)
        ok &= dates.between(settings['start'], settings['end'])
        pred = full.loc[ok].copy()
        if pred.empty:
            raise ValueError(f'No scored outcomes: {target}')
        pred['zero'] = 0.
        actual, dates, sigma = data.loc[ok, column], data.loc[ok, 'date'], data.loc[ok, scale_column]
        error = pred.sub(actual, axis=0)
        daily_ic = pd.DataFrame({model: daily_rank_ic(pred[model], actual, dates) for model in pred}).reindex(calendar)
        daily_mse = error.pow(2).groupby(dates.to_numpy()).mean().reindex(calendar)
        for model in pred:
            for period, mask in [('full_year', np.ones(len(pred), dtype=bool)),
                ('January-June', pd.to_datetime(dates).dt.month.le(6)),
                ('July-December', pd.to_datetime(dates).dt.month.ge(7))]:
                e = error.loc[mask, model]
                ic = daily_rank_ic(pred.loc[mask, model], actual.loc[mask], dates.loc[mask])
                row = {'target': target, 'model': model, 'period': period, 'rows': int(np.sum(mask)),
                       'IC_days': len(ic), 'median_daily_IC': ic.median(),
                       'positive_IC_days_pct': 100 * ic.gt(0).mean() if len(ic) else np.nan,
                       'RMSE_scaled': np.sqrt(e.pow(2).mean()), 'MAE_scaled': e.abs().mean(),
                       'RMSE_residual_bps': np.sqrt((e * sigma.loc[mask] * 10000).pow(2).mean())}
                (quality if period == 'full_year' else halves).append(row)
        labels = pd.Series('all', index=calendar)
        comparisons = [('sol_seven', 'own_history'), ('sol_seven', 'zero'), ('own_plus_btc', 'own_history'),
                       ('sol_seven', 'own_plus_btc'), ('sol_plus_book', 'sol_seven'),
                       ('sol_all_worked_features', 'sol_plus_book')]
        for candidate, baseline in comparisons:
            if candidate not in pred or baseline not in pred:
                continue
            metrics = [('MSE_reduction', daily_mse[baseline] - daily_mse[candidate], 'mean')]
            if baseline != 'zero':
                metrics.append(('IC_gain', daily_ic[candidate] - daily_ic[baseline], 'median'))
            for metric, values, statistic in metrics:
                if (candidate, baseline) in [('sol_seven', 'own_history'), ('sol_seven', 'zero')]:
                    interval = conditional_block_interval(values, labels, 'all', statistic=statistic,
                        block_days=settings['block_days'], samples=settings['bootstrap_samples'], seed=settings['bootstrap_seed'])
                else:
                    estimate, lo, hi, count = feature_interval(values, statistic, settings['block_days'],
                        settings['feature_bootstrap_samples'], settings['bootstrap_seed'])
                    interval = {'estimate': estimate, 'low95': lo, 'high95': hi, 'days': count}
                pairs.append({'target': target, 'candidate': candidate, 'baseline': baseline, 'metric': metric, **interval})
        result[target + '_scored_targets'] = pd.DataFrame({'actual': actual, 'date': dates, 'scale': sigma})
        result[target + '_daily_ic'], result[target + '_daily_mse'] = daily_ic, daily_mse
        coverage.append({'target': target, 'forecast_rows': len(full), 'scored_rows': len(pred), 'defined_IC_days': daily_ic.sol_seven.notna().sum()})
    residual = fitted['residual_y5_full_predictions'].xs(settings['symbol'], level='sym')
    raw = fitted['raw_sol_y5_full_predictions'].xs(settings['symbol'], level='sym')
    result['application_predictions'] = pd.DataFrame({'relative_seven': residual.sol_seven,
        'relative_own_history': residual.own_history, 'raw_seven_control': raw.sol_seven,
        'raw_own_history_control': raw.own_history})
    result.update(forecast_quality=pd.DataFrame(quality), half_year_quality=pd.DataFrame(halves),
                  paired_forecasts=pd.DataFrame(pairs), forecast_coverage=pd.DataFrame(coverage))
    return result


def signal_weights(predictions, clock, settings):
    signals = predictions.reindex(clock)
    scale = signals.rolling(settings['forecast_scale_days'] * BARS_PER_DAY,
                            min_periods=settings['minimum_scale_observations']).std().shift(1)
    scores = signals / scale.where(scale > 0)
    return scores, ((scores - settings['entry_threshold']) / settings['ramp_width']).clip(0, 1)


def backtest(predictions, quotes, settings):
    clock = quotes.index
    scores, weights = signal_weights(predictions, clock, settings)
    calendar = pd.date_range(settings['start'], settings['end'], freq='D', name='day')
    end = calendar[-1] + pd.Timedelta(days=1)
    indices = np.flatnonzero((clock >= calendar[0])
        & (clock + pd.Timedelta(minutes=settings['entry_delay_minutes'] + settings['hold_minutes']) < end)
        & ((clock.hour * 60 + clock.minute) % settings['decision_interval_minutes'] == 0))
    tickets, daily, decisions, metadata = {}, {}, {}, {}
    policies = [(name, name, settings['entry_threshold']) for name in predictions]
    policies += [(f'{name}_gate{cutoff:g}', name, cutoff) for name in ['relative_seven', 'relative_own_history']
                 for cutoff in settings['entry_thresholds']]
    for arm, model, cutoff in policies:
        w = weights[model].copy()
        if cutoff != settings['entry_threshold']:
            if cutoff > settings['entry_threshold']:
                raise ValueError('The participation test is defined only for lower cutoffs.')
            band = scores[model].ge(cutoff) & scores[model].lt(settings['entry_threshold'])
            w = w.mask(band, settings['new_band_weight']).where(scores[model].notna())
        tickets[arm], decisions[arm] = fixed_single_asset_tickets(w, scores[model], quotes.mid, quotes.bid,
            quotes.ask, quotes.ok, indices, settings)
        daily[arm] = daily_ticket_marks(tickets[arm], quotes.mid, quotes.ok, calendar)
        metadata[arm] = {'model': model, 'entry_threshold': cutoff}
    daily['cash'] = pd.DataFrame(0., index=calendar, columns=['gross', 'spread', 'fees', 'net'])
    summaries, periods, concentration, stress, pairs = [], [], [], [], []
    for arm, t in tickets.items():
        curve = daily[arm].net.cumsum()
        summaries.append({'arm': arm, **metadata[arm], 'tickets': len(t), 'gross_usd': t.gross_pnl.sum(),
            'spread_usd': (t.entry_spread_cost + t.exit_spread_cost).sum(),
            'fees_usd': (t.entry_fee + t.exit_fee).sum(), 'net_usd': t.net_pnl.sum(),
            'max_daily_marked_drawdown_usd': (curve.cummax().clip(lower=0) - curve).max(),
            'worst_daily_net_usd': daily[arm].net.min()})
        top5 = t.nlargest(5, 'net_pnl').net_pnl.sum() if len(t) else 0.
        concentration.append({'arm': arm, 'top5_net_usd': top5, 'net_without_top5': t.net_pnl.sum() - top5})
        for label, mask in [('January-June', calendar.month <= 6), ('July-December', calendar.month >= 7)]:
            periods.append({'arm': arm, 'period': label, **daily[arm].loc[mask].sum().to_dict()})
        for bps in settings['extra_slippage_bps_per_transaction']:
            stress.append({'arm': arm, 'extra_slippage_bps_per_transaction': bps,
                           'net_usd': t.net_pnl.sum() - t.transaction_notional.sum() * bps / 10000})
        baseline = arm.split('_gate')[0] if '_gate' in arm else 'cash'
        if arm == 'relative_seven':
            baseline = 'relative_own_history'
        pairs.append({'candidate': arm, 'baseline': baseline,
                      **block_mean_interval(daily[arm].net - daily[baseline].net, seed=settings['bootstrap_seed'],
                          samples=settings['bootstrap_samples'], block=settings['block_days'])})
    pairs.append({'candidate': 'relative_seven', 'baseline': 'cash',
                  **block_mean_interval(daily['relative_seven'].net, seed=settings['bootstrap_seed'],
                      samples=settings['bootstrap_samples'], block=settings['block_days'])})
    result = {'scores': scores, 'daily_mtm': pd.concat(daily, names=['arm', 'day']),
              'pnl_summary': pd.DataFrame(summaries), 'period_summary': pd.DataFrame(periods),
              'concentration': pd.DataFrame(concentration), 'cost_stress': pd.DataFrame(stress),
              'paired_pnl': pd.DataFrame(pairs),
              'decision_coverage': pd.concat(decisions, names=['arm', 'row'])}
    result.update({name + '_tickets': value for name, value in tickets.items()})
    return result


def initialize_run(settings):
    path = run_directory(settings)
    path.mkdir(parents=True, exist_ok=False)
    code = ['python/notset/presentation.py', 'python/notset/features/base.py', 'python/notset/eval/metrics.py',
            'python/notset/eval/single_asset.py', 'python/notset/eval/beta.py', 'python/notset/eval/regimes.py',
            'python/notset/io.py', 'python/notset/config.py']
    metadata = {'settings': settings, 'settings_sha256': settings_hash(settings),
                'code_hashes': {p: digest(ROOT / p) for p in code},
                'notebook_hashes': {str(p.relative_to(ROOT)): digest(p) for p in (ROOT / 'python/notebooks/presentation').glob('*.ipynb')},
                'versions': {'python': platform.python_version(), 'numpy': np.__version__,
                             'pandas': pd.__version__, 'sklearn': sklearn.__version__}}
    (path / 'run.json').write_text(json.dumps(metadata, indent=2))
    return path


def open_run(settings):
    path = run_directory(settings)
    metadata = json.loads((path / 'run.json').read_text())
    if metadata['settings_sha256'] != settings_hash(settings):
        raise ValueError('Configuration changed. Set a new run_name and restart notebook 1.')
    if any(digest(ROOT / p) != h for p, h in metadata['code_hashes'].items()):
        raise ValueError('Implementation changed. Start a new run.')
    return path



def require_pending(path, stage):
    if (path / (stage + '.json')).exists():
        raise FileExistsError(f'{stage} already exists. Set a new run_name and restart notebook 1.')


def save_stage(path, stage, tables, metrics, settings, data_fingerprints=None):
    marker = path / (stage + '.json')
    if marker.exists():
        raise FileExistsError(f'{stage} already completed. Use a new run_name to rerun the pipeline.')
    hashes = {}
    for name, frame in tables.items():
        filename = path / (name + '.pkl')
        if filename.exists():
            raise FileExistsError(f'Partial or existing output {filename}; start a new run.')
        frame.to_pickle(filename)
        hashes[filename.name] = digest(filename)
        frame.to_csv(path / (name + '.csv'))
    record = {'run_id': path.name + '_' + stage, 'experiment': 'presentation_pipeline',
              'settings': settings, 'artifact_dir': str(path), 'metrics': metrics,
              'split': settings['evaluation_label'], 'status': 'ok', 'verdict': 'fixed_specification',
              'run_metadata_sha256': digest(path / 'run.json'), 'files': hashes,
              'data_fingerprints': data_fingerprints}
    marker.write_text(json.dumps(record, indent=2))
    append(record)


def load_stage(path, stage):
    metadata = json.loads((path / (stage + '.json')).read_text())
    result = {}
    for filename, expected in metadata['files'].items():
        source = path / filename
        if digest(source) != expected:
            raise ValueError(f'Run artifact changed: {source}')
        result[source.stem] = pd.read_pickle(source)
    return result


def record_failure(path, stage, error, settings):
    append({'run_id': path.name + '_' + stage + '_failed', 'experiment': 'presentation_pipeline',
            'settings': settings, 'artifact_dir': str(path), 'split': settings['evaluation_label'],
            'status': 'failed', 'error': str(error), 'metrics': {}})


def historical_comparison(run, settings):
    # an optional check, never an input to fitting or trading
    if BOOK not in model_features(settings):
        raise ValueError('Archived parity requires the historical model comparison sample; use the new run results.')
    if (settings['symbol'], settings['leader'], settings['data_start'], settings['start'], settings['end']) != (
            'SOLUSDT', 'BTCUSDT', '2023-11-01', '2024-01-01', '2024-12-31'):
        raise ValueError('Historical parity applies only to the original SOL/BTC data period.')
    manifest = json.loads((ROOT / 'python/notebooks/presentation/sources.json').read_text())
    def reference(group, filename):
        path = ROOT / manifest['sources'][group] / filename
        if digest(path) != manifest['sha256'][str(path.relative_to(ROOT))]:
            raise ValueError(f'Historical reference changed: {path}')
        return pd.read_pickle(path)
    current = load_stage(run, 'forecasts')
    old = reference('features', 'residual_y5_full_predictions.pkl')
    pd.testing.assert_frame_equal(current['residual_y5_full_predictions'], old[list(active_models(settings))],
                                  check_names=False, rtol=1e-8, atol=1e-10)
    old_raw = reference('features', 'raw_sol_y5_full_predictions.pkl')
    pd.testing.assert_frame_equal(current['raw_sol_y5_full_predictions'], old_raw[list(active_models(settings))],
                                  check_names=False, rtol=1e-8, atol=1e-10)
    trading = load_stage(run, 'trading')
    for model in ['relative_seven', 'relative_own_history', 'raw_seven_control', 'raw_own_history_control']:
        pd.testing.assert_frame_equal(trading[model + '_tickets'], reference('selected', model + '_tickets.pkl'),
                                      check_names=False, rtol=1e-8, atol=1e-8)
    return 'Forecast and trade-table parity passed against the original saved results.'


def display_labels(settings):
    name = settings['symbol'].removesuffix('USDT')
    return {key: value.replace('SOL', name) for key, value in LABELS.items()}
