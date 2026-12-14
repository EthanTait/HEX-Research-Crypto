from pathlib import Path
import json
import hashlib
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.ticker as mticker
from matplotlib.patches import Rectangle
import pandas as pd
import numpy as np

from verify_plots import verify, FEATURES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIGURES = HERE / 'figures'
DEVELOPMENT = ROOT / 'output/presentation/sol_relative_2024'
HOLDOUT = ROOT / 'output/holdout/binance2_20251201_20261030_v2'
FULL = HOLDOUT / 'full_seven_inputs'
FIGURES.mkdir(exist_ok=True)
audit = verify()
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 9,
    'axes.titlesize': 10, 'axes.labelsize': 9, 'legend.fontsize': 8,
    'axes.spines.top': False, 'axes.spines.right': False, 'savefig.dpi': 220,
})
COLORS = {'relative_seven': '#183A56', 'relative_own_history': '#C47C37'}
LABELS = {'relative_seven': 'Seven-feature model', 'relative_own_history': 'SOL-only baseline'}
sources = []


def read_table(path):
    sources.append(path)
    return pd.read_csv(path, float_precision='round_trip')


def style_axis(ax, start, end, month_interval, dollars=False):
    ax.axhline(0, color='#777777', lw=.7)
    ax.grid(axis='y', color='#E5E7EB', lw=.6)
    ax.set_axisbelow(True)
    ax.set_xlim(pd.Timestamp(start), pd.Timestamp(end))
    ax.set_xticks(pd.date_range(start, end, freq=f'{month_interval}MS'))
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b\n%Y'))
    ax.tick_params(axis='x', labelsize=8)
    if dollars:
        ax.yaxis.set_major_formatter(mticker.StrMethodFormatter('{x:,.0f}'))


def label_endpoint(ax, day, value, color):
    label = ('-' if value < 0 else '') + '$' + f'{abs(value):,.0f}'
    ax.scatter([day], [value], color=color, s=10, zorder=4, clip_on=False)
    ax.annotate(label, (day, value), xytext=(-5, 7), textcoords='offset points',
                ha='right', color=color, fontsize=8, zorder=5,
                bbox={'facecolor': 'white', 'edgecolor': 'none', 'alpha': .9, 'pad': .2})


def save_figure(fig, name):
    fig.savefig(FIGURES / (name + '.png'))
    fig.savefig(FIGURES / (name + '.pdf'))
    plt.close(fig)


dev = read_table(DEVELOPMENT / 'daily_mtm.csv')
fig, ax = plt.subplots(figsize=(6.8, 2.6), constrained_layout=True)
for arm in COLORS:
    frame = dev.loc[dev.arm.eq(arm)].copy()
    frame['day'] = pd.to_datetime(frame.day)
    frame = frame.sort_values('day')
    cumulative = frame.net.cumsum()
    ax.plot(frame.day, cumulative, color=COLORS[arm], label=LABELS[arm], lw=1.5)
    label_endpoint(ax, frame.day.iloc[-1], cumulative.iloc[-1], COLORS[arm])
ax.set_ylabel('Cumulative net P&L ($)')
ax.set_title('2024 development: unhedged long-only SOL')
style_axis(ax, '2024-01-01', '2024-12-31', 3, dollars=True)
ax.legend(loc='lower right', frameon=False)
save_figure(fig, 'development_net_pnl')

daily = read_table(FULL / 'daily_mtm.csv')
ic = read_table(FULL / 'residual_y5_daily_ic.csv')
date_column = 'day' if 'day' in ic.columns else ic.columns[0]
ic[date_column] = pd.to_datetime(ic[date_column])
ic = ic.set_index(date_column).sort_index()
fig, axes = plt.subplots(2, 1, figsize=(6.8, 4.8), sharex=True, constrained_layout=True)
for arm in COLORS:
    frame = daily.loc[daily.arm.eq(arm)].copy()
    frame['day'] = pd.to_datetime(frame.day)
    frame = frame.sort_values('day')
    cumulative = frame.net.cumsum()
    axes[0].plot(frame.day, cumulative, color=COLORS[arm], label=LABELS[arm], lw=1.5)
    label_endpoint(axes[0], frame.day.iloc[-1], cumulative.iloc[-1], COLORS[arm])
rolling_values = []
for model, arm in [('sol_seven', 'relative_seven'), ('own_history', 'relative_own_history')]:
    rolling = ic[model].rolling('30D', min_periods=20).median()
    rolling_values.append(rolling)
    axes[1].plot(ic.index, rolling,
                 color=COLORS[arm], label=LABELS[arm], lw=1.35)
axes[0].set_title('Extended holdout: December 1, 2025 - October 30, 2026')
axes[0].set_ylabel('Cumulative net P&L ($)')
axes[1].set_ylabel('30-day median daily IC')
axes[0].legend(loc='lower left', frameon=False)
style_axis(axes[0], '2025-12-01', '2026-10-30', 2, dollars=True)
style_axis(axes[1], '2025-12-01', '2026-10-30', 2)
axes[1].set_ylim(bottom=min(-.005, min(x.min() for x in rolling_values) - .005))
save_figure(fig, 'holdout_performance')

order = FEATURES + ['y5']
labels = ['BTC mom.', '15m gap', '60m gap', 'SOL mom.', 'SOL flow', 'Rel. flow', 'BTC vol.', '5m target']
correlation = pd.DataFrame(audit['heatmap']['matrix']).loc[order, order]
fig, ax = plt.subplots(figsize=(6.4, 4.64), constrained_layout=True)
heatmap = ax.imshow(correlation, cmap='RdBu_r', vmin=-1, vmax=1)
ax.set_xticks(range(8), labels, rotation=45, ha='right', fontsize=9)
ax.set_yticks(range(8), labels, fontsize=9)
for i in range(8):
    for j in range(8):
        value = correlation.iloc[i, j]
        ax.text(j, i, f'{value:.3f}', ha='center', va='center', fontsize=8.5,
                color='white' if abs(value) > .55 else '#172b4d')
for xy, width, height in [((-.5, 6.5), 8, 1), ((6.5, -.5), 1, 8)]:
    ax.add_patch(Rectangle(xy, width, height, fill=False, edgecolor='#259e88', linewidth=1.5))
fig.colorbar(heatmap, ax=ax, fraction=.035, pad=.025, label='Spearman correlation')
save_figure(fig, 'feature_target_correlations')

coefficients = pd.DataFrame.from_dict(audit['coefficients']['values'], orient='index').loc[FEATURES]
fig, ax = plt.subplots(figsize=(6.4, 3.7), constrained_layout=True)
positions = np.arange(len(FEATURES))
ax.errorbar(coefficients['mean'], positions, xerr=coefficients['std'], fmt='o',
            color='#183A56', capsize=4, linewidth=1.4, markersize=4)
ax.set_yticks(positions, ['BTC momentum', '15-minute gap', '60-minute gap',
                        'SOL momentum', 'SOL flow', 'Relative flow', 'BTC volatility'])
ax.invert_yaxis()
ax.axvline(0, color='#777777', lw=.8)
ax.grid(axis='x', color='#E5E7EB', lw=.6)
ax.set_axisbelow(True)
ax.set_xlabel('Mean Ridge coefficient +/- one SD across refits')
save_figure(fig, 'coefficient_stability')

summary_files = [
    DEVELOPMENT / 'forecast_quality.csv', DEVELOPMENT / 'paired_forecasts.csv',
    DEVELOPMENT / 'forecast_coverage.csv',
    DEVELOPMENT / 'pnl_summary.csv', DEVELOPMENT / 'paired_pnl.csv',
    DEVELOPMENT / 'concentration.csv', DEVELOPMENT / 'cost_stress.csv',
    DEVELOPMENT / 'feature_distributions.csv',
    HOLDOUT / 'forecast_quality.csv', HOLDOUT / 'paired_forecasts.csv',
    HOLDOUT / 'forecast_coverage.csv', HOLDOUT / 'comparison.csv',
    HOLDOUT / 'pnl_summary.csv', HOLDOUT / 'paired_pnl.csv',
    HOLDOUT / 'original_pipeline_parity.csv', HOLDOUT / 'notebook_complete.json',
    FULL / 'forecast_quality.csv', FULL / 'paired_forecasts.csv',
    FULL / 'forecast_coverage.csv',
    FULL / 'pnl_summary.csv', FULL / 'paired_pnl.csv',
    FULL / 'concentration.csv', FULL / 'cost_stress.csv',
    ROOT / 'reports/slides/sharpe.json',
    ROOT / 'reports/slides/feature-target-correlations.json',
    ROOT / 'python/notset/presentation.py', ROOT / 'python/notset/holdout.py',
    ROOT / 'python/notset/features/base.py',
    ROOT / 'config/presentation.yaml', ROOT / 'config/holdout_binance2.yaml',
    ROOT / 'docs/DATA.md', ROOT / 'docs/THESIS.md',
    ROOT / 'output/checkpoint15/checkpoint15_20261123T231613Z_dc827fb9/coefficient_summary.csv',
]
sources.extend(summary_files)
sources.extend(ROOT / name for name in audit['source_sha256'])
sources.extend([HERE / 'build_figures.py', HERE / 'verify_plots.py', HERE / 'plot_audit.json'])
manifest = {
    'report_date': '2026-12-14',
    'scope': 'Document and figures from existing saved results; no fitting or trade simulation.',
    'plot_validation': 'plot_audit.json; all checks passed before figure generation',
    'development_run': str(DEVELOPMENT.relative_to(ROOT)),
    'holdout_run': str(HOLDOUT.relative_to(ROOT)),
    'extended_holdout_run': str(FULL.relative_to(ROOT)),
    'sources': {
        str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in dict.fromkeys(sources)
    },
    'figures': {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(FIGURES.iterdir()) if p.suffix in ['.png', '.pdf']
    },
}
(HERE / 'sources.json').write_text(json.dumps(manifest, indent=2) + '\n')
