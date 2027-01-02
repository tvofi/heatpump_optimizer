"""No wish pressed: houses and days the designer's 168 cells do not hold. Every published value, entity, write, event and stored document per step. null2.py OUT part parts"""
from common import *
import copy
ZG = {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": 0.08, "lower_floor_heat_loss": 0.07}
PRES = {"away_enabled": True, "away_presence_entity": "input_boolean.away"}
def mode(m):
    async def f(r): await r.call("set_mode", {"mode": m}); await r.settle()
    return f
async def reload(r): await r.reload()
async def restart(r): await r.restart(7)
async def fail(r): SOLVE["fail"] = True
async def ok(r): SOLVE["fail"] = False
def st(e, v):
    async def f(r): r.extra[e] = v; r.touch()
    return f
def sel(v):
    async def f(r): r.act["select.mode"] = (v, r.act["select.mode"][1]); r.touch()
    return f
def val(e, v):
    async def f(r): r.vals[e] = (v, r.vals[e][1]); r.touch()
    return f
OP = ["cool", "heat", "DHW", "COOLDHW", "HEATDHW"]
CASES = {
 "plain": ({}, {}), "reload": ({}, {1: reload}), "restart": ({}, {1: restart}), "solver fails, back": ({}, {1: fail, 6: ok}),
 "modes in turn": ({}, {1: mode("economy"), 2: mode("comfort"), 3: mode("boost"), 4: mode("off"), 5: mode("auto")}), "boost, restart": ({}, {1: mode("boost"), 2: restart, 3: mode("auto")}),
 "off, reload, auto": ({}, {1: mode("off"), 2: reload, 3: mode("auto")}), "comfort, solver fails": ({}, {1: mode("comfort"), 2: fail}),
 "presence home": (dict(cfg=PRES, states={"input_boolean.away": "off"}), {}), "presence away in auto": (dict(cfg=PRES, states={"input_boolean.away": "off"}), {1: st("input_boolean.away", "on"), 4: st("input_boolean.away", "off")}),
 "presence away in economy": (dict(cfg=PRES, states={"input_boolean.away": "on"}), {1: mode("economy"), 3: restart}), "presence away in off": (dict(cfg=PRES, states={"input_boolean.away": "on"}), {1: mode("off")}),
 "presence unknown": (dict(cfg=PRES, states={"input_boolean.away": "unavailable"}), {2: reload}),
 "away with return entity": (dict(cfg={**PRES, "away_return_entity": "input_datetime.ret"}, states={"input_boolean.away": "on", "input_datetime.ret": "2026-01-14 20:00:00"}), {}),
 "cooling": ({}, {1: sel("Cooling"), 4: sel("Heating + DHW")}), "pump in hot water by hand": ({}, {1: sel("DHW (Hot Water)")}),
 "two zones, lower read": (dict(cfg={**ZG, "lower_floor_temp_entity": "sensor.lower"}, states={"sensor.lower": "20.0"}), {2: reload}), "two zones, lower unread": (dict(cfg=ZG), {2: restart}),
 "space pump, vvc": (dict(cfg={"space_circulation_pump_entity": "switch.sp", "vvc_pump_entity": "switch.vvc"}, states={"switch.sp": "on", "switch.vvc": "off"}), {2: mode("off"), 3: mode("auto")}),
 "valve written": (dict(cfg={"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "buffer_tank_volume": 500.0}, states={"number.valve": ("35", {"min": 20, "max": 55, "step": 1})}), {2: mode("off"), 3: mode("comfort")}),
 "displace": (dict(cfg={"ecl110_command_topic": "e/c", "ecl110_displace_set_topic": "e/s", "ecl110_state_topic": "e/t"}), {2: mode("boost"), 3: mode("off")}),
 "frequency": (dict(cfg={"compressor_freq_entity": "number.hz"}, states={"number.hz": ("45", {"min": 20, "max": 90, "step": 1})}), {2: mode("off")}),
 "frost hold": (dict(t_out=-12.0, cfg={"frost_hold": True}), {2: mode("off"), 4: mode("auto")}), "room cold": ({}, {1: val("sensor.indoor", "15.0")}), "sensors gone": ({}, {1: val("sensor.indoor", "unavailable"), 3: val("sensor.tank", "unknown")}),
 "no tank": (dict(cfg={"dhw_enabled": False}, drop=("dhw_temp_entity", "dhw_setpoint_entity", "heat_pump_power_entity")), {1: mode("boost"), 2: mode("auto")}),
 "no power switch": (dict(drop=("heat_pump_switch_entity", "heat_pump_power_entity")), {1: mode("comfort")}), "room source": (dict(cfg={"room_source_a_kind": "stove", "room_source_a_flag_entity": "input_boolean.stove"}, states={"input_boolean.stove": "off"}), {1: st("input_boolean.stove", "on")}),
 "summer": (dict(t_out=18.0), {1: val("sensor.indoor", "24.0")}), "peaks, fuse": (dict(cfg={"peak_tariff_enabled": True, "peak_tariff_price_per_kw": 45.0, "main_fuse_amperes": 20, "peak_guard_enabled": True}), {}),
 "switch off by hand": ({}, {1: lambda r: r.hass.services.async_call("switch", "turn_off", {"entity_id": "switch.hp"})}),
}
def ents(r):
    out = {}
    for k, e in r.ents.items():
        try: s = e.hvac_mode if k.startswith("climate") else e.is_on if k.startswith(("switch", "binary")) else None if k.startswith("button") else e.native_value
        except Exception as x: s = repr(x)[:80]
        try: a = e.extra_state_attributes
        except Exception as x: a = repr(x)[:80]
        out[k] = [s, e.available, a]
    return out
async def case(name):
    k, steps = CASES[name]; k = copy.deepcopy(k); SOLVE["fail"] = False; fresh()
    r = Rig(**{**K, "price": lambda t: 0.6 + 0.5 * (t.hour % 12) / 12, **k}); await r.start(); out = []
    for i in range(7):
        await r.cycle(30)
        if i in steps: await steps[i](r); await r.drain()
        out.append(dict(data=r.c.data, ents=ents(r), writes=r.writes(), pump={a: b[0] for a, b in r.act.items()}, holds=off_restore.diagnostics(r.entry).get("armed", []), fired=[x[0] for x in r.hass.fired], err=r.errors,
                        disk={a.split("_e1_")[-1]: json.loads(b) for a, b in storage._DISK.items()}))
        out[-1] = json.loads(json.dumps(out[-1], default=str))
    return out
async def main():
    p, n = int(sys.argv[2]), int(sys.argv[3]); out = {}
    for name in list(CASES)[p::n]:
        try: out[name] = await case(name)
        except Exception as x: out[name] = repr(x)[:300]
    json.dump(out, open(sys.argv[1], "w"))
asyncio.run(main())
