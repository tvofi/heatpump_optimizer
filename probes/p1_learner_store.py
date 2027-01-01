"""F1: the learned emitter strengths of zone groups beside two floors, stored by one version and loaded by another.

    python3 p1_learner_store.py <tree of the release> learn <case> store.json
    python3 p1_learner_store.py <tree of the head> load <case> store.json

Cases: "different" the floors' losses do not add up to the house's own figure, "rounded" they miss it by the
setup's own rounding (0.0001 kW/K), "equal" and "one_zone" the null controls. The true conductances are 0.11 and 0.14 kW/K."""
import json
import sys
from dataclasses import replace

import lib

tree, what, case, out = sys.argv[1:5]
ver = lib.use(tree)
from heatpump_optimizer import emitter_learning as el, emitters as em, zone_answers as za  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402

upper, lower, house = {
    "different": (0.10, 0.12, None), "equal": (0.10, 0.12, 0.22), "rounded": (0.0715, 0.0847, 0.1561),
    "rounded_equal": (0.0715, 0.0847, 0.1562), "one_zone": (None, None, 0.15)}[case]
cfg = {
    "mixing_valve_mode": "manual", "buffer_tank_volume": 300.0, "heat_pump_max_electrical_power": 3.0, "heat_pump_cop_nominal": 4.0,
    "indoor_temp_entity": "sensor.room", "room_temperature_entities": ["sensor.up", "sensor.down"]}
if upper is not None:
    cfg.update({"two_zone_mode": "on", "upper_floor_heat_loss": upper, "lower_floor_heat_loss": lower})
if house is not None:
    cfg["house_heat_loss_coefficient"] = house
if what == "learn":
    cfg["zone_groups"] = za.build_groups(
        [za.ZoneAnswer("Up", ("sensor.up",), "direct", 60.0), za.ZoneAnswer("Down", ("sensor.down",), "direct", 60.0)],
        cfg, ThermalParameters.from_config(cfg))
else:
    cfg = json.load(open(out))["cfg"]
p = ThermalParameters.from_config(cfg)
assert p.nzone_active
lr = el.EmitterLearner()
if what == "learn":
    true = (0.11, 0.14)
    for i in range(48 * 40):
        rooms = (18.0 if (i // 48) % 2 else 21.0, 21.0)
        kw = true[0] * (38.0 - rooms[0]) + true[1] * (38.0 - rooms[1])
        s = el.make_sample(p, i * 0.5, tank_c=42.0, outlet_c=38.0, rooms_c=rooms, outdoor_c=0.0, pump_heat_kw=kw, pump_on=True,
                           has_heat_meter=True, has_outlet=True, separable=(False, False))
        lr.observe(p, s._replace(pump_heat_kw=kw + s.tank_loss_kw))
    json.dump({"cfg": cfg, "raw": lr.as_dict()}, open(out, "w"))
else:
    lr.load(json.load(open(out))["raw"], p, metered=True)
got, ev = lr.in_use(p) if hasattr(lr, "in_use") else (lr.strengths(p), 1.0)
plan = em.zone_conductances(replace(p, emitter_output=got, emitter_evidence=ev))
shown = el._diagnostics_view(lr, p)["zones"]
print(f"{ver:5s} {case:13s} {what:5s} strengths {[round(v, 3) for _, v in got]} plan kW/K {[round(x, 3) for x in plan]} nameplate "
      f"{[round(x, 3) for x in em.zone_conductances(p)]} shown {[(z['source'], z['count']) for z in shown]}")
