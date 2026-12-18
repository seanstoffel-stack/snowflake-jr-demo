#!/usr/bin/env python3
"""Recorded-answer check: every figure in recorded_answers.json must match the data in this app.

The existing check_figures.py tests the data. This script tests the answer text: it recalculates each figure from the
CSVs, then compares it to what the agent wrote, including the sign, the units and the words that go with it
(FAVORABLE / UNFAVORABLE, "below Low", "spending above budget").

It fails closed. A figure that no rule below covers is a FAIL, so a new or reworded answer can't slip through unchecked.

Rounding follows the SQL views (sql/10_semantic_view.sql): amounts are $K to one decimal, half away from zero, and a
variance is the rounded actual minus the rounded plan, so the numbers on the page always add up.

It does not catch amounts written as words ("about half", "doubled") or claims about why something happened.

Put it in scripts/. Usage: python3 scripts/check_recorded_answers.py [-v] [path/to/answers.json]
Exit code 1 on any mismatch. -v also lists every figure that passed."""
import json, os, re, sys
from decimal import Decimal, ROUND_HALF_UP

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import engine  # noqa: E402,F401  (adds engine/ to sys.path)
import pandas as pd  # noqa: E402
from engine import mock_ctx as M  # noqa: E402

FY = 2027
Q3 = ("2026-08-01", "2026-10-01")
REV = ["Product revenue", "Professional services revenue"]
ACT, BUD, LOW, HIGH = "ACTUAL", "BUDGET_FY2027", "BUDGET_FY2027_LOW", "BUDGET_FY2027_HIGH"

# Account names as the agent writes them -> account id
ACCOUNTS = {
    "Compute consumption revenue": "4000", "Storage revenue": "4010", "Data transfer revenue": "4020",
    "AI services revenue": "4030", "Professional services revenue": "4100", "Hosting - compute": "5000",
    "Hosting - storage": "5010", "Hosting - data transfer": "5020", "AI inference (GPU)": "5030",
    "Support and SRE personnel": "5100", "Professional services delivery": "5200",
    "Amortization of acquired intangibles (COGS)": "5300", "Salaries and benefits": "6000",
    "Stock-based compensation-related charges": "6050", "Software and tools": "6100", "Marketing programs": "6200",
    "Travel and entertainment": "6300", "Rent and facilities": "6400", "Professional fees": "6500",
    "Sales commissions": "6600", "R&D cloud environments": "6700", "Amortization of acquired intangibles (opex)": "6800",
    "Interest income": "7000", "Acquisition-related expenses": "7100", "Income taxes": "7500"}


# ---------------------------------------------------------------- math (all of it happens here, none of it in the model)
def tenth(x):
    return x.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def k(usd):
    """Dollars -> $K, one decimal, half away from zero."""
    return tenth(Decimal("%.2f" % usd) / 1000)


def money(d, plus=False):
    sign = "-" if d < 0 else "+" if plus and d > 0 else ""
    return "%s$%sK" % (sign, "{:,.1f}".format(abs(d)))


def amt(usd):
    return money(k(usd))


def var(a, b):
    """Rounded actual minus rounded plan, as the SQL views do it."""
    return money(k(a) - k(b), plus=True)


def pct(num, den):
    return "%s%%" % tenth(Decimal("%.2f" % num) / Decimal("%.2f" % den) * 100)


def direction(a, b, higher_is_better=True, flat="ON BUDGET"):
    if round(a - b, 2) == 0:
        return flat
    return "FAVORABLE" if (a > b) == higher_is_better else "UNFAVORABLE"


pnl = M.q_pnl()
pnl["PERIOD"] = pd.to_datetime(pnl["PERIOD"])
pnl["FY"] = pnl.PERIOD.dt.year + (pnl.PERIOD.dt.month >= 2).astype(int)


def lines(version, basis, q3=False):
    d = pnl[(pnl.VERSION == version) & (pnl.BASIS == basis) & (pnl.FY == FY) & (pnl.LINE_GROUP != "OTHER")]
    if q3:
        d = d[d.PERIOD.between(*Q3)]
    return d.groupby("PNL_LINE").AMOUNT_USD.sum()


def revenue(version, basis="GAAP", q3=False):
    return lines(version, basis, q3)[REV].sum()


def op_income(version, basis, q3=False):
    s = lines(version, basis, q3)
    return s[REV].sum() - s.drop(REV).sum()


# ---------------------------------------------------------------- matching the text
FIG = re.compile(r"[-+\u2212]?\$?\d[\d,]*(?:\.\d+)?\s?(?:%|bps\b|[KMB]\b)?")
LABEL = re.compile(r"\bFY\d{4}\b|\bQ[1-4]\b")      # period names are not figures
AMT, VAR, PCT = r"-?\$[\d,]+\.\dK", r"[-+]?\$[\d,]+\.\dK", r"-?[\d.]+%"
DIR = r"FAVORABLE|UNFAVORABLE|ON BUDGET|ON PLAN"


class Answer:
    def __init__(self, rec):
        self.n, self.text, self.sql = rec["n"], rec["answer"], rec.get("sql", "")
        masked = LABEL.sub(lambda m: "x" * len(m.group()), self.text)
        self.figs = [(m.start(), m.end()) for m in FIG.finditer(masked)]
        self.seen, self.ok, self.fails, self.notes = set(), [], [], []

    def section(self, start, end=None):
        i = self.text.find(start)
        if i < 0:
            return (0, 0)
        j = self.text.find(end, i + len(start)) if end else -1
        return (i, j if j >= 0 else len(self.text))

    def claim(self, label, pattern, want, span=None):
        """Find one sentence, then compare each named part of it to the calculated value."""
        lo, hi = span or (0, len(self.text))
        hits = list(re.compile(pattern, re.M).finditer(self.text, lo, hi))
        if len(hits) != 1:
            self.fails.append("%s: expected this sentence once, found it %d times" % (label, len(hits)))
            return
        m = hits[0]
        for part, value in want.items():
            got = m.group(part)
            if got is None:
                continue
            for i, (s, e) in enumerate(self.figs):
                if s >= m.start(part) and e <= m.end(part):
                    self.seen.add(i)
            name = "%s, %s" % (label, part.replace("_", " "))
            if got == value:
                self.ok.append("%-74s %s" % (name, got))
            else:
                self.fails.append("%s: answer says %s, data says %s" % (name, got, value))

    def expect(self, label, good, detail):
        (self.ok if good else self.fails).append(label if good else "%s: %s" % (label, detail))

    def finish(self):
        for i, (s, e) in enumerate(self.figs):
            if i not in self.seen:
                ctx = self.text[max(0, s - 45):e + 25].replace("\n", " ")
                self.fails.append('figure %s is not covered by any check: "...%s..."' % (self.text[s:e].strip(), ctx))


# ---------------------------------------------------------------- one function per recorded question
def q1(a):
    """Actual vs the Low, Base and High budget cases."""
    for label, f in (("Revenue", lambda v: revenue(v)), ("Non-GAAP operating income", lambda v: op_income(v, "NON_GAAP")),
                     ("GAAP operating income", lambda v: op_income(v, "GAAP"))):
        x, lo, ba, hi = f(ACT), f(LOW), f(BUD), f(HIGH)
        lands = "below Low" if x < lo else "between Low and Base" if x < ba else "between Base and High" if x < hi else "above High"
        a.claim("FY2027 " + label,
                r"^%s: actual (?P<actual>%s); Low (?P<low>%s), Base (?P<base>%s), High (?P<high>%s)\. "
                r"Actual vs Low (?P<vs_low>%s) \((?P<vs_low_word>%s)\), vs Base (?P<vs_base>%s) \((?P<vs_base_word>%s)\), "
                r"vs High (?P<vs_high>%s) \((?P<vs_high_word>%s)\)\. Actual lands (?P<position>[\w ]+)\.$"
                % (re.escape(label), AMT, AMT, AMT, AMT, VAR, DIR, VAR, DIR, VAR, DIR),
                dict(actual=amt(x), low=amt(lo), base=amt(ba), high=amt(hi), vs_low=var(x, lo), vs_low_word=direction(x, lo),
                     vs_base=var(x, ba), vs_base_word=direction(x, ba), vs_high=var(x, hi), vs_high_word=direction(x, hi), position=lands))
    a.claim("FY2027 non-GAAP less GAAP gap", r"gap between non-GAAP and GAAP operating income is (?P<gap>%s)" % VAR,
            dict(gap=var(op_income(ACT, "NON_GAAP"), op_income(ACT, "GAAP"))))


def q2(a):
    """Q3 operating income vs budget, with the lines that drove it."""
    for basis, label, sec in (("NON_GAAP", "Non-GAAP", a.section("Top Drivers (Non-GAAP):", "Top Drivers (GAAP):")),
                              ("GAAP", "GAAP", a.section("Top Drivers (GAAP):"))):
        x, b = op_income(ACT, basis, True), op_income(BUD, basis, True)
        a.claim("Q3 %s operating income" % label,
                r"^%s: actual (?P<actual>%s) vs budget (?P<budget>%s), variance (?P<variance>%s) (?P<word>%s) \((?P<variance_pct>%s)\)\. "
                r"Actual operating margin (?P<actual_margin>%s) vs budget (?P<budget_margin>%s)\.$" % (label, AMT, AMT, VAR, DIR, PCT, PCT, PCT),
                dict(actual=amt(x), budget=amt(b), variance=var(x, b), word=direction(x, b), variance_pct=pct(x - b, abs(b)),
                     actual_margin=pct(x, revenue(ACT, basis, True)), budget_margin=pct(b, revenue(BUD, basis, True))))
        la, lb = lines(ACT, basis, True), lines(BUD, basis, True)
        named = re.findall(r"^- (.+?) [-+]\$", a.text[sec[0]:sec[1]], re.M)
        top = (la - lb).abs().sort_values(ascending=False).index[:len(named)].tolist()
        a.expect("Q3 %s: the drivers named are the %d largest, in order" % (label, len(named)), named and named == top, "named %s, data says %s" % (named, top))
        for line in named:
            if line not in la.index:
                a.fails.append("Q3 %s driver: %r is not a P&L line" % (label, line))
                continue
            x, b, rev = la[line], lb[line], line in REV
            a.claim("Q3 %s %s" % (label, line),
                    r"^- %s (?P<effect_on_income>%s) (?P<word>%s)(?: \(actual (?P<actual>%s) vs budget (?P<budget>%s)(?: \u2014 spending (?P<note>\w+) budget)?\))?$"
                    % (re.escape(line), VAR, DIR, AMT, AMT),
                    dict(effect_on_income=var(x, b) if rev else var(-x, -b), word=direction(x, b, rev), actual=amt(x), budget=amt(b),
                         note="above" if x > b else "below"), sec)


def q3(a):
    """Every account's Q3 variance to budget."""
    g = M.q_gl()
    g["PERIOD"] = pd.to_datetime(g.PERIOD)
    g["ACCOUNT_ID"] = g.ACCOUNT_ID.astype(str)
    g = g[g.PERIOD.between(*Q3)]
    t = {v: g[g.VERSION == v].groupby("ACCOUNT_ID").AMOUNT_USD.sum() for v in (ACT, BUD)}
    up = g.drop_duplicates("ACCOUNT_ID").set_index("ACCOUNT_ID").FAVORABLE_WHEN.eq("ACTUAL_ABOVE_PLAN")
    ids = sorted(set(t[ACT].index) | set(t[BUD].index))
    get = lambda v, i: float(t[v].get(i, 0.0))
    moved = {i for i in ids if round(get(ACT, i) - get(BUD, i), 2) != 0}

    named = re.findall(r"^- (.+?) [-+]\$", a.text, re.M)
    for name in named:
        i = ACCOUNTS.get(name)
        if i is None:
            a.fails.append("Q3 account %r is not a known account" % name)
            continue
        x, b = get(ACT, i), get(BUD, i)
        a.claim("Q3 " + name,
                r"^- %s (?P<variance>%s) (?P<word>%s) \(actual (?P<actual>%s) vs budget (?P<budget>%s)(?: \u2014 expense (?P<note>\w+) plan)?\)$"
                % (re.escape(name), VAR, DIR, AMT, AMT),
                dict(variance=var(x, b), word=direction(x, b, bool(up[i]), "ON PLAN"), actual=amt(x), budget=amt(b), note="above" if x > b else "below"))
    for head, word, end in (("Key Unfavorable Variances:", "UNFAVORABLE", "Key Favorable Variances:"), ("Key Favorable Variances:", "FAVORABLE", "On Plan Accounts")):
        s, e = a.section(head, end)
        got = re.findall(r"^- .+? (%s) \(" % DIR, a.text[s:e], re.M)
        a.expect("Q3 accounts under '%s' all read %s" % (head, word), got and set(got) == {word}, "found %s" % got)
    a.claim("Q3 on-plan accounts", r"^On Plan Accounts \(variance = (?P<variance>%s)\): " % AMT, dict(variance="$0.0K"))
    m = re.search(r"^On Plan Accounts \(.*?\): (.+)\.$", a.text, re.M)
    flat = [x.strip() for x in re.sub(r",? and (?=[^,]+$)", ", ", m.group(1)).split(",") if x.strip()] if m else []
    unknown = [x for x in flat if x not in ACCOUNTS]
    a.expect("Q3 on-plan names are all known accounts", not unknown, "unknown: %s" % unknown)
    flat_ids, named_ids = {ACCOUNTS[x] for x in flat if x in ACCOUNTS}, {ACCOUNTS[x] for x in named if x in ACCOUNTS}
    a.expect("Q3 on-plan list has only accounts with zero variance", not flat_ids & moved, "these moved: %s" % sorted(flat_ids & moved))
    missing = sorted(set(ids) - flat_ids - named_ids)
    a.expect("Q3 all %d accounts are in the answer" % len(ids), not missing, "missing: %s" % missing)


def q4(a):
    """GAAP to non-GAAP walk."""
    adj = M.q_adj()
    adj["PERIOD"] = pd.to_datetime(adj.PERIOD)
    s = adj[(adj.VERSION == ACT) & adj.PERIOD.between(*Q3)].groupby("ADJ_TYPE").AMOUNT_USD.sum()
    get = lambda t: float(s.get(t, 0.0))
    gaap, non = op_income(ACT, "GAAP", True), op_income(ACT, "NON_GAAP", True)
    a.claim("Q3 GAAP operating income", r"^GAAP operating income \(loss\): (?P<amount>%s)$" % AMT, dict(amount=amt(gaap)))
    for label, t in (("Stock-based compensation-related charges", "SBC_RELATED"), ("Amortization of acquired intangibles", "AMORT_INTANGIBLES"),
                     ("Expenses associated with acquisitions and strategic investments", "ACQ_RELATED"), ("Restructuring (recoveries), net", "RESTRUCTURING"),
                     ("Asset impairment related to office facility exits, net of sublease income", "OFFICE_IMPAIRMENT")):
        a.claim("Q3 add-back: " + label, r"^- %s: (?P<amount>%s)$" % (re.escape(label), VAR), dict(amount=money(k(get(t)), plus=True)))
    a.claim("Q3 non-GAAP operating income", r"^Non-GAAP operating income: (?P<amount>%s)$" % AMT, dict(amount=amt(non)))
    a.expect("Q3 bridge foots: GAAP + add-backs = non-GAAP", k(gaap) + sum(k(x) for x in s) == k(non), "%s + %s is not %s" % (k(gaap), [str(k(x)) for x in s], k(non)))
    a.claim("Q3 gap sentence", r"^The (?P<gap>%s) gap between non-GAAP and GAAP operating income is primarily driven by stock-based compensation-related "
            r"charges \((?P<sbc>%s)\) and amortization of acquired intangibles \((?P<amortization>%s)\)\.$" % (AMT, AMT, AMT),
            dict(gap=money(k(non) - k(gaap)), sbc=amt(get("SBC_RELATED")), amortization=amt(get("AMORT_INTANGIBLES"))))
    if "gap" not in a.sql.lower():
        a.notes.append("the gap figure matches the data, but the recorded SQL has no gap column; add one so SQL supplies the figure")


CHECKS = {1: q1, 2: q2, 3: q3, 4: q4}


def main(argv):
    verbose = "-v" in argv
    paths = [x for x in argv if x != "-v"]
    with open(paths[0] if paths else os.path.join(ROOT, "recorded_answers.json"), encoding="utf-8") as f:
        answers = [Answer(r) for r in json.load(f)]
    bad = figures = 0
    if sorted(a.n for a in answers) != sorted(CHECKS):
        bad += 1
        print("FAIL  expected answers %s, found %s" % (sorted(CHECKS), sorted(a.n for a in answers)))
    for a in answers:
        if a.n in CHECKS:
            CHECKS[a.n](a)
        a.finish()
        bad += len(a.fails)
        figures += len(a.figs)
        print("%s  answer %d: %d of %d figures checked" % ("FAIL" if a.fails else "PASS", a.n, len(a.seen), len(a.figs)))
        for x in (a.ok if verbose else []):
            print("        ok    " + x)
        for x in a.fails:
            print("        FAIL  " + x)
        for x in a.notes:
            print("        note  " + x)
    print("\n%s: %d figures, %d problem(s)" % ("FAIL" if bad else "ALL PASS", figures, bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
