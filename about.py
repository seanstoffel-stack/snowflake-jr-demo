"""About page: what this demo is, what is real in this offline copy and what is replaced."""
import streamlit as st

import theme as T

T.page_header("About this demo", "Snowflake Jr.", "Synthetic FP&A demo · offline copy")
st.markdown(T.md_safe("""
**Snowflake Jr. Planning** is a synthetic finance planning and analysis (FP&A) demo, built by Sean Stoffel of
[20/20 Solutions](https://2020solutions.ai) on Snowflake. It models a fictional, roughly 100-person cloud data company that sells on
consumption-based pricing, and it answers the questions a CFO asks: how did we do against budget, what drives the gap between GAAP and
non-GAAP, what happens to FY2028 if customers optimize or hosting costs rise.

**All data is synthetic.** The company, customers, contracts, employees and vendors are invented. It is a demo modeled on the publicly described
consumption model of a cloud data platform; it is not affiliated with or endorsed by Snowflake Inc. Everything is shown in $K.
"""))

c1, c2 = st.columns(2)
with c1:
    T.card_title("What was built on Snowflake")
    st.markdown(T.md_safe("""
- A governed data model and a driver-based forecast model (Snowpark), with budget cases, forecast snapshots and a GAAP to non-GAAP bridge.
- **Cortex Analyst + Cortex Agent** over a **semantic view**, so finance questions are answered from verified, governed definitions.
- Variance logic where the account type decides favorable or unfavorable, and non-GAAP adjustments are account tags.
- Close, reconciliation, payables, collections and revenue-recognition modules with 14 control tests and a SOX-style users and roles view.
- **124 automated checks** that must all pass after every data load.
- An accuracy test of the agent: **14 of 15** evaluation questions correct on the latest run.
- A 28-page Streamlit app (what you are looking at), with a phone layout.
"""))
with c2:
    T.card_title("How this offline copy differs from the live app")
    st.markdown(T.md_safe("""
- **Same pages, same numbers.** The pages run unchanged on the synthetic seed data (CSV files in this app), with no connection to Snowflake.
- **Recorded agent answers** replace the live "Ask the agent" chat: five real questions and the agent's actual answers and SQL, captured from the live trial.
- **Snowflake ML and AI output is fixed or placeholder.** The FY2028 90% likely range (the Board pack, ML page) uses the values from the live run,
  anomaly flags use a simple rolling rule, and AI-written notes on the operations pages show placeholder text.
- **Read-only.** Edits, approvals and comments are switched off.
"""))

T.card_title("Where to look")
st.markdown(T.md_safe("""
Use the menu on the left (or **Menu: jump to any page** at the top of each page).
Good starting points: **Executive dashboard**, **Board pack** (FY2028 outlook with its likely range), **Non-GAAP bridge**,
**Budget cases & forecasts**, **Scenarios** (move the sliders), and **Recorded agent answers**.
"""))
T.note("20/20 Solutions · 2020solutions.ai · synthetic data · built with AI-assisted development")
