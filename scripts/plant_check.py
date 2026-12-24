#!/usr/bin/env python3
"""plant_check.py ARMS.py BASE.json: does arms.py charge a planted fault to the function that holds it, and to no other?

One function with known faults is added to boost.py of the tree in the current directory; BASE.json is `arms.py one` of the
untouched tree. Prints every local value that differs, and fails unless the planted function carries each expected arm and
nothing outside it changes but the arms that compare functions with each other.
"""
import json, pathlib, shutil, subprocess, sys, tempfile
ARMS, BASE = sys.argv[1:3]
PKG = "custom_components/heatpump_optimizer"
PLANT = '''

def planted_probe(coordinator: "HeatPumpOptimizerCoordinator", a, b, c, d, e, f, g, h, i, j, name):
    """Planted."""
    setattr(a, "planted_field", b)
    left = getattr(c, name)
    right = coordinator._thermal_params
    if left:
        return right
    return (d, e, f, g, h, i, j)
'''
EXPECT = {"computed_attr_access": 1, "reflective_writes": 1, "params_over_10": 1, "coordinator_private_reach": 1, "coord_footprint": None}
with tempfile.TemporaryDirectory() as t:
    root = pathlib.Path(t)
    shutil.copytree(PKG, root / PKG, ignore=shutil.ignore_patterns("__pycache__"))
    p = root / PKG / "boost.py"
    p.write_text(p.read_text() + PLANT)
    r = subprocess.run([sys.executable, ARMS, "one", t], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-800:])
new, old = json.loads(r.stdout), json.load(open(BASE))
me, bad = "boost.py::planted_probe", []
for arm in sorted(new["local"]):
    a, b = old["local"].get(arm, {}), new["local"][arm]
    for k in sorted(set(a) | set(b)):
        if a.get(k, 0) != b.get(k, 0):
            print(f"{arm:32} {k:60} {a.get(k, 0)} -> {b.get(k, 0)}")
            if k != me:
                bad.append((arm, k))
for arm, n in EXPECT.items():
    got = new["local"].get(arm, {}).get(me, 0)
    if not got or (n and got != n):
        bad.append((arm, f"expected {n or 'some'}, read {got}"))
print("vector moved:", {k: (old["vector"][k], v) for k, v in new["vector"].items() if old["vector"][k] != v})
print("size:", new["size"].get(me))
print("PLANT", "FAIL " + str(bad) if bad else "PASS")
sys.exit(bool(bad))
