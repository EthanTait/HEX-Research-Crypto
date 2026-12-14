# descriptive input diagnostics; no fitted model or trading policy is changed
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

FEATURES = ['btc_ema3_15', 'gap15', 'gap60', 'own_ema3', 'tib', 'tib_diff', 'btc_vol']


def feature_target_correlations(inputs, settings):
    clock = inputs.index.get_level_values('ts_end')
    cutoff = pd.Timestamp(settings['start'])
    horizon = pd.Timedelta(minutes=settings['forecast_horizon_minutes'])
    # keep complete forward outcomes outside the evaluation period
    eligible = (clock + horizon < cutoff) & inputs[FEATURES + ['book_imbalance_lag1']].notna().all(axis=1)
    eligible &= inputs['sigma_e'].gt(0)
    sample = inputs.loc[eligible, FEATURES + ['y5']].replace([np.inf, -np.inf], np.nan).dropna()
    if len(sample) < 30:
        raise ValueError('Need at least 30 complete pre-evaluation observations.')
    metadata = {'observations': len(sample),
                'first_decision': str(sample.index.get_level_values('ts_end').min()),
                'last_decision': str(sample.index.get_level_values('ts_end').max()),
                'evaluation_start': str(cutoff), 'method': 'pooled Spearman rank correlation',
                'target': 'next five BTC-adjusted log returns / decision-time residual volatility',
                'horizon_minutes': settings['forecast_horizon_minutes']}
    return sample.corr(method='spearman'), metadata


def plot_feature_target_correlations(correlation, settings):
    order = FEATURES + ['y5']
    values = correlation.loc[order, order].to_numpy()
    follower = settings['symbol'].removesuffix('USDT')
    labels = ['BTC mom.', '15m gap', '60m gap', f'{follower} mom.', f'{follower} flow',
              'Rel. flow', 'BTC vol.', '5m target']
    fig, ax = plt.subplots(figsize=(6.4, 4.64), layout='constrained')
    heatmap = ax.imshow(values, cmap='RdBu_r', vmin=-1, vmax=1)
    ax.set(xticks=range(8), yticks=range(8), yticklabels=labels)
    ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=9)
    ax.tick_params(axis='y', labelsize=9)
    for i in range(8):
        for j in range(8):
            value = values[i, j]
            label = f'{value:.3f}' if np.isfinite(value) else 'NA'
            ax.text(j, i, label, ha='center', va='center', fontsize=7.7,
                    color='white' if abs(value) > .55 else '#172b4d')
    for xy, width, height in [((-.5, 6.5), 8, 1), ((6.5, -.5), 1, 8)]:
        ax.add_patch(Rectangle(xy, width, height, fill=False, edgecolor='#259e88', linewidth=1.7))
    fig.colorbar(heatmap, ax=ax, fraction=.035, pad=.025, label='Spearman correlation')
    return fig
