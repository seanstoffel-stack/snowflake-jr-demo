# Snowflake Jr. Finance & Accounting Suite

Planning, close, reconciliations, AP/AR, and reporting for a fictional company. This repository is the offline Streamlit copy of that app: it runs on synthetic CSV files, with no Snowflake connection and no secrets.

**Live demo:** <https://jr-fpa-demo.streamlit.app/>

Built by Sean Stoffel as a personal project. All data is synthetic.

> Snowflake Jr. is a fictional demo company modeled on the business model Snowflake describes in its public filings. Customers, contracts, order forms and employees are invented. It is not affiliated with or endorsed by Snowflake Inc.

The Snowflake source (setup SQL, semantic view, Cortex Agent, and the Streamlit-in-Snowflake app) lives in [snowflake-fpa-forecast](https://github.com/seanstoffel-stack/snowflake-fpa-forecast). This repo is the public, read-only copy of the same pages. Entry file: `app.py`.

## Who it is for

The app is a walkthrough of a finance and accounting system for Snowflake Jr. (Demo), a fictional cloud data company of about 100 people that sells on consumption-based pricing. It is meant for people who want to see how planning, close, and reporting can sit on one governed model: FP&A, accounting, and anyone reviewing the demo.

Fiscal years end on January 31. History in the seed data runs from February 2023 through January 2027 (FY2024–FY2027). The driver forecast covers February 2027 through January 2030 (FY2028–FY2030). Amounts in the UI are shown in thousands of US dollars ($K). Negatives appear in parentheses.

## The company in the data

Snowflake Jr. (Demo) sells a cloud data platform:

- Most customers sign capacity contracts and prepay. Product revenue is recognized as they consume compute credits, storage, and data transfer. Usage above the prepaid balance is billed in arrears.
- On-demand customers are billed monthly in arrears.
- Professional services are a small separate revenue line.
- Cost of product revenue is mostly hyperscaler hosting, GPU inference for AI services, and support/SRE people.
- Operating expenses are sales and marketing, R&D, and G&A.
- GAAP and non-GAAP are both shown. Non-GAAP excludes stock-based compensation-related charges, amortization of acquired intangibles, acquisition-related expenses, restructuring, and office-exit impairment.

The seed files contain 100 employees (Sales 22, Marketing 8, R&D 38, Support/SRE 10, Professional services 6, G&A 16), 386 customers ever, and 319 customers with consumption in January 2027 (274 capacity, 45 on-demand). The largest table is `data/consumption_monthly.csv` (10,277 customer-month rows). The `data/` folder is about 7.9 MB.

## Using the app

The default page is **About this demo**. Use the sidebar or **Menu: jump to any page** to move around.

Most pages share one filter bar: version, fiscal year, time grain (month, quarter, or year), department, and GAAP / non-GAAP / side by side. Filter values stay in session state as you change pages. A few pages add region, entity, cost center, window, and comparison. About, Recorded agent answers, and the Admin pages do not show the filter bar.

Statement tables open with ▸ / ▾. On several reporting pages, clicking an account opens the GL lines behind it.

The sidebar also has **Acting as (demo user)**. That picker is for the write-path screens. In this offline copy, writes are refused.

## Pages

Menu titles are listed below. Where the page heading differs, the heading is in parentheses.

### About

| Page | What it shows |
|---|---|
| About this demo | What the demo is, how this offline copy differs from the Snowflake app, and suggested starting pages. |

### Reporting

| Page | What it shows |
|---|---|
| Executive dashboard | KPI tiles for revenue, product revenue growth, NRR, GAAP and non-GAAP operating margin, free cash flow, ending headcount, and revenue per employee. Also monthly revenue for actual, budget, and working forecast; a FY2027 budget-to-actual operating income waterfall; opex by department; and headcount by department. For FY2027 and earlier, the free-cash-flow tile is the FY2028 forecast. |
| Income statement | Revenue through net income for the selected version, with expandable account lines, optional months / quarters / year columns, GAAP vs non-GAAP side by side, drill to GL lines on GL-grain versions, and CSV export. Department detail is available for Actual and the FY2027 budget and forecast-snapshot versions. |
| Statements explorer & drill (Financial statements explorer) | Income statement, opex by department, or cost of revenue, rolled up by statement line, account, and department. Compares to budget, the Q3 forecast snapshot, or prior year. Favorable / unfavorable direction comes from account attributes. Drill opens GL transactions that tie to the selected cell. |
| GAAP vs non-GAAP | GAAP, adjustments, and non-GAAP for a quarter or the full year, with product gross margin and operating margin on both bases, and a quarterly operating-margin chart. |
| Non-GAAP bridge (GAAP to non-GAAP bridge) | Waterfall from GAAP to non-GAAP for operating income, product gross profit, or net income. Adjustment types can be toggled. Lines open to accounts, then GL detail. |
| Cash & balance sheet | Balance sheet built from subledgers (cash, investments, AR, prepaids, fixed assets, leases, AP, deferred revenue, and related lines) for FY2026 and FY2027, with each line opening to its records. Cash flow is the working forecast (or the current scenario): operating and investing lines, free cash flow, adjusted free cash flow, collections, and ending cash, deferred revenue, RPO, and cRPO. |
| Revenue | Customers by size, industry, edition, cloud, region, billing model, and fictional Global 2000 flag, with drill to a customer. Industry and display names are assigned in the app from the customer id. Revenue drivers (credits, storage, price per credit, or the forecast split of compute / storage / transfer / AI). Retention: NRR, GRR, and related customer counts. |

### Finance

| Page | What it shows |
|---|---|
| Budget cases & forecasts | FY2027 Actual vs Low / Base / High budget, or Base budget vs the Q2 close forecast, Q3 close forecast, and Actual. Expandable P&Ls and a change waterfall. |
| Line-item planning | Plan by P&L line, account, and department for a budget or forecast version. Opening a department shows the splits (positions, vendors, cloud, programs, customer cohorts). The editor can add or copy splits in the session, but Save is refused in this offline copy. |
| Scenarios (Scenario planning) | Six levers: customer optimization, price per credit, Business Critical mix, hosting cost, AI adoption multiplier, and top-customer downsell. Recalculates the driver forecast and compares it with the base working forecast. |
| Headcount (Workforce planning) | Workforce plan, roster, open requisitions, hires vs plan, planned attrition, a hiring-delay / freeze what-if that stays in the session, and a payroll-to-GL tie-out for accounts 6000, 5100, and 5200. |
| Headcount detail | Headcount by department, level, and location, with employee lists, fully loaded cost, span of control, hires vs plan, open reqs, leavers, and attrition. |
| Opex (Operating expense sheet) | Operating expense by account tree or by department, vs the selected GL-grain version. Forecast versions fall back to Actual. Drill to GL lines. |
| Cloud spend | Hosting and related cloud cost by vendor and category (consolidated by default), unit-cost trend, share of product revenue, usage lines, and commitment burn-down. |
| Fixed assets | Asset register by class, depreciation, net book value, capex placed in service, and a reconciliation of register depreciation to GL account 6900. |
| Assumptions | Planning assumptions grouped by area (revenue, AI, cloud, people, SBC, opex, one-time items, capex, cash / tax / FX), with value, owner, source, and dates. |
| ML forecast & anomalies | FY2028 product revenue: driver plan vs a stored ML band. Daily hosting spend with anomaly flags. See [Architecture](#architecture-and-data-flow) for how those series are produced offline. |

### Accounting

The first four Accounting pages are the operations modules. Their files live in `ops_pages/`.

| Page | What it shows |
|---|---|
| Close & controls | January 2027 close as of business day 4: progress, late tasks, days to close, checklist grouped by phase, automated control results, and a seeded agent activity log. |
| Reconciliations & journal review | Bank-to-GL match, exception queue, intercompany matching, January vs December flux, and journal entries flagged by rules. Offline AI notes on this page are placeholder text. |
| Payables & procure-to-pay | Three-way match, match exceptions, duplicate invoices, invoice-to-ERP tie-out, process-mining wait times, and proposed GRNI accruals. Offline, extracted invoice fields are copied from the ERP records, and accrual memos are placeholders. |
| Collections & revenue | AR aging, a collections priority worklist, dunning drafts (never sent), and capacity drawdown / expected unused capacity. Offline dunning text is a placeholder. |
| Journal entries | JE register and lines, pending manual entries, and accrual reversals. Approve / Reject call the write path and are refused offline. |
| Revenue recognition | Deferred revenue rollforward and RPO / cRPO rollforward, with a tie of product revenue to the GL. |
| Leases & prepaids | ASC 842 operating leases: liability, right-of-use asset, maturity, and the lease register. Prepaid amortization for the selected window. |
| Tax | Income tax provision and effective rate from the GL, and indirect tax collected, remitted, and filed by jurisdiction. |
| Treasury | Cash by bank and entity, short-term investments, FX rates, and the 13-week cash forecast. |
| Consolidation | Legal-entity structure and a consolidating income statement by entity. Foreign subsidiaries are cost centers; intercompany eliminations are shown as zero on this page, with breaks listed under Reconciliations. |

### Admin

| Page | What it shows |
|---|---|
| Master data | Chart of accounts as a tree, account attributes that drive variance direction and the non-GAAP tags, departments, cost centers, and legal entities. Attribute Save is refused offline. |
| Versions (Version management) | Version list, lock / unlock / copy controls, and the version audit log. Writes are refused offline. |
| Roles, users & SOX | App roles and users, segregation-of-duties rules and conflicts, access review, ITGCs by domain, security policy definitions, and the audit log. |
| Comments & mentions | Comments keyed to version, period, account, department, and line item, plus a mentions inbox. Resolving a comment is refused offline. |

### Assistant

| Page | What it shows |
|---|---|
| Recorded agent answers | Four questions asked of the Snowflake Cortex Agent on the live trial (December 12, 2026), with the recorded answer text and the SQL for each answer. Answer 4's SQL includes a gap column, non-GAAP operating income minus GAAP operating income, so the quoted gap is copied from SQL. This copy cannot call the agent or take a new question. `scripts/check_recorded_answers.py` recalculates the figures from the local data and fails any figure that is not in that answer's SQL result. |

## Architecture and data flow

```
data/*.csv  (synthetic seed)
        |
        v
engine/session.py   OfflineSession  (stand-in for a Snowpark session)
        |-- engine/mock_ctx.py     pandas + engine/fpa_model.py
        |                          forecast, scenarios, P&L, GL, KPIs, ML band, headcount
        |-- engine/mockdb.py       DuckDB over ops CSVs + engine/sql/03, 22, 23
        +-- engine/sysdb.py        DuckDB over data/system CSVs + views
        |
        v
fpa_data.py / theme.run_query()     same SQL strings the Snowflake app uses
        |
        v
app.py, sys_pages/, ops_pages/, recorded_answers.py, about.py
```

Pages call the query helper in `theme.py` or the loaders in `fpa_data.py`. Those send Snowflake SQL (`FPA_LAB.…`) to `OfflineSession`. The session never opens a network connection.

1. **Python model path.** Forecast, scenario, P&L, GL, consumption rollup, ML band, anomalies, and headcount queries are answered in pandas. The FY2028–FY2030 plan and scenarios run `engine/fpa_model.py`, the same driver model used in the Snowflake procedures.
2. **DuckDB path.** Other queries run against in-memory tables loaded from the CSVs. View SQL in `engine/sql/` and `data/system/_views.sql` is translated from Snowflake dialect to DuckDB.
3. **Writes.** `CALL FPA_LAB.ADM.SP_APP_WRITE` returns a read-only error. `sys_write.py` is the write implementation used by the Snowflake app; this copy does not persist edits.
4. **Agent.** `SELECT SNOWFLAKE.CORTEX.DATA_AGENT_RUN(...)` raises. The Assistant page reads `recorded_answers.json` instead.

Financial totals, variances, forecasts, matches, aging, rollforwards, and control tests are computed in Python or SQL. This offline app does not call an LLM. Recorded agent answers are stored text from the live trial; the check script recomputes those figures from the CSVs. On the Snowflake side, the ops SQL comments state that Cortex classifies, extracts, and writes words, and that amounts come from SQL. In this copy those Cortex outputs are replaced as follows:

| Snowflake feature | Offline stand-in |
|---|---|
| Tables loaded in Snowflake | Same synthetic CSVs in `data/` |
| Snowpark driver forecast and scenarios | `engine/fpa_model.py` |
| SQL views and control tests | DuckDB, using `engine/sql/` |
| Snowflake ML FORECAST 90% band | Band pinned so the scaled FY2028 product-revenue range matches the live run (`engine/mock_ctx.py`) |
| Hosting anomaly detection | Rolling 14-day median by cloud; a day is flagged when spend exceeds 1.6× that median |
| Cortex `AI_CLASSIFY` / `AI_COMPLETE` / `AI_EXTRACT` | Fixed labels for known recon references, placeholder notes, or ERP fields copied into the extract tie-out |
| Cortex Agent | Recorded answers |
| Masking, row-access policies, Snowflake roles | Not enforced. The roster shows synthetic compensation. Policy definitions are listed on the security page. |
| Plan edits, JE approval, comments, version lock | Read-only |

Annual KPI rows used on the dashboard and cash page (`NRR`, customers over $1M, Global 2000 counts, and the January 2027 RPO / deferred revenue tiles) are pinned in `engine/mock_ctx.py` to the live Snowflake annual KPI values. The Revenue retention tab recalculates NRR from customer consumption.

## Data model

All files are synthetic. Row counts below are data rows, excluding the header.

### Planning and actuals (`data/`)

| File | Rows | Contents |
|---|---|---|
| `data/customers.csv` | 386 | Customer id, size tier, edition, cloud, region, fictional Global 2000 flag, billing model, first month, churn month |
| `data/consumption_monthly.csv` | 10,277 | Customer-month credits, storage, and product revenue split (compute, AI, storage, transfer) |
| `data/capacity_contracts.csv` | 458 | Capacity contracts: term, commit, edition, discount, billing, rollover |
| `data/capacity_balances.csv` | 274 | Prepaid balance and remaining commit by capacity customer |
| `data/price_list.csv` | 9 | List price per credit by edition and region |
| `data/gl_actuals.csv` | 2,212 | Monthly GL actuals by account and department, February 2023–December 2026 |
| `data/incoming/gl_actuals_2027_01.csv` | 49 | January 2027 GL actuals, unioned with `data/gl_actuals.csv` at load |
| `data/budget_fy2027.csv` | 588 | FY2027 Base budget by account and department |
| `data/plan_versions_fy2027.csv` | 2,354 | Low / High budget and Q2 / Q3 forecast snapshots |
| `data/drivers.csv` | 70 | Named driver values for the forecast model |
| `data/opening_balances.csv` | 2 | Opening cash and AR |
| `data/employees.csv` | 100 | Employee id, title, department, region, hire date, pay rates |
| `data/daily_hosting_spend.csv` | 4,383 | Daily hosting spend by cloud |
| `data/headcount/hc_roster.csv` | 100 | Named roster with level, location, pay, and SBC grant |
| `data/headcount/hc_open_reqs.csv` | 25 | Open requisitions |
| `data/headcount/hc_hiring_plan.csv` | 39 | Planned hires by month and department |
| `data/headcount/hc_attrition_assumptions.csv` | 6 | Annual attrition rate by department |

### Operations (`data/ops/`)

| File | Rows | Contents |
|---|---|---|
| `data/ops/vendors.csv` | 18 | Vendors |
| `data/ops/purchase_orders.csv` | 60 | Purchase orders |
| `data/ops/goods_receipts.csv` | 55 | Goods receipts |
| `data/ops/ap_invoices.csv` | 61 | AP invoices |
| `data/ops/ap_invoice_documents.csv` | 7 | Invoice document text |
| `data/ops/ar_invoices.csv` | 120 | AR invoices |
| `data/ops/ar_payments.csv` | 87 | AR payments |
| `data/ops/bank_statement_lines.csv` | 47 | Bank statement lines |
| `data/ops/gl_cash_lines.csv` | 46 | GL cash lines used in the bank match |
| `data/ops/gl_journal_entries.csv` | 74 | Journal entries used by ops review |
| `data/ops/intercompany.csv` | 12 | Intercompany pairs |
| `data/ops/p2p_event_log.csv` | 432 | Procure-to-pay events |
| `data/ops/close_tasks.csv` | 25 | January 2027 close tasks |
| `data/ops/close_history.csv` | 11 | Days to close for prior periods |
| `data/ops/change_log.csv` | 10 | Seeded change-log rows |

### Finance system (`data/system/`)

`data/system/_schema.json` is the column list and types. `data/system/_views.sql` is the portable view SQL loaded with these tables.

| File | Rows | Contents |
|---|---|---|
| `data/system/entities.csv` | 6 | Legal entities (US parent and five subsidiaries) |
| `data/system/departments.csv` | 7 | Departments |
| `data/system/cost_centers.csv` | 19 | Cost centers |
| `data/system/accounts.csv` | 43 | Chart of accounts, including favorable-when and non-GAAP tags |
| `data/system/gl_detail.csv` | 20,388 | GL transaction lines |
| `data/system/je_header.csv` | 1,685 | Journal entry headers |
| `data/system/je_lines_pending.csv` | 12 | Lines for entries pending approval |
| `data/system/plan_line_items.csv` | 11,702 | Plan splits under account × department |
| `data/system/assumptions.csv` | 82 | Planning assumptions |
| `data/system/versions.csv` | 8 | Actual, budgets, forecast snapshots, open WIP forecast, locked model forecast |
| `data/system/cloud_spend.csv` | 2,448 | Cloud spend by vendor, category, account, department |
| `data/system/cloud_commitments.csv` | 3 | Cloud commitments |
| `data/system/fixed_assets.csv` | 160 | Asset register |
| `data/system/fa_depreciation_schedule.csv` | 3,951 | Monthly depreciation and net book value |
| `data/system/employee_attributes.csv` | 100 | Manager, cost center, entity, quota |
| `data/system/employee_leavers.csv` | 22 | Leavers |
| `data/system/deferred_revenue_rollforward.csv` | 48 | Monthly deferred revenue rollforward |
| `data/system/rpo_rollforward.csv` | 48 | Monthly RPO and cRPO rollforward |
| `data/system/leases.csv` | 5 | Office leases |
| `data/system/lease_schedule.csv` | 300 | Monthly lease liability and ROU balances |
| `data/system/prepaids.csv` | 16 | Prepaid expenses |
| `data/system/indirect_tax.csv` | 576 | Indirect tax by period and jurisdiction |
| `data/system/bank_accounts.csv` | 8 | Bank accounts |
| `data/system/bank_balances.csv` | 192 | Bank balances |
| `data/system/fx_rates.csv` | 240 | FX rates |
| `data/system/investments.csv` | 5 | Short-term investments |
| `data/system/cash_forecast_13w.csv` | 78 | 13-week cash forecast lines |
| `data/system/app_users.csv` | 16 | Demo users |
| `data/system/app_roles.csv` | 10 | App roles and permissions |
| `data/system/user_roles.csv` | 18 | User-to-role grants |
| `data/system/sod_rules.csv` | 4 | Segregation-of-duties rules |
| `data/system/access_reviews.csv` | 36 | Access review decisions |
| `data/system/itgc_controls.csv` | 12 | ITGC controls |
| `data/system/security_policies.csv` | 5 | Masking and row-access policy definitions |
| `data/system/comments.csv` | 8 | Cell comments and mentions |
| `data/system/audit_log.csv` | 6 | Seeded audit events |

`recorded_answers.json` holds the four recorded agent questions, answers, SQL, and the SQL result rows recomputed from the seed data.

## Run it locally

Prerequisites: Python 3.11 or later, and pip. No Snowflake account, environment variables, or secrets file is required. `.gitignore` excludes local secrets files. The app does not read environment variables or a secrets file.

`requirements.txt` asks for NumPy 2 or later. Streamlit 1.50 pulls in PyArrow, and current PyArrow builds need NumPy 2 to render tables.

```
python3 -m pip install -r requirements.txt
streamlit run app.py
```

Then open the local URL Streamlit prints (usually `http://localhost:8501`). For a headless start:

```
streamlit run app.py --server.headless true
```

`.streamlit/config.toml` sets the light theme and a minimal toolbar.

### Checks

End-to-end verification steps for a coding agent: [verify.md](verify.md).

These scripts are in the repo. The first three need only `requirements.txt`:

```
python3 scripts/check_figures.py
python3 scripts/check_recorded_answers.py
python3 scripts/privacy_scan.py
python3 engine/verify_local.py
```

- `scripts/check_figures.py` asserts selected FY2027, Q3, forecast, KPI, and recorded-answer figures against the local model.
- `scripts/check_recorded_answers.py` recalculates every figure in `recorded_answers.json` and fails any figure that is not in that answer's SQL result.
- `scripts/privacy_scan.py` looks for account identifiers, emails, phone numbers, addresses, credentials, and names that should not appear.
- `engine/verify_local.py` prints the driver-model base case and the named scenarios.

`scripts/smoke_test.py` loads every page in headless Chrome. It expects the app at `http://localhost:8601` and Playwright with Chrome:

```
streamlit run app.py --server.port 8601 --server.headless true
python3 scripts/smoke_test.py
python3 scripts/smoke_test.py --width 390
```

`scripts/build_recorded_answers.py` rebuilds `recorded_answers.json` from a capture file that is not in this repository. It is not needed to run the app.

## Deployment

The public app is hosted on Streamlit Community Cloud at <https://jr-fpa-demo.streamlit.app/>. Cloud installs from `requirements.txt` and runs `app.py`. This repository does not contain a Streamlit Cloud config file beyond `.streamlit/config.toml`.

Community Cloud sleeps idle apps. `.github/workflows/keep-alive.yml` runs every six hours, and on manual dispatch. It installs Playwright Chromium and runs `scripts/keep_alive.py`, which opens the live URL, clicks the wake button if the sleep page is showing, and checks that the app rendered.

## Project structure

```
app.py                      Streamlit entry: navigation and the reporting / FP&A pages
about.py                    About this demo
recorded_answers.py         Recorded Cortex Agent answers
recorded_answers.json       Captured questions, answers, SQL, and SQL result rows
theme.py                    Layout, filters, query helper, formatting
fpa_data.py                 SQL strings and cached loaders
sys_ui.py                   Finance-system explorer, filters, write helper
sys_write.py                Audited write procedure (refused offline)
engine/
  session.py                Offline Snowpark stand-in
  mock_ctx.py               Pandas answers for forecast, P&L, GL, KPIs, ML
  mockdb.py                 DuckDB ops / controls layer
  sysdb.py                  DuckDB finance-system layer
  fpa_model.py              Driver forecast and scenarios
  headcount_local.py        Headcount monthly and GL tie-out
  verify_local.py           Prints model scenario totals
  sql/                      Core model, ops views, control tests, account attributes
sys_pages/                  Reporting drill, planning, accounting, admin pages
ops_pages/                  Close, reconciliations, payables, collections
data/                       Synthetic CSVs
scripts/                    Figure checks, privacy scan, smoke test, keep-alive
.streamlit/config.toml      Streamlit theme and server settings
.github/workflows/keep-alive.yml
requirements.txt
```

## Known limitations

- No Snowflake connection. Live Cortex, Snowflake ML, masking, and row-access policies are not running here.
- The app is read-only. Plan edits, approvals, comments, version lock, and account-attribute saves are switched off.
- Recorded agent answers cannot be extended from this app.
- Offline ML and AI output is pinned, rule-based, or placeholder text, as described above.
- Annual KPI tiles for NRR, $1M customers, Global 2000, and January 2027 RPO / deferred revenue come from pinned values, not a live Snowflake table.
- Balance sheet subledgers cover FY2026 and FY2027. AR detail starts August 2026; AP detail starts November 2026. Earlier months leave those lines blank.
- Cash flow on Cash & balance sheet is the driver forecast, not a historical cash-flow statement from the GL.
- Opex and some GL drills need a GL-grain version (Actual or a FY2027 budget / forecast snapshot).
- Headcount actual attrition on the workforce page is zero because the roster is current employees only.
- `scripts/smoke_test.py` needs Playwright and Chrome, which are not in `requirements.txt`.
- There is no login. The demo-user picker does not authenticate anyone.

## License and author

No license file is included in this repository.

Author: Sean Stoffel. Personal project. Synthetic data.

Not affiliated with or endorsed by Snowflake Inc.
