"""Free-running, 45 s: a FIRST step on fresh parameters while another thread deep-copies them (the step adds the stamp's key once)."""
import sys; from common import *; load(sys.argv[1])
import threading, collections, time
from heatpump_optimizer.thermal_model import ThermalModel
sys.setswitchinterval(1e-6); H, mk, S = next(houses()); c = collections.Counter(); end = time.time() + 45
while time.time() < end:
    p = mk(); m = ThermalModel(p); go = threading.Event()
    def cp():
        go.set()
        for _ in range(3):
            c["copies"] += 1
            try: copy.deepcopy(p)
            except RuntimeError as e: c[str(e)] += 1
    t = threading.Thread(target=cp); t.start(); go.wait(); m.simulate_step(S, 5.0, 0.0); c["first steps"] += 1; t.join()
print(sys.argv[1].rsplit("/", 1)[1], dict(c))
