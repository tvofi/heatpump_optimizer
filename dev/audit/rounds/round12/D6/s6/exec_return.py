"""b8-85/b8-89: how often is the heating mode rewritten while the select stays on cooling?
Run from the export root: PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/exec_return.py"""
import sys as _s; _s.path.insert(0, __file__.rsplit('/', 1)[0]); import checkenv  # noqa: F401  thread pin and closing RESULT lines
import asyncio, logging, sys
from datetime import timedelta
sys.dont_write_bytecode = True
logging.disable(logging.CRITICAL)
from homeassistant.util import dt
from harness import FakeEntry, FakeHass, FakeState
from plants import _LC_DATA, _R11AR_T0 as T0, _r11ar_plan
from heatpump_optimizer import pump_arbiter as pa, supply_hold, const
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord

timers = []
pa.async_track_time_interval = lambda _h, fn, _i: (timers.append(fn), (lambda: None))[1]
CYCLE, END = const.DEFAULT_OPTIMIZATION_INTERVAL, 60
OPTIONS = ["Heating", "Cooling", "DHW (Hot Water)", "Cooling + DHW", "Heating + DHW"]


async def run(name, duties, *, switch, duty="observe", mode="Cooling"):
    timers.clear()
    states = {"select.hp_mode": FakeState(mode, last_updated=T0 - timedelta(hours=1), attributes={"options": OPTIONS}),
              "sensor.outdoor": FakeState("5", unit="°C", last_updated=T0)}
    data = {**_LC_DATA, "outdoor_temp_entity": "sensor.outdoor", "heat_pump_mode_entity": "select.hp_mode",
            "no_cooling_circuit": True, "pump_duty_mode": duty}
    if switch:
        states["switch.hp"] = FakeState("on", last_updated=T0 - timedelta(hours=1))
        data["heat_pump_switch_entity"] = "switch.hp"
    hass = FakeHass(states)
    writes, now_min = [], [0]

    async def select(call):  # the pump never takes it: the state stays cooling
        writes.append(now_min[0])
    hass.services.async_register("select", "select_option", select)
    coord = Coord(hass, FakeEntry(data=data, entry_id=name))
    coord._mode = "auto"
    plan = _r11ar_plan(duties)
    for m in range(END + 1):
        now = T0 + timedelta(minutes=m)
        dt.freeze(now)
        now_min[0] = m
        if m % CYCLE == 0:
            coord._optimization_result, coord._last_optimization = plan, now
            await coord._update_current_state()
            coord._cut_action(HeatPumpOptimizer(coord._thermal_model, coord._ctx._opt_config))
            await coord._apply_action()
            async with pa.state_for(coord).tail_lock:
                await coord._async_step_tail()
        if m:
            for tick in list(timers):
                await tick(now)
    dt.freeze(None)
    issue = [i[1] for i in getattr(hass, "issues", []) if i[1] == supply_hold.ISSUE_RETURN]
    print(f"RESULT {name}_write_times={writes} min")
    print(f"RESULT {name}_kept_cooling_issue={bool(issue)} bool")


async def main():
    print(f"RESULT cycle_interval={CYCLE} min")
    for duty in ("observe", "control"):
        await run(f"switch_heat_{duty}", "ssssssss", switch=True, duty=duty)
        await run(f"noswitch_heat_{duty}", "ssssssss", switch=False, duty=duty)
    await run("switch_idle", "--------", switch=True)
    await run("noswitch_idle", "--------", switch=False)
    await run("null_select_heating", "ssssssss", switch=True, mode="Heating")

asyncio.run(main())
