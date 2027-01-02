"""The written valve's hottest flow and the stores the first day's refusal counts, for every kind of house.

    python3 p14_cap_held.py <tree> <out.json>      then   python3 p14_cap_held.py --compare a.json b.json

Every house of p3_houses.py, and every one- and two-storey house with each order of one, two or three emitter kinds in a
zone, with the slab behind the valve and fed around it. Group: r13-one-engine-end."""
import itertools
import json
import sys

if "--compare" in sys.argv:
    a, b = (json.load(open(x, encoding="utf-8")) for x in sys.argv[2:4])
    print("houses", len(a), len(b), "only in one", sorted(set(a) ^ set(b))[:4])
    for what in ("cap", "behind"):
        other = [n for n in a if n in b and a[n][what] != b[n][what]]
        plain = [n for n in other if not a[n]["groups"]]
        print(what, "differs in", len(other), "of them without zone groups", len(plain), [(n, a[n][what], b[n][what]) for n in (plain or other)[:5]])
    for label, rows in (("first", a), ("second", b)):
        hot = [n for n, r in rows.items() if r["cap"] > 45.0 and r["behind"]]
        cold = [n for n, r in rows.items() if r["cap"] <= 45.0 and not r["behind"]]
        print(label, "| floor heating behind the valve given more than 45:", len(hot), hot[:4], "| none behind it, held to 45:", len(cold), cold[:4])
        odd = [n for n, r in rows.items() if abs(r["under"] - r["zones"]) > 1e-9]
        print(label, "| stores by the house under the groups and by the zones differ in", len(odd), "of them without groups", sum(not rows[n]["groups"] for n in odd))
    sys.exit()

OUT = sys.argv[2]
sys.argv = [sys.argv[0], sys.argv[1], "/dev/null", "--only", "no house has this name"]
import p3_houses as p3  # noqa: E402
from heatpump_optimizer import const as c, emitters as em, valve_store as vs  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402

WRITE = {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "mixing_valve_write_target_kind": "flow", "buffer_tank_volume": 300.0}
ORDERS = [list(x) for n in (1, 2, 3) for x in itertools.permutations(("floor", "radiators", "fan_convectors"), n)]
ROOMS = {"indoor_temp_entity": "sensor.room", "room_temperature_entities": p3.ROOMS, "heat_pump_max_electrical_power": 3.0, "heat_pump_cop_nominal": 4.0}


def more():
    for around in (False, True):
        lay = {"topology_layout": c.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB} if around else {}
        for one in ORDERS:
            yield f"orders, one zone {'+'.join(one)}, around {around}", {**ROOMS, **WRITE, **lay, **p3.kinds(house=one)}
            for two in ORDERS:
                yield f"orders, two floors {'+'.join(one)} / {'+'.join(two)}, around {around}", {**ROOMS, **WRITE, **lay, **p3.TWO, **p3.kinds(upper=one, lower=two)}


rows = {}


def book(name, p):
    if p.nzone_active:
        behind = any(g.emitter_kind in ("slab",) and g.emitter_share > 0.0 and not g.bypasses_valve for g in p.zone_groups)
    else:
        h = em.house_emitters(p)
        behind = any(one.slab is not None and not d for one, d in zip(h.circuits, h.direct))
    rows[name] = {"cap": vs._written_flow_cap(p), "behind": behind, "groups": bool(p.nzone_active), "written": bool(p.valve_flow_written),
                  "under": sum(s.mass for s in em.slabs(p)) + sum(z.thermal_mass_kwh_per_k for z in p.zones), "zones": p.envelope_thermal_mass}


for name, cfg, learnt in p3.houses():
    if cfg is not None:
        book(name, p3.params_of(cfg, learnt))
for name, cfg in more():
    book(name, ThermalParameters.from_config(cfg))
json.dump(rows, open(OUT, "w", encoding="utf-8"))
print("houses", len(rows), "with a written flow", sum(r["written"] for r in rows.values()))
