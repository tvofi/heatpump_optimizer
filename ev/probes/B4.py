"""R9-P3 arm (a) shape coverage (D14 r12 B): feed _r9p3_groups (tests/features.py)
the package plus ONE planted second floor of cop_nominal in heat_energy's
observe_cycle site, spelled each way, and print whether the arm keys it.
Metric: planted spellings the arm reports / spellings planted.
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/B/p3_shapes.py
"""
import os, sys
sys.path[:0] = ["tests", "custom_components"]
from pathlib import Path
SRC = "tests/features_cycle.py" if "def _r9p3_groups" in Path("tests/features_cycle.py").read_text() else "tests/features.py"
MARK = "R.section(\"R9-P3: one floor" if SRC.endswith("cycle.py") else "# -- R9-P3: one floor per quantity"
lines = Path(SRC).read_text().splitlines(keepends=True)
a = next(i for i, l in enumerate(lines) if MARK in l)
b = next(i for i, l in enumerate(lines) if i > a and l.startswith("_r9p3_dir ="))
import ast as _r9p3_ast; g = {"__name__": "p3", "_r9p3_ast": _r9p3_ast, "R": type("R", (), {"section": staticmethod(print)})}
exec(compile("".join(lines[a:b]), "features.py[R9-P3 defs]", "exec"), g)
pkg = Path("custom_components/heatpump_optimizer")
src = {p.stem: p.read_text() for p in sorted(pkg.glob("*.py"))}
OLD = "max_heat_kw=params.max_electrical_power * params.cop_nominal_floored,"
assert src["heat_energy"].count(OLD) == 1
spell = {
    "max(E, 0.5)": "max(params.cop_nominal, 0.5)",
    "max(0.5, E)": "max(0.5, params.cop_nominal)",
    "np.maximum(E, 0.5)": "float(np.maximum(params.cop_nominal, 0.5))",
    "max(E, 0.5, 0.0) (3-arg)": "max(params.cop_nominal, 0.5, 0.0)",
    "E if E > 0.5 else 0.5": "(params.cop_nominal if params.cop_nominal > 0.5 else 0.5)",
    "max(E, floor_local)": "max(params.cop_nominal, _cop_floor)",
    "np.clip(E, 0.5, None)": "float(np.clip(params.cop_nominal, 0.5, None))",
    "max(E, c) with lowercase module const": "max(params.cop_nominal, cop_min)",
}
base = g["_r9p3_groups"](src)
print("RESULT baseline_groups=%d" % len(base))
hit = 0
for name, expr in spell.items():
    s = dict(src); s["heat_energy"] = src["heat_energy"].replace(OLD, f"max_heat_kw=params.max_electrical_power * {expr},")
    if "cop_min" in expr:
        s["heat_energy"] = "cop_min = 0.5\n" + s["heat_energy"]
    out = g["_r9p3_groups"](s)
    keyed = "cop_nominal" in out
    hit += keyed
    print(f"  {'KEYED ' if keyed else 'MISSED'} {name}")
print(f"RESULT keyed={hit} of {len(spell)} spellings")
