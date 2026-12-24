"""D7-s2-01: of 78 nights whose COP, outdoor temperature or free heat differs from what the experiment is told,
how many adopt a heat loss more than 10 % wrong. The finder's harness is not on origin; the axes here are this
note's own. From the repository root: PYTHONPATH=tests/hastub:custom_components:tests python3 <this file> [--bar 1.5]
The house, the plant and the night are tests/features.py's own _z1524_run, taken from its source."""
import ast, sys, types, itertools, json, os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(v, "1")
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import numpy as np
sys.path[:0] = ["tests/hastub", "custom_components", "tests"]
from heatpump_optimizer import const, presets, sysid as S
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from stress import BUILDINGS
from profiles import house as _grad_house
SRC = open("tests/features.py").read(); T = ast.parse(SRC)
ns = dict(np=np, datetime=datetime, timedelta=timedelta, timezone=timezone, _z1524_replace=replace, _const922=const,
    presets=presets, _SysIdModule=S, Coord=Coord, EntryConfig=EntryConfig, ThermalModel=ThermalModel, HousePlant=S.HousePlant,
    _grad_house=_grad_house, ThermalParameters=ThermalParameters, ThermalState=ThermalState, _b942=BUILDINGS, _NS=types.SimpleNamespace, const=const)
want = {"_z1524_night", "_z1524_learned", "_z1524_run"}
for n in T.body:
    nm = getattr(n, "name", None) or (n.targets[0].id if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) else None)
    if nm in want: exec(compile(ast.Module([n], []), "features", "exec"), ns)
AX = [("cop_ratio", m) for m in (.85, .9, .95, 1.05, 1.1, 1.15)] + [("outdoor_bias", m) for m in (-1., -.5, .5, 1.)] + [("true_gains", m) for m in (-.4, .4, .8)]
def one(a):
    name, zone, (ax, m) = a
    d, _, why = ns["_z1524_run"](name, zone, **{ax: m})
    return name, zone, ax, m, d.admit, d.scale, d.weight, why
if __name__ == "__main__":
    if "--bar" in sys.argv: S.UA_ADOPTION_HALFWIDTH_BAR = float(np.log(float(sys.argv[-1])))
    if "--cop-sd" in sys.argv: S.COP_PRIOR_LOG_SD = float(sys.argv[-1])
    if "--gains-sd" in sys.argv: S.SLAB_INTERCEPT_PRIOR_SD_KW = float(sys.argv[-1])
    cells = list(itertools.product(BUILDINGS, (False, True), AX))
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "2")), __import__("multiprocessing").get_context("fork")) as ex: R = list(ex.map(one, cells))
    bad = [r for r in R if r[4] and abs(r[5] - 1) > .10]
    for r in bad: print("BAD %-12s two_zone=%d %-12s %+.2f scale %.3f weight %.2f" % (r[0], r[1], r[2], r[3], r[5], r[6]))
    null = [one((n, z, ("cop_ratio", 1.0))) for n in BUILDINGS for z in (False, True)]
    print("NULL told truly: admitted", sum(r[4] for r in null), "of", len(null), "weights", [round(r[6], 2) for r in null])
    for cap in (1.0, 0.5): print("APPLIED cap", cap, "nights above 10 %:", sum(abs(r[5]-1)*min(r[6], cap) > .10 for r in bad))
    print("RESULT nights", len(R), "admitted", sum(r[4] for r in R), "admitted_above_10pct", len(bad), "worst_applied %.3f" % max([abs(r[5]-1)*r[6] for r in bad] or [0]))
