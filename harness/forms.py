"""forms.py <tree> <out.json>: walk every options page of a tree over many stored configurations.
Per (config, page): open, save untouched, empty each shown field, flip each switch, refuse-then-fix. Records what is stored, or the exception."""
import asyncio, json, os, sys, itertools, logging
tree, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
sys.path[:0] = [tree + "/tests", tree + "/tests/hastub", tree + "/custom_components"]
os.chdir(tree); logging.disable(logging.CRITICAL)
sys.argv = ["x"]
import types
_p = tree + "/tests/config_flow_steps.py"; _s = open(_p, encoding="utf-8").read()
_i = _s.rindex("sys.exit(asyncio.run(main()))")  # the module runs its checks when imported: load it without that call
T = types.ModuleType("steps"); T.__file__ = _p; sys.modules["steps"] = T; exec(compile(_s[:_i], _p, "exec"), T.__dict__)
from heatpump_optimizer import config_flow as cf, const as c
import voluptuous as vol
from golden import _nested_schema
from homeassistant.helpers import selector
def post(schema, change):
    def fill(level):
        o = {}
        for m, v in level.schema.items():
            k = str(m); inner = _nested_schema(v)
            if inner is not None: o[k] = fill(inner); continue
            shown = m.default() if m.default is not vol.UNDEFINED else (m.description or {}).get("suggested_value")
            t = change.get(k, shown)
            if t is not None and t != "": o[k] = t
        return o
    return schema(fill(schema))
def fields(schema):
    r = {}
    for m, v in schema.schema.items():
        inner = _nested_schema(v)
        if inner is not None: r.update(fields(inner)); continue
        shown = m.default() if m.default is not vol.UNDEFINED else (m.description or {}).get("suggested_value")
        r[str(m)] = (shown, v)
    return r
WOOD = {"wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wt", "wood_tank_bottom_entity": "sensor.wb", "wood_price_sek_m3": 600.0, "external_heat_entity": "binary_sensor.fire"}
HY = {"hybrid_source_enabled": True, "hybrid_source_cost": 0.9, "hybrid_source_cost_entity": "sensor.gas", "hybrid_source_availability_entity": "binary_sensor.hy", "hybrid_source_capacity_kw": 9.0, "mixing_valve_mode": "manual"}
RA = {"room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.sa", "room_source_a_surface_coeff": 0.1, "room_source_a_firing_kwh": 20.0, "room_source_a_burn_hours": 2.0, "room_source_a_decay_hours": 9.0, "room_source_b_kind": "air-to-air", "room_source_b_power_entity": "sensor.pb", "room_source_b_factor": 3.0, "room_source_b_rated_kw": 2.0}
DHW = {"dhw_temp_entity": "sensor.tank", "dhw_windows": "05:00-07:00", "holiday_dhw_windows": "08:00-10:00", "dhw_windows_by_day": True, "dhw_windows_mon": "06:00-08:00"}
CUR = {"ecl110_command_topic": "a/cmd", "ecl110_displace_set_topic": "a/set", "ecl110_state_topic": "a/st"}
GRID = {"peak_tariff_enabled": True, "peak_tariff_price": 60.0, "peak_tariff_months": "nov-mar", "peak_tariff_hours": "07:00-19:00", "silent_mode_windows": "22:00-06:00", "silent_mode_fraction": 0.5, "grid_fee_rules": "nov-mar mon-fri 06:00-22:00 = 0.76; = 0.30", "scenario_savings_enabled": True, "scenario_offset": -0.2}
SW = {"heat_pump_switch_entity": "switch.hp", "frost_hold": False, "frost_hold_below_c": 1.0, "space_setpoint_entity": "number.sp", "space_setpoint_unit": "flow", "flow_meter_entity": "sensor.fl", "house_flow_meter_entity": "sensor.hf", "house_supply_temp_entity": "sensor.hs", "house_return_temp_entity": "sensor.hr"}
TZ = {"two_zone_enabled": True, "lower_floor_temp_entity": "sensor.low", "upper_floor_thermal_mass": 8.0, "lower_floor_thermal_mass": 12.0}
COP = {"heat_pump_cop_map": "-15 -7 2 7\n35 2.2 2.8 3.6 4.4\n55 1.6 2.0 2.5 3.0"}
NULLS = {"wood_furnace_enabled": True, "wood_price_sek_m3": None, "hybrid_source_enabled": True, "hybrid_source_cost": None, "dhw_windows": "", "grid_fee_rules": "", "peak_tariff_hours": None, "silent_mode_windows": None, "ecl110_state_topic": None}
ONE = {"bare": {}, "wood": WOOD, "hybrid": HY, "rooms": RA, "dhw": DHW, "curve": CUR, "grid": GRID, "switch": SW, "twozone": TZ, "cop": COP, "nulls": NULLS, "nodhw": {"dhw_enabled": False}}
CFG = dict(ONE)
for a, b in itertools.combinations([k for k in ONE if k not in ("bare", "nulls", "nodhw")], 2): CFG[a + "+" + b] = {**ONE[a], **ONE[b]}
CFG["all"] = {k: v for d in (WOOD, HY, RA, DHW, CUR, GRID, SW, TZ, COP) for k, v in d.items()}
STEPS = [s for s in dict.fromkeys(r.step for r in cf._OPTION_FIELDS)]
def js(d): return json.loads(json.dumps(d, default=str, sort_keys=True))
def delta(e, before):
    now = {**e.data, **e.options}; return js({k: now.get(k, "<absent>") for k in set(now) | set(before) if now.get(k, "<absent>") != before.get(k, "<absent>")})
async def one(stored, step, *changes):
    flow, e, h = T.fresh_options(pre_options=stored); before = {**e.data, **e.options}
    try:
        f = await getattr(flow, "async_step_" + step)(None); first = f
        for ch in changes:
            if f.get("type") != "form" and f.get("type") is not None and "data_schema" not in f: break
            f = await getattr(flow, "async_step_" + step)(post(f["data_schema"], ch))
        return {"errors": f.get("errors") or None, "delta": delta(e, before)}, first
    except Exception as x: return {"EXC": type(x).__name__ + ": " + str(x)[:160]}, None
BAD = [("dhw_windows", "xx"), ("peak_tariff_months", "xx"), ("silent_mode_windows", "xx"), ("grid_fee_rules", "xx"), ("room_source_a_kind", "masonry")]
SWITCHES = ("wood_furnace_enabled", "hybrid_source_enabled")
def markers(schema):
    r = {}
    for m, v in schema.schema.items():
        inner = _nested_schema(v)
        if inner is not None: r.update(markers(inner))
        else: r[str(m)] = m
    return r
async def refuse_fix(stored, step, bad, value, empties, switch, back):
    flow, e, h = T.fresh_options(pre_options=stored); before = {**e.data, **e.options}
    try:
        f = await getattr(flow, "async_step_" + step)(None); orig = fields(f["data_schema"])[bad][0]
        first = {bad: value, **{k: None for k in empties}}
        if switch: first[switch] = False
        f = await getattr(flow, "async_step_" + step)(post(f["data_schema"], first))
        err1 = f.get("errors")
        if not err1: return None
        second = {bad: orig}
        if back: second[switch] = True
        reshown = {k: v[0] for k, v in fields(f["data_schema"]).items()}
        f = await getattr(flow, "async_step_" + step)(post(f["data_schema"], second))
        now = {**e.data, **e.options}
        return js({"errors1": err1, "errors": f.get("errors") or None, "delta": delta(e, before),
                   "emptied_stored": {k: now.get(k, "<absent>") for k in empties}, "reshown": {k: reshown.get(k, "<hidden>") for k in empties},
                   "untouched_changed": sorted(k for k in delta(e, before) if k not in (bad, switch, *empties))})
    except Exception as x: return {"EXC": type(x).__name__ + ": " + str(x)[:160]}
async def main():
    await T.seed_base_entry() if asyncio.iscoroutinefunction(T.seed_base_entry) else T.seed_base_entry()
    res = {}
    for name, cfg in CFG.items():
        for s in STEPS:
            r, first = await one(cfg, s, {}); res[f"{name}|{s}|untouched"] = r
            if first is None: continue
            fs = fields(first["data_schema"]); res[f"{name}|{s}|shown"] = js({k: v[0] for k, v in fs.items()})
            if "+" in name: continue
            for k, (shown, w) in fs.items():
                if isinstance(shown, bool): r, _ = await one(cfg, s, {k: not shown}); res[f"{name}|{s}|flip {k}"] = r
                elif shown not in (None, "", []): r, _ = await one(cfg, s, {k: None}); res[f"{name}|{s}|empty {k}"] = r
    for name, cfg in {**ONE, "gridfee": {**GRID, "grid_fee_mode": "rules", "grid_fee_entity": "sensor.fee"}}.items():
        for s in STEPS:
            _, first = await one(cfg, s, {})
            if first is None: continue
            fs = fields(first["data_schema"]); ms = markers(first["data_schema"])
            # companions: shown, not a switch, holding a value; where a schema default exists, emptying refills it
            can = [k for k, (v, w) in fs.items() if not isinstance(v, bool) and v not in (None, "", [])]
            for bad, value in BAD:
                if bad not in fs: continue
                sets = [(k,) for k in can if k != bad]
                both = tuple(k for k in ("wood_price_sek_m3", "wood_tank_top_entity") if k in can)
                if len(both) == 2: sets.append(both)
                for empties in sets:
                    for switch, back in [(None, False)] + [(w, b) for w in SWITCHES if fs.get(w, (None,))[0] is True and w not in empties for b in (False, True)]:
                        r = await refuse_fix(cfg, s, bad, value, empties, switch, back)
                        if r is not None: res[f"{name}|{s}|refuse {bad}, empty {'+'.join(empties)}" + (f", {switch} off{' then on' if back else ''}" if switch else "")] = r
    json.dump(res, open(out, "w"), indent=0, sort_keys=True); print(len(res), "rows;", sum("EXC" in v for v in res.values()), "exceptions")
asyncio.run(main())
