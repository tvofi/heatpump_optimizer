"""A charge entered at 17:14 in a house warm enough to want no heating, then a limit or an order; minutes on, level and starts after 17:15."""
import sys
sys.path[:0] = ["tests"]
import asyncio, logging
from datetime import timedelta
logging.disable(logging.CRITICAL)
from unittest import mock
from harness import FakeState, with_config
import plants as P
from plants import _R9F13_NOW, _r9f13_make, _r9f13_inline
from homeassistant.util import dt as dtu
from heatpump_optimizer import coordinator as cm, pump_arbiter as pa, boost
five = _R9F13_NOW.replace(hour=17)


async def solve(c):
    await c._update_current_state()
    with mock.patch.object(cm, "_await_optimize", _r9f13_inline):
        await c.async_run_optimization()


def go(name, opts=None, acts=None, tank=44.0, enter=14, house=0.3, until=45):
    async def run():
        dtu.freeze(five + timedelta(minutes=enter - 0.5))
        h, e, c = _r9f13_make("l" + name, {
            "dhw_enabled": True, "dhw_tank_volume": 200, "dhw_temp_entity": "sensor.dhw", "dhw_legionella_enabled": False,
            "pump_duty_mode": "control", "dhw_schedule_enabled": True, "dhw_windows": "15:00-17:15", "heat_pump_mode_entity": "select.m",
            "dhw_setpoint_entity": "number.d", "space_setpoint_entity": "number.s", "space_setpoint_unit": "flow",
            "house_power_entity": "sensor.house", "heat_pump_switch_entity": "switch.pump", **(opts or {})})
        for k, v in {"sensor.dhw": FakeState(str(tank), unit="°C"), "sensor.indoor": FakeState("25", unit="°C"), "sensor.house": FakeState(str(house), unit="kW"),
                     "select.m": FakeState("Heating", attributes={"options": list(P._PA_TUYA)}),
                     "number.d": FakeState("50", attributes={"min": 30, "max": 63}), "number.s": FakeState("35", attributes={"min": 25, "max": 63}),
                     "switch.pump": FakeState("on")}.items():
            h.states.set(k, v)
        await solve(c)
        seen = []
        for m in range(enter, until):
            now = five + timedelta(minutes=m)
            dtu.freeze(now)
            if acts and m in acts:
                await acts[m](c, now)
            await pa.apply(c, now)
            for _d, _s, data in list(h.services.calls):
                v, ent = (data or {}).get("option", (data or {}).get("value")), (data or {}).get("entity_id")
                if v is not None and h.states.get(ent):
                    h.states.get(ent).state = str(v)
            h.services.calls.clear()
            inp = c.arbiter_inputs()
            i = pa.plan_step_index(inp.plan, now)
            kw = 0.0 if i is None else float(list(inp.plan.dhw_power_schedule or [0.0] * (i + 1))[i])
            seen.append((m, pa.step_supply(inp, boost.held_for(c), now), pa.step_duty(inp.plan, now), round(kw, 2)))
        on = [bool(s) for _m, s, _d, _k in seen]
        after = [x for x in seen if x[0] >= 15 and x[1]]
        starts = sum(b and not a for a, b in zip(on, on[1:]))
        runs, n = [], 0
        for v in on + [False]:
            if v:
                n += 1
            elif n:
                runs.append(n)
                n = 0
        print(f"{name:45s} | min on after 17:15 {len(after):2d} | levels {sorted({x[3] for x in after})} | starts after the first {starts} | runs {runs}", flush=True)
    try:
        asyncio.run(run())
    finally:
        dtu.freeze(None)


def load(kw):
    async def act(c, now):
        c.hass.states.set("sensor.house", FakeState(str(kw), unit="kW"))
        await solve(c)
    return act


async def replan(c, now):
    await solve(c)


def order(fn, then=False):
    async def act(c, now):
        fn(c, now)
        if then:
            await solve(c)
    return act


def fuse(a, n):
    return {"fuse_guard_enabled": True, "main_fuse_amperes": a, "main_fuse_phases": n}


if __name__ == "__main__":
    go("null: no limit")
    go("null: shortest run 0", {"mode_leg_dhw_min_minutes": 0})
    for f, kws in ((fuse(25, 1), (0.3, 3.0, 5.7)), (fuse(16, 2), (0.3, 5.0, 7.3)), (fuse(16, 3), (0.3, 8.0, 11.0))):
        for kw in kws:
            go(f"fuse {f['main_fuse_amperes']} A x{f['main_fuse_phases']}, house {kw} kW", f, {15: load(kw)})
    for share in (0.5, 0.25, 0.1):
        go(f"silent window at {share}", {"quiet_silent_windows": "17:15-19:00", "silent_mode_power_fraction": share})
    hw = lambda on, block=False: (lambda c, now: boost.held_for(c).set("dhw", on, now, block=block))
    go("hot water blocked 17:16, no new plan", None, {16: order(hw(True, True))})
    go("hot water blocked 17:16, new plan", None, {16: order(hw(True, True), True)})
    go("all blocked 17:16", None, {16: order(lambda c, n: (boost.held_for(c).set("dhw", True, n, block=True), boost.held_for(c).set("space", True, n, block=True)))})
    go("mode off 17:16", None, {16: order(lambda c, n: setattr(c, "_mode", "off"))})
    go("hot water switched off 17:16, no new plan", None, {16: order(lambda c, n: with_config(c, {"dhw_enabled": False}))})
    go("boost on 17:15, off 17:17", None, {15: order(hw(True)), 17: order(hw(False))})
    go("boost alone 17:14-17:16, plan idle", {"dhw_schedule_enabled": False}, {14: order(hw(True)), 16: order(hw(False))}, tank=55.0)
    go("off window 17:15", {"quiet_off_windows": "17:15-19:00"})
    for every in (1, 2, 5):
        go(f"fuse comes and goes, new plan every {every} min", fuse(25, 1),
           {15 + k * every: load(5.7 if k % 2 == 0 else 0.3) for k in range(0, 15 // every)})
