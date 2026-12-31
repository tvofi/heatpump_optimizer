import asyncio, sys
from datetime import datetime, timedelta, timezone
sys.path.insert(0, "tests")
from harness import FakeHass
from heatpump_optimizer import legionella as L, disinfection as D
from heatpump_optimizer.thermal_model import ThermalParameters
REASON_LEGIONELLA = L.REASON_LEGIONELLA
from heatpump_optimizer.const import DHW_LEGIONELLA_BOOST_MAX_HOURS
T0 = datetime(2026, 3, 2, 12, 0, tzinfo=timezone.utc)

def rig(eid):
    act = {"dhw_reason": REASON_LEGIONELLA}
    g = L.LegionellaGuard(FakeHass(), eid, lambda: ThermalParameters(dhw_enabled=True, dhw_legionella_enabled=True,
        dhw_legionella_temp=60.0, dhw_setpoint=52.0), {"dhw_temp_entity": "sensor.tank"}, action=lambda: {**act, "plan_start": None, "cycle_shown": True},
        disinfect=D.DisinfectionSwitch({}, None, lambda *_: None), dhw_blocked=lambda: False,
        interrupted=lambda s: None, read_tank=lambda: 50.0)
    g.sensor_step.observe(50.1)
    return g, act

async def cycle(step_h):
    """Boost opens at T0; the clock is then set back step_h; tank later holds 61 C."""
    g, act = rig(f"c{step_h}")
    g.last_cycle = T0 - timedelta(days=8)
    L.dt_util.freeze(T0); await g.async_track_cycle(50.0); act["dhw_reason"] = "idle"
    t = T0 - timedelta(hours=step_h)
    out = []
    for i in range(1, 8):   # 7 h of real time after the step, tank at target
        L.dt_util.freeze(t + timedelta(hours=i))
        await g.async_observe(61.0, None)
        await g.async_track_cycle(61.0)
        out.append(int(g.holding))
    return g.last_cycle is not None and g.last_cycle > T0 - timedelta(days=1) - timedelta(hours=step_h), out

async def countdown(step_h):
    """Fresh install counting from T0; clock set back step_h; hours_since over the next 48 h."""
    g, _ = rig(f"d{step_h}")
    g.counted_from = T0
    rows = []
    for h in (0, 24, 48):
        L.dt_util.freeze(T0 - timedelta(hours=step_h) + timedelta(hours=h))
        await g.async_observe(None, None)
        rows.append(g.hours_since())
    return rows

async def main():
    bad = 0
    control = sys.argv[1:] == ["control"]  # no step back: exits 0
    for s in ((0,) if control else (0, 6)):
        credited, active = await cycle(s)
        print(f"step={s}h credited={credited} duty held on hot water at hour 1..7={active} (bound {DHW_LEGIONELLA_BOOST_MAX_HOURS} h)")
        bad |= any(active[1:])  # bounded by the stall: informational unless held past hour 1
    for s in ((0,) if control else (0, 48)):
        r = await countdown(s)
        print(f"step={s}h counted_from-only hours_since at +0,+24,+48: {r}")
        bad |= r[2] - r[1] < 23
    sys.exit(int(bool(bad)))
asyncio.run(main())
