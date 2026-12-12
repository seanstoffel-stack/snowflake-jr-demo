"""Local mock of the OPS/CTRL layer in DuckDB: runs the real view SQL from sql/22 and the control tests from sql/23
(translated to DuckDB dialect); AI outputs are stubbed. Used only for local smoke tests and screenshots."""
import os, re
import duckdb

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)          # showcase-app root (holds data/)
D = os.path.join(REPO, "data")
SQL = os.path.join(HERE, "sql")


def tr(sql):
    s = sql.replace("FPA_LAB.", "")
    s = re.sub(r"\bCOMMENT\s*=\s*'[^']*'", "", s)
    s = re.sub(r"\bDAYOFWEEKISO\(", "isodow(", s)
    s = re.sub(r"LISTAGG\((\w+), ' > '\) WITHIN GROUP \(ORDER BY (\w+)\)", r"string_agg(\1, ' > ' ORDER BY \2)", s)
    s = s.replace("ARRAY_TO_STRING(ARRAY_CONSTRUCT_COMPACT(", "(concat_ws(', ', ").replace("NULL)), ', ')", "NULL)))")
    s = re.sub(r"REGEXP_REPLACE\(([\w.]+), '\[\^0-9\]', ''\)", r"regexp_replace(\1, '[^0-9]', '', 'g')", s)
    s = s.replace("ILIKE", "ILIKE")
    s = re.sub(r"::INT\b", "::INTEGER", s)
    return s


def build():
    con = duckdb.connect()
    con.execute("CREATE MACRO iff(a, b, c) AS CASE WHEN a THEN b ELSE c END")
    for sc in ("ops", "core", "ctrl"):
        con.execute(f"CREATE SCHEMA {sc}")
    ops = ["vendors", "purchase_orders", "goods_receipts", "ap_invoices", "ap_invoice_documents", "ar_invoices", "ar_payments",
           "bank_statement_lines", "gl_cash_lines", "gl_journal_entries", "intercompany", "p2p_event_log", "close_tasks", "close_history"]
    for t in ops:
        con.execute(f"CREATE TABLE ops.{t} AS SELECT * FROM read_csv_auto('{D}/ops/{t}.csv', all_varchar=false)")
    con.execute(f"CREATE TABLE ctrl.change_log AS SELECT * FROM read_csv_auto('{D}/ops/change_log.csv')")
    # string columns that must stay strings
    for t, c in (("ops.vendors", "default_account_id"), ("ops.purchase_orders", "account_id"), ("ops.gl_journal_entries", "account_id")):
        con.execute(f"ALTER TABLE {t} ALTER {c} TYPE VARCHAR")
    con.execute(f"CREATE TABLE core.dim_customer AS SELECT * FROM read_csv_auto('{D}/customers.csv')")
    con.execute(f"CREATE TABLE core.fct_capacity_balances AS SELECT * FROM read_csv_auto('{D}/capacity_balances.csv')")
    con.execute(f"CREATE TABLE core.fct_consumption AS SELECT * FROM read_csv_auto('{D}/consumption_monthly.csv')")
    con.execute(f"CREATE TABLE core.fct_gl_actuals AS SELECT period, account_id::VARCHAR account_id, dept_id, amount_usd FROM read_csv_auto('{D}/gl_actuals.csv') "
                f"UNION ALL SELECT period, account_id::VARCHAR, dept_id, amount_usd FROM read_csv_auto('{D}/incoming/gl_actuals_2027_01.csv')")
    core = open(os.path.join(SQL, "03_core_model.sql")).read()
    vals = re.findall(r"\('(\d{4})','([^']*)','([^']*)','(\w+)',(\d+),(NULL|'\w+')\)", core)
    con.execute("CREATE TABLE core.dim_account (account_id VARCHAR, account_name VARCHAR, pnl_line VARCHAR, account_type VARCHAR, sort_order INT, adj_type VARCHAR)")
    con.executemany("INSERT INTO core.dim_account VALUES (?,?,?,?,?,?)", [(a, b, c, d, int(e), None if f == "NULL" else f.strip("'")) for a, b, c, d, e, f in vals])
    # views from sql/22 (CREATE OR REPLACE VIEW ... ; and the deterministic table BANK_GL_MATCH)
    s22 = open(os.path.join(SQL, "22_ops_modules.sql")).read()
    for stmt in s22.split(";\n"):
        st = re.sub(r"(?m)^\s*--.*$", "", stmt).strip()
        if "V_AP_EXTRACT_TIEOUT" in st: continue
        if st.startswith("CREATE OR REPLACE VIEW") or st.startswith("CREATE OR REPLACE TABLE OPS.BANK_GL_MATCH"):
            con.execute(tr(st))
    # stubbed AI tables
    key = {"FEE-0112": "Bank fee not booked", "FEE-0126": "Bank fee not booked", "CHK-10452": "Timing difference or outstanding item",
           "PMT-X001": "Keying error", "INV-DUPL": "Duplicate posting", "WIRE-UNK": "Unidentified receipt"}
    con.execute("CREATE TABLE ops.recon_exceptions AS SELECT m.*, CASE reference " + " ".join(f"WHEN '{k}' THEN '{v}'" for k, v in key.items())
                + " END AS ai_category, 'Offline copy: placeholder text. In the live Snowflake app Cortex AI_COMPLETE writes this suggested action.' AS ai_explanation, "
                "'stub' AS ai_model, 'OPEN' AS queue_status, 'Staff accountant' AS owner_role FROM ops.bank_gl_match m WHERE match_status <> 'MATCHED'")
    con.execute("CREATE TABLE ops.je_review AS SELECT *, 'Offline copy: placeholder text. In the live Snowflake app Cortex AI_COMPLETE writes this reviewer note.' AS ai_review_note "
                "FROM ops.v_je_flags WHERE risk_score >= 2")
    con.execute("CREATE TABLE ops.dunning_drafts AS SELECT ar_invoice_id, customer_id, open_usd, days_past_due, priority_score, "
                "'Subject: Invoice ' || ar_invoice_id || E' is past due\n\n(Offline copy: placeholder. In the live Snowflake app Cortex AI_COMPLETE drafts this email.)' AS draft_text, 'DRAFT' AS status "
                "FROM ops.v_collections_priority WHERE days_past_due > 0 QUALIFY ROW_NUMBER() OVER (ORDER BY priority_score DESC, ar_invoice_id) <= 5")
    con.execute("CREATE VIEW ops.v_ap_extract_tieout AS SELECT d.invoice_id, v.vendor_name AS extracted_vendor, i.vendor_invoice_no AS extracted_invoice_no, "
                "i.po_id AS extracted_po, i.amount_usd AS extracted_total_usd, i.amount_usd AS erp_amount_usd, i.po_id AS erp_po_id, TRUE AS total_ties "
                "FROM ops.ap_invoice_documents d JOIN ops.ap_invoices i USING (invoice_id) JOIN ops.vendors v USING (vendor_id)")
    con.execute("CREATE TABLE ops.je_proposed AS SELECT 'JEP-' || po_id AS proposal_id, 'ACCRUAL_GRNI' AS je_type, account_id AS debit_account_id, '2100' AS credit_account_id, "
                "dept_id, accrual_usd AS amount_usd, 'Accrue ' || description || ' received from ' || vendor_name || ' (placeholder memo)' AS memo, "
                "'AGENT:ACCRUAL_DRAFTER' AS prepared_by, 'AGENT' AS prepared_role, CASE po_id WHEN 'PO-0014' THEN 'APPROVED_PENDING_POST' WHEN 'PO-0028' THEN 'REJECTED' ELSE 'PROPOSED' END AS status, "
                "CASE WHEN po_id IN ('PO-0014','PO-0028') THEN 'DEMO_USER' END AS decided_by, CASE WHEN po_id IN ('PO-0014','PO-0028') THEN 'FPA_OPS_APPROVER' END AS decided_role, "
                "NULL AS decision_note FROM ops.v_grni_accrual_candidates")
    con.execute("CREATE TABLE ctrl.agent_audit_log AS SELECT now() AS event_ts, 'ACCRUAL_DRAFTER' AS agent_name, 'PROPOSE_ACCRUAL_JE' AS action, proposal_id AS object_ref, "
                "'FPA_OPS_PREPARER' AS invoked_role, 'PROPOSED' AS outcome FROM ops.je_proposed "
                "UNION ALL SELECT now(), 'COLLECTIONS_DRAFTER', 'DRAFT_DUNNING_EMAIL', ar_invoice_id, 'FPA_ADMIN', 'DRAFT_ONLY_NOT_SENT' FROM ops.dunning_drafts")
    con.execute("CREATE TABLE ctrl.v_access_review_latest (role_name VARCHAR, privilege VARCHAR, granted_on VARCHAR, object_name VARCHAR)")
    con.execute("CREATE TABLE ctrl.git_deploy_snapshot AS SELECT 'main' AS branch, repeat('a', 40) AS commit_hash")
    # controls: real test SQL from sql/23
    s23 = open(os.path.join(SQL, "23_ops_controls.sql")).read()
    block = s23[s23.index("INSERT INTO CTRL.CONTROLS VALUES"):]
    block = block[:block.index("$$);") + 4]
    rows = re.findall(r"\('([\w-]+)', '([^']*)', '((?:[^']|'')*)', '([^']*)',\s*'([^']*)', '([^']*)', '([^']*)', '([^']*)', (TRUE|FALSE), '([^']*)',\s*\$\$(.*?)\$\$\)", block, re.S)
    con.execute("CREATE TABLE ctrl.v_control_status (control_id VARCHAR, process VARCHAR, control_name VARCHAR, risk VARCHAR, control_type VARCHAR, nature VARCHAR, "
                "frequency VARCHAR, owner_role VARCHAR, key_control BOOLEAN, framework VARCHAR, exceptions INT, result VARCHAR, tested_at TIMESTAMP)")
    for r in rows:
        n = con.execute("SELECT COUNT(*) FROM (" + tr(r[10]) + ")").fetchone()[0]
        con.execute("INSERT INTO ctrl.v_control_status VALUES (?,?,?,?,?,?,?,?,?,?,?,?,now())",
                    [r[0], r[1], r[2].replace("''", "'"), r[3], r[4], r[5], r[6], r[7], r[8] == "TRUE", r[9], n, "PASS" if n == 0 else "FAIL"])
    return con


if __name__ == "__main__":
    con = build()
    q = lambda s: con.execute(s).fetchall()
    print("close", q("SELECT tasks, tasks_complete, tasks_late, planned_days_to_close FROM ops.v_close_kpis"))
    print("recon", q("SELECT items, auto_matched, exceptions, unreconciled_usd FROM ops.v_recon_summary"))
    print("ic breaks", q("SELECT COUNT(*) FROM ops.v_intercompany_recon WHERE ic_status <> 'MATCHED'"))
    print("je flagged", q("SELECT je_id, risk_score, flags FROM ops.v_je_flags WHERE risk_score >= 2"))
    print("ap", q("SELECT match_status, COUNT(*) FROM ops.v_ap_three_way_match GROUP BY 1"))
    print("dups", q("SELECT COUNT(*) FROM ops.v_ap_duplicates"), "grni", q("SELECT COUNT(*), SUM(accrual_usd) FROM ops.v_grni_accrual_candidates"))
    print("ar", q("SELECT COUNT(*), SUM(open_usd), COUNT(*) FILTER (WHERE aging_bucket = '90+') FROM ops.v_ar_aging"))
    print("prio rows", q("SELECT COUNT(*) FROM ops.v_collections_priority"))
    print("p2p", q("SELECT * FROM ops.v_p2p_kpis"))
    print("bottleneck", q("SELECT * FROM ops.v_p2p_bottlenecks ORDER BY avg_wait_days DESC LIMIT 3"))
    print("flux", q("SELECT COUNT(*) FROM ops.v_flux"))
    print("capacity", q("SELECT COUNT(*), SUM(expected_unused_capacity_usd) FROM ops.v_capacity_drawdown"))
    print("controls", q("SELECT control_id, exceptions, result FROM ctrl.v_control_status ORDER BY 1"))
