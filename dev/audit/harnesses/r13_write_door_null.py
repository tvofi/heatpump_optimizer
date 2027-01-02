#!/usr/bin/env python3
"""ADR-R13-001 null control: a house whose devices take every write gets the same calls, at the same minutes, before and after.

Drives the real coordinator over a hand-built plan, three hours minute by minute: the
half-hourly cycle (state, cut action, apply, step tail), the arbiter's pass and the step
tick each minute. Every device keeps what it is sent. What is compared is the full list of
(minute, service, entity or topic, value) each tree sends.

Matrix: one floor, two floors and three zone groups; a buffer tank and none; the valve none,
read, and written as a room and as a flow target; hot water on and off; the pump's duty
observed, controlled, and off; the heat curve over a topic, an offset number and a stored
number; a compressor frequency and circulation pumps on every second house.

RESULT houses, houses_with_calls: the matrix, and how much of it sends anything.
RESULT calls: the calls of the tree before.
RESULT moved: houses whose list differs. 0 wanted.
RESULT moved_in_minute: houses that send other calls in some minute, whatever the order inside it. 0 wanted, also where the
order of a minute's writers is what changed (ADR-R13-002: the tick takes the cycle's).
RESULT seen_lost: houses that differ when this tree's devices lose every value at minute 50; 0
would mean the comparison sees nothing.

Command:
  python3 dev/audit/harnesses/r13_write_door_null.py --before <tree at the base> [--after <tree>]
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")

HERE = Path(__file__).resolve()
SHARDS, MINUTES, LOST_AT = 4, 180, 50


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


def houses():
    groups = [{"group_id": f"g{k}", "label": f"g{k}", "thermal_mass_kwh_per_k": 3.0 + k} for k in range(3)]
    shape = {"one floor": {}, "two floors": {"two_zone_mode": "on"}, "three groups": {"zone_groups": groups}}
    written = {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "mixing_valve_target": 22.0}
    valve = {"none": {}, "read": {"mixing_valve_mode": "smart_read"}, "room": written, "flow": {**written, "mixing_valve_write_target_kind": "flow"}}
    curve = {"topic": {"ecl110_displace_set_topic": "e/set", "ecl110_command_topic": "e/cmd"},
             "offset": {"heat_curve_displace_entity": "number.curve", "heat_curve_target_kind": "offset"},
             "stored": {"heat_curve_displace_entity": "number.curve", "heat_curve_target_kind": "persistent"}}
    extras = {"compressor_freq_entity": "number.freq", "freq_control_mode": "control",
              "space_circulation_pump_entity": "switch.circ", "vvc_pump_entity": "switch.vvc"}
    rows = []
    for n, (s, tank, v, water, duty, c) in enumerate(itertools.product(
            shape, (500.0, 0.0), valve, (True, False), ("observe", "control", "off"), curve)):
        rows.append((f"{s}, {tank:.0f} l, valve {v}, water {water}, duty {duty}, curve {c}{', extras' if n % 2 else ''}",
                     {**shape[s], **valve[v], **curve[c], **(extras if n % 2 else {}),
                      "buffer_tank_volume": tank, "dhw_enabled": water, "pump_duty_mode": duty}))
    return rows


def drive(rows, lose):
    """One line of JSON per house: its name and the calls it sent."""
    import asyncio
    import logging
    import tempfile
    from datetime import datetime, timedelta, timezone
    tree = Path.cwd()
    os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
    sys.path[:0] = [str(tree / part) for part in ("tests/hastub", "tests", "custom_components")]
    import solve_state  # noqa: F401 - the suite's own plan setter
    from harness import FakeEntry, FakeHass, FakeState, learners_of
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import heat_curve, pump_arbiter as arb
    try:
        from heatpump_optimizer import step_pass as ticks
    except ImportError:  # a tree with the tick in the arbiter
        ticks = arb
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    from heatpump_optimizer.optimizer import OptimizationResult
    logging.disable(logging.CRITICAL)
    t0, minute = datetime(2026, 1, 14, 12, 0, tzinfo=timezone.utc), timedelta(minutes=1)
    clock = [0.0]
    heat_curve.time = type("Clock", (), {"monotonic": staticmethod(lambda: clock[0])})
    steps = [(0.0, 0.0), (2.5, 0.0), (4.0, 0.0), (1.0, 2.0), (0.0, 2.0), (2.5, 0.0), (0.0, 0.0), (0.0, 0.0), (1.0, 0.0), (4.0, 0.0), (2.5, 2.0), (0.0, 0.0), (2.5, 0.0)]

    def states():
        def number(value, low, high, step, unit):
            return FakeState(value, unit=unit, last_updated=t0 - timedelta(hours=2), attributes={"min": low, "max": high, "step": step})
        return {
            "switch.hp": FakeState("off", last_updated=t0 - timedelta(hours=2)), "switch.circ": FakeState("off"), "switch.vvc": FakeState("off"),
            "select.mode": FakeState("Heating", last_updated=t0 - timedelta(hours=2), attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}),
            "number.dhw": number("50", 25, 65, 1, "°C"), "number.space": number("35", 20, 63, 0.5, "°C"), "number.valve": number("21", 15, 45, 0.5, "°C"),
            "number.freq": number("40", 20, 100, 1, "Hz"), "number.curve": number("0", -9, 9, 1, "K"),
            "sensor.tank": FakeState("42", unit="°C"), "sensor.indoor": FakeState("20.5", unit="°C"), "sensor.outdoor": FakeState("2.0", unit="°C"),
            "sensor.power": FakeState("0.05", unit="kW")}

    async def house(name, config):
        dt_util.freeze(t0)
        hass = FakeHass(states())
        sent, now = [], [0]

        async def call(domain, service, data=None, blocking=False, **_kw):
            entity = data.get("entity_id")
            value = data.get("payload", data.get("option", data.get("value", data.get("temperature", service))))
            sent.append([now[0], f"{domain}.{service}", entity or data["topic"], str(float(value) if isinstance(value, (int, float)) else value)])
            state = hass.states.get(entity) if entity else None
            if state is not None:
                text = {"turn_on": "on", "turn_off": "off"}.get(service, str(value))
                fresh = FakeState(text, last_updated=dt_util.utcnow(), attributes=state.attributes)
                fresh.last_changed = dt_util.utcnow() if text != state.state else state.last_changed
                hass.states.set(entity, fresh)
        hass.services.async_call = call
        entry = FakeEntry(data={
            "price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home", "frost_hold": False,
            "heat_pump_switch_entity": "switch.hp", "heat_pump_mode_entity": "select.mode", "dhw_setpoint_entity": "number.dhw",
            "space_setpoint_entity": "number.space", "space_setpoint_unit": "flow", "dhw_temp_entity": "sensor.tank", "dhw_tank_volume": 200.0,
            "dhw_setpoint": 50.0, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
            "heat_pump_power_entity": "sensor.power", "heat_pump_min_power": 1.0, "heat_pump_max_power": 4.0, "staleness_watchdog_enabled": False,
            "mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0, **config}, entry_id=name)  # its own: the stored holds of one house are no other's
        coord = HeatPumpOptimizerCoordinator(hass, entry)
        entry.runtime_data, coord._mode = coord, "auto"
        water = config["dhw_enabled"]
        plan = [(a, b if water else 0.0) for a, b in steps]
        n = len(plan)
        result = OptimizationResult(
            timestamps=[t0 + 15 * minute * i for i in range(n)], power_schedule=[a for a, _ in plan], dhw_power_schedule=[b for _, b in plan],
            optimal_setpoints=[20.0 + 0.5 * (i % 5) for i in range(n)], prices=[1.0] * n, room_temp_trajectory=[21.0] * (n + 1),
            slab_temp_trajectory=[23.0] * (n + 1), predicted_cost=1.0, baseline_cost=1.0, predicted_savings=0.0, savings_percentage=0.0,
            status="optimal", heat_pump_on_schedule=[a + b > 0 for a, b in plan], displace_schedule=[float(i % 5 - 2) for i in range(n)],
            valve_target_schedule=[20.0 + i % 6 for i in range(n)])
        result.duty_floor_kw = 1.0
        coord._optimization_result = result
        for hz in range(20, 101, 4):
            for _ in range(40):
                learners_of(coord).freq_map.observe(float(hz), hz / 20.0, 20.0, 100.0)
        held = arb.state_for(coord)
        for m in range(MINUTES):
            now[0], clock[0] = m, clock[0] + 60.0
            dt_util.freeze(t0 + m * minute)
            if lose and m == LOST_AT:
                for entity, state in states().items():
                    if not entity.startswith("sensor."):
                        hass.states.set(entity, state)
            if m % 30 == 0:
                await coord._update_current_state()
                coord._last_optimization = dt_util.now()
                coord._cut_action()
                coord._overlay_boost()
                await coord._apply_action()
                async with held.tail_lock:
                    await held.run_tail(coord._async_step_tail)
            if getattr(held.wiring, "row", None) is None:  # the row's own ticker
                await arb.apply(coord, dt_util.now())
            if held.wiring is not None:
                await ticks.supply_tick(held, held.wiring, dt_util.now())
        return sent

    for name, config in rows:
        try:
            out = asyncio.run(house(name, config))
        except Exception as err:  # noqa: BLE001 - a house that cannot run is told, and compared as such
            out = f"{type(err).__name__}: {err}"
        print("HOUSE " + json.dumps([name, out]), flush=True)


def run(tree, *args):
    def shard(k):
        out = subprocess.run([sys.executable, str(HERE), "--drive", str(k), *args], cwd=tree, capture_output=True, text=True,
                             env={**os.environ, "PYTHONPATH": str(Path(tree) / "tests/hastub")}, check=False)
        rows = [json.loads(line[6:]) for line in out.stdout.splitlines() if line.startswith("HOUSE ")]
        if len(rows) != len(houses()[k::SHARDS]):
            raise SystemExit(f"{tree} shard {k}: {len(rows)} houses\n{out.stderr[-2000:]}")
        return rows
    with ThreadPoolExecutor(SHARDS) as pool:
        return dict(row for rows in pool.map(shard, range(SHARDS)) for row in rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--before")
    parser.add_argument("--after", default=str(repo_root(HERE)))
    parser.add_argument("--drive", type=int)
    parser.add_argument("--lose", action="store_true")
    args = parser.parse_args()
    if args.drive is not None:
        drive(houses()[args.drive::SHARDS], args.lose)
        return 0
    if not args.before:
        parser.error("--before <tree at the base> is needed")
    before, after, lost = run(args.before), run(args.after), run(args.after, "--lose")
    broken = [name for name, out in {**before, **after}.items() if isinstance(out, str)]
    moved = [name for name in before if before[name] != after[name]]
    def minutes(calls):
        return sorted(map(tuple, calls))

    others = [name for name in moved if minutes(before[name]) != minutes(after[name])]
    for name in others:
        was, now = (Counter(minutes(tree[name])) for tree in (before, after))
        print(f"OTHER {name}: gone {sorted((was - now).elements())} new {sorted((now - was).elements())}")
    for name in moved[:10]:
        print(f"MOVED {name}: {next(((a, b) for a, b in itertools.zip_longest(before[name], after[name]) if a != b), None)}")
    for name in broken[:5]:
        print(f"BROKEN {name}: {before[name] if isinstance(before[name], str) else after[name]}")
    print(f"RESULT houses={len(before)} count\nRESULT broken={len(broken)} count")
    print(f"RESULT houses_with_calls={sum(bool(v) for v in before.values())} count\nRESULT calls={sum(map(len, before.values()))} count")
    print(f"RESULT moved_in_minute={len(others)} count")
    print(f"RESULT moved={len(moved)} count\nRESULT seen_lost={sum(after[k] != lost[k] for k in after)} count")
    return 1 if moved or broken else 0


if __name__ == "__main__":
    sys.exit(main())
