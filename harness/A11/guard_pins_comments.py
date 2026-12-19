#!/usr/bin/env python3
"""D5 A11: comments in tests/guard_pins.py that the executed code contradicts.

Count key: one per comment/docstring unit whose stated fact differs from what
the code it names does when executed (module imported, functions called).
Arms:
  module_doc  - the module docstring says the file pins survivors that "do not
                live in coordinator.py"; the file's own _lrn_coord() builds a
                live heatpump_optimizer.coordinator coordinator.
  topo_lines  - "# <topology function>: ... (N)" comments; N must fall inside
                that function's body in custom_components/.../topology.py.
  f55b7c97    - "orig X, mutant Y" beside _sidM_predict_peak_covers_relax;
                X is sysid._predict_step_excursion's peak, Y the step-end move.
  cusum_nth   - "the CUSUM judges from the Nth sample": the first sample index
                _observe_cop_health judges, driven through _lrn_cop_health.
Null control: the "0.603 tempered" figure beside 9174794d (A1 seed-1000
confidence) is checked the same way and reads clean.

    PYTHONPATH=tests/hastub python3 guard_pins_comments.py --root .
"""
import argparse, ast, os, re, sys

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=".")
a = ap.parse_args()
root = os.path.abspath(a.root)
os.chdir(root)
sys.path.insert(0, os.path.join(root, "tests"))
sys.path.insert(0, os.path.join(root, "custom_components"))

import guard_pins as g  # noqa: E402
from heatpump_optimizer import sysid  # noqa: E402

src = open("tests/guard_pins.py").read()
false = 0

# module_doc
doc = ast.get_docstring(ast.parse(src)) or ""
coord = g._lrn_coord()
drives_coord = type(coord).__module__.endswith("heatpump_optimizer.coordinator")
bad = int("do not live in coordinator.py" in doc and drives_coord)
print(f"RESULT module_doc_false={bad}  (docstring excludes coordinator.py; _lrn_coord() -> {type(coord).__module__})")
false += bad

# topo_lines
topo = open("custom_components/heatpump_optimizer/topology.py").read()
spans = {n.name: (n.lineno, n.end_lineno) for n in ast.walk(ast.parse(topo))
         if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
tb = 0
for m in re.finditer(r"^\s*# (\w+): .*\((\d+)\)\s*$", src, re.M):
    fn, n = m.group(1), int(m.group(2))
    if fn not in spans:
        continue
    lo, hi = spans[fn]
    ok = lo <= n <= hi
    tb += (not ok)
    print(f"  topo {fn} ({n}): body {lo}-{hi} {'ok' if ok else 'OUTSIDE'}")
print(f"RESULT topo_lines_false={tb}")
false += tb

# f55b7c97
m = re.search(r"f55b7c97:.*?\(orig ([\d.]+), mutant ([\d.]+)\)", src, re.S)
orig, mut = float(m.group(1)), float(m.group(2))
peak, _ = sysid._predict_step_excursion(20.0, 2.0, 0.2, 10.0, 0.3, 0.0, 2.0, 2.0)
step, _ = sysid._predict_step_excursion(20.0, 2.0, 0.2, 10.0, 0.3, 0.0, 2.0, 0.0)
fb = int(abs(orig - peak) > 5e-4 or abs(mut - step) > 5e-4)
print(f"RESULT f55b7c97_false={fb}  (comment orig {orig} mutant {mut}; executed peak {peak:.4f} step-end {step:.4f})")
false += fb

# cusum_nth
m = re.search(r"CUSUM judges from the (\d+)(?:st|nd|rd|th) sample", src)
said = int(m.group(1))
first = None
for k in range(1, 40):  # k-th sample is the probe after k-1 baseline samples
    if g._lrn_cop_health([3.0] * (k - 1) + [2.0])[0] != 0.0:
        first = k
        break
cb = int(first != said)
print(f"RESULT cusum_nth_false={cb}  (comment {said}; first judged sample executed {first})")
false += cb

# null control
m = re.search(r"Seed 1000: ([\d.]+) tempered", src)
r = g._sidA1_first_order(1000)
nc = int(abs(float(m.group(1)) - r.confidence) > 5e-4)
print(f"RESULT null_control_9174794d_false={nc}  (comment {m.group(1)}; executed {r.confidence:.4f})")

print(f"RESULT false_units={false}")
