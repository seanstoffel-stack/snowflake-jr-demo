#!/usr/bin/env python3
"""Builds recorded_answers.json from the captured agent_answers.md.

Rules (set by Sean's brief):
  * Answers and SQL are copied verbatim from the capture.
  * Q1: only the leading internal-reasoning paragraph (it starts "I can see there's a verified query" and ends "Let me execute that query.") is dropped.
  * Only questions whose answers came out correct are shown: PASSED below is the allowlist of question ids that came out correct.
    Q5 is dropped (the bp_40 accuracy test marked "Which lines drove the change in the FY2027 full-year forecast" incorrect)
    and Q6 is dropped (it did not give the range it was asked for).
Usage: python3 scripts/build_recorded_answers.py [path/to/agent_answers.md]
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else "/workspace/snowflake-fpa-forecast-build/showcase/agent_answers.md"
OUT = os.path.join(HERE, "..", "recorded_answers.json")
PASSED = {1, 2, 3, 4}   # allowlist: recorded questions whose answers came out correct
LEAD_START, LEAD_END = "I can see there's a verified query", "one line with the gap."

text = open(SRC, encoding="utf-8").read()
blocks = re.split(r"(?m)^## (\d+)\. ", text)[1:]
out = []
for num, body in zip(blocks[0::2], blocks[1::2]):
    n = int(num)
    if n not in PASSED:
        continue
    question = body.split("\n", 1)[0].strip()
    ans = body.split("**Answer text (as displayed):**", 1)[1].split("**Generated SQL", 1)[0].strip()
    sql = re.search(r"~~~sql\n(.*?)\n~~~".replace("~~~", "\x60\x60\x60"), body, re.S).group(1).strip()
    if n == 1:
        a, b = ans.index(LEAD_START), ans.index(LEAD_END) + len(LEAD_END)
        assert a == 0, "the reasoning paragraph is expected at the very start of Q1"
        ans = ans[b:].strip()
    out.append({"n": n, "question": question, "answer": ans, "sql": sql})
assert [o["n"] for o in out] == sorted(PASSED), [o["n"] for o in out]
json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("wrote", os.path.relpath(OUT), len(out), "answers")
print("recompute SQL result rows with: python3 scripts/check_recorded_answers.py --write-results")
