"""Zones, hot water before it is asked, and the cost of one reading."""
import harness, runpy, os, sys, time
ns = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "i1.py")); c, R = ns["c"], ns["R"]
def show(n, cfg): print(f"{n:52}", [(r.gain, r.key) for r in R.missing(cfg)])
G = [{"label": "A", "area_m2": 60, "rooms": ["sensor.a"]}, {"label": "B", "area_m2": 60, "rooms": []}]
from heatpump_optimizer import zone_groups as Z
import inspect
print([n for n in dir(Z) if "read" in n.lower()], [n for n in dir(c) if "ZONE_GROUP" in n])
for dhw in ({}, {"dhw_enabled": True}, {"dhw_enabled": False}): show(f"nothing else, {dhw}", dhw)
t = time.process_time()
for _ in range(200): R.missing(ns["homes"]["switch+setpoint"])
print("one reading, ms", round((time.process_time() - t) * 5, 2))
