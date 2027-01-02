"""Set the teaching aside at a verdict, put it back at Ignore, by the product's own restore path and LEARNERS rows; no list of its own.
Every row of the indoor sensor is planted. COMMAND (a patched tree's root): PYTHONPATH=tests/hastub python3 aside.py"""
import json
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M
from heatpump_optimizer import fabric_learning as F

KEY = "indoor_temp_entity"
r = M.Rig(); co = r.co; L = co._learned; Tracker = type(co._accuracy)
for h in range(48):
    r.cycle(); r.interval(2.0)
plain = lambda x: json.loads(json.dumps(x, default=str))
rows = [k for row in F.LEARNERS.values() if KEY in row.fitted for k in row.keys]
counts = {"house_heat_loss_scale": "house_heat_loss_samples"}
thermal = [k for k in rows if "/" not in k]; thermal += [counts[k] for k in thermal if k in counts]; band = [k.split("/")[1] for k in rows if "/" in k]


def live():
    return plain(L.payload()), plain(co._accuracy.as_dict())


def begin(record):
    """The first beginning keeps what it takes out; a later one takes out and keeps nothing."""
    t, a = live()
    record.setdefault("aside", {"thermal_learning": {k: t[k] for k in thermal if k in t}, "accuracy": {k: a[k] for k in band if k in a}})
    doc = dict(t); doc["heat_loss_zone_entities"] = {**doc["heat_loss_zone_entities"], KEY: "sensor.other"}
    co._apply_learner_payloads({"thermal_learning": doc}); L.vent_cusum = M.Rig().co._learned.vent_cusum
    co._accuracy = Tracker.from_dict({k: v for k, v in co._accuracy.as_dict().items() if k not in band})


def put_back(record):
    t, _ = live(); co._apply_learner_payloads({"thermal_learning": {**t, **record["aside"]["thermal_learning"]}})
    L.vent_cusum.load(record["aside"]["thermal_learning"]["vent_cusum"])
    co._accuracy = Tracker.from_dict({**co._accuracy.as_dict(), **record["aside"]["accuracy"]})


for k, v in vars(L.vent_cusum).items():
    if isinstance(v, float): setattr(L.vent_cusum, k, 0.37)
L.curve_learner.bias = -.6; L.internal_gains_profile = [.5] * 24; L.house_heat_loss_scale = 1.3; L.house_heat_loss_samples = 400
for k in L.solar_aperture: L.solar_aperture[k] = 1.7
co._accuracy = Tracker.from_dict({**co._accuracy.as_dict(), "lead_sigma": {"6": .4}, "lead_counts": {"6": 30}, "drift_days": [["2026-12-20", .4, 20]]})
t0, a0 = live(); record = {}
print("rows of", KEY, rows, "| band now:", {k: str(a0.get(k))[:60] for k in band})
begin(record); t1, a1 = live()
print("after the verdict, rows that did not move:", [k for k in thermal if not t1.get(k) != t0.get(k)] + [k for k in band if not a1.get(k) != a0.get(k)])
print("other keys moved:", [k for k in t0 if k not in thermal and t0[k] != t1.get(k)] + [k for k in a0 if k not in band and a0[k] != a1.get(k)])
first = plain(record); L.cop_samples = 99; begin(record); print("a second beginning changes what was kept:", plain(record) != first)
put_back(plain(record)); t2, a2 = live()
print("after Ignore, rows not as before:", [(k, str(t0.get(k))[:60], str(t2.get(k))[:60]) for k in thermal if t2.get(k) != t0.get(k)] + [k for k in band if a2.get(k) != a0.get(k)], "| learned meanwhile, kept: cop_samples", L.cop_samples)
