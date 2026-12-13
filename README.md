# Snowflake Jr. Finance & Accounting Suite

*Planning, close, reconciliations, AP/AR and reporting on Snowflake.*

A synthetic finance demo by Sean Stoffel (personal project).

All data is synthetic. Agent answers were recorded from a live Snowflake Cortex Agent trial.

**Snowflake source:** the live build (setup SQL `sql/00`-`32`, the semantic view, the Cortex Agent and the Streamlit-in-Snowflake app) is in [seanstoffel-stack/snowflake-fpa-forecast](https://github.com/seanstoffel-stack/snowflake-fpa-forecast). Snowflake installs the app straight from that repo through a Git repository object.

This is an offline copy of the Snowflake Jr. Finance & Accounting Suite app that runs in Snowflake. It is plain Streamlit with no Snowflake connection and no secrets. Entry file: `app.py`.

## Run it

```
pip install -r requirements.txt
streamlit run app.py
```

## What's in it

- The same 28 app pages as the live Snowflake app, plus an **About** page and a **Recorded agent answers** page (the questions whose recorded answers came out correct, with the agent's answers and the SQL it generated).
- `data/`: the synthetic seed data (CSV). The app's queries are answered locally by `engine/` (pandas, the repo's forecast model and DuckDB).
- Read-only: edits, approvals and comments are switched off. Snowflake ML and AI output that cannot run offline is fixed to the live-run value or shown as labeled placeholder text.

## Checks

```
python3 scripts/check_figures.py   # key figures (e.g. FY2027 revenue $48,329.3K, Board range $57,211K to $64,211K)
python3 scripts/privacy_scan.py    # account ids, emails, phones, addresses, credentials
python3 scripts/smoke_test.py      # loads every page in a headless browser (needs playwright and Chrome)
```

Not affiliated with or endorsed by Snowflake Inc.
