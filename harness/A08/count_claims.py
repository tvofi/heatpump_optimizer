"""C1: counts stated in tests/features.py comments (lines 26776-52604) against the code they describe.

Each row reads the comment text from the tree at --root (so a comment edit moves it) and
measures the counted thing by importing / parsing the production or test code.
"""
import argparse, ast, os, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default=".")
a = ap.parse_args()
root = os.path.abspath(a.root)
sys.path[:0] = [os.path.join(root, "tests", "hastub"), os.path.join(root, "tests"), os.path.join(root, "custom_components")]
os.chdir(root)
WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
def num(tok):
    tok = tok.lower()
    return int(tok) if tok.isdigit() else WORDS.get(tok)
src = open("tests/features.py", encoding="utf-8").read()
tree = ast.parse(src)
def tuple_named(name):
    for n in tree.body:
        if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == name for t in n.targets):
            return ast.literal_eval(n.value)
def stated(pattern):
    m = re.search(pattern, src)
    return (num(m.group(1)), m.group(0)) if m else (None, "<comment gone>")
rows = []
# 1. the services.py move list
moved = tuple_named("_HPO_MOVED")
handles = [x for x in moved if x.startswith("handle_")]
import heatpump_optimizer.services as svc
present = [x for x in moved if callable(getattr(svc, x, None))]
s_total, t1 = stated(r"# The (\w+) moved definitions \(\w+ handle_\*")
s_handle, t2 = stated(r"moved definitions \((\w+) handle_\*")
rows.append(("services move: moved defs (handles + _manual_targets)", s_total, len(handles) + 1, t1))
rows.append(("services move: handle_* functions", s_handle, len([h for h in handles if h in present]), t2))
# 2. DhwPlan's keys
from dataclasses import fields
from heatpump_optimizer.dhw_planner import DhwPlan
s, t = stated(r"# The DHW tail already returns these (\w+) keys")
rows.append(("DhwPlan fields", s, len(fields(DhwPlan)), t))
# 3. golden fixtures a --record would rewrite
import golden
s, t = stated(r"would re-record (\w+) fixtures")
rows.append(("golden fixtures recorded by --record", s, len(golden.SCENARIOS) + len(golden.coordinator_scenarios()) + 1, t))
# 4. ServiceValidationError raise sites in production
pkg = os.path.join("custom_components", "heatpump_optimizer")
sites = 0
for f in sorted(os.listdir(pkg)):
    if f.endswith(".py"):
        for n in ast.walk(ast.parse(open(os.path.join(pkg, f), encoding="utf-8").read())):
            if isinstance(n, ast.Raise) and isinstance(n.exc, ast.Call) and getattr(n.exc.func, "id", None) == "ServiceValidationError":
                sites += 1
s, t = stated(r"Each of the (\w+) raise sites")
rows.append(("ServiceValidationError raise sites", s, sites, t))
# 5. the checks this script holds (#374 comment): R.check call sites in tests/features.py
calls = sum(1 for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
            and n.func.attr == "check" and getattr(n.func.value, "id", None) == "R")
s, t = stated(r"would put these (\d+)\s*\n?#?\s*checks")
rows.append(("R.check call sites in tests/features.py", s, calls, t))
# 6. registered actions whose schema refuses entry_id (D10-s1-51 census note)
import asyncio, voluptuous as vol
import heatpump_optimizer as integ
from harness import FakeHass, ha_setup_component
_h = FakeHass(); asyncio.run(ha_setup_component(integ, _h))
refuse = 0
for (d, name), sch in _h.services._schemas.items():
    if d != integ.DOMAIN:
        continue
    try:
        sch({"entry_id": "x"})
    except vol.Invalid as e:
        if ("entry_id",) in {tuple(getattr(x, "path", [])) for x in getattr(e, "errors", [e])}:
            refuse += 1
s, t = stated(r"\((\w+) actions act on every loaded entry and take none")
rows.append(("registered actions taking no entry_id", s, refuse, t))
# null controls: nearby counts that hold
nulls = []
core = tuple_named("_EP_CORE")
from heatpump_optimizer.dhw_planner import DhwPlanner
s, t = stated(r"# The (\w+)-method DHW planner core")
nulls.append(("DhwPlanner core methods", s, len([m for m in core if hasattr(DhwPlanner, m)]), t))
s, t = stated(r"D1-s2-52: the (\w+) cycle writers")
nulls.append(("F1.4 cycle writers", s, len(tuple_named("_F14_WRITERS")), t))
nbad = 0
for label, s, m, t in nulls:
    nbad += s != m
    print(f"null {'ok  ' if s == m else 'FAIL'} {label}: comment says {s} ({t!r}), code has {m}")
print(f"RESULT null_mismatches={nbad}")
bad = 0
for label, s, m, t in rows:
    ok = s == m
    bad += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {label}: comment says {s} ({t!r}), code has {m}")
print(f"RESULT count_rows={len(rows)}")
print(f"RESULT count_mismatches={bad}")
