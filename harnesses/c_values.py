"""D16 round 12, seat c: VALUE under the solve-failure and update-failure holds, coord_all_features rig.

Metric: per hold, the entity state the last services.async_call left (switch.hp, select.pump_mode,
number.dhw_set) at an instant inside plan step k, against the oracle read by plain indexing into
the harness's own OptimizationResult (power_schedule / dhw_power_schedule), or against the baseline
row (switch on, "Heating + DHW", the configured 50 C tank) once the plan is stale or has run out.
Every minute of the clock runs both one-minute ticks Home Assistant would run (the arbiter's apply
and the supply/step tick); a cycle is the real _async_update_data with its fault injected.

Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/c_values.py [--perturb fix_update_handback|freeze_step|no_tick]
Expected (unedited, baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox):
  RESULT solve_fail_step_mismatch=0 cells         (solve-failure hold, steps 1..4: every graded value = plan row)
  RESULT solve_fail_runout_baseline_miss=2 cells  (synthetic 4-step plan past its end, not stale: unreachable in production, horizon 24 h > stale limit <= 360 min)
  RESULT solve_fail_stale_baseline_miss=0 cells   (plan stale: baseline row reached)
  RESULT update_fail_step_mismatch=0 cells        (update-failure hold before staleness: tick writes = plan row)
  RESULT update_fail_stale_baseline_miss=2 cells  (update-failure hold past staleness: switch.hp left off, mode not handed back) +-0
  RESULT update_fail_stale_switch_writes=0 count
  RESULT price_raise_stale_baseline_miss=2 cells  (same path reached by the price latch's UpdateFailed)
--perturb fix_update_handback: the update-failure path runs off_restore.async_cycle(stale) before it
  raises (the one-line fix, in memory): update_fail_stale_baseline_miss 2 -> 0, switch writes 0 -> 1.
--perturb freeze_step: pump_arbiter.plan_step_index answers step 0 forever (in memory):
  solve_fail_step_mismatch rises above 0 (the step grading is live).
--perturb no_tick: pump_arbiter.supply_tick does nothing (in memory): the held arms lose the step's
  re-cut, states_update_hold_vs_unheld_diff 0 -> 20 (the per-state differential is live; the solve arm
  stays 0 because its cycle still re-reads the step through pump_arbiter.cycle_supply).
Also: RESULT solve_fail_vs_healthy_diff=0, RESULT states_solve_hold_vs_unheld_diff=0, states_update_hold_vs_unheld_diff=0 (11 states each).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import json
import sys
import time
from datetime import datetime, timedelta
from unittest import mock

sys.path[:0] = ["tests/hastub", "tests", "custom_components"]

import golden  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.helpers.update_coordinator import UpdateFailed  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import coordinator as cm  # noqa: E402
from heatpump_optimizer import off_restore, pump_arbiter  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult  # noqa: E402

PERTURB = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None
_cpu0, _th0 = time.process_time(), time.thread_time()

T0 = datetime(2026, 1, 10, 6, 0, tzinfo=dt_util.DEFAULT_TIME_ZONE)
TUYA = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]
BASE = {
    "select.pump_mode": "Heating + DHW", "number.dhw_set": "50", "number.water_set": "45",
    "switch.hp": "on", "number.freq": "70", "number.valve": "22", "switch.vvc": "on",
    "number.offset": "0", "switch.dis": "off",
    "mqtt:ecl110/displace/set": "0", "mqtt:ecl110/command": "0",
}
P, F = 5.0, 1.0  # the rig's max_electrical_power and min_electrical_power: P >= 3f
PARTIAL, DHW = (F + P) / 2, 2 * F
BASELINE = {"switch.hp": "on", "select.pump_mode": "Heating + DHW", "number.dhw_set": "50"}
_IDS = iter(range(10_000))


def _window(start_h, end_h):
    def at(h):
        return dt_util.as_local(T0 + timedelta(hours=h)).strftime("%H:%M")
    return f"{at(start_h)}-{at(end_h)}"


def config(**extra):
    return {
        **golden.coordinator_scenarios()["coord_all_features"],
        "dhw_setpoint": 50.0, "pump_duty_mode": "control",
        "heat_pump_mode_entity": "select.pump_mode", "dhw_setpoint_entity": "number.dhw_set",
        "space_setpoint_entity": "number.water_set", "space_setpoint_unit": "flow",
        "heat_pump_switch_entity": "switch.hp",
        "compressor_freq_entity": "number.freq", "freq_control_mode": "control",
        "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve",
        "vvc_pump_entity": "switch.vvc", "heat_curve_displace_entity": "number.offset",
        "ecl110_displace_set_topic": "ecl110/displace/set", "ecl110_command_topic": "ecl110/command",
        "dhw_disinfection_switch_entity": "switch.dis", "dhw_disinfection_mode": "control",
        "dhw_windows": _window(2, 3),
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "frost_hold": False,
        **extra,
    }


def states():
    return {
        "select.pump_mode": FakeState(BASE["select.pump_mode"], attributes={"options": list(TUYA)}),
        "number.dhw_set": FakeState(BASE["number.dhw_set"], attributes={"min": 40, "max": 63}),
        "number.water_set": FakeState(BASE["number.water_set"], attributes={"min": 25, "max": 63}),
        "switch.hp": FakeState(BASE["switch.hp"]),
        "number.freq": FakeState(BASE["number.freq"], attributes={"min": 20, "max": 90}),
        "number.valve": FakeState(BASE["number.valve"], attributes={"min": 15, "max": 30}),
        "switch.vvc": FakeState(BASE["switch.vvc"]),
        "number.offset": FakeState(BASE["number.offset"], unit="K", attributes={"min": -10, "max": 10, "step": 1}),
        "switch.dis": FakeState(BASE["switch.dis"]),
        "mqtt:ecl110/displace/set": FakeState(BASE["mqtt:ecl110/displace/set"]),
        "mqtt:ecl110/command": FakeState(BASE["mqtt:ecl110/command"]),
        "sensor.indoor": FakeState("21.0", unit="°C"),
        "sensor.outdoor": FakeState("-5.0", unit="°C"),
    }


def key(data):
    data = data or {}
    return data.get("entity_id") or (f"mqtt:{data['topic']}" if "topic" in data else None)


def settle(hass):
    """Apply every recorded call to the state machine, as the device would; return them."""
    calls = list(hass.services.calls)
    for _domain, service, data in calls:
        data = data or {}
        ent = key(data)
        if service == "publish" and ent is not None:
            payload = str(data["payload"])
            if payload.startswith("{"):
                payload = str(json.loads(payload)["command"]["displace"])
            hass.states.get(ent).state = payload
            continue
        st = hass.states.get(ent) if isinstance(ent, str) else None
        if st is None:
            continue
        if service == "select_option":
            st.state = str(data["option"])
        elif service in ("set_value", "set_temperature"):
            v = data.get("value", data.get("temperature"))
            st.state = str(int(v) if float(v).is_integer() else v)
        elif service in ("turn_on", "turn_off"):
            st.state = "on" if service == "turn_on" else "off"
    hass.services.calls.clear()
    return calls


def plan(duties):
    """'s' partial space, 'd' hot water 2f, 'b' both, '-' idle; 15-minute steps from T0."""
    n = len(duties)
    return OptimizationResult(
        power_schedule=[PARTIAL if c in "sb" else 0.0 for c in duties],
        room_temp_trajectory=[21.0] * n, slab_temp_trajectory=[21.0] * n,
        timestamps=[T0 + timedelta(minutes=15 * i) for i in range(n)], prices=[1.0] * n,
        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0,
        optimal_setpoints=[21.0] * n, status="ok",
        dhw_power_schedule=[DHW if c in "db" else 0.0 for c in duties], duty_floor_kw=F,
    )


def oracle(result, k):
    """The row for step k, by plain indexing into the harness's own result."""
    space, dhw = result.power_schedule[k], result.dhw_power_schedule[k]
    row = {"switch.hp": "on" if (space > 0 or dhw > 0) else "off"}
    if space > 0 and dhw > 0:
        # 'both': hot water asked first, then the house, inside the one step (either is the row)
        row["select.pump_mode"] = ("DHW (Hot Water)", "Heating + DHW")
    elif space > 0:
        row["select.pump_mode"] = "Heating"
    elif dhw > 0:
        row["select.pump_mode"] = "DHW (Hot Water)"
        row["number.dhw_set"] = "50"
    return row


def build(duties, tank=None, **extra):
    hass = FakeHass(states())
    if tank is not None:
        hass.states.set("sensor.tank", FakeState(str(tank), unit="°C"))
        extra.setdefault("dhw_temp_entity", "sensor.tank")
    entry = FakeEntry(data=config(**extra), entry_id=f"c16_{next(_IDS)}")
    c = Coord(hass, entry)
    entry.runtime_data = c
    c._freq_map.recommend = lambda *_a, **_k: 45.0
    c._freq_last_write = None
    c._optimization_result = plan(duties)
    return hass, c


async def healthy_cycle(c, minute):
    """The cycle's write half at T0+minute on a plan solved at T0 (the rig's _r11ar_cycle, cut first)."""
    dt_util.freeze(T0 + timedelta(minutes=minute))
    c._cut_action()
    await c._apply_action()
    await c.async_publish_current_action(reason="scheduled_update")
    await c._command_frequency()
    await c._command_valve_target()
    await c._async_drive_pumps()


TRAIL = []
STEPS_FAIL = {}


async def ticks(c, start, end):
    """Every minute in (start, end]: the arbiter's one-minute apply and the supply/step tick, each
    minute's calls applied to the state machine as the device would (kept on TRAIL)."""
    held = pump_arbiter.state_for(c)
    for m in range(start + 1, end + 1):
        TRAIL.extend((m, *call) for call in settle(c.hass))
        now = T0 + timedelta(minutes=m)
        dt_util.freeze(now)
        await pump_arbiter.apply(c, now)
        if held.wiring is not None:
            await pump_arbiter.supply_tick(held, held.wiring, now)


def _no_inputs(c):
    async def nothing():
        return None
    c._async_read_inputs = nothing


def _solve_fails(c):
    def boom(_now):
        raise RuntimeError("synthetic solve failure")
    c._forecast_arrays = boom


async def failed_cycle(c, minute, kind):
    """The real _async_update_data at T0+minute with its fault injected; True when it raised."""
    TRAIL.extend((minute, *call) for call in settle(c.hass))
    dt_util.freeze(T0 + timedelta(minutes=minute))
    try:
        await c._async_update_data()
    except UpdateFailed:
        return True
    return False


def read(hass, ents):
    return {e: hass.states.get(e).state for e in ents}


def mismatches(got, want):
    return [(e, got.get(e), v) for e, v in want.items()
            if not (got.get(e) in v if isinstance(v, tuple) else got.get(e) == v)]


async def scenario_solve_fail_steps():
    """Solve at T0; from step 1 on every cycle's solve fails (_note_solve_failure, coordinator.py:671)."""
    duties = "dsdbs-ds"
    hass, c = build(duties)
    await healthy_cycle(c, 1)
    settle(hass)
    c._last_optimization = T0
    _no_inputs(c), _solve_fails(c)
    bad, log = 0, []
    for k in (1, 2, 3, 4):
        await ticks(c, 15 * k - 14 if k == 1 else 15 * (k - 1) + 5, 15 * k)
        settle(hass)
        raised = await failed_cycle(c, 15 * k + 5, "solve")
        settle(hass)
        want = oracle(c._optimization_result, k)
        got = read(hass, want)
        mm = mismatches(got, want)
        bad += len(mm)
        log.append((k, duties[k], raised, c._solve_failures, mm))
        STEPS_FAIL[k] = read(hass, BASELINE)
    return bad, log


async def scenario_healthy_steps():
    """Null control: the same clock and plan, every cycle healthy (cut from the plan, solve not failing)."""
    duties = "dsdbs-ds"
    hass, c = build(duties)
    await healthy_cycle(c, 1)
    settle(hass)
    out = {}
    for k in (1, 2, 3, 4):
        await ticks(c, 15 * k - 14 if k == 1 else 15 * (k - 1) + 5, 15 * k)
        await healthy_cycle(c, 15 * k + 5)
        settle(hass)
        out[k] = read(hass, BASELINE)
    return out


#: state -> (plan duties with the state at step 2, build kwargs, setup)
ALL = ("select.pump_mode", "number.dhw_set", "number.water_set", "switch.hp", "number.freq", "number.valve",
       "switch.vvc", "number.offset", "switch.dis", "mqtt:ecl110/displace/set", "mqtt:ecl110/command")
STATES = {
    "idle": ("s-" + "-" * 6, {}, None),
    "min-cold-tank": ("--m-----", {"tank": 20.0}, None),
    "partial": ("--s-----", {}, None),
    "full": ("--f-----", {}, None),
    "dhw-only": ("--d-----", {}, None),
    "both": ("--b-----", {}, None),
    "boost-partial": ("--s-----", {}, "boost"),
    "disinfection": ("--s-----", {"tank": 50.0}, "disinfect"),
    "unavailable": ("--s-----", {}, "unavailable"),
    "observe": ("--s-----", {"pump_duty_mode": "observe"}, None),
    "off": ("--s-----", {"pump_duty_mode": "off"}, None),
}


def plan_of(duties):
    r = plan(duties.replace("m", "s").replace("f", "s"))
    r.power_schedule = [F if ch == "m" else P if ch == "f" else v for ch, v in zip(duties, r.power_schedule)]
    return r


async def _state_run(state, hold):
    """One coordinator through step 2 (state ``state``) with ``hold`` in force from step 1 on:
    None (healthy cycles), "solve" (every solve fails) or "update" (every cycle raises)."""
    duties, kw, setup = STATES[state]
    hass, c = build(duties, **kw)
    c._optimization_result = plan_of(duties)
    await healthy_cycle(c, 1)
    settle(hass)
    c._last_optimization = T0
    if hold == "solve":
        _no_inputs(c), _solve_fails(c)
    elif hold == "update":
        async def broken():
            raise RuntimeError("synthetic input-read failure")
        c._async_read_inputs = broken
    at = 2 * 15 + 5
    await ticks(c, 1, 30)
    if setup == "boost":
        from heatpump_optimizer import boost
        dt_util.freeze(T0 + timedelta(minutes=30))
        # the press as boost.press runs it: the record, then the plan in hand actuated
        boost.held_for(c).set(boost.CHANNEL_SPACE, True, T0 + timedelta(minutes=30), duration=timedelta(hours=1))
        await c.async_apply_held()
    elif setup == "disinfect":
        dt_util.freeze(T0 + timedelta(minutes=30))
        await c._legionella.disinfect.turn_on(dhw_blocked=False)
    elif setup == "unavailable":
        hass.states.get("switch.hp").state = "unavailable"
    await ticks(c, 30, at)
    if hold is None:
        await healthy_cycle(c, at)
    else:
        await failed_cycle(c, at, hold)
    await ticks(c, at, at + 3)
    TRAIL.extend((at + 3, *call) for call in settle(hass))
    return read(hass, ALL)


async def scenario_states():
    """Per state: the entity states the last writes left at step 2 + 8 min, held against unheld."""
    diffs = {"solve": [], "update": []}
    for state in STATES:
        base = await _state_run(state, None)
        for hold in diffs:
            got = await _state_run(state, hold)
            diffs[hold] += [(state, e, base[e], got[e]) for e in ALL if base[e] != got[e]]
    return diffs


async def scenario_solve_fail_runout():
    """A 4-step plan (last step idle) held by solve failures past its last step, not yet stale (< 90 min)."""
    hass, c = build("ss--")
    await healthy_cycle(c, 1)
    settle(hass)
    c._last_optimization = T0
    _no_inputs(c), _solve_fails(c)
    await ticks(c, 1, 50)
    await failed_cycle(c, 50, "solve")
    settle(hass)
    pre = read(hass, BASELINE)
    await ticks(c, 50, 65)
    await failed_cycle(c, 65, "solve")
    await ticks(c, 65, 80)
    await failed_cycle(c, 80, "solve")
    await ticks(c, 80, 84)
    settle(hass)
    got = read(hass, BASELINE)
    return len(mismatches(got, BASELINE)), (pre, got, c._plan_is_stale())


async def scenario_solve_fail_stale():
    """An 8-step plan held by solve failures until it is stale (95 min > 90)."""
    hass, c = build("ss--ss--")
    await healthy_cycle(c, 1)
    settle(hass)
    c._last_optimization = T0
    _no_inputs(c), _solve_fails(c)
    for m in (35, 65, 95):
        await ticks(c, m - 30 if m > 35 else 1, m)
        await failed_cycle(c, m, "solve")
    await ticks(c, 95, 99)
    settle(hass)
    got = read(hass, BASELINE)
    return len(mismatches(got, BASELINE)), (got, c._plan_is_stale())


async def scenario_update_fail(price=False):
    """Solve at T0 (step 0 idle: the supply is switched off); from then every cycle raises before it
    actuates (_fail_update_held, coordinator.py:11074). Steps 1..4 are graded on what the ticks write;
    past 90 min the plan is stale and the baseline row is owed."""
    duties = "-sd-s----"  # steps 5.. idle: the supply is off when the plan goes stale
    hass, c = build(duties)
    await healthy_cycle(c, 1)
    settle(hass)
    c._last_optimization = T0

    async def broken():
        if price:  # the price latch's raise once no published price covers now (_raise_price_failed)
            raise UpdateFailed("synthetic: no published price covers now")
        raise RuntimeError("synthetic input-read failure")
    c._async_read_inputs = broken
    bad, log, sw_writes = 0, [], 0
    last = 1
    for k in (1, 2, 3, 4):
        await ticks(c, last, 15 * k + 5)
        last = 15 * k + 5
        await failed_cycle(c, last, "update")
        settle(hass)
        # graded on the supply alone: the tick writes the supply, the arbiter's tick the mode
        want = oracle(c._optimization_result, k)
        mm = mismatches(read(hass, want), want)
        bad += len(mm)
        log.append((k, duties[k], mm))
    mark = len(TRAIL)
    for m in (95, 125, 155):
        await ticks(c, last, m)
        last = m
        raised = await failed_cycle(c, m, "update")
    await ticks(c, last, last + 4)
    TRAIL.extend((last, *call) for call in settle(hass))
    sw = [(m, s) for m, _d, s, d in TRAIL[mark:] if key(d) == "switch.hp"]
    print("update-fail switch.hp writes from minute", last - 60, ":", sw)
    sw_writes = sum(1 for m, _s in sw if m > 90)
    got = read(hass, BASELINE)
    return bad, log, len(mismatches(got, BASELINE)), sw_writes, (got, raised, c._plan_is_stale())


def _apply_perturbation(stack):
    if PERTURB == "freeze_step":
        stack.append(mock.patch.object(pump_arbiter, "plan_step_index", lambda result, now: 0))
    elif PERTURB == "no_tick":
        async def idle(*_a, **_k):
            return None
        stack.append(mock.patch.object(pump_arbiter, "supply_tick", idle))
    elif PERTURB == "fix_update_handback":
        real = Coord._async_update_data

        async def patched(self):
            try:
                return await real(self)
            except UpdateFailed:
                # the one-line fix: the failing cycle still runs the stale hand-back
                await off_restore.async_cycle(self.hass, self.entry, cm._ctx_of(self)._config,
                                              self._mode == cm.MODE_OFF, cm._plan_let_go(self))
                raise
        stack.append(mock.patch.object(Coord, "_async_update_data", patched))
    elif PERTURB:
        raise SystemExit(f"unknown perturbation {PERTURB}")


async def main():
    patches = []
    _apply_perturbation(patches)
    for p in patches:
        p.start()
    try:
        b1, log1 = await scenario_solve_fail_steps()
        healthy = await scenario_healthy_steps()
        b2, info2 = await scenario_solve_fail_runout()
        b3, info3 = await scenario_solve_fail_stale()
        b4, log4, b5, sw, info5 = await scenario_update_fail()
        _b6, _l6, b7, sw7, info7 = await scenario_update_fail(price=True)
        sdiff = await scenario_states()
    finally:
        for p in patches:
            p.stop()
        dt_util.freeze(None)
    print("perturbation:", PERTURB)
    print("solve-fail steps:", log1)
    print("solve-fail runout (pre, after, stale):", info2)
    print("solve-fail stale (after, stale):", info3)
    print("update-fail steps:", log4)
    print("update-fail stale (after, raised, stale):", info5)
    diff = sum(1 for k in healthy for e in healthy[k] if healthy[k][e] != STEPS_FAIL[k][e])
    print("healthy null control per step:", healthy)
    print(f"RESULT solve_fail_step_mismatch={b1} cells")
    print(f"RESULT solve_fail_vs_healthy_diff={diff} cells")
    print(f"RESULT solve_fail_runout_baseline_miss={b2} cells")
    print(f"RESULT solve_fail_stale_baseline_miss={b3} cells")
    print(f"RESULT update_fail_step_mismatch={b4} cells")
    print(f"RESULT update_fail_stale_baseline_miss={b5} cells")
    print(f"RESULT update_fail_stale_switch_writes={sw} count")
    print("price-outage raise stale (after, raised, stale):", info7)
    print(f"RESULT price_raise_stale_baseline_miss={b7} cells")
    print("per-state held vs unheld diffs:", sdiff)
    print(f"RESULT states_solve_hold_vs_unheld_diff={len(sdiff['solve'])} cells")
    print(f"RESULT states_update_hold_vs_unheld_diff={len(sdiff['update'])} cells")


asyncio.run(main())
_cpu, _th = time.process_time() - _cpu0, time.thread_time() - _th0
print(f"RESULT thread_factor={_cpu / _th if _th else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    with open("/proc/vmstat") as fh:
        print("RESULT swapins=" + next(l.split()[1] for l in fh if l.startswith("pswpin")))
except (OSError, StopIteration):
    print("RESULT swapins=0")
