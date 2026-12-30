"""Worker: one per tree. Reads scenario labels on stdin, solves each with tests/stress.py's build_case."""
import json, os, sys

root = sys.argv[1]
os.chdir(root)
for part in ("custom_components", os.path.join("tests", "hastub"), "tests"):
    sys.path.insert(0, os.path.join(root, part))
out = os.fdopen(os.dup(1), "w")
os.dup2(2, 1)
import stress

combos = {c["label"]: {k: v for k, v in c.items() if k != "label"}
          for c in stress.sweep_combinations()}
import heatpump_optimizer.optimizer as o
assert o.__file__.startswith(root + os.sep), o.__file__
stress.build_case(**combos["winter/2z/dhw"])  # warm-up, not recorded
print("ready", file=out, flush=True)
for line in sys.stdin:
    run = stress.build_case(**combos[line.strip()])
    print(json.dumps({
        "cpu_ms": run["solve_cpu_ms"],
        "evals": run["solver_evals"],
        "steps": run["solver_simulate_steps"],
        "objective": float(run["result"].objective_value),
    }), file=out, flush=True)
