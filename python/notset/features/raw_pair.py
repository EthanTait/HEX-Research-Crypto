import numpy as np
import pandas as pd

from . import build as fb
from .base import ema, ewm_vol, fwd_sum, live, log_ret, rolling_beta
from ..config import BARS_PER_DAY


FEATURES = ['leader_ema3_15', 'gap15', 'gap60', 'own_ema3', 'tib', 'tib_diff', 'leader_vol']


def raw_pair_panel(l1, trades, lagged_book, target, leader, beta_days=7, horizon=5):
    assert target != leader
    assert horizon == 5
    mid, carry = l1['close_mid'], l1['carryover']
    assert {target, leader}.issubset(mid.columns)
    assert all(frame.index.equals(mid.index) for frame in trades.values())
    assert all(frame.index.equals(mid.index) for frame in lagged_book.values())
    returns = log_ret(mid, carry)
    ok = live(mid, carry)
    own, leading = returns[target], returns[leader]
    # estimate the reversed regression directly; its slope is not the reciprocal forward beta
    beta = rolling_beta(own, leading, beta_days * BARS_PER_DAY).shift(1)
    residual = own - beta * leading
    tib = fb.imbalance(trades['buy_volume'], trades['sell_volume']).apply(ema, span=5)
    leader_tib = tib[leader].where(ok[leader])
    # fb.raw has already shifted after-timestamp books by one minute
    sizes = lagged_book['bid_size'] + lagged_book['ask_size']
    valid_book = lagged_book['carryover'].eq(0)
    valid_book &= np.isfinite(lagged_book['bid_size']) & np.isfinite(lagged_book['ask_size']) & np.isfinite(sizes)
    valid_book &= lagged_book['bid_size'].ge(0) & lagged_book['ask_size'].ge(0) & sizes.gt(0)
    book_ratio = (lagged_book['bid_size'] - lagged_book['ask_size']) / sizes.where(sizes.gt(0))
    frame = pd.DataFrame(index=mid.index)
    frame['sym'] = target
    frame['leader_ema3_15'] = (ema(leading, 3) - ema(leading, 15)).where(ok[leader])
    frame['gap15'] = residual.rolling(15, min_periods=15).sum().where(ok[target])
    frame['gap60'] = residual.rolling(60, min_periods=60).sum().where(ok[target])
    frame['own_ema3'] = ema(own, 3).where(ok[target])
    frame['tib'] = tib[target].where(ok[target])
    frame['tib_diff'] = (tib[target] - leader_tib).where(ok[target])
    frame['leader_vol'] = np.log(ewm_vol(leading)).where(ok[leader])
    frame['book_imbalance_lag1'] = book_ratio[target].where(valid_book[target])
    frame['sigma_raw'] = ewm_vol(own)
    frame['raw_target_y5'] = fwd_sum(own, horizon) / frame['sigma_raw']
    frame['beta_to_leader'] = beta
    frame['date'] = (frame.index - pd.Timedelta(minutes=1)).date
    frame.index.name = 'ts_end'
    return (frame.reset_index().set_index(['ts_end', 'sym']).sort_index()
            .replace([np.inf, -np.inf], np.nan))
