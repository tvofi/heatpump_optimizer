"""V2 of D17-s3-71. Metric: of 24 half-hour cycles after switch.block_dhw is turned on, the cycles in which the block is held off and the cycles
with hot water commanded (dhw_power > 0.05), per tank sensor state: none configured, unavailable from the start, lost after a 54 C reading,
measured 54 C (control), measured 46 C; and set_boost(all, block) with no sensor: cycles with the supply on. Full coordinator, real input path.
Baseline 9b111749."""
from common import *  # noqa: F403


async def one(tag, drop=(), tank="54", lost=False, full=False, settle_h=3):
    fresh(); r = Rig(drop=drop, price=lambda t: .6 + .5 * (t.hour % 12) / 12, t_out=0.0); r.vals["sensor.indoor"] = ("22.5", "°C")
    r.vals["sensor.tank"] = (tank, "°C"); await r.start(); await r.cycle(30, settle_h * 2)
    if lost: r.vals["sensor.tank"] = ("unavailable", None); await r.cycle(30, 1)
    if full: await r.call("set_boost", {"channel": "all", "active": True, "block": True, "duration": 480})
    else: await r.ents["switch.block_dhw"].async_turn_on()
    await r.settle(); held = hot = on = n = 0; why = {}; T = []
    for _ in range(4 if not full else 14):
        e = r.ents["switch.block_dhw"]
        if not full and not e.is_on: break
        a = r.c.data["current_action"]; rel = (e.extra_state_attributes or {}).get("block_release"); n += 1
        held += bool(rel); hot += a.get("dhw_power", 0) > .05; on += bool(a.get("heat_pump_on")); why[rel] = why.get(rel, 0) + 1; T.append(round(r.c._current_state.dhw_temperature, 1) if hasattr(r.c, "_current_state") else None); await r.cycle(30)
    print(f"  {tag}: {n} cycles, reasons {why}, internal tank {T}, switch.hp {r.act['switch.hp'][0]}, select {r.act['select.mode'][0]}, published tank {r.c.data.get('dhw_temperature')}")
    res(f"{tag}_cycles", n, "count"); res(f"{tag}_held_off", held, "count"); res(f"{tag}_hot_water_on", hot, "count"); res(f"{tag}_supply_on", on, "count")

N = ("dhw_temp_entity",)
go({"none": lambda: one("no_sensor", N), "unavail": lambda: one("unavailable", tank="unavailable"), "lost": lambda: one("lost_after_54", lost=True), "m54": lambda: one("measured_54"),
    "m46": lambda: one("measured_46", tank="46"), "m45": lambda: one("measured_45", tank="45"), "full": lambda: one("full_block_no_sensor", N, full=True), "full54": lambda: one("full_block_measured_54", full=True)})
