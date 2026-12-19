#!/usr/bin/env bash
# c4 D5 C1 harness, tests/config_flow_steps.py: comment units contradicted by the code they cite.
# Key: one count per (unit, stale statement). Four rules, each comparing a comment's statement
# with the production or test artifact it names:
#  R1 "fifteen" options pages/steps vs len(options_steps) in Ledger.report (the tuple the comment
#     at L617 sits on), counted once per comment/docstring saying "fifteen" next to "options".
#  R2 "config_flow.py:<N>" line citation: the cited line must contain the symbol the comment names
#     (is_valid_spec).
#  R3 "module import of ``grid_fee``" sitting above the .dhw_schedule import: config_flow.py must
#     import grid_fee at module level.
#  R4 "declared <ver> floor": hacs.json's homeassistant floor must equal the version stated.
set -euo pipefail
ROOT=${1:?tree root}; cd "$ROOT"
python3 -I - <<'PY'
import ast, json, re
T = "tests/config_flow_steps.py"; P = "custom_components/heatpump_optimizer/config_flow.py"
src = open(T, encoding="utf-8").read(); prod = open(P, encoding="utf-8").read().splitlines()
tree = ast.parse(src)
n_opt = None
for node in ast.walk(tree):
    if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "options_steps" for t in node.targets):
        n_opt = len(node.value.elts)
stale = 0
words = {15: "fifteen", 25: "twenty-five"}
for m in re.finditer(r"(?:#[^\n]*|\"\"\"[\s\S]*?\"\"\")", src):
    seg = m.group(0)
    line = src.count("\n", 0, m.start()) + 1
    for hit in re.finditer(r"\bfifteen(?:-step)?\s+(?:OPTIONS|options)", seg):
        if n_opt != 15:
            stale += 1; print(f"R1 {T}:{line + seg.count(chr(10), 0, hit.start())} says fifteen; options_steps has {n_opt}")
for m in re.finditer(r"config_flow\.py:(\d+)", src):
    ln = int(m.group(1)); line = src.count("\n", 0, m.start()) + 1
    if "is_valid_spec" not in prod[ln - 1]:
        real = [i + 1 for i, l in enumerate(prod) if "is_valid_spec(" in l and "def " not in l]
        stale += 1; print(f"R2 {T}:{line} cites config_flow.py:{ln}; is_valid_spec is called at {real}")
if re.search(r"module import of ``grid_fee``", src):
    imp = [l for l in prod if re.match(r"\s*from \.grid_fee import|\s*from \. import .*\bgrid_fee\b|\s*import .*grid_fee", l)]
    if not imp:
        stale += 1; print("R3 comment names a module import of grid_fee; config_flow.py has none")
floor = json.load(open("hacs.json"))["homeassistant"]
for m in re.finditer(r"declared (\d{4}\.\d+\.\d+) floor", src):
    if m.group(1) != floor:
        line = src.count("\n", 0, m.start()) + 1
        stale += 1; print(f"R4 {T}:{line} says declared {m.group(1)} floor; hacs.json floor {floor}")
print(f"RESULT stale_statements={stale}")
PY
