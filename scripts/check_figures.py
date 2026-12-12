#!/usr/bin/env python3
"""Key-figure check: asserts that the data snapshot in this folder reproduces the figures verified in the live Snowflake app
(and quoted in the recorded agent answers). Exit code 1 on any mismatch. Usage: python3 scripts/check_figures.py"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import engine  # noqa: E402,F401  (adds engine/ to sys.path)
import pandas as pd  # noqa: E402
from engine import mock_ctx as M  # noqa: E402

REV = ["Product revenue", "Professional services revenue"]
COR = ["Cost of product revenue", "Cost of professional services"]
OPX = ["Sales and marketing", "Research and development", "General and administrative"]
pnl = M.q_pnl()
pnl["PERIOD"] = pd.to_datetime(pnl["PERIOD"])
pnl["FY"] = pnl.PERIOD.dt.year + (pnl.PERIOD.dt.month >= 2).astype(int)
pnl["FQ"] = ((pnl.PERIOD.dt.month - 2) % 12) // 3 + 1
fails = []


def k(version, basis="GAAP", fy=2027, fq=None, lines=None):
    d = pnl[(pnl.VERSION == version) & (pnl.BASIS == basis) & (pnl.FY == fy)]
    if fq: d = d[d.FQ == fq]
    return d.groupby("PNL_LINE").AMOUNT_USD.sum() if lines is None else d[d.PNL_LINE.isin(lines)].AMOUNT_USD.sum()


def oi(version, basis="GAAP", fy=2027, fq=None):
    s = k(version, basis, fy, fq)
    return s[REV].sum() - s[COR].sum() - s[OPX].sum()


def check(label, got_usd, want_k, tol=0.05):
    got = got_usd / 1000.0
    ok = abs(got - want_k) <= tol
    print("%s %-62s got %12s  want %12s" % ("PASS" if ok else "FAIL", label, "{:,.1f}".format(got), "{:,.1f}".format(want_k)))
    if not ok: fails.append(label)


# 1. FY2027 actuals vs the Low / Base / High budget cases (recorded answer 1; Q12 revenue)
check("FY2027 actual total revenue ($K)  [Q12]", k("ACTUAL", lines=REV), 48329.3)
for v, want in (("BUDGET_FY2027_LOW", 45186.1), ("BUDGET_FY2027", 49572.8), ("BUDGET_FY2027_HIGH", 53959.4)):
    check("FY2027 %s total revenue" % v, k(v, lines=REV), want)
check("FY2027 actual non-GAAP operating income", oi("ACTUAL", "NON_GAAP"), 7594.6)
check("FY2027 actual GAAP operating income", oi("ACTUAL", "GAAP"), -7584.6)
check("FY2027 Base budget non-GAAP operating income", oi("BUDGET_FY2027", "NON_GAAP"), 9029.6)
check("FY2027 Low budget GAAP operating income", oi("BUDGET_FY2027_LOW", "GAAP"), -7439.0)
check("FY2027 High budget GAAP operating income", oi("BUDGET_FY2027_HIGH", "GAAP"), -3215.3)
check("FY2027 non-GAAP less GAAP gap", oi("ACTUAL", "NON_GAAP") - oi("ACTUAL", "GAAP"), 15179.2)
# 2. Q3 FY2027 bridge and variance to budget (recorded answers 2 and 4)
check("Q3 FY2027 actual GAAP operating income", oi("ACTUAL", "GAAP", fq=3), -1882.1)
check("Q3 FY2027 actual non-GAAP operating income", oi("ACTUAL", "NON_GAAP", fq=3), 2051.8)
check("Q3 FY2027 budget non-GAAP operating income", oi("BUDGET_FY2027", "NON_GAAP", fq=3), 2425.4)
check("Q3 FY2027 budget GAAP operating income", oi("BUDGET_FY2027", "GAAP", fq=3), -1292.3)
adj = M.q_adj(); adj["PERIOD"] = pd.to_datetime(adj.PERIOD)
a3 = adj[(adj.VERSION == "ACTUAL") & (adj.PERIOD >= "2026-08-01") & (adj.PERIOD <= "2026-10-01")].groupby("ADJ_TYPE").AMOUNT_USD.sum()
check("Q3 FY2027 SBC-related add-back", a3["SBC_RELATED"], 3622.9)
check("Q3 FY2027 amortization add-back", a3["AMORT_INTANGIBLES"], 290.2)
check("Q3 FY2027 acquisition-related add-back", a3["ACQ_RELATED"], 20.8)
# 3. Forecast change between the Q2 and Q3 close (recorded answer 5)
for v, want in (("FCST_Q2_FY2027", 46866.7), ("FCST_Q3_FY2027", 46584.5)):
    check("FY2027 product revenue in %s" % v, k(v, lines=["Product revenue"]), want)
# 4. FY2028 base forecast and the Board pack likely range (Board range 57,211 to 64,211)
fc = M.forecast_rows(); fc["PERIOD"] = pd.to_datetime(fc.PERIOD)
f28 = fc[(fc.PERIOD >= "2027-02-01") & (fc.PERIOD <= "2028-01-01")]
check("FY2028 base forecast product revenue", f28.PRODUCT_REV.sum(), 60691.7)
check("FY2028 base forecast total revenue", f28.PRODUCT_REV.sum() + f28.SERVICES_REV.sum(), 63119.4)
ml = M.q_ml(); ml["PERIOD"] = pd.to_datetime(ml.PERIOD)
m28 = ml[(ml.PERIOD >= "2027-02-01") & (ml.PERIOD <= "2028-01-01")]
scale = f28.PRODUCT_REV.sum() / m28.ML_FORECAST.sum()
check("Board range low (FY2028 product revenue, 90%)", m28.ML_LOWER_90.sum() * scale, 57211.0, tol=0.5)
check("Board range high (FY2028 product revenue, 90%)", m28.ML_UPPER_90.sum() * scale, 64211.0, tol=0.5)
# 5. Annual KPIs shown on the Board pack
kp = M.q_kpi(); r = kp[kp.FISCAL_YEAR == 2027].iloc[0]
check("FY2027 RPO ($K)", r.RPO_USD, 37699.5)
check("FY2027 deferred revenue ($K)", r.DEFERRED_REVENUE_USD, 5202.9)
# 6. The recorded answers quote the same numbers
# Only answers that came out correct are published: the allowlist in build_recorded_answers.py (Q5 failed the bp_40 accuracy test, Q6 gave no range).
ans = {a["n"]: a["answer"] for a in json.load(open(os.path.join(ROOT, "recorded_answers.json"), encoding="utf-8"))}
ok = sorted(ans) == [1, 2, 3, 4]
print("%s recorded answers are exactly questions 1-4 (got %s)" % ("PASS" if ok else "FAIL", sorted(ans)))
if not ok: fails.append("recorded answer set")
for n, needle in ((1, "$48,329.3K"), (1, "$45,186.1K"), (1, "$7,594.6K"), (2, "$2,051.8K"), (4, "$3,622.9K"), (4, "$290.2K")):
    ok = needle in ans[n]
    print("%s recorded answer %d contains %s" % ("PASS" if ok else "FAIL", n, needle))
    if not ok: fails.append("answer %d %s" % (n, needle))
print("\n%s: %d check(s) failed" % ("FAIL" if fails else "ALL PASS", len(fails)))
sys.exit(1 if fails else 0)
