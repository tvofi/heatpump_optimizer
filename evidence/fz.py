"""fz.py OUT FROM TO: random houses, plans, solves, failures, restarts, orders; per seed once in frost and once warm."""
import json, random, sys
import rf
from harness import FakeState
import plants as P

KINDS = {
    "plain": {}, "combi": {"combi_store": "layered", "dhw_combi_tank_enabled": True, "buffer_tank_volume": 500.0},
    "two_tank": {"topology_layout": "two_tank_4way", "wood_furnace_enabled": True, "wood_tank_volume": 750.0},
    "two_zone": {"two_zone_mode": "on", "lower_floor_temp_entity": "sensor.indoor", "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor"},
    "one_zone": {"two_zone_mode": "off", "mixing_valve_mode": "none"},
    "curve": {"mixing_valve_mode": "none", "space_setpoint_entity": None, "dhw_setpoint_entity": None, "compressor_freq_entity": None},
    "no_switch": {"heat_pump_switch_entity": None}, "no_mode": {"heat_pump_mode_entity": None}, "input_select": {"heat_pump_mode_entity": "input_select.pump_mode"},
}
try:
    import zone_rows
    KINDS["groups"] = {"zone_groups": zone_rows.groups(2), "two_zone_mode": "on", "mixing_valve_mode": "manual", "topology_layout": "single_tank_valve", "buffer_tank_volume": 500.0}
except Exception as e:  # noqa: BLE001
    print("no groups", e)

def case(seed, frost):
    g = random.Random(seed)
    k = rf.fuzz(seed, frost)
    seq, cur = [], "".join(g.choice("dds-----") for _ in range(8))
    for _ in range(16):
        cur = "".join(g.choice("ddds---b") if g.random() < 0.35 else ch for ch in cur); seq.append(cur)
        cur = cur[1:] + g.choice("dds----")
    kind = g.choice(list(KINDS))
    k.update(plan=rf.changing(seq), extra=KINDS[kind], tank0=g.choice((30.0, 38.0, 44.0)))
    if g.random() < 0.25: k["cut"] = g.randrange(20, 150)
    if g.random() < 0.2 and frost: a = g.randrange(2, 9); k["outf"] = lambda m: 1.0 if (m // a) % 3 else 3.5
    return kind, k

def main():
    res = {}
    for s in range(int(sys.argv[2]), int(sys.argv[3])):
        for fr in (True, False):
            kind, k = case(s, fr)
            try:
                r = rf.run(**k)
            except Exception as e:  # noqa: BLE001
                r = {"err": repr(e)[:300]}
            r["kind"] = kind; r["opts"] = k["opts"]; r["legs"] = (k["heat_min"], k["dhw_min"])
            res[f"{s}{'F' if fr else 'W'}"] = r
    json.dump(res, open(sys.argv[1], "w"))

if __name__ == "__main__":
    main()
