"""The hybrid section #4967 held at 886a83161e (dropped by its merge 8b71c99fff), run against a checkout's product code.

argv <checkout> [old]: `old` puts the one-shot law from before #4967 back first (the checks must then fail).
"""
import subprocess
import sys

root = sys.argv[1]
sys.path[:0] = [root + "/custom_components", root + "/tests/hastub", root + "/tests"]
import numpy as np
from types import SimpleNamespace
from heatpump_optimizer import mixing_valve as _mv, valve_store as vs
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

if sys.argv[2:] == ["old"]:
    vs._step_series_lift = lambda c, flow, tank, floor, kw, loss, cb, dt, s, d: vs.series_lift(
        c, flow, tank, lambda x: vs.tank_bounded_draw(x, kw, loss, cb, tank, floor, dt), s, d)
if not hasattr(vs, "two_zone_uas"):  # main reads the two conductances off the circuits
    vs.two_zone_uas = lambda p: tuple(c.ua for c in vs.emitter_circuits(p))
t = subprocess.run(["git", "-C", root, "show", "886a83161e:tests/features_actuation.py"], capture_output=True, text=True, check=True).stdout
a = t.index("def _hy_water_side(")
b = t.index("\n)\n", t.index("single-zone step: with the tank at return", a)) + 3


class R:
    n = bad = 0

    @classmethod
    def check(cls, name, ok, detail=""):
        cls.n += 1
        cls.bad += not ok
        print("ok  " if ok else "FAIL", name[:110], "" if ok else str(detail)[:300])


src = t[a:b].replace("_hy_ret, 22.0,", "_hy_ret, _Z(22.0),").replace("35.0, 29.96, 0.0, -15.5", "35.0, _Z(29.96), 0.0, -15.5")
import math
from dataclasses import replace
from heatpump_optimizer.thermal_model import WeatherSeries

g = {"_hy_math": math, "_hy_replace": replace, "_hy_vs": vs, "_hy_WS": WeatherSeries, "R": R, "np": np, "SimpleNamespace": SimpleNamespace, "_mv": _mv, "ThermalModel": ThermalModel, "ThermalParameters": ThermalParameters, "ThermalState": ThermalState, "_Z": lambda z: [z]}
real = vs.single_valve_rates


def rates(p, tank, slabs, *a, **k):  # main takes and returns a list of slabs
    q, *rest = real(p, tank, slabs if isinstance(slabs, list) else [slabs], *a, **k)
    return (q[0], *rest)


vs.single_valve_rates = rates
exec(compile(src, "886a83161e-hybrid-section", "exec"), g)
print(R.n, "checks,", R.bad, "failed")
