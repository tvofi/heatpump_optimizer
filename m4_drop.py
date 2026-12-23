# Companion to m4_effect.py: a planned hot-water run on a tank the pump would not start on.
# Metric: hot-water kWh drawn, space kWh drawn, final tank, compressor starts for hot water, and
#   the mode writes as landed, over the planned run.
# Command (repository root): PYTHONPATH=tests/hastub python3 <dir>/m4_drop.py
# Rules (in-memory over production):
#   today    unpatched
#   blind    the round-1 rule: a run opens on the tank alone, the plan copy read by _arbitrate only
#   served   a run also opens on the charge-under-way reading the solve uses
#            (pump_signals.with_dhw_under_way); the copy read by _arbitrate and _lead_mode
#   served+off   the same, and step_supply reads the copy too
# On the spike tree `today` is the spike itself, and the frequency target's rows print too.
# Set-point 48, hysteresis 5: the pump starts a charge below 43. One process per case.
import asyncio
import multiprocessing as mp
import os
import sys
from dataclasses import dataclass, replace
from datetime import timedelta
from types import SimpleNamespace as NS

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_effect as m4  # noqa: E402
from harness import FakeState  # noqa: E402

from heatpump_optimizer import boost, const, duty_switch, pump_arbiter as pa, pump_mode, pump_signals  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402

SW = "switch.m4_pump"
#   name: space plan, dhw plan, tank at start, mode at start, charge running at start, switch reads
CASES = {
    "tank45_dhw1": ([0, 0, 0], [0, 2, 0], 45.0, "Heating", False, None),
    "tank45_both4": ([0, 1.5, 1.5, 1.5, 1.5, 0], [0, 2, 2, 2, 2, 0], 45.0, "Heating", False, None),
    "null_tank36": ([0] * 6, [0, 2, 2, 2, 2, 0], 36.0, "Heating", False, None),
    "underway_dhw1": ([0, 0, 0], [0, 2, 0], 40.0, "DHW (Hot Water)", True, None),
    "underway_both1": ([0, 1.5, 0], [0, 2, 0], 40.0, "Heating + DHW", True, None),
    "switch_dhw1": ([0, 0, 0], [0, 2, 0], 45.0, "Heating", False, "off"),
    "switch_both1": ([0, 1.5, 0], [0, 2, 0], 45.0, "DHW (Hot Water)", False, "off"),
    "switch_null36": ([0, 0, 0], [0, 2, 0], 36.0, "Heating", False, "off"),
}


@dataclass
class _S:
    dhw_charge_under_way: bool = True


class Latch:
    step = None
    open = False


def under_way(coord, inp):
    """What a solve now would read as ``dhw_charge_under_way`` (duty_switch.solve_fields)."""
    rec = duty_switch.record_for(coord)
    running, pending = duty_switch.running_now(rec, inp.action), rec.signal.tracker.pending
    newest = running if pending is None or pending[0] is None else pending[0]
    mode = pump_mode.capability(getattr(pa._slot_state(inp, "mode"), "state", None))
    if getattr(pa.supply_switch(inp), "state", None) == "off":
        return False                            # a pump switched off runs no charge
    observed = pump_signals.read_duty(pa._reader(inp.hass, inp.config))[0]
    return pump_signals.with_dhw_under_way(
        _S(), NS(mode=mode, mode_observed=mode.known), newest, inp.action, observed).dhw_charge_under_way


def effective(coord, latch, inp, now, rule):
    """``inp`` with the run's hot water zero while the run is not open; judged once per step."""
    i, dhw = pa.plan_step_index(inp.plan, now), list(inp.plan.dhw_power_schedule)
    if i is None or not dhw[i] > 0.0:
        latch.step, latch.open = None, False
        return inp
    if latch.step != i:
        below, tank = pa._dhw_start_below_c(inp), inp.state.dhw_temperature
        latch.open = latch.open or below is None or tank is None or tank < below or (
            rule != "blind" and under_way(coord, inp))
        latch.step = i
    if latch.open:
        return inp
    end = next((k for k in range(i, len(dhw)) if not dhw[k] > 0.0), len(dhw))
    plan = NS(**vars(inp.plan))
    plan.dhw_power_schedule = dhw[:i] + [0.0] * (end - i) + dhw[end:]
    return replace(inp, plan=plan)


def case(job):
    name, rule = job
    space, dhw, tank, mode, charging, switch = CASES[name]
    space, dhw = [float(v) for v in space], [float(v) for v in dhw]
    coord = m4.Coord(m4.build_plan(space, dhw), water=35.0, tank=tank)
    coord.hass.states.get(m4.MODE).state = mode
    if switch:
        coord.hass.states._states[SW] = FakeState(switch)
        coord.config = EntryConfig.from_mapping({**dict(coord.config), const.CONF_HEAT_PUMP_SWITCH_ENTITY: SW})
    pump = m4.Pump(coord, water=35.0, tank=tank, space_hyst=3.0, dhw_hyst=5.0)
    pump.mode, pump.dhw_run = mode, charging
    raw, latch, clock, lead = coord.arbiter_inputs, Latch(), [m4.T0], [False]
    orig_arb, orig_lead, orig_sub = pa._arbitrate, pa._lead_mode, pump._sub
    pa.dt_util = NS(**{**vars(pa.dt_util), "now": lambda: clock[0]})
    copied = rule != "today"

    async def arbitrate(c, held, inp, *a, **k):
        return await orig_arb(c, held, effective(c, latch, inp, clock[0], rule) if copied else inp, *a, **k)

    async def lead_mode(c, on):
        lead[0] = True
        await orig_lead(c, on)
        lead[0] = False
    pa._arbitrate, pa._lead_mode = arbitrate, lead_mode

    def inputs():
        inp = raw()
        return effective(coord, latch, inp, clock[0], rule) if copied and rule != "blind" and lead[0] else inp
    coord.arbiter_inputs = inputs

    def sub(dt):
        if switch and coord.hass.states.get(SW).state != "on":
            pump.run = pump.dhw_run = False
            pump.s = 0.0
            return
        orig_sub(dt)
    pump._sub = sub
    last, writes, seen = False, [], 0
    for m in range(len(space) * m4.STEP_MIN):
        k = m // m4.STEP_MIN
        clock[0] = m4.T0 + timedelta(minutes=m, seconds=20)
        coord.action = {"mode": "eco", "power": space[k], "dhw_power": dhw[k]}
        coord.state.dhw_temperature = round(pump.tank, 2)
        if switch:
            inp = raw()
            on = pa.step_supply(effective(coord, latch, inp, clock[0], rule) if rule == "served+off" else inp,
                                boost.held_for(coord), clock[0])
            if on and not last:
                asyncio.run(pa.write_supply(coord, SW, True, "step"))
                coord.hass.states.get(SW).state = "on"
                last = True
        pump.minute(m)
        calls = coord.hass.services.calls
        for _d, _s, data in calls[seen:]:
            if data.get("entity_id") in (m4.MODE, SW):
                writes.append((m, "on" if data["entity_id"] == SW else data.get("option")))
        seen = len(calls)
    kwh = [sum(r[c] for r in pump.log) / 60 for c in (1, 2)]
    return f"RESULT {name:15s} {rule:10s} dhw_kwh={kwh[1]:.2f} space_kwh={kwh[0]:.2f} tank_end={pump.tank:.1f} dhw_starts={pump.dhw_starts} writes={writes}"


def freq():
    """The frequency target's kW on a run not served, and where nothing may be zeroed (spike tree only)."""
    now, out = m4.T0 + timedelta(minutes=16), []
    pa.dt_util = NS(**{**vars(pa.dt_util), "now": lambda: now})
    for name in ("not_served", "boost", "disinfection", "experiment", "duty_off_after_control", "tank_below_start"):
        coord = m4.Coord(m4.build_plan([0.0, 1.5, 0.0], [0.0, 2.0, 0.0]), water=35.0, tank=36.0 if name == "tank_below_start" else 45.0)
        coord.action = {"mode": "eco", "power": 1.5, "dhw_power": 2.0}
        before = pa.served_kw(coord, (1.5, 2.0)) if name == "duty_off_after_control" else None
        if name == "boost":
            boost.held_for(coord).active = lambda channel, _now: channel == boost.CHANNEL_DHW
        elif name == "disinfection":
            coord.action["dhw_reason"] = pa.REASON_LEGIONELLA
        elif name == "experiment":
            coord.action["mode"] = "system_identification"
        elif before is not None:
            coord.config = EntryConfig.from_mapping({**dict(coord.config), "pump_duty_mode": "off"})
        out.append(f"RESULT freq_{name} target_kw={pa.served_kw(coord, (1.5, 2.0))} of 3.5")
    return out


if __name__ == "__main__":
    if hasattr(pa, "served_kw"):
        print("\n".join(freq()))
    rules = ("today", "blind", "served", "served+off")
    jobs = [(n, r) for n in CASES for r in rules if r != "served+off" or CASES[n][5]]
    with mp.get_context("fork").Pool(min(4, os.cpu_count() or 1), maxtasksperchild=1) as pool:
        print("\n".join(pool.map(case, jobs, chunksize=1)))
