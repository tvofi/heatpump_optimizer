"""Free-running: one thread assigns a field of a shared set of parameters, one steps. Exceptions and stale-at-rest counted."""
import sys; from common import *; load(sys.argv[1])
import threading, collections
from heatpump_optimizer.thermal_model import ThermalModel
sys.setswitchinterval(1e-6); H, mk, S = next(houses()); c = collections.Counter()
import time; end = time.time() + 45
while time.time() < end:
    c["rounds"] += 1; p = mk(); m = ThermalModel(p); m.simulate_step(S, 5.0, 0.0)
    t = threading.Thread(target=lambda: [setattr(p, "buffer_tank_volume", 30.0 + i) for i in range(60)]); t.start()
    while t.is_alive():
        c["steps"] += 1
        try: m.simulate_step(S, 5.0, 0.0)
        except RuntimeError as e: c[str(e)] += 1
    t.join(); c["stale at rest"] += out(m, S, False, STEPS[:1]) != out(ThermalModel(copy.deepcopy(p)), S, False, STEPS[:1])
print(sys.argv[1].rsplit("/", 1)[1], dict(c))
