"""Recorded agent answers: real questions put to the Snowflake Cortex Agent on the live trial, with the agent's answer and the SQL it generated."""
import json
import os

import streamlit as st

import theme as T

T.page_header("Recorded agent answers", "Assistant", "Snowflake Cortex Agent · recorded on the live trial · read-only")
st.info("**These answers were recorded, not generated here.** Each question was asked of the Snowflake Cortex Agent (FPA_AGENT) in the live Snowflake app "
        "on December 12, 2026, while the trial was running. The answer text is copied from that session"
        " (for the first answer only the agent's opening reasoning lines were removed). Answer 4's SQL adds the gap column"
        " non-GAAP operating income minus GAAP operating income, because the recorded answer quotes that gap and the original SQL did not return it."
        " This offline copy has no live agent, so you cannot ask new questions. "
        "Every figure below ties to the data in this app and to that answer's SQL result; the check script in scripts/ asserts that.", icon=":material/history:")

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "recorded_answers.json"), encoding="utf-8") as f:
    ANSWERS = json.load(f)

st.caption("Defaults when asked: FY2027, Actual, GAAP, all amounts in $K. The agent answers from a governed semantic view (Cortex Analyst) and "
           "verified queries, so it does not invent figures.")
for a in ANSWERS:
    st.markdown("##### Question %d" % a["n"])
    with st.chat_message("user"):
        st.markdown(T.md_safe(a["question"]))
    with st.chat_message("assistant"):
        st.markdown(T.md_safe(a["answer"]).replace("\n\n", "\x00").replace("\n", "  \n").replace("\x00", "\n\n"))   # keep the capture's line breaks
        with st.expander("How this was calculated (generated SQL)", expanded=False):
            st.code(a["sql"], language="sql")
T.note("Recorded from Snowflake Cortex Agent (FPA_AGENT, semantic view FPA_SEMANTIC_VIEW) on the live Snowflake trial. Synthetic data.")
