# checks the final report's numbers without touching market data:
#   1. arithmetic that must hold between figures the report prints
#   2. the same figures in the machine-written records kept in the repo (plot_audit.json, the experiment
#      registry, the slides' holdout summary, the two settings files, the source manifest)
#   3. latex cross-references, citations and figure files
#   4. the holdout figures against the saved holdout tables, on the machine that has that run
# every figure is quoted as printed and must still be in the .tex, so a later edit to the report shows up
# here as a failed quote instead of a silent pass. the 2024 rerun from raw files is a separate script,
# python/scripts/verify_report_2024.py.
# usage: python reports/final/verify_report.py        writes reports/final/report_audit.json
#        python reports/final/verify_report.py --holdout-run <dir>     a saved holdout run somewhere else
import argparse
import hashlib
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--holdout-run", default="output/holdout/binance2_20251201_20261030_v2/full_seven_inputs")
args = parser.parse_args()
TEX = (HERE / "HEX_project_report.tex").read_text(encoding="utf-8")
results = []


def ok(section, label, passed, detail=""):
    results.append({"section": section, "check": label, "pass": bool(passed), "detail": detail})


def n(printed):
    # a figure exactly as the report prints it (sign aside)
    if printed.lstrip("-") not in TEX:
        ok("quotes", f"figure {printed} is still in the report", False, "not found in the .tex")
    return float(printed.replace(",", ""))


def close(section, label, left, right, tol=0.011):
    # one cent of slack: the report rounds each component separately
    ok(section, label, abs(left - right) <= tol, f"{left:,.4f} against {right:,.4f}")


def same(section, label, printed, value):
    # a recorded full-precision value must round to what the report prints
    s = printed.replace(",", "")
    decimals = len(s.split(".")[1]) if "." in s else 0
    ok(section, label, abs(float(value) - n(printed)) <= 0.5 * 10 ** -decimals * (1 + 1e-6) + 1e-12, f"report {printed}, record {value!r}")


# ---- 1. arithmetic inside the report
A = "arithmetic"
dev = {k: n(v) for k, v in dict(gross="24,334.92", spread="658.73", fees="9,319.03", net="14,357.16", h1="6,598.38", h2="7,758.77",
                                top5="19,912.78", rest="-5,555.62", dd="8,194.79", mean="39.23", edge="11.19").items()}
base = {k: n(v) for k, v in dict(gross="14,314.18", spread="340.02", fees="3,710.83", net="10,263.34", h1="11,103.16", h2="-839.83").items()}
hold = {k: n(v) for k, v in dict(gross="6,726.71", spread="2,316.95", fees="20,585.18", net="-16,175.41", costs="22,902.12", dd="16,628.98",
                                 mean="-48.43", edge="39.75", base="-29,452.54", top5="6,241.10", rest="-22,416.51").items()}
close(A, "2024 model: gross - spread - fees = net", dev["gross"] - dev["spread"] - dev["fees"], dev["net"])
close(A, "2024 baseline: gross - spread - fees = net", base["gross"] - base["spread"] - base["fees"], base["net"])
close(A, "2024 model: january-june + july-december = full year", dev["h1"] + dev["h2"], dev["net"])
close(A, "2024 baseline: january-june + july-december = full year", base["h1"] + base["h2"], base["net"])
close(A, "2024 model: five best trades + the rest = net", dev["top5"] + dev["rest"], dev["net"])
close(A, "holdout: gross - spread - fees = net", hold["gross"] - hold["spread"] - hold["fees"], hold["net"])
close(A, "holdout: spread + fees = the costs quoted in the text", hold["spread"] + hold["fees"], hold["costs"])
close(A, "holdout: five best trades + the rest = net", hold["top5"] + hold["rest"], hold["net"])
days_dev = (date(2024, 12, 31) - date(2024, 1, 1)).days + 1
days_hold = (date(2026, 10, 30) - date(2025, 12, 1)).days + 1
ok(A, "2024 has the 366 calendar days quoted", days_dev == n("366"), str(days_dev))
ok(A, "1 dec 2025 to 30 oct 2026 is the 334 calendar days quoted", days_hold == n("334"), str(days_hold))
close(A, "2024 mean daily net = net / 366", dev["net"] / days_dev, dev["mean"], 0.006)
close(A, "holdout mean daily net = net / 334", hold["net"] / days_hold, hold["mean"], 0.006)
close(A, "2024 mean daily edge over baseline = difference of nets / 366", (dev["net"] - base["net"]) / days_dev, dev["edge"], 0.006)
close(A, "holdout mean daily edge over baseline = difference of nets / 334", (hold["net"] - hold["base"]) / days_hold, hold["edge"], 0.006)
close(A, "2024 drawdown as % of the 100,000 budget", dev["dd"] / 1000, n("8.19"), 0.006)
close(A, "holdout drawdown as % of the 100,000 budget", hold["dd"] / 1000, n("16.63"), 0.006)
for label, book, rows in [("2024", dev, [("0.5", "13,425.25"), ("1", "12,493.35"), ("2", "10,629.54")]),
                          ("holdout", hold, [("0.5", "-18,233.93"), ("1", "-20,292.44"), ("2", "-24,409.48")])]:
    traded = book["fees"] / 5e-4     # fees are 5 bps of every fill, so this is the value traded
    for bps, printed in rows:
        close(A, f"{label} net with {bps} bps extra slippage = net - bps x value traded", book["net"] - traded * float(bps) / 1e4, n(printed), 0.02)
ok(A, "threshold table: gross rises as the threshold falls", n("24,334.92") <= n("24,962.51") <= n("26,405.95"))
for fine, coarse in [("0.05236", "0.0524"), ("0.02285", "0.0229"), ("0.03417", "0.0342"), ("0.026881", "0.0269"), ("0.018560", "0.0186"),
                     ("0.036367", "0.0364"), ("0.03130", "0.0313"), ("0.02448", "0.0245"), ("0.04180", "0.0418"),
                     ("2.129671", "2.1297"), ("2.130073", "2.1301")]:
    d = len(coarse.split(".")[1])
    ok(A, f"{fine} in the appendix rounds to {coarse} in the body", abs(n(fine) - n(coarse)) <= 0.5 * 10 ** -d + 1e-12)
ok(A, "ema weights 1/2, 1/8, 1/3 are 2/(span+1) for spans 3, 15, 5", [2 / (s + 1) for s in (3, 15, 5)] == [1 / 2, 1 / 8, 1 / 3])
ok(A, "position weight reaches 1 at the stated score of 4.5", (4.5 - 3) / 1.5 == 1)
ok(A, "60 days before 1 jan 2024 is the 2 nov 2023 in the worked example", date(2024, 1, 1) - timedelta(days=60) == date(2023, 11, 2))
ok(A, "366 days refit every 7 gives the 53 fits quoted", -(-days_dev // 7) == n("53"))
ok(A, "beta minimum of 2,520 pairs is a quarter of the 10,080-minute window", n("2,520") * 4 == n("10,080") == 7 * 1440)
stale = [s for s in ["14,407", "0.0522", "8,147", "5,506", "5,561", "19,859"] if s in TEX]
ok(A, "no figure from the superseded 2024 run remains", not stale, ", ".join(stale))

# ---- 2. machine-written records in the repo
R = "records"
audit = json.loads((HERE / "plot_audit.json").read_text())
ok(R, "plot audit status is passed", audit["status"] == "passed", audit["status"])
for period, arm, net, dd, tickets, days in [("development_PnL", "relative_seven", "14,357.16", "8,194.79", "234", "366"),
                                            ("development_PnL", "relative_own_history", "10,263.34", "2,080.83", "110", "366"),
                                            ("holdout_PnL", "relative_seven", "-16,175.41", "16,628.98", "468", "334")]:
    a = audit[period][arm]
    same(R, f"plot audit, {period} {arm}: net", net, a["net_endpoint_usd"])
    same(R, f"plot audit, {period} {arm}: max drawdown", dd, a["max_daily_marked_drawdown_usd"])
    same(R, f"plot audit, {period} {arm}: trades", tickets, a["tickets"])
    same(R, f"plot audit, {period} {arm}: calendar days", days, a["calendar_days"])
same(R, "plot audit, holdout baseline net", "-29,452.54", audit["holdout_PnL"]["relative_own_history"]["net_endpoint_usd"])
for period, rows_, days, model, baseline in [("development_IC", "515,933", "364", "0.0524", "0.0229"), ("holdout_IC", "477,382", "333", "0.0614", "0.0294")]:
    a = audit[period]
    same(R, f"plot audit, {period}: scored rows", rows_, a["scored_rows"])
    same(R, f"plot audit, {period}: defined-ic days", days, a["models"]["sol_seven"]["defined_days"])
    same(R, f"plot audit, {period}: model median ic", model, a["models"]["sol_seven"]["median_daily_IC"])
    same(R, f"plot audit, {period}: baseline median ic", baseline, a["models"]["own_history"]["median_daily_IC"])
same(R, "plot audit, heatmap observations", "84,754", audit["heatmap"]["observations"])
same(R, "plot audit, spearman of sol momentum and sol flow", "0.648", audit["heatmap"]["matrix"]["own_ema3"]["tib"])
co = audit["coefficients"]["values"]
same(R, "plot audit, weekly refits", "53", audit["coefficients"]["refits_per_feature"])
ok(R, "plot audit, average weights: btc momentum positive; both gaps, sol momentum, sol flow, relative flow negative",
   co["btc_ema3_15"]["mean"] > 0 and all(co[f]["mean"] < 0 for f in ["gap15", "gap60", "own_ema3", "tib", "tib_diff"]))

registry = {}
for line in (ROOT / "experiments/registry.jsonl").read_text(encoding="utf-8").splitlines():
    if line.strip():
        r = json.loads(line)
        registry[r.get("run_id")] = r
m = registry["sol_relative_2024_v2_trading"]["metrics"]
same(R, "registry, 2024 run: net", "14,357.16", m["net_usd"])
same(R, "registry, 2024 run: trades", "234", m["tickets"])
same(R, "registry, 2024 run: sharpe", "1.14", m["annualized_daily_Sharpe"])
m = registry["sol_relative_2024_v2_forecasts"]["metrics"]
same(R, "registry, 2024 run: model median ic", "0.0524", m["median_daily_IC"])
same(R, "registry, 2024 run: scored rows", "515,933", m["scored_rows"])
same(R, "registry, 2024 run: heatmap observations", "84,754", registry["sol_relative_2024_v2_feature_target"]["metrics"]["observations"])
m = registry["binance2_20251201_20261030_v2_notebook_complete"]["metrics"]["full_seven_inputs"]
same(R, "registry, holdout run: net", "-16,175.41", m["net_usd"])
same(R, "registry, holdout run: sharpe", "-2.87", m["Sharpe"])
same(R, "registry, holdout run: max drawdown", "16,628.98", m["drawdown_usd"])
same(R, "registry, holdout run: trades", "468", m["trades"])

h = json.loads((ROOT / "reports/slides/holdout-results.json").read_text())["cohorts"]["full_seven_inputs"]
for label, printed, key in [("model median ic", "0.0614", "model_IC"), ("baseline median ic", "0.0294", "baseline_IC"), ("paired ic gain", "0.03130", "paired_IC_gain"),
                            ("ic gain low95", "0.02448", "IC_gain_low95"), ("ic gain high95", "0.04180", "IC_gain_high95"), ("net", "-16,175.41", "net_usd"),
                            ("gross", "6,726.71", "gross_usd"), ("spread + fees", "22,902.12", "costs_usd"), ("sharpe", "-2.87", "Sharpe"),
                            ("max drawdown", "16,628.98", "drawdown_usd"), ("trades", "468", "trades")]:
    same(R, f"slides holdout summary: {label}", printed, h[key])

S = "settings"
cfg = yaml.safe_load((ROOT / "config/presentation.yaml").read_text())
hcfg = json.loads((HERE / "holdout_v2_settings.json").read_text())
stated = dict(training_days=60, refit_days=7, purge_minutes=5, feature_clip=5.0, target_clip=5.0, ridge_penalty_per_row=1.0, beta_window_days=7,
              forecast_horizon_minutes=5, entry_threshold=3.0, ramp_width=1.5, forecast_scale_days=7, minimum_scale_observations=1440,
              decision_interval_minutes=5, entry_delay_minutes=1, hold_minutes=10, capital_usd=100000.0, taker_fee_bps=5.0, block_days=7,
              bootstrap_samples=2000, feature_bootstrap_samples=1000, bootstrap_seed=42, new_band_weight=1 / 3, symbol="SOLUSDT", leader="BTCUSDT")
for name, c in [("2024 config", cfg), ("holdout settings", hcfg)]:
    wrong = {k: c.get(k) for k, v in stated.items() if c.get(k) != v}
    ok(S, f"{name}: every model and trading parameter the report states", not wrong, str(wrong) if wrong else f"{len(stated)} parameters")
ok(S, "2024 config: dates the report states", (str(cfg["data_start"]), str(cfg["start"]), str(cfg["end"])) == ("2023-11-01", "2024-01-01", "2024-12-31"))
ok(S, "holdout settings: dates the report states", (hcfg["start"], hcfg["end"]) == ("2025-12-01", "2026-10-30"))
ok(S, "2024 config: thresholds 3, 2.5, 2 and slippage 0, 0.5, 1, 2 bps", cfg["entry_thresholds"] == [3.0, 2.5, 2.0] and cfg["extra_slippage_bps_per_transaction"] == [0.0, 0.5, 1.0, 2.0])
expected = {"name", "run_name", "output_root", "backend", "input_directory", "data_start", "start", "end", "evaluation_label", "forecast_models", "entry_thresholds"}
differ = sorted(k for k in set(cfg) & set(hcfg) if cfg[k] != hcfg[k] and k not in expected)
ok(S, "holdout settings equal the 2024 config on every shared model and trading field", not differ, ", ".join(differ))
manifest = json.loads((HERE / "sources.json").read_text())["sources"]
changed = [p for p, digest in manifest.items() if (ROOT / p).is_file() and not p.startswith("output/")
           and hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != digest]
tracked = [p for p in manifest if (ROOT / p).is_file() and not p.startswith("output/")]
ok(S, "code, config and docs fingerprinted in sources.json are unchanged since the report", not changed, ", ".join(changed) if changed else f"{len(tracked)} files")

# ---- 3. latex
L = "latex"
labels, refs = set(re.findall(r"\\label\{([^}]+)\}", TEX)), set(re.findall(r"\\ref\{([^}]+)\}", TEX))
cites = {k.strip() for group in re.findall(r"\\cite\{([^}]+)\}", TEX) for k in group.split(",")}
bib = set(re.findall(r"\\bibitem\{([^}]+)\}", TEX))
ok(L, "every \\ref points at a \\label", refs <= labels, ", ".join(sorted(refs - labels)))
ok(L, "every \\cite has a \\bibitem", cites <= bib, ", ".join(sorted(cites - bib)))
ok(L, "every reference in the list is cited in the text", bib <= cites, "never cited: " + ", ".join(sorted(bib - cites)) if bib - cites else "")
figures = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", TEX)
ok(L, "every included figure file exists", all((HERE / f).is_file() for f in figures), f"{len(figures)} figures")
pdf, tex = HERE / "HEX_project_report.pdf", HERE / "HEX_project_report.tex"
ok(L, "the compiled pdf exists", pdf.is_file())

# ---- 4. the saved holdout tables. the run is local to the machine that made it, so this part is skipped elsewhere
H = "saved holdout tables"
run = Path(args.holdout_run) if Path(args.holdout_run).is_absolute() else ROOT / args.holdout_run
skipped = None if (run / "pnl_summary.csv").is_file() else f"{args.holdout_run} is not on this machine"
if not skipped:
    def table(name):
        return pd.read_csv(run / (name + ".csv"), float_precision="round_trip")

    q = table("forecast_quality")
    q = q.loc[q.target.eq("residual_y5")].set_index("model")
    bps = "RMSE_return_bps" if "RMSE_return_bps" in q else "RMSE_residual_bps"
    for model, spec in {"sol_seven": {"rows": "477,382", "IC_days": "333", "median_daily_IC": "0.0614", "positive_IC_days_pct": "86.79",
                                      "RMSE_scaled": "2.1554", "MAE_scaled": "1.4893", bps: "11.556"},
                        "own_history": {"median_daily_IC": "0.0294", "RMSE_scaled": "2.1566", "MAE_scaled": "1.4907", bps: "11.565"},
                        "zero": {"RMSE_scaled": "2.1566", "MAE_scaled": "1.4910", bps: "11.564"}}.items():
        for column, printed in spec.items():
            same(H, f"forecast_quality, {model}: {column}", printed, q.loc[model, column])
    p = table("paired_forecasts")
    p = p.loc[p.target.eq("residual_y5")].set_index(["candidate", "baseline", "metric"])
    for key, figures in {("sol_seven", "own_history", "IC_gain"): ("0.03130", "0.02448", "0.04180"),
                         ("sol_seven", "own_history", "MSE_reduction"): ("0.004824", "0.002472", "0.006705")}.items():
        for column, printed in zip(["estimate", "low95", "high95"], figures):
            same(H, f"paired_forecasts, {key[2]} vs {key[1]}: {column}", printed, p.loc[key, column])
    pnl = table("pnl_summary").set_index("arm")
    for column, printed in {"tickets": "468", "gross_usd": "6,726.71", "spread_usd": "2,316.95", "fees_usd": "20,585.18", "net_usd": "-16,175.41",
                            "annualized_daily_Sharpe": "-2.87", "max_daily_marked_drawdown_usd": "16,628.98",
                            "max_daily_marked_drawdown_pct": "16.63", "calendar_days": "334"}.items():
        same(H, f"pnl_summary, model: {column}", printed, pnl.loc["relative_seven", column])
    same(H, "pnl_summary, baseline: net_usd", "-29,452.54", pnl.loc["relative_own_history", "net_usd"])
    pp = table("paired_pnl").set_index(["candidate", "baseline"])
    for key, figures in {("relative_seven", "cash"): ("-48.43", "-81.61", "-11.26"), ("relative_seven", "relative_own_history"): ("39.75", "-3.35", "92.01")}.items():
        for column, printed in zip(["mean_daily_usd", "low95_usd", "high95_usd"], figures):
            same(H, f"paired_pnl, model vs {key[1]}: {column}", printed, pp.loc[key, column])
    con = table("concentration").set_index("arm").loc["relative_seven"]
    same(H, "concentration: five best trades", "6,241.10", con.top5_net_usd)
    same(H, "concentration: net without them", "-22,416.51", con.net_without_top5)
    cs = table("cost_stress")
    cs = cs.loc[cs.arm.eq("relative_seven")].set_index("extra_slippage_bps_per_transaction").net_usd
    for extra, printed in [(0.5, "-18,233.93"), (1.0, "-20,292.44"), (2.0, "-24,409.48")]:
        same(H, f"cost_stress: net with {extra:g} bps extra slippage", printed, cs.loc[extra])

failed = [r for r in results if not r["pass"]]
for section in dict.fromkeys(r["section"] for r in results):
    part = [r for r in results if r["section"] == section]
    print(f"{section}: {sum(r['pass'] for r in part)} of {len(part)} pass")
if skipped:
    print("saved holdout tables: skipped,", skipped)
for r in failed:
    print("FAIL", r["section"], "|", r["check"], "|", r["detail"])
(HERE / "report_audit.json").write_text(json.dumps({
    "report": "reports/final/HEX_project_report.tex", "report_sha256": hashlib.sha256(tex.read_bytes()).hexdigest(),
    "scope": "arithmetic between printed figures, agreement with machine-written records in the repo, latex references, "
             "and the saved holdout tables where that run exists; no market data",
    "saved_holdout_tables": skipped or "checked against " + args.holdout_run,
    "checks": len(results), "passed": len(results) - len(failed), "failed": [r["check"] for r in failed], "results": results}, indent=1), encoding="utf-8", newline="\n")
print(f"{len(results) - len(failed)} of {len(results)} checks pass; wrote reports/final/report_audit.json")
sys.exit(1 if failed else 0)
