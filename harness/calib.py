"""calib.py TREE HOUSE: the efficiency and the emitters the tree plans with, to set the plant beside them."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); tree, house = sys.argv[1:3]; os.chdir(tree); sys.path[:0] = [HERE, "tests", "tests/hastub", "custom_components"]
from datetime import datetime
import settings
from houses import HOUSES
from heatpump_optimizer import thermal_model as TM
_, p = settings.received(HOUSES[house][0], datetime(2026, 1, 15)); m = TM.ThermalModel(p)
def t(f):
    try: return round(float(f()), 2)
    except Exception as e: return type(e).__name__ + str(e)[:60]
print(os.path.basename(tree), house, "space cop", {o: t(lambda: m.compute_cop(o)) for o in (-12, -10, 0, 7)}, "| hot cop", {(o, w): t(lambda: m.compute_cop_dhw(o, w)) for o in (-10, 7) for w in (30, 40, 48)},
      "| cooling kW/K", t(lambda: p.buffer_tank_heat_loss_coefficient), "gains", p.internal_gains, "emitter", {k: str(getattr(p, k))[:40] for k in dir(p) if "emitter" in k and not k.startswith("_") and not callable(getattr(p, k))})
