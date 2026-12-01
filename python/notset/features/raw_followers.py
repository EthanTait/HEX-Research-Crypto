# frozen seven-feature raw-return study; supports eth without changing historical follower globals
import numpy as np
import pandas as pd

from . import build as fb
from .base import ema, ewm_vol, fwd_sum, live, log_ret, rolling_beta
from ..config import BARS_PER_DAY


def build_raw_followers(d0, d1, followers, beta_days=7, horizon=5):
    followers = list(followers)
    assert followers and len(set(followers)) == len(followers) and "BTCUSDT" not in followers
    l1, trades, book = fb.raw(d0, d1)
    mid, carry = l1["close_mid"], l1["carryover"]
    assert set(followers).issubset(mid.columns)
    assert all(frame.index.equals(mid.index) for frame in book.values())
    returns = log_ret(mid, carry)
    rb = returns["BTCUSDT"]
    btc_ok = live(mid, carry)["BTCUSDT"]
    tib = fb.imbalance(trades["buy_volume"], trades["sell_volume"]).apply(ema, span=5)
    tib_btc = tib["BTCUSDT"].where(btc_ok)
    btc_momentum = (ema(rb, 3) - ema(rb, 15)).where(btc_ok)
    btc_vol = np.log(ewm_vol(rb)).where(btc_ok)
    # fb.raw already moves the after-timestamp snapshots forward one minute; do not shift twice
    size_sum = book["bid_size"] + book["ask_size"]
    book_ok = book["carryover"].eq(0)
    book_ok &= np.isfinite(book["bid_size"]) & np.isfinite(book["ask_size"]) & np.isfinite(size_sum)
    book_ok &= book["bid_size"].ge(0) & book["ask_size"].ge(0) & size_sum.gt(0)
    raw_book = ((book["bid_size"] - book["ask_size"]) / size_sum.where(size_sum.gt(0))).where(book_ok)
    parts = []
    for symbol in followers:
        own_ok = live(mid, carry)[symbol]
        beta = rolling_beta(returns[symbol], rb, beta_days * BARS_PER_DAY).shift(1)
        residual = returns[symbol] - beta * rb
        frame = pd.DataFrame(index=mid.index)
        frame["sym"] = symbol
        frame["btc_ema3_15"] = btc_momentum
        frame["gap15"] = residual.rolling(15, min_periods=15).sum().where(own_ok)
        frame["gap60"] = residual.rolling(60, min_periods=60).sum().where(own_ok)
        frame["own_ema3"] = ema(returns[symbol], 3).where(own_ok)
        frame["tib"] = tib[symbol].where(own_ok)
        frame["tib_diff"] = (tib[symbol] - tib_btc).where(own_ok)
        frame["btc_vol"] = btc_vol
        frame["book_imbalance_lag1"] = raw_book[symbol]
        frame["sigma_raw"] = ewm_vol(returns[symbol])
        frame["raw_follower_y5"] = fwd_sum(returns[symbol], h=horizon) / frame["sigma_raw"]
        frame["date"] = (frame.index - pd.Timedelta(minutes=1)).date
        parts.append(frame)
    panel = pd.concat(parts).rename_axis("ts_end").reset_index().set_index(["ts_end", "sym"]).sort_index()
    return panel.replace([np.inf, -np.inf], np.nan), l1
