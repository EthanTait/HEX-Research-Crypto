# synthetic checks; no course data, q process or historical output is required
import numpy as np
import pandas as pd
import pytest

from notset import presentation as study


@pytest.mark.parametrize('include_book', [False, True])
def test_features_do_not_use_later_prices(monkeypatch, include_book):
    clock = pd.date_range('2024-01-01 00:01', periods=6000, freq='min', name='ts_end')
    rng = np.random.default_rng(42)
    mid = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, .001, (len(clock), 2)), axis=0)),
                       index=clock, columns=['SOLUSDT', 'BTCUSDT'])
    carry = pd.DataFrame(0, index=clock, columns=mid.columns)
    carry.iloc[4000, 0] = 1
    trades = {k: pd.DataFrame(rng.uniform(1, 5, mid.shape), index=clock, columns=mid.columns)
              for k in ['buy_volume', 'sell_volume']}
    trades['carryover'] = carry
    book_clock = clock - pd.Timedelta(minutes=1)
    book = {k: pd.DataFrame(v, index=book_clock, columns=['SOLUSDT'])
            for k, v in [('bid_size', 2.), ('ask_size', 1.), ('carryover', 0.)]}
    def provider(table, symbols, settings, columns):
        if table == 'l1bar':
            return {'close_mid': mid.copy(), 'close_bid': mid * .9999,
                    'close_ask': mid * 1.0001, 'carryover': carry.copy()}
        if table == 'tradebar':
            return trades
        assert include_book, 'selected models must not request book data'
        return book
    monkeypatch.setattr(study, '_read_market', provider)
    settings = {'symbol': 'SOLUSDT', 'leader': 'BTCUSDT', 'beta_window_days': 7, 'start': '2024-01-04'}
    if include_book:
        settings['forecast_models'] = list(study.MODELS)
    before, _ = study.build_inputs(settings)
    cutoff = clock[5000]
    mid.loc[mid.index > cutoff, 'BTCUSDT'] *= 1.5
    after, _ = study.build_inputs(settings)
    a, b = before['inputs'], after['inputs']
    prefix = a.index.get_level_values('ts_end') <= cutoff
    columns = study.model_features(settings)
    pd.testing.assert_frame_equal(a.loc[prefix, columns], b.loc[prefix, columns])
    assert (study.BOOK in a) == include_book
    # the carried bar and following return cannot become training observations
    for timestamp in clock[[4000, 4001]]:
        assert pd.isna(a.loc[(timestamp, 'SOLUSDT'), 'ret'])
    assert not np.isclose(a.loc[(cutoff, 'SOLUSDT'), 'y5'], b.loc[(cutoff, 'SOLUSDT'), 'y5'])


def test_weekly_training_respects_the_purge(monkeypatch):
    clock = pd.date_range('2024-01-01', '2024-01-07', freq='min', inclusive='left', name='ts_end')
    index = pd.MultiIndex.from_arrays([clock, ['SOLUSDT'] * len(clock)], names=['ts_end', 'sym'])
    frame = pd.DataFrame(1., index=index, columns=study.FEATURES + [study.BOOK])
    frame['y5'] = np.arange(len(clock), dtype=float)
    frame['raw_sol_y5'] = frame.y5
    training_targets = []
    class RecordingRidge:
        def __init__(self, alpha):
            self.alpha = alpha
        def fit(self, x, y):
            training_targets.append(y.copy())
            self.coef_ = np.zeros(x.shape[1])
            self.intercept_ = 0.
        def predict(self, x):
            return np.zeros(len(x))
    monkeypatch.setattr(study, 'Ridge', RecordingRidge)
    settings = {'start': '2024-01-05', 'end': '2024-01-06', 'training_days': 2, 'refit_days': 1,
                'purge_minutes': 5, 'feature_clip': 5., 'target_clip': 1e9, 'ridge_penalty_per_row': 1.}
    result = study.fit_weekly(frame, settings)
    for i, targets in enumerate(training_targets):
        block = i // (len(study.active_models(settings)) * len(study.TARGETS))
        decision = pd.Timestamp(settings['start']) + pd.Timedelta(days=block)
        last_training_time = clock[int(targets.max())]
        assert last_training_time < decision - pd.Timedelta(minutes=5)
        assert clock[int(targets.min())] >= decision - pd.Timedelta(days=2)
    prediction = result['residual_y5_full_predictions']
    assert prediction.index.get_level_values('ts_end').min() == pd.Timestamp(settings['start'])


def test_selected_forecasts_do_not_depend_on_book_availability():
    clock = pd.date_range('2024-01-01', '2024-01-07', freq='min', inclusive='left', name='ts_end')
    index = pd.MultiIndex.from_arrays([clock, ['SOLUSDT'] * len(clock)], names=['ts_end', 'sym'])
    rng = np.random.default_rng(7)
    inputs = pd.DataFrame(rng.normal(size=(len(clock), len(study.FEATURES))), index=index, columns=study.FEATURES)
    inputs['y5'] = rng.normal(size=len(clock))
    inputs['raw_sol_y5'] = inputs.y5
    # missing future labels must not suppress an otherwise usable forecast
    inputs.loc[index[-10:], ['y5', 'raw_sol_y5']] = np.nan
    settings = {'start': '2024-01-05', 'end': '2024-01-06', 'training_days': 2, 'refit_days': 1,
                'purge_minutes': 5, 'feature_clip': 5., 'target_clip': 5., 'ridge_penalty_per_row': 1.}
    without_column = study.fit_weekly(inputs, settings)
    with_missing_book = study.fit_weekly(inputs.assign(**{study.BOOK: np.nan}), settings)
    for target in study.TARGETS:
        key = target + '_full_predictions'
        pd.testing.assert_frame_equal(without_column[key], with_missing_book[key])
        assert len(without_column[key]) == 2 * 1440
        assert without_column[key].notna().all().all()


def test_optional_book_comparisons_share_the_required_sample():
    clock = pd.date_range('2024-01-01', '2024-01-07', freq='min', inclusive='left', name='ts_end')
    index = pd.MultiIndex.from_arrays([clock, ['SOLUSDT'] * len(clock)], names=['ts_end', 'sym'])
    rng = np.random.default_rng(8)
    frame = pd.DataFrame(rng.normal(size=(len(clock), len(study.FEATURES))), index=index, columns=study.FEATURES)
    frame['y5'] = rng.normal(size=len(clock))
    frame['raw_sol_y5'] = frame.y5
    frame[study.BOOK] = 0.
    frame.loc[(clock >= '2024-01-05') & (clock < '2024-01-05 01:00'), study.BOOK] = np.nan
    settings = {'start': '2024-01-05', 'end': '2024-01-06', 'training_days': 2, 'refit_days': 1,
                'purge_minutes': 5, 'feature_clip': 5., 'target_clip': 5., 'ridge_penalty_per_row': 1.,
                'forecast_models': list(study.MODELS)}
    prediction = study.fit_weekly(frame, settings)['residual_y5_full_predictions']
    assert len(prediction) == 2 * 1440 - 60
    assert prediction.notna().all().all()


def test_stage_files_are_checked_before_loading(tmp_path):
    import hashlib
    import json
    frame = pd.DataFrame({'value': [1., 2.]})
    path = tmp_path / 'inputs.pkl'
    frame.to_pickle(path)
    metadata = {'files': {'inputs.pkl': hashlib.sha256(path.read_bytes()).hexdigest()}}
    (tmp_path / 'data.json').write_text(json.dumps(metadata))
    pd.testing.assert_frame_equal(study.load_stage(tmp_path, 'data')['inputs'], frame)
    frame['value'] = 0.
    frame.to_pickle(path)
    with pytest.raises(ValueError, match='artifact changed'):
        study.load_stage(tmp_path, 'data')


def test_local_pickle_preserves_gaps_and_holdout_guard(tmp_path, monkeypatch):
    clock = pd.date_range('2024-01-01 00:01', periods=3, freq='min')
    frame = pd.DataFrame({'ts_end': clock[[0, 2]], 'sym': ['SOLUSDT'] * 2,
                          'carryover': [0, 0], 'close_mid': [100., 102.]})
    frame.to_pickle(tmp_path / 'level1.pkl')
    monkeypatch.setattr(study, 'ROOT', tmp_path)
    settings = {'backend': 'pickle', 'input_directory': '.',
                'data_start': '2024-01-01', 'end': '2024-01-01'}
    panel = study._read_market('l1bar', ['SOLUSDT'], settings, ['close_mid'])
    assert len(panel['close_mid']) == 1440
    assert panel['close_mid'].loc[clock[0], 'SOLUSDT'] == 100.
    assert pd.isna(panel['close_mid'].loc[clock[1], 'SOLUSDT'])
    assert pd.isna(panel['carryover'].loc[clock[1], 'SOLUSDT'])
    monkeypatch.delenv('NOTSET_HOLDOUT', raising=False)
    with pytest.raises(PermissionError):
        study._read_market('l1bar', ['SOLUSDT'], {**settings, 'end': '2025-01-01'}, ['close_mid'])
