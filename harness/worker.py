"""One process: the six scenarios of one tree, by that tree's own stress.py functions."""
import json, os, sys
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
import stress as S

LABELS = ["shoulder/1z/space", "flat/1z/dhw", "light_new/winter",
          "heavy_old/winter", "shoulder/cycle", "typical_slab/winter"]
combos = {c["label"]: {k: v for k, v in c.items() if k != "label"} for c in S.sweep_combinations()}
table = S.load_budget_table()
cal = S.Calibration(S.CALIBRATION_WINDOW)
cal.warm_up()
S.build_case(**combos[LABELS[0]])  # discarded: first-solve costs
out = {}
for label in LABELS:
    sample = cal.sample()
    unit = cal.unit_ms
    run = S.build_case(**combos[label])
    out[label] = dict(
        ratio=run["solve_cpu_ms"] / unit, cpu_ms=run["solve_cpu_ms"], unit_ms=unit,
        ref_ms=sample, evals=int(run["solver_evals"]), steps=int(run["solver_simulate_steps"]),
        objective=float(run["result"].objective_value),
        recorded=S.scenario_recorded_ratio(label, table), limit=S.scenario_budget(label, table))
print("JSON " + json.dumps(dict(arch=S.live_blas_arch(), scen=out)))
