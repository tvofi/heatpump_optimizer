"""b8-73: after a manual switch-off during a fault hold, when does the optimizer switch the pump on again?
Run from the export root: PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/exec_fault.py"""
import sys as _s; _s.path.insert(0, __file__.rsplit('/', 1)[0]); import checkenv  # noqa: F401  thread pin and closing RESULT lines
import asyncio, logging, sys
from datetime import timedelta
sys.dont_write_bytecode = True
logging.disable(logging.CRITICAL)
from homeassistant.util import dt
from harness import FakeEntry, FakeHass, FakeState
from plants import _LC_DATA, _R11AR_T0 as T0, _r11ar_plan
from heatpump_optimizer import boost, pump_arbiter as pa, fault_hold
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord

timers = []
pa.async_track_time_interval = lambda _h, fn, _i: (timers.append(fn), (lambda: None))[1]
from heatpump_optimizer.const import DEFAULT_OPTIMIZATION_INTERVAL as CYCLE  # the shipped cycle, minutes
OFF_AT, END = 3, 75  # minutes


async def run(name, duties, duty="observe", outdoor=5.0, user_off=True, fault="on", off_at=OFF_AT):
    timers.clear()
    hass = FakeHass({
        "switch.hp": FakeState("on", last_updated=T0 - timedelta(hours=1)),
        "binary_sensor.pump_fault": FakeState(fault, last_updated=T0 - timedelta(minutes=30)),
        "sensor.outdoor": FakeState(str(outdoor), unit="°C", last_updated=T0),
        "select.hp_mode": FakeState("Heating", last_updated=T0 - timedelta(hours=1),
                                    attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]})})
    calls, now_min = [], [0]

    def switch(value):
        async def handler(call):
            calls.append((now_min[0], value))
            hass.states.set("switch.hp", FakeState(value, last_updated=T0 + timedelta(minutes=now_min[0])))
        return handler
    hass.services.async_register("switch", "turn_on", switch("on"))
    hass.services.async_register("switch", "turn_off", switch("off"))
    coord = Coord(hass, FakeEntry(data={
        **{k: v for k, v in _LC_DATA.items() if k != "frost_hold"},  # frost hold at its default (on)
        "outdoor_temp_entity": "sensor.outdoor", "heat_pump_switch_entity": "switch.hp",
        "heat_pump_mode_entity": "select.hp_mode", "pump_duty_mode": duty,
        "heat_pump_fault_entity": "binary_sensor.pump_fault"}, entry_id=name))
    coord._mode = "auto"
    plan = _r11ar_plan(duties)
    held_trace = []
    for m in range(END + 1):
        now = T0 + timedelta(minutes=m)
        dt.freeze(now)
        now_min[0] = m
        if user_off and m == off_at:
            hass.states.set("switch.hp", FakeState("off", last_updated=now))
            for ids, action in list(getattr(hass, "state_listeners", [])):
                if "switch.hp" in ([ids] if isinstance(ids, str) else ids):
                    action(type("E", (), {"data": {"new_state": hass.states.get("switch.hp")}})())
        if m % CYCLE == 0:  # the coordinator cycle: read, cut the action, actuate, step tail
            coord._optimization_result, coord._last_optimization = plan, now
            await coord._update_current_state()
            coord._cut_action(HeatPumpOptimizer(coord._thermal_model, coord._ctx._opt_config))
            await coord._apply_action()
            async with pa.state_for(coord).tail_lock:
                await coord._async_step_tail()
        if m:
            for tick in list(timers):
                await tick(now)
        if m in (1, off_at + 1):
            held_trace.append((m, pa.state_for(coord).supply_held))
    watched = any("switch.hp" in ([i] if isinstance(i, str) else i) for i, _a in getattr(hass, "state_listeners", []))
    print(f"RESULT {name}_switch_state_listener={watched} bool")
    holding = fault_hold.held(coord.entry)
    dt.freeze(None)
    on = [t for t, v in calls if v == "on" and t >= off_at]
    print(f"RESULT {name}_fault_holding={holding} bool")
    print(f"RESULT {name}_switch_calls={calls or 'none'} (minute,value)")
    print(f"RESULT {name}_supply_held_at={held_trace} (minute,bool)")
    print(f"RESULT {name}_off_to_on={(on[0] - off_at) if on else 'never(>%d)' % (END - off_at)} min")


async def main():
    await run("plan_on", "ssssssss")
    await run("plan_off", "--------")
    await run("off_then_on_at_15", "-sssssss")
    await run("off_then_on_at_45", "---sssss")
    await run("plan_on_control_duty", "ssssssss", duty="control")
    await run("plan_off_control_duty", "--------", duty="control")
    await run("plan_off_frost_cold", "--------", outdoor=-10.0)
    await run("plan_on_off_at_28", "ssssssss", off_at=28)
    await run("null_no_fault_plan_on", "ssssssss", fault="off")

asyncio.run(main())
