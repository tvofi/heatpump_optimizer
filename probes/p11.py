"""The zone rows and series of form-made zones over the kinds of house: each row and value sound, one per zone, in the layout's order. Writes the states for the card."""
from lib import *
import math, time
A = za.ZoneAnswer
OUT = sys.argv[1]
NAMES = [("Ground floor", "slab", None), ("Bedrooms", "direct", 19.0), ("Cellar", "none", 12.0), ("Hall", "direct", None),
         ("Bath", "slab", 23.0), ("Office", "direct", 20.0), ("Garage", "none", 8.0), ("Attic", "direct", 18.0)]
WOOD = {"wood_furnace_enabled": True, "wood_tank_volume": 800.0, "wood_tank_top_entity": "sensor.wood_top", "buffer_tank_volume": 300.0}
HOUSES = {
    "no tank": ({}, {}),
    "buffer and hot water": ({"buffer_tank_volume": 300.0, "dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_tank_temp_entity": "sensor.dhw"}, {"sensor.dhw": "48"}),
    "valve": ({"buffer_tank_volume": 300.0, "mixing_valve_mode": "manual", "topology_layout": "single_tank_valve"}, {}),
    "valve, slab direct": ({"buffer_tank_volume": 300.0, "mixing_valve_mode": "manual", "topology_layout": "valve_upper_direct_slab"}, {}),
    "wood tank": ({**WOOD, "mixing_valve_mode": "manual", "topology_layout": "two_tank_4way"}, {"sensor.wood_top": "70"}),
    "no indoor sensor": ({}, {}),
    "indoor sensor silent": ({}, {"sensor.indoor": "unavailable"}),
}
def sound(v):
    return isinstance(v, (int, float)) and math.isfinite(v)
out = {}
for house_name, (extra, said) in HOUSES.items():
    for k in ((2,) if "wood" in house_name else (1, 3, 8)):
        t0 = time.process_time()
        ans = tuple(A(n, (f"sensor.z{i}",), e, 20.0 + 5 * i, day_c=d) for i, (n, e, d) in enumerate(NAMES[:k]))
        rooms_said = {f"sensor.z{i}": 21.0 - 1.5 * i for i in range(k)}
        now = datetime.now(timezone.utc)
        states = {e: FakeState(v, last_updated=now - timedelta(minutes=2)) for e, v in said.items()}
        try:
            c, e = house(ans, rooms_said, indoor=None if house_name == "no indoor sensor" else 21.25, extra=extra, states=states)
            cycle(c)
            at = attrs(c, e)
        except Exception as err:  # noqa: BLE001 - the probe names the house it failed in
            print(f"FAILED {house_name}, {k} zones: {type(err).__name__}: {str(err)[:200]}"); continue
        rows, series, n = at.get("zones") or [], at.get("zone_forecast") or {}, len(at.get("forecast") or [])
        ids = [r["group_id"] for r in rows]
        layout = [p[5:] for p in at["setup_topology"].get("zone_emitters", {})]
        faults = []
        if ids != layout: faults.append(f"ids {ids} for the layout's {layout}")
        if list(series) != ids: faults.append(f"series {list(series)}")
        if any(len(v) != n or not all(map(sound, v)) for v in series.values()): faults.append("a series with a hole or another length")
        for r in rows:
            if not all(sound(r[key]) for key in ("temperature", "target_c", "min_c")): faults.append(f"unsound {r}")
            if r["min_c"] > r["target_c"]: faults.append(f"{r['group_id']} floor above target")
            jump = abs(series.get(r["group_id"], [r["temperature"]])[0] - r["temperature"])
            if jump > 0.6: faults.append(f"{r['group_id']}: now {r['temperature']}, the plan starts at {series[r['group_id']][0]}")
        json.dumps(at, default=str, allow_nan=False)
        print(f"{'FAULT ' if faults else 'sound '} {house_name}, {k} zones, layout {at['setup_topology'].get('layout')}: measured {[r['measured'] for r in rows]}, now {[r['temperature'] for r in rows]}, house {c.data.get('room_temperature') or c.data.get('current_temperature')} cpu {time.process_time() - t0:.1f}s {faults}")
        st = {"sensor.heat_pump_optimizer_plan_space_heating": {"state": "x", "attributes": json.loads(json.dumps(at, default=str))}}
        out[f"{house_name}, {k}"] = {"states": st}
json.dump(out, open(OUT, "w"))
