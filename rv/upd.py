"""A store written by v12.0.0 (base tree), loaded by v12.0.0 and by the prototype. write <dir> in the base tree; read <dir> in each.
NULL: base reading its own file."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M, json, asyncio, os
from heatpump_optimizer import emitter_learning as EL, fabric_learning as F
TWO = {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": .08, "lower_floor_heat_loss": .07, "lower_floor_temp_entity": "sensor.lower"}
H = {"one zone": {}, "two zones, heat meter": {**TWO, "heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_thermal_power_entity": "sensor.heat"}, "valve, seeded strength": {"mixing_valve_mode": "smart_write", "mixing_valve_entity": "number.valve"}}
mode, d = sys.argv[1:]
def learn(r):
    for i in range(70): r.cycle(); r.interval(r.hold())
    return r.co._learned
for n, (name, cfg) in enumerate(H.items()):
    f = os.path.join(d, f"u{n}.json")
    if mode == "write":
        L = learn(M.Rig(**cfg)); doc = L.payload()
        if n == 2:
            lr = EL.EmitterLearner(); lr.load(None, L._ports.params(), {"position": .4}); doc["emitter_output"] = lr.as_dict()
        arms = {"as learned": doc, "count 0, refit accepted": {**doc, "house_heat_loss_scale": 1.4, "house_heat_loss_samples": 0}}
        json.dump(arms, open(f, "w"), default=str); continue
    for arm, doc in json.load(open(f)).items():
        r = M.Rig(**cfg); L = r.co._learned
        class S:
            async def async_load(self): return json.loads(json.dumps(doc))
            async def async_save(self, x): self.x = x
            async def async_wait_for_read(self): pass
        L.store = S(); asyncio.run(L.async_load()); out = json.loads(json.dumps(L.payload(), default=str))
        diff = {k: (doc.get(k), out.get(k)) for k in doc if k not in ("updated_at",) and doc.get(k) != out.get(k)}
        e = doc.get("emitter_output") or {}
        print(f"UPDATE {name:24s} {arm:24s} house n={doc['house_heat_loss_samples']}; changed by loading:", {k: str(v)[:110] for k, v in diff.items()} or "nothing", "| emitter count", e.get("count"), "seeded", e.get("seeded_from_evidence"), "in use", L.emitter_learner.in_use(L._ports.params()), "" if not hasattr(F, "taught") else f"taught(count)={F.taught(e.get('count'))}")
