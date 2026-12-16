# reruns the 2024 development result from the raw files through the report's own code path
# (presentation.build_inputs -> fit_weekly -> evaluate_forecasts -> backtest) and compares every 2024 number
# the final report prints. no saved forecast, ticket or run directory is read and no run is saved, so a
# match is a reproduction on another machine and loader, not a readback of the saved tables.
# the holdout numbers cannot be rerun this way: that archive is only on hank's machine.
# usage: python python/scripts/verify_report_2024.py
import json
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd

try:
    import statsmodels.api  # noqa: F401
except ModuleNotFoundError:
    # eval/beta.py imports it for factor_alpha, which nothing on this path calls
    _m, _a = types.ModuleType("statsmodels"), types.ModuleType("statsmodels.api")
    _m.api = _a
    sys.modules["statsmodels"], sys.modules["statsmodels.api"] = _m, _a

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from notset import holdout, presentation as study  # noqa: E402
from notset.config import ROOT, backend  # noqa: E402
from notset.eval import registry  # noqa: E402
from notset.feature_diagnostics import feature_target_correlations  # noqa: E402

TEX = (ROOT / "reports/final/HEX_project_report.tex").read_text(encoding="utf-8")
OUT = ROOT / "reports/final/report_rerun_2024.json"
rows = []


def check(section, label, printed, value):
    # printed is the figure exactly as the report prints it; it must be in the .tex and equal the rerun at that precision
    s = printed.replace(",", "")
    decimals = len(s.split(".")[1]) if "." in s else 0
    in_tex = printed.lstrip("-") in TEX
    ok = bool(np.isfinite(value)) and abs(float(value) - float(s)) <= 0.5 * 10 ** -decimals * (1 + 1e-6) + 1e-12
    rows.append({"section": section, "check": label, "report": printed, "rerun": float(value), "in_report_text": in_tex, "match": ok and in_tex})


def truth(section, label, statement, value):
    rows.append({"section": section, "check": label, "report": statement, "rerun": bool(value), "in_report_text": True, "match": bool(value)})


def main():
    settings = study.load_settings(ROOT / "config/presentation.yaml")
    print("loader:", backend(), "| building inputs from raw files", flush=True)
    tables, _ = study.build_inputs(settings)
    inputs, quotes = tables["inputs"], tables["quotes"]
    print("fitting weekly models", flush=True)
    fitted = study.fit_weekly(inputs, settings)
    ev = study.evaluate_forecasts(inputs, fitted, settings)
    print("trading", flush=True)
    tr = holdout.enrich_trading(study.backtest(ev["application_predictions"], quotes, settings), settings)

    # forecast quality, table 2 and appendix a/d
    q = ev["forecast_quality"].query("target == 'residual_y5'").set_index("model")
    s = "forecast"
    check(s, "scored observations", "515,933", q.loc["sol_seven", "rows"])
    check(s, "days with a defined ic", "364", q.loc["sol_seven", "IC_days"])
    for model, ic4, ic5, pos, rmse6, rmse4, mae, bps in [
            ("sol_seven", "0.0524", "0.05236", "81.32", "2.129671", "2.1297", "1.5135", "19.892"),
            ("own_history", "0.0229", "0.02285", "68.96", "2.130073", "2.1301", "1.5143", "19.898"),
            ("own_plus_btc", None, "0.03417", "76.65", "2.129834", None, None, None),
            ("zero", None, None, None, None, "2.1303", "1.5148", "19.898")]:
        r = q.loc[model]
        for label, printed, value in [("median daily ic", ic4, r.median_daily_IC), ("median daily ic, 5 dp", ic5, r.median_daily_IC),
                                      ("positive-ic days %", pos, r.positive_IC_days_pct), ("scaled rmse, 6 dp", rmse6, r.RMSE_scaled),
                                      ("scaled rmse", rmse4, r.RMSE_scaled), ("scaled mae", mae, r.MAE_scaled),
                                      ("residual rmse bps", bps, r.RMSE_residual_bps)]:
            if printed:
                check(s, f"{model}: {label}", printed, value)
    check(s, "ic after adding btc momentum, 4 dp", "0.0342", q.loc["own_plus_btc", "median_daily_IC"])
    p = ev["paired_forecasts"].query("target == 'residual_y5'").set_index(["candidate", "baseline", "metric"])
    for key, est, lo, hi in [(("sol_seven", "own_history", "IC_gain"), "0.026881", "0.018560", "0.036367"),
                             (("sol_seven", "own_history", "IC_gain"), "0.0269", "0.0186", "0.0364"),
                             (("sol_seven", "own_history", "MSE_reduction"), "0.001704", "-0.000471", "0.003549"),
                             (("sol_seven", "zero", "MSE_reduction"), "0.002596", "0.000151", "0.004926"),
                             (("own_plus_btc", "own_history", "IC_gain"), "0.00863", "0.00641", "0.01144"),
                             (("sol_seven", "own_plus_btc", "IC_gain"), "0.01629", "0.01110", "0.02127")]:
        r = p.loc[key]
        name = f"{key[0]} vs {key[1]} {key[2]}"
        check(s, name + " estimate", est, r.estimate)
        check(s, name + " low95", lo, r.low95)
        check(s, name + " high95", hi, r.high95)

    # fitted signs, section 4 and appendix a
    c = fitted["coefficients"].query("target == 'residual_y5' and model == 'sol_seven'")
    by = c.groupby("feature").coefficient
    s = "coefficients"
    check(s, "weekly refits", "53", c.refit_date.nunique())
    truth(s, "btc momentum weight positive in every fit", "always positive", by.get_group("btc_ema3_15").gt(0).all())
    truth(s, "15-minute gap weight negative in every fit", "always negative", by.get_group("gap15").lt(0).all())
    truth(s, "60-minute gap weight negative in every fit", "always negative", by.get_group("gap60").lt(0).all())
    for f in ["own_ema3", "tib", "tib_diff"]:
        truth(s, f"average {f} weight negative", "average negative", by.get_group(f).mean() < 0)

    # trading, table 4 and appendix b/d
    pnl = tr["pnl_summary"].set_index("arm")
    per = tr["period_summary"].set_index(["arm", "period"])
    s = "trading"
    for arm, n, gross, spread, fees, net, h1, h2, sharpe, dd in [
            ("relative_seven", "234", "24,334.92", "658.73", "9,319.03", "14,357.16", "6,598.38", "7,758.77", "1.14", "8,194.79"),
            ("relative_own_history", "110", "14,314.18", "340.02", "3,710.83", "10,263.34", "11,103.16", "-839.83", "1.56", "2,080.83")]:
        r = pnl.loc[arm]
        for label, printed, value in [("trades", n, r.tickets), ("gross", gross, r.gross_usd), ("spread cost", spread, r.spread_usd),
                                      ("fees", fees, r.fees_usd), ("net", net, r.net_usd), ("january-june net", h1, per.loc[(arm, "January-June"), "net"]),
                                      ("july-december net", h2, per.loc[(arm, "July-December"), "net"]),
                                      ("annualized daily sharpe", sharpe, r.annualized_daily_Sharpe), ("max drawdown", dd, r.max_daily_marked_drawdown_usd)]:
            check(s, f"{arm}: {label}", printed, value)
    check(s, "calendar days", "366", pnl.loc["relative_seven", "calendar_days"])
    check(s, "drawdown as % of budget", "8.19", pnl.loc["relative_seven", "max_daily_marked_drawdown_pct"])
    pp = tr["paired_pnl"].set_index(["candidate", "baseline"])
    for key, est, lo, hi in [(("relative_seven", "cash"), "39.23", "-25.41", "140.72"), (("relative_seven", "relative_own_history"), "11.19", "-44.00", "74.75")]:
        r = pp.loc[key]
        check(s, f"mean daily net vs {key[1]}", est, r.mean_daily_usd)
        check(s, f"mean daily net vs {key[1]} low95", lo, r.low95_usd)
        check(s, f"mean daily net vs {key[1]} high95", hi, r.high95_usd)
    con = tr["concentration"].set_index("arm")
    check(s, "five best trades", "19,912.78", con.loc["relative_seven", "top5_net_usd"])
    check(s, "net without five best", "-5,555.62", con.loc["relative_seven", "net_without_top5"])
    for arm, n, gross, net, dd, rest in [("relative_seven_gate2.5", "555", "24,962.51", "3,983.31", "9,963.25", "-15,929.47"),
                                         ("relative_seven_gate2", "1301", "26,405.95", "-19,579.98", "21,327.44", "-39,366.30")]:
        r = pnl.loc[arm]
        for label, printed, value in [("trades", n, r.tickets), ("gross", gross, r.gross_usd), ("net", net, r.net_usd),
                                      ("max drawdown", dd, r.max_daily_marked_drawdown_usd), ("net without five best", rest, con.loc[arm, "net_without_top5"])]:
            check("threshold sensitivity", f"{arm}: {label}", printed, value)
    cs = tr["cost_stress"].query("arm == 'relative_seven'").set_index("extra_slippage_bps_per_transaction").net_usd
    for bps, printed in [(0.5, "13,425.25"), (1.0, "12,493.35"), (2.0, "10,629.54")]:
        check("slippage", f"net with {bps:g} bps extra slippage", printed, cs.loc[bps])

    # input survey and heatmap, appendix a
    d = tables["feature_distributions"]
    s = "input survey"
    check(s, "survey observations", "85,074", d.loc["gap15", "count"])
    for f, scale, mean, sd, skew, kurt in [("btc_ema3_15", 1e4, "0.000", "2.557", "-1.276", "109.432"), ("gap15", 1e4, "1.125", "54.616", "0.514", "6.854"),
                                           ("gap60", 1e4, "4.458", "108.421", "0.601", "4.391"), ("own_ema3", 1e4, "0.111", "10.345", "-1.664", "85.198"),
                                           ("tib", 1, "-0.008", "0.118", "-0.012", "-0.069"), ("tib_diff", 1, "0.002", "0.181", "0.026", "0.284"),
                                           ("btc_vol", 1, "-7.438", "0.206", "0.418", "-0.504")]:
        r = d.loc[f]
        for label, printed, value in [("mean", mean, r["mean"] * scale), ("std", sd, r["std"] * scale), ("skew", skew, r["skew"]), ("excess kurtosis", kurt, r["kurt"])]:
            check(s, f"{f}: {label}", printed, value)
    corr, sample = feature_target_correlations(inputs, settings)
    check(s, "heatmap observations", "84,754", sample["observations"])
    check(s, "spearman, sol momentum and sol flow", "0.648", corr.loc["own_ema3", "tib"])

    t = pd.DataFrame(rows)
    bad = t.loc[~t.match]
    pd.set_option("display.width", 220, "display.max_rows", 500, "display.max_colwidth", 60)
    print(t.groupby("section", sort=False).match.agg(["sum", "count"]).rename(columns={"sum": "match", "count": "checks"}).to_string())
    print(f"\n{int(t.match.sum())} of {len(t)} figures reproduce" + ("" if bad.empty else "; these do not:"))
    if not bad.empty:
        print(bad.to_string(index=False))
    summary = {"report": "reports/final/HEX_project_report.tex", "report_sha256": study.digest(ROOT / "reports/final/HEX_project_report.tex"),
               "scope": "2024 development figures only, rerun from raw files with config/presentation.yaml; no saved run read or written",
               "loader": backend(), "checks": len(t), "matched": int(t.match.sum()), "failed": bad.check.tolist(), "results": rows}
    OUT.write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8", newline="\n")
    main_q, main_p = q.loc["sol_seven"], pnl.loc["relative_seven"]
    registry.append({"run_id": registry.new_id("report_verification_2024"), "experiment": "report_verification",
                     "split": settings["evaluation_label"], "dates": {"start": settings["start"], "end": settings["end"]},
                     "settings": settings, "metrics": {"checks": len(t), "matched": int(t.match.sum()), "failed": bad.check.tolist(),
                                                       "median_daily_IC": float(main_q.median_daily_IC), "scored_rows": int(main_q.rows),
                                                       "net_usd": float(main_p.net_usd), "tickets": int(main_p.tickets),
                                                       "annualized_daily_Sharpe": float(main_p.annualized_daily_Sharpe)},
                     "status": "ok", "verdict": "n/a",
                     "notes": "independent rerun of the reported 2024 figures from raw files (" + backend() + " loader); nothing selected or tuned"})
    print("wrote", OUT.relative_to(ROOT))
    sys.exit(0 if bad.empty else 1)


if __name__ == "__main__":
    main()
