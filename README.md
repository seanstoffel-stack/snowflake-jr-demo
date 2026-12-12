# Snowflake Jr. – synthetic FP&A demo by Sean Stoffel, 20/20 Solutions (2020solutions.ai)

All data is synthetic. Agent answers were recorded from a live Snowflake Cortex Agent trial.

This is an offline copy of the "Snowflake Jr." FP&A app that ran in Snowflake. It is plain Streamlit with no Snowflake connection and no secrets. Entry file: `app.py`.

## Run it

```
pip install -r requirements.txt
streamlit run app.py
```

## What's in it

- The same 28 app pages as the live Snowflake app, plus an **About** page and a **Recorded agent answers** page (five real questions, the agent's answers and the SQL it generated).
- `data/`: the synthetic seed data (CSV). The app's queries are answered locally by `engine/` (pandas, the repo's forecast model and DuckDB).
- Read-only: edits, approvals and comments are switched off. Snowflake ML and AI output that cannot run offline is fixed to the live-run value or shown as labeled placeholder text.

## Checks

```
python3 scripts/check_figures.py   # key figures (e.g. FY2027 revenue $48,329.3K, Board range $57,211K to $64,211K)
python3 scripts/privacy_scan.py    # account ids, emails, phones, addresses, credentials
python3 scripts/smoke_test.py      # loads every page in a headless browser (needs playwright and Chrome)
```

Not affiliated with or endorsed by Snowflake Inc.
