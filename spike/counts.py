"""The count rule (one function, `taught`): each learned value that has a count, stored odd with count 0, 1 or none. Prints what loads.
NULL: count 1 and no count load as stored. COMMAND: PYTHONPATH=tests/hastub python3 counts.py"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M
from heatpump_optimizer import zone_learning as Z, dhw_learning as D
TWO = {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": .08, "lower_floor_heat_loss": .07, "lower_floor_temp_entity": "sensor.lower"}
def scalar(key, count, odd, read):
    out = []
    for n in (0, 1, None):
        r = M.Rig(**TWO); L = r.co._learned
        L._load_scalars({key: odd, **({} if n is None else {count: n})}); out.append(round(float(read(L)), 4))
    print(f"COUNT {key} odd={odd} zero={out[0]} one={out[1]} absent={out[2]}")
scalar("house_heat_loss_scale", "house_heat_loss_samples", 1.4, lambda L: L.house_heat_loss_scale)
scalar("lower_floor_loss_ratio", "lower_floor_loss_samples", 1.3, lambda L: L.splits[__import__("heatpump_optimizer.thermal_learning", fromlist=["x"]).LOWER].ratio)
scalar("cop_scale", "cop_samples", 1.2, lambda L: L.cop_scale)
scalar("buffer_cooling_rate", "buffer_cooling_samples", 0.9, lambda L: L.buffer_cooling_rate)
class P: dhw_cooling_rate = 0.5; dhw_tank_volume = 200.0
for label, extra in (("no anchor", {}), ("anchor", {"cooling_configured": 0.5, "cooling_tank_volume": 200.0})):
    out = []
    for n in (0, 1, None):
        s = D.StandbyCooling(lambda: P, lambda **k: None, None); s.load({"cooling_rate": 0.8, **extra, **({} if n is None else {"cooling_samples": n})}); out.append(s.rate)
    print(f"COUNT hot-water cooling_rate ({label}) odd=0.8 zero={out[0]} one={out[1]} absent={out[2]}")
r = M.Rig(); r.co._learned._load_folds({"capacity_envelope": {"0": [6.0, 0]}}); print("COUNT capacity_envelope, count 0 is a measured floor:", dict(r.co._learned.capacity_envelope))
# The one record asked for something else: an emitter strength seeded from the older store has count 0 by design and is asked for its seed.
from heatpump_optimizer import emitter_learning as EL, fabric_learning as F
ask = getattr(F, "taught", lambda n: n != 0)
def emitter(label, seed):
    p = M.Rig(mixing_valve_mode="smart_write", mixing_valve_entity="number.valve").co._learned._ports.params()
    a = EL.EmitterLearner(); a.load(None, p, {"position": .4} if seed else None); doc = a.as_dict()
    b = EL.EmitterLearner(); b.load(doc, p); used, _ = b.in_use(p)
    print(f"COUNT emitter record ({label}) count={doc['count']}: loads in use {[round(v, 3) for _, v in used] or 'nothing'}; asked by count alone {bool(ask(doc['count']))}, by count or seed {bool(ask(doc['count']) or doc['seeded_from_evidence'])}")
emitter("seeded", True); emitter("null: never seeded", False)
