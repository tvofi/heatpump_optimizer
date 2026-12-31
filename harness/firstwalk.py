"""Deterministic: a deep copy of the parameters is half way through their __dict__ when another user of them makes a step.
'first': the parameters were never stepped; 'later': stepped before; 'assigned': stepped, and the walk is met by an assignment."""
import sys; from common import *; load(sys.argv[1])
from heatpump_optimizer.thermal_model import ThermalModel
class Meet(list):
    act = None
    def __deepcopy__(self, memo):
        a, Meet.act = Meet.act, None
        if a: a()
        return list(self)
for H, mk, S in houses():
    r = {}
    for k in ("first", "later", "assigned"):
        p = mk(); p.internal_gains_profile = Meet([0.1] * 24); m = ThermalModel(p)
        if k != "first": m.simulate_step(S, 1.0, 0.0)
        before = set(p.__dict__); Meet.act = (lambda: m.simulate_step(S, 5.0, 0.0)) if k != "assigned" else (lambda: setattr(p, "slab_heat_transfer", 0.77))
        try: copy.deepcopy(p); r[k] = "ok"
        except RuntimeError: r[k] = "RuntimeError"
        r[k] += " +" + ",".join(sorted(set(p.__dict__) - before)) + " -" + ",".join(sorted(before - set(p.__dict__)))
    print(H, r)
