"""One planted fault per new line, each judged by the hot-water block of tests/features_model.py cut out as it stands (the reviewer's slice)."""
import subprocess, sys, os, shutil, concurrent.futures as cf
H = os.path.expanduser("~"); D = "custom_components/heatpump_optimizer/dhw_charges.py"; S = "custom_components/heatpump_optimizer/setup_history.py"
M = {
 "none": (D, "", ""),
 "known-shifted": (D, "temps[:step + 1] = known[:step + 1]", "temps[:step + 1] = known[:1]"),
 "known-default": (D, "known: Sequence[float] = (store[1],)", "known: Sequence[float] = (store[1] + 1.0,)"),
 "walk-from-0": (D, "planner._dhw_extend_temps(temps, step, trial", "planner._dhw_extend_temps(temps, 0, trial"),
 "walk-no-humidity": (D, "ctx.outdoor_temps, store[2], ctx.dt, ctx.humidity)\n        return temps", "ctx.outdoor_temps, store[2], ctx.dt, None)\n        return temps"),
 "may-charge-true": (D, "return bool(startable_steps(trial, temps, start_below, charge_running)[hour])", "return True"),
 "forced-off-not-passed": (D, "ctx.p_dhw_max, forced_off)\n\n\n", "ctx.p_dhw_max, None)\n\n\n"),
 "forced-off-ignored": (D, " or (forced_off is not None and forced_off[hour])", ""),
 "fits-whole-plan": (D, "walk(trial[:hour + 1], temps, step)", "walk(trial, temps, step)"),
 "fits-from-0": (D, "walk(trial[:hour + 1], temps, step)", "walk(trial[:hour + 1])"),
 "fits-one-late": (D, "walk(trial[:hour + 1], temps, step)", "walk(trial[:hour + 1], temps, min(step + 1, hour))"),
 "before-walk-dropped": (D, "        temps = walk(trial[:hour], temps, before)\n", ""),
 "before-walk-whole": (D, "temps = walk(trial[:hour], temps, before)", "temps = walk(trial, temps, before)"),
 "search-not-on-held": (D, "_hold_hour(plan, walk, held, int(hour)", "_hold_hour(plan, walk, first, int(hour)"),
 "trial-from-0": (D, "walk(trial, held, int(np.argmax(trial != plan)))", "walk(trial)"),
 "trial-from-hour": (D, "walk(trial, held, int(np.argmax(trial != plan)))", "walk(trial, held, int(hour))"),
 "trial-one-late": (D, "int(np.argmax(trial != plan))", "int(np.argmax(trial != plan)) + 1"),
 "held-not-kept": (D, "plan, held, short, least_short = trial, temps, left,", "plan, short, least_short = trial, left,"),
 "combi-not-cleared": (S, '"combi_store_direct_slab", ', ""),
}
def build(name):
    t = f"{H}/m/{name}"; shutil.rmtree(t, ignore_errors=True)
    subprocess.run(["git", "worktree", "prune"], cwd=f"{H}/w/head"); os.makedirs(t)
    p = subprocess.run(f"git archive HEAD custom_components tests dev tools docs README.md | tar -x -C {t}", shell=True, cwd=f"{H}/w/head", check=True)
    f, a, b = M[name]; s = open(f"{t}/{f}").read()
    if a:
        assert s.count(a) == 1, (name, s.count(a)); s = s.replace(a, b)
    if name == "search-not-on-held":
        s = s.replace("    held = walk(plan)\n", "    held = walk(plan)\n    first = held\n")
    open(f"{t}/{f}", "w").write(s)
    if name == "none" or f == D:
        L = open(f"{t}/tests/features_model.py").read().split("\n")
        i = next(k for k, l in enumerate(L) if l.startswith("def _gwy_solve")); i0 = i
        while not L[i0].startswith("from heatpump_optimizer.optimizer import HeatPumpOptimizer"): i0 -= 1
        j = next(k for k, l in enumerate(L) if l.startswith("_gwy_cap_m = "))
        head = '''import sys, os
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from datetime import UTC, datetime, timedelta
from dataclasses import replace
from unittest import mock
import numpy as np
from harness import Results
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
R = Results("slice")
'''
        open(f"{t}/tests/slice.py", "w").write(head + "\n".join(L[i0:j]) + "\nprint('SLICE END')\n")
    return t
def run(name):
    t = build(name); cmd = "tests/setup_check.py" if M[name][0] == S else "tests/slice.py"
    r = subprocess.run([sys.executable, cmd], cwd=t, capture_output=True, text=True, env={**os.environ, "PYTHONPATH": "tests/hastub", "OPENBLAS_NUM_THREADS": "1"}, timeout=1500)
    bad = [l.strip()[:170] for l in (r.stdout + r.stderr).split("\n") if "FAIL" in l or "Error" in l]
    return name, r.returncode, "SLICE END" in r.stdout, len(bad), bad[:3]
os.makedirs(f"{H}/m", exist_ok=True)
names = sys.argv[1:] or list(M)
with cf.ThreadPoolExecutor(int(os.environ.get("J", 2))) as ex:
    for r in ex.map(run, names): print(r, flush=True)
