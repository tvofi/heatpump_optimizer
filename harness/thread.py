"""An edit by another thread inside each window of _PreparedPlant.__init__, made deterministic; then free-running threads."""
import sys; from common import *; load(sys.argv[1])
import threading, inspect
from heatpump_optimizer.thermal_model import ThermalModel
from heatpump_optimizer import zone_physics as zp
real = copy.deepcopy
def run(where, fld):
    p = mk(); m = ThermalModel(p); hit = []
    def dc(x, *a):
        if x is p and not hit and where == "before copy": hit.append(1); setattr(p, fld, getattr(p, fld) * 1.6)
        r = real(x, *a)
        if x is p and not hit and where == "after copy": hit.append(1); setattr(p, fld, getattr(p, fld) * 1.6)
        return r
    class C: deepcopy = staticmethod(dc); copy = staticmethod(copy.copy); replace = getattr(copy, "replace", None)
    zp.copy = C
    try: m.simulate_step(STATE, 1.0, 0.0)
    finally: zp.copy = copy
    f = ThermalModel(real(p)); return bool(hit), out(m, STATE, False) == out(f, STATE, False)
for H, mk, STATE in houses():
    for w in ("before copy", "after copy"):
        r = {f: run(w, f) for f in ("buffer_max_temp", "buffer_tank_volume", "buffer_tank_heat_loss", "slab_heat_transfer", "radiator_power_fraction", "max_electrical_power", "tank_room_temp", "buffer_cooling_rate")}
        print(H, w, "edited", all(a for a, _ in r.values()), "stale after:", [f for f, (_, ok) in r.items() if not ok])
sys.setswitchinterval(1e-6); H, mk, STATE = next(houses()); stale = 0
for rnd in range(300):
    p = mk(); m = ThermalModel(p)
    t = threading.Thread(target=lambda: [setattr(p, "slab_heat_transfer", 0.5 + 0.01 * i) or setattr(p, "buffer_tank_volume", 30.0 + i) for i in range(40)]); t.start()
    while t.is_alive(): m.simulate_step(STATE, 5.0, 0.0)
    t.join(); stale += out(m, STATE, False, STEPS[:1]) != out(ThermalModel(real(p)), STATE, False, STEPS[:1])
print("free-running rounds 300 stale at rest", stale)
