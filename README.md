# Snowflake Jr. Finance & Accounting Suite

*Planning, close, reconciliations, AP/AR and reporting on Snowflake.*

A finance and accounting app for a fictional company, built on Snowflake by Sean Stoffel (personal project). **All data is synthetic.**

* **Live demo (no login):** <https://jr-fpa-demo.streamlit.app/>
* **Snowflake source:** [snowflake-fpa-forecast](https://github.com/seanstoffel-stack/snowflake-fpa-forecast): setup SQL (`sql/00`-`32`), the semantic view, the Cortex Agent and the Streamlit-in-Snowflake app. Snowflake installs the app straight from that repo through a Git repository object.
* **This repo:** an offline copy of the same app. It is plain Streamlit with no Snowflake connection and no secrets, so anyone can open it. Entry file: `app.py`.

> Snowflake Jr. is a fictional demo company modeled on the business model Snowflake describes in its public filings. Customers,
> contracts, order forms and employees are invented. It is not affiliated with or endorsed by Snowflake Inc.

## Five-minute tour
1. Open the [demo](https://jr-fpa-demo.streamlit.app/) and start with the **Executive dashboard** under Reporting.
2. Use **Menu: jump to any page** to move around, and the filters at the top to change version, year, time period, department and GAAP or non-GAAP basis.
3. Open the **Income statement**. Click any ▸ line to see its accounts, pick Months, Quarters or Year columns, and click an account to see its GL lines.
4. Under Finance, open **Headcount** for the workforce plan, hires vs plan and the payroll-to-GL tie-out.
5. Open **Recorded agent answers** to see plain-English questions asked of the Snowflake Cortex Agent, with its answers and the SQL it wrote.

## The business story
Snowflake Jr. (Demo) sells a cloud data platform with **consumption-based pricing**, the way Snowflake
describes its own model in its 10-K and 10-Q filings:

* **Capacity contracts.** Most customers sign 1–4 year capacity commitments, invoiced **annually in
  advance**. The prepaid amount sits in **deferred revenue**; it is drawn down as the customer consumes.
* **Product revenue is recognized on consumption** of compute (credits), storage (per TB) and data
  transfer, not ratably. Consumption above the commitment is billed in arrears; unused capacity can
  **roll over** only if the customer renews with an equal or larger commitment.
* **On-demand** customers pay list price monthly in arrears (a few percent of revenue).
* **Professional services** are a small line (about 4% here).
* **Price per credit** depends on edition (Standard / Enterprise / Business Critical) and cloud region.
* **Cost of product revenue** is mostly hyperscaler hosting (AWS, Azure, GCP), plus GPU inference for AI
  services and support/SRE people.
* Opex is Sales & Marketing, R&D and G&A for ~100 people.
* **GAAP and non-GAAP** are reported the way Snowflake does it. SBC-related charges (stock comp plus employer
  payroll tax on equity) run about 27% of revenue; amortization of acquired intangibles comes from one fictional
  acquisition (Litware AI Labs, Feb 2025); there is one small restructuring and office-exit impairment (Aug 2025).
  Non-GAAP excludes those five adjustment types, so Snowflake Jr. runs a GAAP operating loss with a ~15–17%
  non-GAAP operating margin, the same shape as Snowflake's Q3 FY27 results.

The CFO wants a FY2028–FY2030 plan that answers: *what happens to product revenue, NRR, gross margin and
free cash flow if customers optimize, if pricing or edition mix shifts, if hosting gets more expensive,
if AI usage ramps faster, or if our largest customer downsells?* The [Snowflake source](https://github.com/seanstoffel-stack/snowflake-fpa-forecast) builds the whole answer inside
Snowflake: data load, governed model, a Snowpark driver model, ML forecasts, AI commentary, a semantic
layer, search, an agent and an app.

| Size (kept small on purpose) | |
|---|---|
| Employees | 100 (Sales 22, Marketing 8, R&D 38, Support/SRE 10, Prof. services 6, G&A 16) |
| Customers | 386 ever, 319 active at Jan 2027 (274 capacity, 45 on-demand) |
| History | 48 months (Feb 2023 – Jan 2027) |
| Largest table | 10,277 customer-month consumption rows |
| Revenue | FY2027 $48.3M (product $46.5M); non-GAAP operating margin 15.7%, GAAP −15.7% |
| Total data | ~1 MB of CSV |

**Fiscal calendar matches Snowflake's: the fiscal year ends January 31** (FY2027 = Feb 2026 – Jan 2027; Q3 = Aug – Oct,
the quarter in Snowflake's Q3 FY27 release). History is Feb 2023 – Jan 2027 (FY2024–FY2027); the forecast is Feb 2027 – Jan 2030 (FY2028–FY2030).

### How the KPIs are defined
Definitions follow Snowflake's public filings (listed under [Sources](#sources) at the end).
* **NRR** = this year's product revenue from capacity customers active at the start of the prior year,
  divided by their prior-year product revenue; churned customers count as zero (the 10-K uses the same
  cohort logic over a trailing two-year window).
* **Customers > $1M** = capacity customers with trailing-12-month product revenue above $1M.
* **G2000 customers** = customers flagged as (fictional) Forbes Global 2000 members.
* **RPO** = deferred revenue + committed capacity not yet invoiced (on-demand excluded). **cRPO** = the
  part expected to be consumed in the next 12 months.
* **FCF** = operating cash flow − capital expenditures.

## GAAP vs non-GAAP and the bridge
Non-GAAP adjustment types (from the Q3 FY27 release): **SBC-related charges**, **amortization of acquired intangibles**,
**expenses (benefits) associated with acquisitions and strategic investments**, **restructuring (recoveries), net**, and **asset
impairment related to office facility exits**. SBC is spread by function (cost of product revenue, cost of professional services,
S&M, R&D, G&A) at about the release's mix (R&D 15%, S&M 6%, G&A 3%, cost of revenue 2.6% of revenue). Simplifications: no income-tax
effect on adjustments, no debt (so no debt-cost adjustments), and the free-cash-flow bridge exists for forecast and scenario versions only
(adjusted FCF = FCF + employer payroll tax on equity).

## Key results
FY2027 results (USD):

| Version | Revenue | Non-GAAP operating income | GAAP operating income |
|---|---|---|---|
| Low | 45,186,104 | 6,522,071 (14.4%) | −7,439,037 (−16.5%) |
| Base | 49,572,760 | 9,029,643 (18.2%) | −5,327,163 (−10.7%) |
| High | 53,959,416 | 11,537,215 (21.4%) | −3,215,290 (−6.0%) |
| Forecast at Q2 close | 48,739,018 | 8,134,729 (16.7%) | −6,527,843 (−13.4%) |
| Forecast at Q3 close | 48,456,807 | 7,686,572 (15.9%) | −7,319,239 (−15.1%) |
| Actual | 48,329,345 | 7,594,608 (15.7%) | −7,584,598 (−15.7%) |

Actual revenue and non-GAAP operating income land between Low and Base. GAAP operating income lands slightly below Low (−$146K), because
actual SBC ran over budget and the $185K restructuring was not budgeted in any case.

Base forecast, FY2028-FY2030:

| Forecast (base) | FY2028 | FY2029 | FY2030 |
|---|---|---|---|
| Product revenue | $60,691,716 | $77,616,704 | $98,200,421 |
| Total revenue | $63,119,385 | $80,721,373 | $102,128,437 |
| Product GM, non-GAAP / GAAP | 72.69% / 69.70% | 72.16% / 69.44% | 72.10% / 69.56% |
| Operating margin, non-GAAP / GAAP | 15.38% / −13.66% | 15.69% / −12.97% | 17.48% / −10.88% |
| SBC-related charges, % of revenue | 27.27% | 27.27% | 27.27% |
| NRR / customers > $1M / G2000 (expected values) | 130.1% / 10.7 / 13.4 | 126.2% / 15.0 / 13.8 | 125.0% / 19.8 / 14.4 |
| RPO / cRPO (model) | $78,220,848 / $49,548,925 | $68,490,048 / $51,373,796 | $69,207,866 / $46,107,863 |
| FCF / adjusted FCF | $15,553,945 / $16,156,371 | $15,521,609 / $16,292,033 | $23,035,934 / $24,010,672 |
| Ending cash | $45,553,945 | $61,075,554 | $84,111,488 |

Scenarios (FY2028):

| Scenario (FY2028) | Result |
|---|---|
| 15% optimization | Product revenue $53,249,855; NRR 114.1%; non-GAAP operating margin 8.25%; GAAP −21.03% |
| Price +5% and Business Critical mix +20% | Product revenue $63,272,517; NRR 135.6%; non-GAAP operating margin 18.23% |
| Hosting cost +10% | Non-GAAP product GM 70.56%; GAAP 67.57%; non-GAAP operating margin 13.33% |
| AI ramp 2x | AI revenue $2,763,370; non-GAAP operating margin 15.61% |
| Top customer downsell 50% | Product revenue $59,875,864; NRR 128.3%; non-GAAP operating margin 14.70% |

## The pages
**Filters (one bar at the top of every page, kept as you move around):** Version (Actual, FY2027 budget with Low and High cases,
forecasts taken at the Q2 and Q3 close, the working forecast, a scenario), Fiscal year (Feb-Jan; the year ends Jan 31),
Time (month, quarter or year), Department, and Basis (GAAP, non-GAAP or side by side). Amounts are in $K; negatives show in
parentheses; subtotals are bold. Use **Menu: jump to any page** to move between pages.

**How the tables work:** statements read like a planning system. Click a ▸ line to open it and ▾ to close it, or switch on
*Show account detail*. The line column stays pinned when you scroll sideways. Statements can show months, quarters and the
year together (each quarter after its three months, the year last, totals shaded). Clicking an account opens the GL lines behind it.

| Section | Page | What it shows |
|---|---|---|
| Reporting | Executive dashboard | KPI tiles (revenue, product revenue growth, NRR, GAAP and non-GAAP operating margin, FCF, ending headcount, revenue per employee); revenue actual vs budget vs forecast; budget-to-actual operating income bridge |
| Reporting | Income statement | Revenue, cost of revenue, gross profit, opex, EBITDA and operating income, expandable to accounts; months, quarters and year side by side; drill to GL lines; CSV export |
| Reporting | Statements explorer & drill | Pivot of any statement by line, account and department with budget comparison, favorable/unfavorable variance and drill to transactions |
| Reporting | GAAP vs non-GAAP | GAAP, adjustments and non-GAAP side by side for a quarter or year, with margins on both bases |
| Reporting | Non-GAAP bridge | Waterfall from GAAP to non-GAAP by adjustment type (SBC, amortization, acquisition, restructuring, impairment); drill to GL lines |
| Reporting | Cash & balance sheet | Balance sheet built from the subledgers (cash, investments, AR, prepaids, fixed assets, leases, AP, deferred revenue) by month, quarter or year, each line opening to its records; cash flow with FCF, collections and ending RPO/cRPO |
| Reporting | Revenue | Customers by size, industry and region with drill to each (fictional) customer; revenue drivers (credits, storage, price per credit); NRR and gross retention |
| Finance | Budget cases & forecasts | FY2027 Low / Base / High budget and the Q2 vs Q3 forecast, as expandable P&Ls with a change waterfall |
| Finance | Line-item planning | Plan by P&L line, account and department; click a department to edit its splits (positions, vendors, cloud, programs, customer cohorts): add, copy, or copy to other months. Writes go through one audited procedure that rejects locked versions |
| Finance | Scenarios | Six forecast levers (optimization, price, edition mix, hosting cost, AI ramp, top-customer downsell) with base vs scenario P&L |
| Finance | Headcount | Workforce plan by month, quarter or year (actuals, to-be-hired or both), roster, open reqs, hires vs plan, attrition, a hiring-freeze what-if, and the payroll-to-GL tie-out (within 0.19%) |
| Finance | Headcount detail | Headcount by department, level and location with employee lists; fully loaded cost; span of control |
| Finance | Opex | Department x account tree (Payroll > Salaries, Bonus, Benefits, ...) vs budget, with drill to GL lines |
| Finance | Cloud spend | Hosting cost by vendor and cost category, consolidated by default |
| Finance | Fixed assets | Asset classes opening to assets, depreciation schedules and net book value |
| Finance | Assumptions | Planning assumptions grouped by area (revenue, pricing, hosting, people, opex, SBC, cash) |
| Finance | ML forecast & anomalies | `ML.FORECAST` band vs the driver plan; hosting-spend anomaly detection |
| Accounting | Close & controls | Close checklist grouped by phase with late tasks flagged; SOX controls matrix with automated tests |
| Accounting | Reconciliations | Bank-to-GL auto-match, exceptions with AI root cause, intercompany matching |
| Accounting | Payables & P2P | Three-way match, duplicate invoices, AI invoice capture, GRNI accruals, process mining |
| Accounting | Collections & revenue | AR aging, collection priority, AI dunning drafts (never sent), capacity drawdown |
| Accounting | Journal entries | JE anomaly flags with AI review notes; agent-drafted accruals awaiting a separate approver |
| Accounting | Revenue recognition, Leases & prepaids, Tax, Treasury, Consolidation | Rollforwards and schedules for each area; consolidation by entity with eliminations |
| Admin | Master data | Chart of accounts as a tree (assets through memo), account attributes that drive variance direction and the non-GAAP bridge |
| Admin | Versions | Version status, locks and copies |
| Admin | Roles, users & SOX | App roles, segregation of duties, access review, ITGCs grouped by domain |
| Admin | Comments & mentions | Cell-level comments with @mentions |
| Assistant | Recorded agent answers | Questions asked of the live Cortex Agent in the Snowflake trial, with its answers and the SQL it generated (the offline copy cannot call the agent) |

## What runs in Snowflake (and how this copy stands in)
| In Snowflake ([source repo](https://github.com/seanstoffel-stack/snowflake-fpa-forecast)) | In this offline copy |
|---|---|
| Data loaded from Git with `COPY FILES` / `COPY INTO`; streams, tasks and a dynamic table for the month-end refresh | The same synthetic CSVs in `data/`, queried locally |
| Governed model: masking and row-access policies, secure views, least-privilege roles | The same synthetic data, read-only; there are no user roles offline, so the policies are not exercised |
| Snowpark Python procedure for the driver forecast and scenarios | The same model code (`engine/`), run with pandas |
| SQL views and the semantic view | The view SQL is answered by DuckDB and pandas in `engine/` |
| `SNOWFLAKE.ML.FORECAST` and `ANOMALY_DETECTION` | Fixed to the values from the live run |
| Cortex AI functions (`AI_COMPLETE`, `AI_CLASSIFY`, `AI_EXTRACT`, `AI_AGG`) | Fixed to the live-run output, or labeled placeholder text |
| Cortex Agent over the semantic view, Cortex Search and a procedure tool | Recorded answers from the live agent |
| Writes (plan edits, approvals, comments) through one audited procedure with segregation of duties | Read-only: edits, approvals and comments are switched off |

## Run it locally
```
pip install -r requirements.txt
streamlit run app.py
```

## Checks
```
python3 scripts/check_figures.py   # key figures (e.g. FY2027 revenue $48,329.3K, Board range $57,211K to $64,211K)
python3 scripts/check_recorded_answers.py   # every figure in the recorded agent answers, recalculated from the data
python3 scripts/privacy_scan.py    # account ids, emails, phones, addresses, credentials
python3 scripts/smoke_test.py      # loads every page in a headless browser (needs playwright and Chrome); add --width 390 for phones
```

## Sources
Public documents used for the business model. Definitions only: no Snowflake numbers are copied, except the calibration targets noted below.

* **[Snowflake Form 10-K, fiscal 2026](https://www.sec.gov/Archives/edgar/data/1640147/000164014726000008/snow-20260131.htm)** (filed Mar 20, 2026)
  * Product revenue recognized on consumption; capacity contracts of 1-4 years billed annually in advance; rollover; on-demand billed in arrears
  * Definitions of NRR, $1M+ customers, Forbes Global 2000 customers and RPO
  * Cost of revenue = third-party cloud infrastructure plus support personnel
* **[Snowflake Form 10-Q, quarter ended Oct 31, 2026](https://www.sec.gov/Archives/edgar/data/1640147/000164014726000051/snow-20261031.htm)** (filed Dec 4, 2026)
  * Current RPO (portion expected in the next 12 months) and weighted remaining life
  * AI/GPU costs in cost of revenue; free cash flow definition
* **[Snowflake Form 10-K, fiscal 2025](https://www.sec.gov/Archives/edgar/data/1640147/000164014725000052/snow-20250131.htm)**
  * Consumption optimization and seasonality (holiday consumption dip; FCF highest in Q1 and Q4)
* **[Snowflake Q3 FY27 earnings release](https://www.sec.gov/Archives/edgar/data/1640147/000164014726000046/fy2027q3earnings.htm)** (Dec 2, 2026)
  * The five non-GAAP adjustment categories and the reconciliation format (product gross profit, operating income, net income, FCF, adjusted FCF)
  * Calibration targets: product gross margin 69.2% GAAP vs 72.6% non-GAAP; operating margin -12.9% vs 16.6%; SBC-related charges about 27% of revenue
* **[Snowflake Service Consumption Table](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf)**
  * Shape of the price list: on-demand price per credit by edition and region; storage per TB per month

Not affiliated with or endorsed by Snowflake Inc.
