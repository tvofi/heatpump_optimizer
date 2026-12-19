#!/usr/bin/env bash
# c4 D5 C1 harness, tests/coverage_ratchet.py: the module docstring's count of the numbers
# recorded in tests/coverage_budgets.json vs the numeric rows that file holds and the
# script's own validator requires (recorded_at/reason excluded).
# Key: 1 when "<word> numbers, all recorded in tests/coverage_budgets.json" disagrees.
set -euo pipefail
ROOT=${1:?root}; cd "$ROOT"
python3 -I - <<'PY'
import ast, json, re
W = {"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7}
doc = ast.get_docstring(ast.parse(open("tests/coverage_ratchet.py", encoding="utf-8").read()))
m = re.search(r"(\w+) numbers, all recorded in ``tests/coverage_budgets.json``", doc)
rows = [k for k, v in json.load(open("tests/coverage_budgets.json")).items()
        if isinstance(v, (int, float)) and not isinstance(v, bool)]
bad = int(bool(m) and W.get(m.group(1).lower()) != len(rows))
print(f"stated={m.group(1) if m else None} numeric_rows={len(rows)} {rows}")
print(f"RESULT contradicted={bad}")
PY
