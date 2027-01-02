"""Round 2's set-aside (its own aside.py steps) through what it did not run. COMMAND (root of the merged predecessor with the prototype):
PYTHONPATH=tests/hastub PYTHONHASHSEED=0 python3 aside2.py edit | moved <days> | swap"""
import json, sys
sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import numpy as np
import m3_learner_freeze as M
from heatpump_optimizer import fabric_learning as F
KEY = "indoor_temp_entity"; plain = lambda x: json.loads(json.dumps(x, default=str))
rows = [k for row in F.LEARNERS.values() if KEY in row.fitted for k in row.keys]
thermal = [k for k in rows if "/" not in k] + ["house_heat_loss_samples"]


def begin(co, rec):
    t = plain(co._learned.payload()); rec.setdefault("aside", {k: t[k] for k in thermal if k in t})
    doc = dict(t); doc["heat_loss_zone_entities"] = {**doc["heat_loss_zone_entities"], KEY: "sensor.other"}; co._apply_learner_payloads({"thermal_learning": doc})


def put_back(co, rec, extra=()):
    t = plain(co._learned.payload()); co._apply_learner_payloads({"thermal_learning": {**t, **rec["aside"], **dict(extra)}})


def loss(co):
    p = co._ctx._thermal_params; L = co._learned
    return f"scale {L.house_heat_loss_scale:.3f} x entered {p.heat_loss_coefficient:.4f} = {L.house_heat_loss_scale * p.heat_loss_coefficient:.4f} kW/K, samples {L.house_heat_loss_samples}"


def day(r, rng):
    order = np.argsort(rng.random(24))
    for h in range(48):
        r.cycle()
        if h % 2 == 0: p = float(np.clip(r.hold() * 2, 0, 5.)) if order[h // 2] < 12 else 0.
        r.interval(p)


mode = sys.argv[1]; r = M.Rig(); co = r.co; L = co._learned; rng = np.random.default_rng(5)
for h in range(6): r.cycle(); r.interval(2.0)
base = co._ctx._thermal_params.heat_loss_coefficient
if mode == "edit":      # the owner corrects the entered loss while the verdict stands
    L.house_heat_loss_scale = 1.35; L.house_heat_loss_samples = 700; print("learned:", loss(co)); rec = {}; begin(co, rec); print("verdict:", loss(co)); doc = plain(L.payload()); anchors = {k: v for k, v in doc.items() if "anchor" in k and "loss" in k}
    for name, extra in (("as the note puts it back", ()), ("with the anchors it was taken under", anchors)):
        r2 = M.Rig(house_heat_loss_coefficient=round(base * 1.35, 4)); r2.cycle(); c2 = r2.co; c2._apply_learner_payloads({"thermal_learning": doc}); print("  entered loss raised 1.35 times:", loss(c2)); put_back(c2, rec, extra); print(f"  Ignore, {name}:", loss(c2), "| truth", round(base * 1.35, 4))
if mode == "moved":     # a true verdict, the sensor moved, learned well, a later false verdict, Ignore
    L.house_heat_loss_scale = 1.785; L.house_heat_loss_samples = 400; rec = {}; begin(co, rec); trace = []
    for d in range(int(sys.argv[2])): day(r, rng)
    print("moved, learned anew:", loss(co)); begin(co, rec); put_back(co, rec); print("later verdict, Ignore:", loss(co), flush=True)
    for d in range(int(sys.argv[2])): day(r, rng); trace.append(round(L.house_heat_loss_scale, 3))
    print("scale by day after that, true 1.0:", trace)
if mode == "swap":      # the rows left unproven: real content, then out and back; and another sensor of the row swapped in between
    t = plain(L.payload()); print("emitter rows:", {k: t.get(k) for k in ("emitter_output", "emitter_evidence")}); a = co._accuracy; print("pending", len(a.lead_pending), "drift", a.drift.as_dict())
    L.internal_gains_profile = [.5] * 24; rec = {}; begin(co, rec); ids = t["heat_loss_zone_entities"]
    now = {**CFG, "outdoor_temp_entity": "sensor.outdoor2"} if (CFG := M.CFG) else None
    r2 = M.Rig(outdoor_temp_entity="sensor.outdoor2"); r2.co.hass.states.set("sensor.outdoor2", M.FakeState("-1", last_updated=r2.t, unit="°C")); c2 = r2.co; c2._apply_learner_payloads({"thermal_learning": plain(L.payload())}); put_back(c2, rec)
    print("outdoor sensor replaced while the verdict stood, then Ignore: gains back:", c2._learned.internal_gains_profile is not None, "| the product's own rule for a stored copy of those ids:", F.without_swapped({"internal_gains_profile": [1]}, ids, {**ids, "outdoor_temp_entity": "sensor.outdoor2"}))
