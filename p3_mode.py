"""A mode pressed at every write of a cycle: once everything has ended, does the house stand as it does when the press
came after the cycle? The plan is the first solve's, answered again."""
import sys, time as _t
from operator import eq
from lv import *
from house import full_states
CONF = {**BASE, "pump_duty_mode": "control", "heat_pump_mode_entity": "select.pump_mode", "dhw_setpoint_entity": "number.dhw_set",
        "space_setpoint_entity": "number.water_set", "space_setpoint_unit": "flow", "heat_pump_power_entity": "sensor.p",
        "space_circulation_pump_entity": "switch.circ"}
T0 = datetime(2026, 12, 10, 1, 0, 5, tzinfo=timezone.utc)
WATCH = ("switch.pump", "select.pump_mode", "number.dhw_set", "number.water_set", "switch.circ")

async def cell(mode, at):
    """`mode` pressed as write number `at` of the third cycle starts; None: after the cycle."""
    storage._reset_store_disk()
    dt_util.freeze(T0)
    h, e = House(full_states({"sensor.p": "1.0"})), Entry(data=dict(CONF))
    await H.ha_setup_entry(integration, h, e); await settle(h)
    c = e.runtime_data
    for k in (1, 2):
        dt_util.freeze(T0 + timedelta(minutes=30 * k))
        refresh_states(h); await c.async_refresh(); await settle(h)
    dt_util.freeze(T0 + timedelta(hours=9))          # another price hour: the plan's action has changed
    refresh_states(h)
    # Off, then back: the next cycle of the plan arms and writes every slot again
    await c.async_set_mode("off"); await settle(h)
    await c.async_set_mode("auto", refresh=False); await settle(h)
    refresh_states(h)
    h.latency = 0.01
    n, press, inner = 0, None, h.services.async_call
    async def counted(*a, **k):
        nonlocal n, press
        n += 1
        if n in (at,) and press is None:
            press = h.loop.create_task(c.async_set_mode(mode))
            await asyncio.sleep(0)
        return await inner(*a, **k)
    h.services.async_call = counted
    await c.async_refresh()
    writes = n
    if press is None:
        press = h.loop.create_task(c.async_set_mode(mode))
    await press
    first = {k: h.states.get(k).state for k in WATCH}
    await settle(h)
    h.services.async_call = inner
    end = {k: h.states.get(k).state for k in WATCH}
    act = {k: c._current_action.get(k) for k in ("mode", "heat_pump_on")}
    await H.ha_unload_entry(integration, h, e); await settle(h)
    return writes, first, end, act, h.escaped

async def main():
    logging.disable(logging.CRITICAL); feed(); canned("mode")
    wrong = 0
    for mode in ("off", "comfort", "boost"):
        writes, _f, want, want_act, _x = await cell(mode, None)
        print(f"null {mode}: {writes} writes in the cycle, ends {want} {want_act}", flush=True)
        for at in range(1, writes + 1):
            _w, first, got, act, esc = await cell(mode, at)
            bad = not (eq(got, want) and eq(act, want_act)) or bool(esc)
            wrong += bad
            print(f"cell {mode} at write {at}: {'DIFFERS' if bad else 'same'} {got if bad else ''} {act if bad else ''} {esc if esc else ''} at the press's return {first if bad else ''}", flush=True)
    one_line("differs", wrong)
asyncio.run(main())
