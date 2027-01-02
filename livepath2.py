"""Planted teaching on every thermal row of the indoor sensor, then the product's restore path as a live void."""
import json, sys
sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M
from heatpump_optimizer import fabric_learning as F
r = M.Rig(); co = r.co; L = co._learned
for h in range(48):
    r.cycle(); r.interval(2.0)
plain = lambda x: json.loads(json.dumps(x, default=str, sort_keys=True))
start = plain(L.payload())
def plant_cusum():
    for k, v in vars(L.vent_cusum).items():
        if isinstance(v, float): setattr(L.vent_cusum, k, 0.37)
plant_cusum()
L.curve_learner.bias = 0.6
for k in L.solar_aperture: L.solar_aperture[k] = 1.7
L.internal_gains_profile = [0.5] * 24
L.adopt_house(1.3, 50.0) if False else setattr(L, "house_heat_loss_scale", 1.3); L.house_heat_loss_samples = 400
taught = plain(L.payload()); rows = ["house_heat_loss_scale", "house_heat_loss_samples", "vent_cusum", "internal_gains_profile", "solar_aperture", "curve_learner", "emitter_output", "emitter_evidence"]
print("taught:", {k: str(taught.get(k))[:70] for k in rows})
now = F.learner_entities(getattr(co, "_ctx", co)._config); was = {**now, "indoor_temp_entity": "sensor.other"}
L.restore(F.without_swapped(L.payload(), was, now)); a = plain(L.payload())
print("after the restore path, as a replaced sensor is handled there:", {k: str(a.get(k))[:70] for k in rows})
plant_cusum(); L.curve_learner.bias = 0.6; L.internal_gains_profile = [0.5] * 24
for k in L.solar_aperture: L.solar_aperture[k] = 1.7
L.house_heat_loss_scale = 1.3; L.house_heat_loss_samples = 400
L._void([F.HEAT_LOSS_LEARNERS[0]], [], "swings with the heating"); b = plain(L.payload())
print("after _void alone:", {k: str(b.get(k))[:70] for k in rows})
plant_cusum(); L.curve_learner.bias = 0.6; L.internal_gains_profile = [0.5] * 24
for k in L.solar_aperture: L.solar_aperture[k] = 1.7
L.house_heat_loss_scale = 1.3; L.house_heat_loss_samples = 400; L.cop_samples = 77; L.buffer_cooling_samples = 5
acc = plain(co._accuracy.as_dict()); th = plain(L.payload()); doc = dict(L.payload()); doc["heat_loss_zone_entities"] = {**doc["heat_loss_zone_entities"], "indoor_temp_entity": "sensor.other"}
since = co._accuracy.evidence_since; co._apply_learner_payloads({"thermal_learning": doc}); c = plain(L.payload())
print("the live document through _apply_learner_payloads with the sensor's id changed:", {k: str(c.get(k))[:50] for k in rows})
print("evidence date", since, "->", co._accuracy.evidence_since, "| other keys changed:", [k for k in th if k not in rows and th[k] != c.get(k)], "| accuracy rows there:", [k for k in ("lead_sigma", "lead_counts", "lead_pending", "drift_days") if k in acc], "touched:", [k for k in acc if k != "evidence_since" and plain(co._accuracy.as_dict()).get(k) != acc[k]])
