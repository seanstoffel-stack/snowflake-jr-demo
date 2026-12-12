"""A tiny stand-in for a Snowpark session. The unchanged app pages call session.sql(query, params).to_pandas();
this answers them from the synthetic seed data in data/ (CSV files in this folder), using
  * pandas + the repo's Python forecast model for the forecast, scenario, KPI, headcount and ML-band queries, and
  * DuckDB for everything else (the repo's own view SQL and control tests, translated to DuckDB).
Nothing here connects to Snowflake or the network. Writes are refused: this is a read-only copy."""
import json
import threading

import duckdb
import pandas as pd
import streamlit as st

from engine import mock_ctx, mockdb, sysdb

READ_ONLY_MSG = "This is a read-only offline copy of the demo, so edits, approvals and comments are switched off. In the live Snowflake app they are written to audited tables."


@st.cache_resource(show_spinner="Loading synthetic data…")
def _db():
    con = mockdb.build()
    sysdb.add_system(con)
    return con, threading.Lock()


class _Rows(list):
    pass


class _Result:
    def __init__(self, df=None, rows=None):
        self.df, self._rows = df, rows

    def to_pandas(self):
        return self.df.copy()

    def collect(self):
        return self._rows if self._rows is not None else [self.df.iloc[0].to_dict()]


class OfflineSession:
    def sql(self, q, params=None):
        import fpa_data as Q
        if q.lstrip().upper().startswith("CALL FPA_LAB.ADM.SP_APP_WRITE"):
            return _Result(rows=[[json.dumps({"ok": False, "reason": READ_ONLY_MSG})]])
        if q == Q.Q_AGENT:
            raise RuntimeError("The live agent is not part of the offline copy")
        try:
            return mock_ctx.MockSession().sql(q, params)          # pandas / Python-model queries
        except KeyError:
            pass
        con, lock = _db()
        with lock:
            df = con.cursor().execute(mockdb.tr(q), list(params) if params else []).df()
        return _Result(df)


_S = OfflineSession()


def get_session():
    return _S
