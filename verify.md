# Verify Snowflake Jr.

Follow these steps after a change. Pass means every expected result below matches. An unconfirmed check is a fail.

Deterministic code and SQL do the math. Do not recompute figures by hand or with a model.

## 1. Environment and tests

Python 3.11 or later. From the repo root:

```
python3 -m pip install -r requirements.txt
python3 scripts/check_figures.py
python3 scripts/check_recorded_answers.py
python3 scripts/privacy_scan.py
python3 engine/verify_local.py
```

Expected:

- `check_figures.py`: 32 `PASS` lines, then `ALL PASS: 0 check(s) failed`
- `check_recorded_answers.py`: answers 1–4 pass, `ALL PASS: 94 figures, 0 problem(s)`
- `privacy_scan.py`: `scanned 124 text files`, `0 hit(s)`
- `verify_local.py`: exit 0. FY2027 actual rev `48329344.52`. BASE FY2028 prodRev `60691716.15`

## 2. DuckDB seed and SQL figures

The app builds DuckDB in memory on first load (`engine/session.py` → `engine/mockdb.py` + `engine/sysdb.py`). There is no separate seed command.

```
python3 - <<'PY'
from engine.mockdb import build, tr
from engine.sysdb import add_system, checks_sql
con = add_system(build())
print("gl_detail", con.execute("SELECT COUNT(*) FROM acct.gl_detail").fetchone()[0])
print("accounts", con.execute("SELECT COUNT(*) FROM adm.accounts").fetchone()[0])
print("gl_actuals", con.execute("SELECT COUNT(*) FROM core.fct_gl_actuals").fetchone()[0])
rows = con.execute(tr(checks_sql())).fetchall()
print("checks", len(rows), "fail", sum(1 for r in rows if r[-1] != "PASS"))
print("fy2027_rev_k", con.execute("""
SELECT ROUND(SUM(g.amount_usd)/1000.0, 1)
FROM core.fct_gl_actuals g
JOIN core.dim_account a ON g.account_id = a.account_id
WHERE a.pnl_line IN ('Product revenue','Professional services revenue')
  AND g.period >= DATE '2026-02-01' AND g.period <= DATE '2027-01-01'
""").fetchone()[0])
PY
```

Expected: `gl_detail 20388`, `accounts 43`, `gl_actuals 2261`, `checks 39 fail 0`, `fy2027_rev_k 48329.3`.

Page figures come from SQL or code:

- Pages call `theme.run_query()` or loaders in `fpa_data.py`.
- `engine/session.py` answers forecast, scenario, P&L, GL, KPI, and headcount queries in pandas / `engine/fpa_model.py`, and sends the rest to DuckDB.
- `scripts/check_figures.py` and the DuckDB query above both produce FY2027 actual total revenue `$48,329.3K`. The dashboard tile shows the same amount rounded to `$48,329K`.

## 3. Local app and pages

```
python3 -m streamlit run app.py --server.port 8601 --server.headless true
```

Open `http://127.0.0.1:8601`. Confirm the About page loads with no Streamlit exception box.

Open **Menu: jump to any page**. Confirm About this demo, Executive dashboard, Income statement, Cash & balance sheet, Scenarios, ML forecast & anomalies, Close and controls, and Recorded agent answers. This menu has no Board pack page.

Then run the page smoke test (needs Playwright and Chrome at `/usr/bin/google-chrome`):

```
python3 -m pip install playwright
python3 scripts/smoke_test.py http://127.0.0.1:8601 --width 1440
```

Expected: `33 of 33 pages passed`.

## 4. Phone width and desktop

Desktop (`1440` CSS px): About, Executive dashboard, Income statement. On Income statement turn on **Show account detail**. Account rows appear, including Compute consumption revenue and Hosting - compute.

Phone (`390` CSS px):

```
python3 scripts/smoke_test.py http://127.0.0.1:8601 --width 390
```

Expected: `33 of 33 pages passed`.

Also open Income statement at 390px with a phone user agent (iPhone). The compact view shows FY2027 and Budget columns. Turn on **Show account detail** and confirm Compute consumption revenue and Total revenue `$48,329K`.

## 5. Known-good numbers from the running app

Defaults: Version Actual, FY2027, GAAP, all departments.

| Where | Figure |
|---|---|
| Executive dashboard | Revenue FY2027 `$48,329K` |
| Executive dashboard | Product revenue growth `35.4%`, NRR `123%` |
| Executive dashboard | GAAP operating margin `(15.7%)`, non-GAAP `15.7%` |
| Executive dashboard | FCF (FY2028 forecast) `$15,554K`, ending headcount `100` |
| Income statement, Columns = Year only | Total revenue `$48,329K`, operating income `(7,585K)` |
| Income statement, account detail on | Compute consumption revenue `$38,208K` |
| Income statement, Version = Budget FY2027 | Total revenue `$49,573K` |
| Recorded agent answers, Question 1 | actual revenue `$48,329.3K`, non-GAAP operating income `$7,594.6K` |
| Cash & balance sheet | Deferred revenue `$5,203K`, RPO `$37,699K` |
| Scenarios, default levers | FY2028 product revenue `$60,692K` |

CSV export on Income statement (Year column only) has Total revenue `48329344.519999996` for Actual.

## 6. Edge cases

1. Income statement: set Version to **Budget FY2027**. Total revenue changes from `$48,329K` to `$49,573K`.
2. Scenarios: set Customer optimization to `0.15`, click **Run scenario**. FY2028 product revenue changes from `$60,692K` to `$53,250K` (`($7,442K) vs base`).
3. Income statement: turn **Show account detail** on, then off. Account rows appear, then hide.
4. Dashboard: set Basis to **Non-GAAP**. The header changes to Non-GAAP. Revenue FY2027 stays `$48,329K`.

## 7. Live healthz (read only)

```
curl -sS https://jr-fpa-demo.streamlit.app/healthz
```

Expected: HTTP 200 and body `{"status":"ok"}`. Do not wake, log in, or change the live app.
