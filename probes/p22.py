"""nzone-publish: a person renames, removes and adds a zone. What is published right after the save, and after the next plan."""
from lib import *
from heatpump_optimizer.const import CONF_TOPOLOGY_POSITIONS
A = za.ZoneAnswer
OUT = sys.argv[1]
a1 = (A("Ground floor", ("sensor.g1",), "slab", 60.0), A("Bedrooms", ("sensor.b1",), "direct", 40.0), A("Cellar", ("sensor.c1",), "none", 30.0, day_c=12.0))
said = {"sensor.g1": 21.2, "sensor.b1": 19.4, "sensor.c1": 12.6, "sensor.n1": 18.0}
c1, e1 = house(a1, said)
c1.entry = e1
cycle(c1)
old = c1.data
def line(tag, at):
    ids = [p[5:] for p in at["setup_topology"].get("zone_emitters", {}) if p.startswith("zone_")]
    rows = at.get("zones") or []
    print(f"{tag}: layout says {ids}; rows {[(r['group_id'], r['label'], r['target_c']) for r in rows]}; series {list(at.get('zone_forecast') or {})}")
line("before the change", attrs(c1, e1))
kept = list(za.answers_of(e1.data))
changes = {
    "every zone removed": (),
    "the same three zones, none changed": kept,
}
out = {}
for name, answers in changes.items():
    data = dict(e1.data)
    if answers is None:
        data["zone_groups"] = made(tuple(kept[:2]), data)
        again = list(za.answers_of(data)) + [A("Cellar", ("sensor.c1",), "none", 30.0, day_c=12.0)]
        data["zone_groups"] = made(tuple(again), data)
    else:
        data["zone_groups"] = made(tuple(answers), data) if answers else []
    e2 = FakeEntry(data=data)
    c2 = Coord(c1.hass, e2, skip_first_solve=True, reload_handover=dict(old))
    c2._fetch_tibber_prices, c2._prices = c1._fetch_tibber_prices, c1._prices
    c2.data = asyncio.run(c2._async_update_data())
    first = attrs(c2, e2)
    print("\n==", name)
    line("   right after the save", first)
    out[name] = {"states": {"sensor.heat_pump_optimizer_plan_space_heating": {"state": "x", "attributes": json.loads(json.dumps(first, default=str))}}}
    cycle(c2)
    line("   after the next plan ", attrs(c2, e2))
# the first zones of a house that had none
c0, e0 = house((), said, extra={"two_zone_enabled": True, "lower_floor_temp_entity": "sensor.g1"}); cycle(c0); data = dict(e0.data); data["zone_groups"] = made(a1, data)
e3 = FakeEntry(data=data); c3 = Coord(c0.hass, e3, skip_first_solve=True, reload_handover=dict(c0.data)); c3._fetch_tibber_prices, c3._prices = c0._fetch_tibber_prices, c0._prices
c3.data = asyncio.run(c3._async_update_data()); first = attrs(c3, e3); print("\n== two floors, then the first three zones"); line("   right after the save", first)
out["first zones"] = {"states": {"sensor.heat_pump_optimizer_plan_space_heating": {"state": "x", "attributes": json.loads(json.dumps(first, default=str))}}}
cycle(c3); line("   after the next plan ", attrs(c3, e3))
json.dump(out, open(OUT, "w"))
