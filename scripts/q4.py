"""An outage of prices, no wish: what each house is left with, minute by minute ticks included. Both trees. q4.py <house...>"""
from common import *
HOUSES = {
 "plain": {}, "frost -15": dict(t_out=-15.0), "frost -15, hold": dict(t_out=-15.0, cfg={"frost_hold": True}),
 "found in hot water": dict(_mode="DHW (Hot Water)", t_out=-15.0), "flow found 22": dict(_flow="22", t_out=-15.0),
 "switch found off": dict(_sw="off", t_out=-15.0), "no power switch": dict(drop=("heat_pump_power_entity", "heat_pump_switch_entity"), t_out=-15.0),
 "no mode entity": dict(drop=("heat_pump_power_entity", "heat_pump_mode_entity"), t_out=-15.0),
 "switch only": dict(drop=("heat_pump_power_entity", "heat_pump_mode_entity", "space_setpoint_entity", "dhw_setpoint_entity"), t_out=-15.0),
 "no tank": dict(cfg={"dhw_enabled": False}, drop=("heat_pump_power_entity", "dhw_temp_entity", "dhw_setpoint_entity"), t_out=-15.0),
 "no room sensor": dict(drop=("heat_pump_power_entity", "indoor_temp_entity"), t_out=-15.0),
 "displace": dict(cfg={"ecl110_mqtt_topic": "ecl/set"}, t_out=-15.0), "advisory": dict(cfg={"pump_duty_mode": "observe"}, t_out=-15.0)}
async def outage(name, **k):
    mode, flow, sw = k.pop("_mode", None), k.pop("_flow", None), k.pop("_sw", None)
    for start in ("switch off", "hot water", "as planned"):
        fresh(); r = Rig(**{**K, **k})
        if mode: r.act["select.mode"] = (mode, r.act["select.mode"][1])
        if flow: r.act["number.flow"] = (flow, r.act["number.flow"][1])
        if sw: r.act["switch.hp"] = (sw, {})
        if start == "hot water": r.vals["sensor.tank"] = ("41", "°C")
        if start == "switch off": r.price = lambda t: 3.0 if t.hour < 20 else 0.2; r.vals["sensor.indoor"] = ("23.5", "°C")
        await r.start(); await r.cycle(30, 2); r.writes(); no_prices(r)
        trail = [tuple(v[0] for v in r.act.values())]
        for i in range(8):
            for _ in range(2):
                r.now += 15 * M; r.touch()
                await r.c.async_boundary_tick() if hasattr(r.c, "async_boundary_tick") else None
            await r.c.async_refresh(); await r.drain()
            trail.append(tuple(v[0] for v in r.act.values()))
        say = [f"{30*i}:{'/'.join(t)}" for i, t in enumerate(trail) if i == 0 or t != trail[i-1]]
        row(name, "|", start, "|", " -> ".join(say), "|", sorted(off_restore.diagnostics(r.entry).get("armed", [])), r.errors[:1])
async def main():
    for n in (sys.argv[1:] or HOUSES): await outage(n, **dict(HOUSES[n]))
asyncio.run(main())
