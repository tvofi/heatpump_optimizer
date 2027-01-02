"""Every sensor of the integration, built by its own set-up from a real cycle, as the states a card reads. Writes one set per house."""
from lib import *
import re
A = za.ZoneAnswer
OUT = sys.argv[1]
STR = json.load(open(os.path.join(os.path.dirname(integ.__file__), "strings.json")))["entity"]["sensor"]
slug = lambda s: re.sub(r"_+", "_", re.sub(r"[^a-z0-9]+", "_", s.lower())).strip("_")
def clim(t, target, act="idle"):
    return FakeState("heat", attributes={"current_temperature": t, "temperature": target, "hvac_action": act}, last_updated=datetime.now(timezone.utc) - timedelta(minutes=5))
three = (A("Ground floor", ("climate.ground",), "slab", 60.0), A("Bedrooms", ("sensor.bed1", "climate.bed2"), "direct", 40.0), A("Cellar", ("sensor.cellar",), "none", 30.0, day_c=12.0))
said3 = {"climate.ground": clim(21.2, 21.0, "heating"), "sensor.bed1": 17.4, "climate.bed2": clim(17.8, 18.0), "sensor.cellar": 9.6}
NAMES = [("Ground floor", "slab", None), ("Bedrooms", "direct", 19.0), ("Cellar", "none", 12.0), ("Hall", "direct", None), ("Bath", "slab", 23.0), ("Office", "direct", 20.0), ("Garage", "none", 8.0), ("Attic", "direct", 18.0)]
eight = tuple(A(n, (f"sensor.z{i}",), e, 20.0 + 5 * i, day_c=d) for i, (n, e, d) in enumerate(NAMES))
said8 = {f"sensor.z{i}": 21.0 - 1.5 * i for i in range(8)}
VALVE = {"buffer_tank_volume": 300.0, "mixing_valve_mode": "manual", "topology_layout": "single_tank_valve", "dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_tank_temp_entity": "sensor.dhw"}
warm = {"sensor.dhw": FakeState("48", last_updated=datetime.now(timezone.utc) - timedelta(minutes=2))}
HOUSES = {"one": (three[:1], {k: said3[k] for k in ("climate.ground",)}, {}, {}), "three": (three, said3, {}, {}), "three, valve and tanks": (three, said3, VALVE, warm),
          "eight": (eight, said8, {}, {}), "no groups, one floor": ((), {}, {}, {}),
          "no groups, two floors": ((), {}, {"two_zone_enabled": True, "lower_floor_temp_entity": "sensor.low"}, {"sensor.low": FakeState("19.5", last_updated=datetime.now(timezone.utc) - timedelta(minutes=2))})}
out = {}
for name, (ans, said, extra, states) in HOUSES.items():
    c, e = house(ans, said, extra=extra, states=states)
    cycle(c)
    e.runtime_data = c
    got = []
    asyncio.run(sn.async_setup_entry(c.hass, e, lambda ents, *a, **k: got.extend(ents)))
    st = {}
    for ent in got:
        key = getattr(ent, "_attr_translation_key", None) or ent._attr_unique_id.split("_", 1)[1]
        try:
            value, at = ent.native_value, ent.extra_state_attributes or {}
        except Exception as err:  # noqa: BLE001 - named, and the sensor left out
            print(f"   {name}: {key} raises {type(err).__name__} {str(err)[:90]}"); continue
        st["sensor.heat_pump_optimizer_" + slug((STR.get(key) or {}).get("name") or key)] = {"state": "unknown" if value is None else str(value), "attributes": json.loads(json.dumps(at, default=str))}
    out[name] = {"states": st}
    zone_lp = {k: v for k, v in ((c.data.get("learner_progress") or {})).items() if k.startswith("zone_")}
    print(f"{name}: {len(st)} sensors; learner progress of zones {zone_lp}")
json.dump(out, open(OUT, "w"))
