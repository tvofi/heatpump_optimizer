# (g2) probe: shoulder/tariff+pv+cycle committed solve evals, softplus vs hard hinge,
# at widths given on argv (default 0.002). Run from the worktree's tests/ dir.
import os, sys
sys.path.insert(0, os.getcwd())
import stress
from stress import build_case, sweep_combinations, optimizer_module
c = next(dict(c) for c in sweep_combinations() if c["label"] == "shoulder/tariff+pv+cycle"); c.pop("label")
orig = optimizer_module.DESCENT_HINGE_KW
optimizer_module.DESCENT_HINGE_KW = None
hard = build_case(**c)["solver_evals"]
out = [f"hard={hard}"]
for w in (sys.argv[1:] or ["0.002"]):
    optimizer_module.DESCENT_HINGE_KW = float(w)
    s = build_case(**c)["solver_evals"]
    out.append(f"w={w} soft={s} ratio={s/hard:.3f} pass0.9={0 < s <= 0.9*hard}")
optimizer_module.DESCENT_HINGE_KW = orig
print(os.environ.get("OPENBLAS_CORETYPE"), " ".join(out))
