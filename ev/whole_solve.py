"""Reviewer's harness (not the fixer's, not the design's): whole solves and every entity, one tree per run.
python3 whole_solve.py <tree> <out.json>"""
import asyncio, json, os, sys, random, dataclasses, copy, traceback, unittest.mock as mock
root, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
sys.path[:0] = [root+"/tests/hastub", root+"/tests", root+"/custom_components"]; os.chdir(root)
import numpy as np
from datetime import timedelta
from homeassistant.util import dt
import plants
from harness import FakeState
from heatpump_optimizer import coordinator as cm, sensor, binary_sensor, notifier, diagnostics, published_plan
from heatpump_optimizer.thermal_model import ThermalParameters
from heatpump_optimizer.accuracy import AccuracyTracker
try: from heatpump_optimizer import plan_rows
except ImportError: plan_rows = None
assert os.path.realpath(cm.__file__).startswith(os.path.realpath(root)), cm.__file__
def norm(v):
    if isinstance(v, dict): return {str(k): norm(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)): return [norm(x) for x in v]
    if isinstance(v, np.ndarray): return norm(v.tolist())
    if isinstance(v, np.generic): return norm(v.item())
    if isinstance(v, float): return repr(v)
    if v is None or isinstance(v, (bool, int, str)): return v
    if dataclasses.is_dataclass(v): return norm({f.name: getattr(v, f.name) for f in dataclasses.fields(v)})
    return str(v) if "0x" not in str(v) else type(v).__name__
def scrub(v):
    if isinstance(v, dict): return {k: scrub(x) for k, x in v.items() if k not in ("solve_time_ms", "solve_ms")}
    return [scrub(x) for x in v] if isinstance(v, list) else v
D = {"dhw_enabled": True}
def rooms(n): return {"room_temperature_entities": [f"sensor.room{i}" for i in range(n)]}
SETUPS = {
 "z1": D, "z1_nodhw": {}, "z2": {**D, "two_zone_mode": "on"}, "z2_nodhw": {"two_zone_mode": "on"},
 "z2_rooms3": {**D, "two_zone_mode": "on", **rooms(3)}, "z2_rooms6": {**D, "two_zone_mode": "on", **rooms(6)},
 "z1_rooms3": {**D, **rooms(3)}, "z1_rooms6": {**D, **rooms(6)},
 "z2_fields": {**D, "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 4.5, "upper_floor_heat_loss": .1, "lower_floor_heat_loss": .09, "inter_zone_heat_transfer": .6, "radiator_power_fraction": .4},
 "z2_smart_store": {**D, "two_zone_mode": "on", "dhw_combi_tank_enabled": True, "dhw_combi_tank_type": "tank_in_tank", "buffer_tank_volume": 500, "mixing_valve_mode": "smart_write"},
 "z1_store": {**D, "dhw_combi_tank_enabled": True, "dhw_combi_tank_type": "tank_in_tank", "buffer_tank_volume": 500, "mixing_valve_mode": "manual"},
}
def entities(coord, hass, entry):
    got = {}
    for mod in (sensor, binary_sensor):
        ents = []
        entry.runtime_data = coord
        asyncio.run(mod.async_setup_entry(hass, entry, lambda es, *a, **k: ents.extend(es)))
        for i, e in enumerate(ents):
            e.hass = hass
            r = {}
            for p in ("native_value", "is_on", "extra_state_attributes", "available"):
                try: r[p] = norm(getattr(e, p)) if hasattr(type(e), p) else "-"
                except Exception as x: r[p] = "RAISES " + repr(x)
            got[f"{mod.__name__.split('.')[-1]}:{i}:{type(e).__name__}"] = r
    return got
def rest(data): # payload without the keys whose shape is meant to move
    d = {k: v for k, v in data.items() if k not in ("schedule", "dhw_schedule", "horizon")}
    for p in ("space_plan", "dhw_plan"): d[p] = {k: v for k, v in (d.get(p) or {}).items() if k != "forecast"}
    return norm(d)
def rowsof(data):
    if plan_rows is None: return norm([data["schedule"], data["dhw_schedule"], data["space_plan"].get("forecast", []), data["dhw_plan"].get("forecast", [])])
    h = plan_rows.horizon_of(data)
    return norm([plan_rows.schedule_rows(h), plan_rows.dhw_schedule_rows(h), plan_rows.space_forecast(h), plan_rows.dhw_forecast(h)])
res, keep = {}, {}
for name, cfg in SETUPS.items():
    dt.freeze(plants._R9F13_NOW)
    hass, entry, c = plants._r9f13_make("rv_"+name, cfg)
    for i in range(6): hass.states.set(f"sensor.room{i}", FakeState(str(19.5+.4*i)))
    with mock.patch.object(cm, "_await_optimize", plants._r9f13_inline):
        reason = asyncio.run(c.async_run_optimization())
    data = c._build_data_dict(); keep[name] = c._optimization_result
    blob = lambda d: len(json.dumps(d, separators=(",", ":"), default=lambda o: o.tolist() if isinstance(o, (np.generic, np.ndarray)) else str(o)))
    r = {"reason": str(reason), "_bytes": blob(data), "solve": norm(c._optimization_result), "action": norm(c._current_action), "payload": rest(data), "rows": rowsof(data)}
    c.data = data
    p = c._ctx._thermal_params; r["flags"] = [p.two_zone_enabled, p.dhw_enabled, p.combi_tank_active]
    r["entities"] = entities(c, hass, entry)
    for mt in (None, 18.0, 30.0):
        r[f"notify{mt}"] = norm(notifier._comfort({**data, "min_temperature": mt}))
    r["diag"] = norm(diagnostics._plan_summary(data, plants._R9F13_NOW))
    for lbl, h in (("+3h", 3), ("+23h50", 23.84), ("+30h", 30)):
        dt.freeze(plants._R9F13_NOW + timedelta(hours=h)); r["ent"+lbl] = entities(c, hass, entry)
    dt.freeze(plants._R9F13_NOW)
    c._optimization_result = None; c._current_action = {}; c.data = c._build_data_dict(); r["ent_unsolved"] = entities(c, hass, entry)
    c.data = None; r["ent_none"] = entities(c, hass, entry)
    res[name] = scrub(r)
    print(name, r["flags"], len(r["solve"]["timestamps"]), "bytes", r["_bytes"], "ents", len(r["entities"]), flush=True)
    r.pop
# short and odd plans, cut from the real solves
rng = random.Random(4913); fz = []
SER = ["power_schedule","optimal_setpoints","prices","room_temp_trajectory","upper_temp_trajectory","lower_temp_trajectory","solar_gain_trajectory","dhw_power_schedule","dhw_temp_trajectory","displace_schedule","outdoor_temps","price_known","space_reasons","dhw_reasons","pv_surplus"]
for k in range(1500):
    nm = rng.choice(list(keep)); q = copy.copy(keep[nm]); cut = {}
    for s in rng.sample(SER, rng.randint(0, 3)):
        v = getattr(q, s)
        if v is None: continue
        L = rng.choice([0, 1, 2, 5, 50, 95, 96, 97]); cut[s] = min(L, len(v)); setattr(q, s, list(v)[:L])
    kw = dict(active=(True, False), params=ThermalParameters(two_zone_enabled=rng.random() < .5), dt_hours=.25, dhw_accuracy=AccuracyTracker(), source_field=rng.choice([{}, {"heat_source_price": 1.234}, {"heat_source_price": None}]), cooling=rng.random() < .2)
    try:
        d = published_plan.solved_payload(q, {}, **kw); val = scrub([rest(d), rowsof(d), norm(notifier._comfort({**d, "min_temperature": 30.0}))])
    except Exception as x: val = "RAISES " + type(x).__name__
    fz.append([nm, cut, val])
res["fuzz"] = fz
json.dump(res, open(out, "w"))
