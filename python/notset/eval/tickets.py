# fixed-ticket accounting extracted from checkpoint 5; no model fitting or data access
import numpy as np
import pandas as pd


def fixed_hedged_tickets(weights, scores, betas, mid, bid, ask, quote_ok,
                         decision_indices, followers, settings):
    clock = mid.index
    end_exclusive = pd.Timestamp(settings["end"]) + pd.Timedelta(days=1)
    delay = settings["entry_delay_minutes"]
    hold = settings["hold_minutes"]
    ticket_rows, decision_rows = [], []
    sleeve_budget = settings["capital_usd"] / len(followers)
    fee = settings["taker_fee_bps"] / 10_000

    for symbol in followers:
        valid = (quote_ok[symbol] & quote_ok["BTCUSDT"]).to_numpy()
        valid_exits = np.flatnonzero(valid & (clock < end_exclusive))
        blocked_until = -1
        w = weights[symbol].to_numpy()
        b = betas[symbol].to_numpy()
        am, ab, aa = (frame[symbol].to_numpy() for frame in [mid, bid, ask])
        bm, bb, ba = (frame["BTCUSDT"].to_numpy() for frame in [mid, bid, ask])

        for decision_i in decision_indices:
            entry_i = decision_i + delay
            planned_exit_i = entry_i + hold
            row = {"symbol": symbol, "decision_time": clock[decision_i]}
            if entry_i < blocked_until:
                row["status"] = "previous_ticket_open"
            elif not np.isfinite(w[decision_i]):
                row["status"] = "missing_signal_or_warmup"
            elif w[decision_i] == 0:
                row["status"] = "inside_no_trade_band"
            elif not np.isfinite(b[decision_i]):
                row["status"] = "missing_beta"
            elif not valid[entry_i]:
                row["status"] = "invalid_entry_quote"
            else:
                exit_slot = np.searchsorted(valid_exits, planned_exit_i)
                if exit_slot == len(valid_exits):
                    raise RuntimeError(f"Unclosed {symbol} ticket at {clock[entry_i]}; extend permitted data or resolve boundary accounting.")
                exit_i = int(valid_exits[exit_slot])
                beta = float(b[decision_i])
                signed_alt_notional = sleeve_budget * w[decision_i] / (1 + abs(beta))
                qa = signed_alt_notional / am[entry_i]
                qb = -beta * signed_alt_notional / bm[entry_i]
                gross_alt = qa * (am[exit_i] - am[entry_i])
                gross_btc = qb * (bm[exit_i] - bm[entry_i])

                alt_entry_fill = aa[entry_i] if qa >= 0 else ab[entry_i]
                alt_exit_fill = ab[exit_i] if qa >= 0 else aa[exit_i]
                btc_entry_fill = ba[entry_i] if qb >= 0 else bb[entry_i]
                btc_exit_fill = bb[exit_i] if qb >= 0 else ba[exit_i]
                entry_spread = abs(qa) * (aa[entry_i] - ab[entry_i]) / 2
                entry_spread += abs(qb) * (ba[entry_i] - bb[entry_i]) / 2
                exit_spread = abs(qa) * (aa[exit_i] - ab[exit_i]) / 2
                exit_spread += abs(qb) * (ba[exit_i] - bb[exit_i]) / 2

                # actual bid/ask differences are authoritative; mids may not be exact quote averages
                gross = gross_alt + gross_btc
                touch_pnl = qa * (alt_exit_fill - alt_entry_fill) + qb * (btc_exit_fill - btc_entry_fill)
                entry_spread = qa * (alt_entry_fill - am[entry_i]) + qb * (btc_entry_fill - bm[entry_i])
                exit_spread = qa * (am[exit_i] - alt_exit_fill) + qb * (bm[exit_i] - btc_exit_fill)
                entry_turnover = abs(qa) * alt_entry_fill + abs(qb) * btc_entry_fill
                exit_turnover = abs(qa) * alt_exit_fill + abs(qb) * btc_exit_fill
                entry_fee, exit_fee = fee * entry_turnover, fee * exit_turnover
                entry_gross = abs(qa) * am[entry_i] + abs(qb) * bm[entry_i]
                assert entry_gross <= sleeve_budget * (1 + 1e-10)
                assert np.isclose(touch_pnl, gross - entry_spread - exit_spread)

                ticket_rows.append({
                    "symbol": symbol, "decision_time": clock[decision_i],
                    "entry_time": clock[entry_i], "scheduled_exit": clock[planned_exit_i],
                    "exit_time": clock[exit_i], "delay_minutes": exit_i - planned_exit_i,
                    "holding_minutes": exit_i - entry_i,
                    "score": scores[symbol].iloc[decision_i], "weight": w[decision_i],
                    "beta": beta, "alt_quantity": qa, "btc_quantity": qb,
                    "entry_gross_notional": entry_gross,
                    "gross_alt_pnl": gross_alt, "gross_btc_pnl": gross_btc,
                    "gross_pnl": gross, "entry_spread_cost": entry_spread,
                    "exit_spread_cost": exit_spread, "entry_fee": entry_fee, "exit_fee": exit_fee,
                    "transaction_notional": entry_turnover + exit_turnover,
                    "after_spread_pnl": touch_pnl,
                    "net_pnl": touch_pnl - entry_fee - exit_fee,
                })
                blocked_until = exit_i
                row["status"] = "traded"
            decision_rows.append(row)

    tickets = pd.DataFrame(ticket_rows, columns=['symbol', 'decision_time', 'entry_time', 'scheduled_exit', 'exit_time', 'delay_minutes', 'holding_minutes', 'score', 'weight', 'beta', 'alt_quantity', 'btc_quantity', 'entry_gross_notional', 'gross_alt_pnl', 'gross_btc_pnl', 'gross_pnl', 'entry_spread_cost', 'exit_spread_cost', 'entry_fee', 'exit_fee', 'transaction_notional', 'after_spread_pnl', 'net_pnl'])
    decisions = pd.DataFrame(decision_rows, columns=["symbol", "decision_time", "status"])
    if not tickets.empty:
        assert np.isfinite(tickets.select_dtypes(include="number")).all().all()
    return tickets, decisions


def hedged_leg_ledgers(tickets, mid, bid, ask, fee_bps):
    # separate identical trade schedules to attribute the hedge and its actual costs
    result = {}
    for leg, symbol_column, quantity_column in [
            ('sol', 'symbol', 'alt_quantity'), ('btc', None, 'btc_quantity')]:
        records = []
        for row in tickets.itertuples():
            symbol = getattr(row, symbol_column) if symbol_column else 'BTCUSDT'
            entry, exit = row.entry_time, row.exit_time
            quantity = getattr(row, quantity_column)
            entry_mid, exit_mid = mid.loc[entry, symbol], mid.loc[exit, symbol]
            entry_fill = ask.loc[entry, symbol] if quantity >= 0 else bid.loc[entry, symbol]
            exit_fill = bid.loc[exit, symbol] if quantity >= 0 else ask.loc[exit, symbol]
            entry_spread = quantity * (entry_fill - entry_mid)
            exit_spread = quantity * (exit_mid - exit_fill)
            entry_fee = fee_bps / 10000 * abs(quantity) * entry_fill
            exit_fee = fee_bps / 10000 * abs(quantity) * exit_fill
            gross = quantity * (exit_mid - entry_mid)
            records.append({'entry_time': entry, 'exit_time': exit, 'quantity': quantity,
                            'entry_spread_cost': entry_spread, 'exit_spread_cost': exit_spread,
                            'entry_fee': entry_fee, 'exit_fee': exit_fee, 'gross_pnl': gross,
                            'net_pnl': gross - entry_spread - exit_spread - entry_fee - exit_fee})
        result[leg] = pd.DataFrame(records, columns=[
            'entry_time', 'exit_time', 'quantity', 'entry_spread_cost', 'exit_spread_cost',
            'entry_fee', 'exit_fee', 'gross_pnl', 'net_pnl'])
    for column in ['gross_pnl', 'net_pnl', 'entry_spread_cost', 'exit_spread_cost', 'entry_fee', 'exit_fee']:
        assert np.allclose(result['sol'][column].to_numpy(dtype=float) + result['btc'][column].to_numpy(dtype=float),
                           tickets[column].to_numpy(dtype=float)), column
    return result
