#!/usr/bin/env python3
"""ADR-R12-053's fitness functions 1-4 on one tree: call sites of each step the two solve paths share.

  python3 fitness.py ROOT   -> one line per step; RESULT shared=<n>, 0 when each has one site
A step is looked for outside its own definition and outside the readers that are no solve path."""
import ast, sys
from pathlib import Path

STEPS = {"baseline": "_compute_baseline_power", "settlement": "_settle_horizon", "fuel cost": "_planned_fuel_sek",
         "objectives": "_solve_objectives", "anticipation": "_anticipatory_weights", "anchor": "_start_anchor",
         "result": "_build_result", "zone walk": "_zone_walk"}
NOT_A_PATH = {"reference_day", "_start_anchor"}
tree = ast.parse((Path(sys.argv[1]) / "custom_components/heatpump_optimizer/optimizer.py").read_text())
sites = {k: [] for k in [*STEPS, "saving"]}
for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
    for n in ast.walk(fn):
        if isinstance(n, ast.Call) and fn.name not in NOT_A_PATH:
            name = getattr(n.func, "attr", getattr(n.func, "id", None))
            for k, v in STEPS.items():
                if name == v: sites[k].append(fn.name)
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "savings": sites["saving"].append(fn.name)
assert all(sites.values()), f"REFUSE: no site for {[k for k, v in sites.items() if not v]}"
for k, v in sites.items(): print(f"{k}: {len(v)} {sorted(v)}")
print(f"RESULT shared={sum(len(v) > 1 for v in sites.values())}")
