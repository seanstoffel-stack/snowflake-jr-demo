"""Adds the FIN/ACCT/ADM system layer to the DuckDB mock and a fake Snowpark session for sys_write."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SQLD = os.path.join(HERE, "sql")
from engine.mockdb import tr

S = json.load(open(f"{REPO}/data/system/_schema.json"))
from engine.sysmeta import SCHEMA_OF, VIEWS


def dtype(t):
    if t.startswith("NUMBER(18,0)"): return "BIGINT"
    if t.startswith("NUMBER"): return "DOUBLE"
    return {"TIMESTAMP_NTZ": "TIMESTAMP"}.get(t, t)


def add_system(con):
    for sc in ("fin", "acct", "adm"):
        con.execute(f"CREATE SCHEMA IF NOT EXISTS {sc}")
    for t, cols in S.items():
        types = ", ".join(f"'{c}': '{dtype(ty)}'" for c, ty in cols)
        con.execute(f"CREATE TABLE {SCHEMA_OF[t]}.{t} AS SELECT * FROM read_csv('{REPO}/data/system/{t}.csv', header=true, columns={{{types}}})")
    con.execute(f"CREATE TABLE IF NOT EXISTS core.fct_budget AS SELECT PERIOD period, ACCOUNT_ID::VARCHAR account_id, DEPT_ID dept_id, AMOUNT_USD amount_usd FROM read_csv_auto('{REPO}/data/budget_fy2027.csv')")
    con.execute(f"CREATE TABLE IF NOT EXISTS core.fct_plan_versions AS SELECT VERSION version, PERIOD period, ACCOUNT_ID::VARCHAR account_id, DEPT_ID dept_id, AMOUNT_USD amount_usd FROM read_csv_auto('{REPO}/data/plan_versions_fy2027.csv')")
    con.execute('CREATE SCHEMA IF NOT EXISTS plan')
    for t_, f_ in (('hc_open_reqs', 'hc_open_reqs'), ('hc_hiring_plan', 'hc_hiring_plan'), ('hc_attrition_assumptions', 'hc_attrition_assumptions')):
        con.execute(f"CREATE TABLE IF NOT EXISTS plan.{t_} AS SELECT * FROM read_csv_auto('{REPO}/data/headcount/{f_}.csv')")
    con.execute(f"CREATE TABLE IF NOT EXISTS core.employees AS SELECT * FROM read_csv_auto('{REPO}/data/employees.csv')")
    con.execute(f"CREATE TABLE IF NOT EXISTS core.v_hc_roster AS SELECT EMPLOYEE_ID employee_id, EMPLOYEE_NAME employee_name, DEPT_ID dept_id, JOB_TITLE job_title, JOB_LEVEL job_level, LOCATION location, REGION region, START_DATE start_date, "
                f"CAST(NULL AS DOUBLE) base_salary_usd, CAST(NULL AS DOUBLE) bonus_target_pct, CAST(NULL AS DOUBLE) benefits_load_pct, CAST(NULL AS DOUBLE) sbc_grant_usd, SBC_VEST_YEARS sbc_vest_years, STATUS status FROM read_csv_auto('{REPO}/data/headcount/hc_roster.csv')")
    con.execute(f"CREATE TABLE IF NOT EXISTS plan.v_hc_people_cost AS SELECT 'ACTUAL' version, DATE '2027-01-01' period, DEPT_ID dept_id, COUNT(*) ending_headcount, "
                f"SUM(BASE_SALARY_USD*(1+BONUS_TARGET_PCT)*(1+BENEFITS_LOAD_PCT))/12 people_cost_usd, SUM(BASE_SALARY_USD*(1+BONUS_TARGET_PCT)*(1+BENEFITS_LOAD_PCT))/COUNT(*) annualized_cost_per_head FROM read_csv_auto('{REPO}/data/headcount/hc_roster.csv') GROUP BY DEPT_ID")
    con.execute(f"CREATE TABLE IF NOT EXISTS plan.hc_monthly AS SELECT 'ACTUAL' version, DATE '2027-01-01' period")
    for st in VIEWS.split(";\n"):
        if st.strip(): con.execute(tr(st))
    t32 = open(f"{SQLD}/32_account_attributes.sql").read()
    adm = re.sub(r"(?m)^\s*--.*$", "", t32[t32.index("-- >>> ADM LOOKUPS"):t32.index("-- <<< ADM LOOKUPS")])
    for st in adm.split(";\n"):
        if st.strip(): con.execute(tr(st))
    return con


class _Res:
    def __init__(self, rows): self.rows = rows
    def collect(self): return self.rows
    def to_pandas(self): return self.df


class FakeSession:
    def __init__(self, con): self.con = con
    def sql(self, q, params=None):
        cur = self.con.execute(tr(q), params or [])
        try: rows = cur.fetchall()
        except Exception: rows = []
        return _Res(rows)


def checks_sql():
    c = open(f"{SQLD}/system_checks.sql").read().strip()
    return "WITH checks(check_name, actual, expected, tol) AS (" + c[len("UNION ALL "):] + ") SELECT check_name, actual, expected, CASE WHEN expected IS NULL OR ABS(actual - expected) <= tol THEN 'PASS' ELSE 'FAIL' END FROM checks"


if __name__ == "__main__":
    from engine.mockdb import build
    con = add_system(build())
    for r in con.execute(tr(checks_sql())).fetchall(): print(r)
