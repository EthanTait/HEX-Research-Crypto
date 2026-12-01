# fixed-quantity single-asset tickets; no hedge or cross-asset quote requirements
import numpy as np
import pandas as pd


def fixed_single_asset_tickets(weights, scores, mid, bid, ask, quote_ok,
                               decision_indices, settings, holding_minutes=None):
    clock = mid.index
    assert all(s.index.equals(clock) for s in [weights, scores, bid, ask, quote_ok])
    assert clock.is_unique and clock.is_monotonic_increasing
    valid = quote_ok.to_numpy(dtype=bool)
    end_exclusive = pd.Timestamp(settings["end"]) + pd.Timedelta(days=1)
    valid_exits = np.flatnonzero(valid & (clock < end_exclusive))
    delay, hold = settings["entry_delay_minutes"], settings["hold_minutes"]
    if holding_minutes is not None:
        assert holding_minutes.index.equals(clock)
        requested = holding_minutes.to_numpy(dtype=float)
        assert np.isfinite(requested).all() and (requested > 0).all()
        assert (requested == np.floor(requested)).all()
    fee = settings["taker_fee_bps"] / 10_000
    m, b, a, w, z = (s.to_numpy() for s in [mid, bid, ask, weights, scores])
    rows, decisions, blocked_until = [], [], -1
    for decision_i in decision_indices:
        entry_i = decision_i + delay
        # freeze the selected horizon at decision time; later policy changes cannot move the exit
        ticket_hold = hold if holding_minutes is None else int(requested[decision_i])
        planned_exit_i = entry_i + ticket_hold
        row = {"symbol": settings["symbol"], "decision_time": clock[decision_i]}
        if entry_i < blocked_until:
            row["status"] = "previous_ticket_open"
        elif not np.isfinite(w[decision_i]):
            row["status"] = "missing_signal_or_warmup"
        elif w[decision_i] == 0:
            row["status"] = "inside_no_trade_band"
        elif not valid[entry_i]:
            row["status"] = "invalid_entry_quote"
        else:
            slot = np.searchsorted(valid_exits, planned_exit_i)
            if slot == len(valid_exits):
                raise RuntimeError(f"Unclosed {settings['symbol']} ticket at {clock[entry_i]}")
            exit_i = int(valid_exits[slot])
            quantity = settings["capital_usd"] * w[decision_i] / m[entry_i]
            entry_fill = a[entry_i] if quantity >= 0 else b[entry_i]
            exit_fill = b[exit_i] if quantity >= 0 else a[exit_i]
            gross = quantity * (m[exit_i] - m[entry_i])
            entry_spread = quantity * (entry_fill - m[entry_i])
            exit_spread = quantity * (m[exit_i] - exit_fill)
            entry_fee = fee * abs(quantity) * entry_fill
            exit_fee = fee * abs(quantity) * exit_fill
            after_spread = quantity * (exit_fill - entry_fill)
            entry_gross = abs(quantity) * m[entry_i]
            assert entry_gross <= settings["capital_usd"] * (1 + 1e-10)
            assert entry_spread >= -1e-8 and exit_spread >= -1e-8
            assert np.isclose(after_spread, gross - entry_spread - exit_spread)
            rows.append({
                "symbol": settings["symbol"], "decision_time": clock[decision_i],
                "entry_time": clock[entry_i], "scheduled_exit": clock[planned_exit_i],
                "exit_time": clock[exit_i], "delay_minutes": exit_i - planned_exit_i,
                "holding_minutes": exit_i - entry_i, "score": z[decision_i],
                "weight": w[decision_i], "quantity": quantity,
                "entry_gross_notional": entry_gross, "gross_pnl": gross,
                "entry_spread_cost": entry_spread, "exit_spread_cost": exit_spread,
                "entry_fee": entry_fee, "exit_fee": exit_fee,
                "transaction_notional": abs(quantity) * (entry_fill + exit_fill),
                "after_spread_pnl": after_spread,
                "net_pnl": after_spread - entry_fee - exit_fee,
            })
            blocked_until = exit_i
            row["status"] = "traded"
        decisions.append(row)
    columns = ["symbol", "decision_time", "entry_time", "scheduled_exit", "exit_time",
               "delay_minutes", "holding_minutes", "score", "weight", "quantity",
               "entry_gross_notional", "gross_pnl", "entry_spread_cost", "exit_spread_cost",
               "entry_fee", "exit_fee", "transaction_notional", "after_spread_pnl", "net_pnl"]
    tickets = pd.DataFrame(rows, columns=columns)
    if len(tickets):
        assert np.isfinite(tickets.select_dtypes(include="number").to_numpy()).all()
    return tickets, pd.DataFrame(decisions, columns=["symbol", "decision_time", "status"])
