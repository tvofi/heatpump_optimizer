"""A charge served late in a quarter, then a step the plan leaves idle for a reason: what the control commands."""
import sys
sys.path[:0] = ["tests"]
import asyncio, logging
from datetime import timedelta
logging.disable(logging.CRITICAL)
from unittest import mock
from harness import FakeState
import plants as P
from plants import _R9F13_NOW, _r9f13_make, _r9f13_inline
from homeassistant.util import dt as dtu
from heatpump_optimizer import coordinator as cm, duty_switch as ds, pump_arbiter as pa, boost, pump_mode as pm
five = _R9F13_NOW.replace(hour=17)


def go(name, opts, enter, act=None, tank=44.0):
    async def run():
        dtu.freeze(five + timedelta(minutes=enter - 0.5))
        h, e, c = _r9f13_make("q" + name + str(enter), {
            "dhw_enabled": True, "dhw_tank_volume": 200, "dhw_temp_entity": "sensor.dhw", "dhw_legionella_enabled": False,
            "pump_duty_mode": "control", "dhw_schedule_enabled": True, "dhw_windows": "17:00-21:00", "heat_pump_mode_entity": "select.m",
            "dhw_setpoint_entity": "number.d", "space_setpoint_entity": "number.s", "space_setpoint_unit": "flow",
            "heat_pump_switch_entity": "switch.pump", **opts})
        for k, v in {"sensor.dhw": FakeState(str(tank), unit="°C"), "select.m": FakeState("Heating", attributes={"options": list(P._PA_TUYA)}),
                     "number.d": FakeState("50", attributes={"min": 30, "max": 63}), "number.s": FakeState("35", attributes={"min": 25, "max": 63}),
                     "switch.pump": FakeState("on")}.items():
            h.states.set(k, v)
        await c._update_current_state()
        with mock.patch.object(cm, "_await_optimize", _r9f13_inline):
            await c.async_run_optimization()
        p = c._optimization_result
        out = [(round(float(a), 2), round(float(b), 2)) for a, b in zip(p.power_schedule[:4], p.dhw_power_schedule[:4])]
        row = []
        for m in range(enter, 31):
            now = five + timedelta(minutes=m)
            dtu.freeze(now)
            if act and m == act[0]:
                await act[1](c, now)
            await pa.apply(c, now)
            for _d, _s, data in list(h.services.calls):
                v, ent = (data or {}).get("option", (data or {}).get("value")), (data or {}).get("entity_id")
                if v is not None and h.states.get(ent):
                    h.states.get(ent).state = str(v)
            h.services.calls.clear()
            inp = c.arbiter_inputs()
            row.append((m, "ON" if pa.step_supply(inp, boost.held_for(c), now) else "off", h.states.get("select.m").state[:7], pa.step_duty(inp.plan, now)))
        seg = []
        for r in row:
            if not seg or seg[-1][1:] != list(r[1:]):
                seg.append([r[0], *r[1:]])
        print(name, "| entered", enter, "| plan heat, hot water kW", out, "| from minute:", seg, flush=True)
    try:
        asyncio.run(run())
    finally:
        dtu.freeze(None)



if __name__ == "__main__":
    # An off window may not overlap a hot-water window: the hot-water window ends where the off window begins.
    valid = {"dhw_windows": "15:00-17:15", "quiet_off_windows": "17:15-19:00"}
    for at in (0, 10, 14):
        go("off window 17:15-19:00", valid, at)
    go("off window, shortest 15", {**valid, "mode_leg_dhw_min_minutes": 15}, 14)
    go("off window, shortest 0", {**valid, "mode_leg_dhw_min_minutes": 0}, 14)
    go("off window, no hot-water window", {"dhw_schedule_enabled": False, "quiet_off_windows": "17:15-19:00"}, 12, tank=38.0)
    go("null: no off window", {"dhw_windows": "15:00-17:15"}, 14)
