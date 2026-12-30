"""Supplement to part 1: one reading of every sweep scenario of one tree, by that tree's own stress.py functions."""
import json, os, sys
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
import stress as S

table = S.load_budget_table()
cal = S.Calibration(S.CALIBRATION_WINDOW)
cal.warm_up()
combos = [dict(c) for c in S.sweep_combinations()]
S.build_case(**{k: v for k, v in combos[0].items() if k != "label"})  # discarded: first-solve costs
out = {}
for c in combos:
    label = c.pop("label")
    cal.sample()
    unit = cal.unit_ms
    run = S.build_case(**c)
    out[label] = dict(ratio=run["solve_cpu_ms"] / unit, cpu_ms=run["solve_cpu_ms"], unit_ms=unit,
                      recorded=S.scenario_recorded_ratio(label, table), limit=S.scenario_budget(label, table))
print("JSON " + json.dumps(dict(arch=S.live_blas_arch(), scen=out)))
