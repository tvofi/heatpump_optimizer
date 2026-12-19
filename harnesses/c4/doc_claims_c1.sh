#!/usr/bin/env bash
# c4 D5 C1 harness, tests/doc_claims.py: two docstrings contradicted by the code they describe.
# Key: one count per contradicted statement.
#  R1 module docstring "derives BOTH sides for <word> claim shapes" vs the number of
#     "  * " shape bullets the same docstring lists under it.
#  R2 check_comment_ratchet's docstring "no test comment gains ..." vs the scope the call it
#     wraps measures: comment_ratchet.in_scope() on a production module (True = scope is wider
#     than test comments, so "test comment" understates it).
set -euo pipefail
ROOT=${1:?root}; cd "$ROOT"
python3 -I - <<'PY'
import ast, re, sys
sys.path.insert(0, "tests"); sys.path.insert(0, "tools/audit")
W = {"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,"ten":10,"eleven":11,"twelve":12}
src = open("tests/doc_claims.py", encoding="utf-8").read()
tree = ast.parse(src); doc = ast.get_docstring(tree)
bad = 0
m = re.search(r"for (\w+) claim shapes", doc)
bullets = len(re.findall(r"(?m)^  \* ", doc))
if m and W.get(m.group(1).lower()) != bullets:
    bad += 1; print(f"R1 docstring says {m.group(1)} claim shapes; it lists {bullets}")
import comment_ratchet
for node in ast.walk(tree):
    if isinstance(node, ast.FunctionDef):
        d = ast.get_docstring(node) or ""
        if "comment_ratchet" in d and re.search(r"no test comment gains", d):
            if comment_ratchet.in_scope("custom_components/heatpump_optimizer/pump_mode.py"):
                bad += 1; print(f"R2 {node.name}: says 'no test comment'; the ratchet's scope includes production modules")
print(f"RESULT contradicted={bad}")
PY
