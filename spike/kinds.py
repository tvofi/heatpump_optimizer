"""Every kind of house with a second source: who makes the hot water, and whether anything else moved.

Command, once in each tree: PYTHONPATH=tests:tests/hastub python3 spike/kinds.py > out.jsonl; then python3 spike/kinds.py --diff base.jsonl new.jsonl
Metric: the plan's hot-water kWh, its predicted cost and reference cost, and a digest of the whole published payload.
Null control: every row whose answer is "the pump" has the same digest in both trees (the payload's two new keys left out).
"""
import hashlib, json, os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "h8")]
NEW_KEYS = ("makes_hot_water", "hot_water_reason")


def diff(a, b):
    rows = [{r["kind"]: r for r in map(json.loads, open(p))} for p in (a, b)]
    for k, r in rows[0].items():
        n = rows[1].get(k)
        if n is None:
            print("MISSING", k); continue
        same = r["digest"] == n["digest"]
        print(f"{k:34s} {'same' if same else 'MOVED':6s} kWh {r['dhw']:5.2f} -> {n['dhw']:5.2f}  plan {r['cost']:7.2f} -> {n['cost']:7.2f}  reference {r['ref']:7.2f} -> {n['ref']:7.2f}  {n['why']}")


if "--diff" in sys.argv:
    i = sys.argv.index("--diff"); diff(sys.argv[i + 1], sys.argv[i + 2]); sys.exit(0)

import d8common as d
from heatpump_optimizer import hybrid_source as hs

HYB = {"hybrid_source_enabled": True, "hybrid_source_cost": 0.9, "hybrid_source_capacity_kw": 10.0, "hybrid_source_availability_entity": "binary_sensor.boiler"}
TANK = {"dhw_temp_entity": "sensor.tank"}
OWN = {"hybrid_source_owns_dhw": True}
ON = {"binary_sensor.boiler": "on"}
BASE = {**d.DHW, **d.VALVE, **HYB, **TANK}
TWO = d.ZONE
#: kind: (toggle, extra config, extra states, operating mode or None)
KINDS = {
    "option off": ("none", BASE, ON, None),
    "no second source": ("none", {**d.DHW, **d.VALVE, **TANK}, {}, None),
    "one zone": ("none", {**BASE, **OWN}, ON, None),
    "two zones": ("two_zone", {**BASE, **OWN}, ON, None),
    "season switch not mapped": ("none", {**BASE, **OWN, "hybrid_source_availability_entity": None}, {}, None),
    "no cost given": ("none", {**BASE, **OWN, "hybrid_source_cost": None}, ON, None),
    "season switch off": ("none", {**BASE, **OWN}, {"binary_sensor.boiler": "off"}, None),
    "season switch unavailable": ("none", {**BASE, **OWN}, {"binary_sensor.boiler": "unavailable"}, None),
    "no tank sensor": ("none", {**BASE, **OWN, "dhw_temp_entity": None}, ON, None),
    "tank sensor unavailable": ("none", {**BASE, **OWN}, {**ON, "sensor.tank": "unavailable"}, None),
    "tank 44 (minimum 45)": ("none", {**BASE, **OWN}, {**ON, "sensor.tank": "44.0"}, None),
    "tank 45.5": ("none", {**BASE, **OWN}, {**ON, "sensor.tank": "45.5"}, None),
    "combi, layered": ("none", {**BASE, **OWN, "combi_store": "layered"}, ON, None),
    "combi, mixed": ("none", {**BASE, **OWN, "combi_store": "uniform"}, ON, None),
    "combi, tank in tank": ("none", {**BASE, **OWN, "combi_store": "tank_in_tank"}, ON, None),
    "no valve (refused)": ("none", {**BASE, **OWN, "mixing_valve_mode": "none"}, ON, None),
    "two tanks, wood (refused)": ("two_tank", {**d.DHW, **HYB, **TANK, **OWN}, ON, None),
    "no hot water": ("none", {**d.VALVE, **HYB, **OWN, "dhw_enabled": False}, ON, None),
    "no room sensor": ("none", {**BASE, **OWN, "indoor_temp_entity": None}, ON, None),
    "pump mode select": ("none", {**BASE, **OWN, "heat_pump_mode_entity": "select.hp_mode"}, {**ON, "select.hp_mode": "heat"}, None),
    "Off": ("none", {**BASE, **OWN}, ON, "off"),
    "Comfort": ("none", {**BASE, **OWN}, ON, "comfort"),
    "Economy": ("none", {**BASE, **OWN}, ON, "economy"),
    "Off, option off": ("none", BASE, ON, "off"),
}


def strip(o):
    if isinstance(o, dict):
        return {str(k): strip(v) for k, v in o.items() if k not in NEW_KEYS}
    if isinstance(o, (list, tuple)):
        return [strip(v) for v in o]
    return o


def one(kind):
    toggle, extra, states, mode = KINDS[kind]
    topo = next(iter(d.golden.coordinator_scenarios()))
    saved = d.TOGGLES[toggle]
    d.TOGGLES[toggle] = (saved[0], {**saved[1], **{k: v for k, v in states.items()}}, mode or saved[2])
    try:
        data, rows, coord = d.run_cell(topo, toggle, extra, cycles=1, states={k: v for k, v in states.items()})[-1]
    finally:
        d.TOGGLES[toggle] = saved
    hz = data.get("horizon") or {}
    skip = {"last_solve_ms", "solve_ms", "solve_time_ms"}
    body = strip({k: v for k, v in data.items() if k not in skip})
    text = json.dumps(body, sort_keys=True, default=str)
    import re
    text = re.sub(r'"[a-z_]*(ms|seconds|cpu|duration)[a-z_]*": [0-9.]+', '""', text)
    ob = hs.observed(coord)
    return dict(kind=kind, dhw=round(sum(x or 0 for x in hz.get("dhw_power") or []) * 0.25, 3), cost=round(float(data.get("predicted_cost") or 0), 3),
                ref=round(float(data.get("baseline_cost") or 0), 3), why=str(getattr(ob, "hot_water", "-")), digest=hashlib.sha256(text.encode()).hexdigest()[:16], size=len(text))


if __name__ == "__main__":
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    for k in only or KINDS:
        try:
            print(json.dumps(one(k)), flush=True)
        except Exception as e:
            print(json.dumps(dict(kind=k, dhw=0, cost=0, ref=0, why="ERROR " + repr(e)[:200], digest="error", size=0)), flush=True)
