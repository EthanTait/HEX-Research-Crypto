from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'python'))

import pandas as pd

from notset import presentation as study, holdout
from notset.feature_diagnostics import feature_target_correlations
from notset.eval.registry import append


parser = argparse.ArgumentParser()
parser.add_argument('--config', default='config/presentation.yaml')
parser.add_argument('--source-run', default='output/presentation/sol_relative_2024')
args = parser.parse_args()
settings = study.load_settings(ROOT / args.config)
source = ROOT / args.source_run
source_metadata = json.loads((source / 'run.json').read_text())
for key in ['symbol', 'leader', 'data_start', 'start', 'end', 'beta_window_days', 'forecast_horizon_minutes']:
    if settings[key] != source_metadata['settings'][key]:
        raise ValueError(f'Saved input construction differs: {key}')
for name in ['python/notset/features/base.py']:
    if study.digest(ROOT / name) != source_metadata['code_hashes'][name]:
        raise ValueError(f'Saved return/target primitives changed: {name}')
if study.BOOK in study.model_features(settings):
    raise ValueError('This rerun uses the selected price/flow inputs.')

saved = study.load_stage(source, 'data')
inputs = saved['inputs'].drop(columns=[study.BOOK], errors='ignore')
quotes = saved['quotes']
usable = inputs[study.FEATURES].notna().all(axis=1)
clock = inputs.index.get_level_values('ts_end')
survey = inputs.loc[usable & (clock < pd.Timestamp(settings['start'])), study.FEATURES]
data = {
    'inputs': inputs, 'quotes': quotes,
    'feature_correlations': survey.corr(method='spearman'),
    'feature_distributions': survey.agg(['count', 'mean', 'std', 'min', 'max', 'skew', 'kurt']).T,
    'feature_quantiles': survey.quantile([.01, .05, .5, .95, .99]),
}
run = study.initialize_run(settings)
metadata = json.loads((run / 'run.json').read_text())
metadata['authorization'] = 'Hank explicitly requested the 2024 rerun and report update.'
metadata['input_reuse'] = {
    'source_run': str(source.relative_to(ROOT)),
    'data_stage_sha256': study.digest(source / 'data.json'),
    'inputs_sha256': study.digest(source / 'inputs.pkl'),
    'quotes_sha256': study.digest(source / 'quotes.pkl'),
    'scope': 'Reuse the complete pre-filter feature/target grid and quotes; refit and regenerate trades.',
}
metadata['code_hashes']['python/scripts/rerun_presentation.py'] = study.digest(Path(__file__))
metadata['code_hashes']['python/notset/holdout.py'] = study.digest(ROOT / 'python/notset/holdout.py')
(run / 'run.json').write_text(json.dumps(metadata, indent=2))
print('New run:', run, flush=True)
stage = 'data'
try:
    study.save_stage(run, stage, data, {'grid_rows': len(inputs), 'eligible_input_rows': int(usable.sum())}, settings)
    print('Inputs saved. Fitting weekly models.', flush=True)
    stage = 'forecasts'
    fitted = study.fit_weekly(inputs, settings)
    evaluation = study.evaluate_forecasts(inputs, fitted, settings)
    coefficients = fitted['coefficients'].groupby(['target', 'model', 'feature']).coefficient
    summary = coefficients.agg(['mean', 'std']).reset_index()
    positive = coefficients.apply(lambda x: 100 * x.gt(0).mean()).rename('positive_refits_pct').reset_index()
    fitted['coefficient_summary'] = summary.merge(positive, on=['target', 'model', 'feature'])
    main = evaluation['forecast_quality'].query("target == 'residual_y5' and model == 'sol_seven'").iloc[0]
    study.save_stage(run, stage, {**fitted, **evaluation},
                     {'median_daily_IC': float(main.median_daily_IC), 'scored_rows': int(main.rows)}, settings)
    print('Forecast IC:', main.median_daily_IC, 'Scored rows:', int(main.rows), flush=True)
    stage = 'trading'
    trading = study.backtest(evaluation['application_predictions'], quotes, settings)
    trading = holdout.enrich_trading(trading, settings)
    main = trading['pnl_summary'].set_index('arm').loc['relative_seven']
    study.save_stage(run, stage, trading, {'net_usd': float(main.net_usd), 'tickets': int(main.tickets),
                     'annualized_daily_Sharpe': float(main.annualized_daily_Sharpe)}, settings)
    print('Trading results:', main.to_dict(), flush=True)
    stage = 'feature_target'
    correlation, sample = feature_target_correlations(inputs, settings)
    diagnostic = {'sample': sample, 'correlations': correlation.to_dict(),
                  'input_sha256': study.digest(run / 'inputs.pkl')}
    (run / 'feature_target_correlations.json').write_text(json.dumps(diagnostic, indent=2))
    append({'run_id': run.name + '_feature_target', 'experiment': 'presentation_feature_target_heatmap',
            'settings': settings, 'artifact_dir': str(run), 'split': 'pre_evaluation_completed_labels',
            'status': 'ok', 'metrics': {'observations': sample['observations']},
            'diagnostic_sha256': study.digest(run / 'feature_target_correlations.json')})
    completion = {'run_id': run.name + '_complete', 'experiment': 'presentation_rerun',
                  'status': 'ok', 'split': settings['evaluation_label'],
                  'artifact_dir': str(run), 'source_run': str(source.relative_to(ROOT)),
                  'metrics': {'net_usd': float(main.net_usd), 'tickets': int(main.tickets),
                              'annualized_daily_Sharpe': float(main.annualized_daily_Sharpe)}}
    (run / 'complete.json').write_text(json.dumps(completion, indent=2))
    append(completion)
    print('Complete:', run, flush=True)
except Exception as error:
    study.record_failure(run, stage, error, settings)
    raise
