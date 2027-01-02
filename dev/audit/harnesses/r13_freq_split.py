#!/usr/bin/env python3
"""#5209 controls: what the compressor is asked for, and what the learners store, as the mode entity follows, lags, stays or is turned.

Drives the production coordinator minute by minute for a day of 15-minute steps
that change duty (``tests/plants.py``'s install, a 20-minute cycle, so it reads the mode at the start of a step, 5 and 10 minutes in, 20 Hz per kW),
the accuracy pairing included, twice. With the meter on the plan's own kW and the
frequency map's learner off, a stored value can differ between two trees only
through the split the learners read. With the meter at Hz / 20 the map learns too.

Arms: ``follows`` shows each written mode at once, ``late`` 3 minutes after the
write, ``never`` stays in Heating, ``person`` is turned to Heating 7 minutes into
every second step, ``turned cool`` to Cooling (a mode the optimizer never
writes). Nulls: ``no mode``, ``no frequency``, ``observe`` and ``duty off``.

RESULT wrong_<arm>: booked minutes the frequency entity is over 0.6 Hz off the plan's answer.
RESULT moved_learned: arms whose stored learner or accuracy state differs between the trees, plan meter. 0 wanted.
RESULT map_off_hz: the furthest a learned map's answer is from 20 Hz per kW in any arm, Hz meter.
RESULT moved_null: figures of a null arm that differ: writes, view, stored value. 0 wanted. ``observe`` under Control has
the fault in what it publishes, so its view may move and is named.
RESULT houses_moved_<arm>: of the 32 kinds of house (zones, buffer tank, valve mode, hot water), those with any figure that
differs, each named with what moved; two hours each.
RESULT seen: arms whose stored state differs with the learners on the plan's split too (``--all``);
0 would mean the comparison sees nothing.

Command:
  python3 dev/audit/harnesses/r13_freq_split.py --before <tree at the base> [--after <tree>]
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import itertools
import json
import os
import subprocess
import sys
from datetime import timedelta
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")

HERE = Path(__file__).resolve()
MODE, FREQ, HZ_PER_KW = "select.pump_mode", "number.freq", 20.0
DAY = [(1.5, 0.0), (0.0, 2.0), (2.0, 0.0), (1.5, 2.0), (0.0, 2.0), (0.0, 2.0), (3.0, 0.0), (0.0, 0.0)] * 6
ARMS = ("follows", "late", "never", "person", "turned cool")
NULLS = {"no mode": {"heat_pump_mode_entity": None}, "no frequency": {"compressor_freq_entity": None},
         "observe": {"freq_control_mode": "observe"}, "duty off": {"pump_duty_mode": "off"}}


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
    """Every kind of house, hot water off or on: (name, options, plan)."""
    for zones, tank, valve, dhw in itertools.product(("off", "on"), (0.0, 500.0), ("none", "manual", "smart_read", "smart_write"), (False, True)):
        yield (f"{'two zones' if zones == 'on' else 'one zone'}, {tank:.0f} l, {valve}, {'hot water' if dhw else 'no hot water'}",
               {"two_zone_mode": zones, "buffer_tank_volume": tank, "mixing_valve_mode": valve, "dhw_enabled": dhw},
               [(a, b if dhw else 0.0) for a, b in DAY[:8]])


def drive(arm, everywhere, by_hz, house=None, DAY=DAY):
    """One arm's day in the tree this process runs in: wrong minutes, and digests of the writes and the stored state."""
    import logging
    import plants
    from harness import FakeEntry, FakeState
    from heatpump_optimizer import pump_arbiter as arb
    try:
        from heatpump_optimizer import step_pass as ticks
    except ImportError:  # a tree with the tick in the arbiter
        ticks = arb
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
    from heatpump_optimizer.optimizer import OptimizationResult
    logging.disable(logging.CRITICAL)
    clock, t0 = plants._r11ar_dt, plants._R11AR_T0
    clock.freeze(t0)
    hass = plants._r11ar_hass({**plants._R11AR_BASE, MODE: "Heating"})
    for name, value, unit in (("sensor.power", 1.5, "kW"), ("sensor.tank", 40.0, "°C"), ("sensor.sup", 33.0, "°C"), ("sensor.ret", 30.0, "°C")):
        hass.states.set(name, FakeState(str(value), unit=unit))
    config = {**plants._r11ar_config(), "heat_pump_power_entity": "sensor.power", "dhw_temp_entity": "sensor.tank",
              "heat_pump_supply_temp_entity": "sensor.sup", "heat_pump_return_temp_entity": "sensor.ret",
              "heat_pump_min_power": 1.0, "heat_pump_max_power": 4.0, "optimization_interval": 20,
              "mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0, **NULLS.get(arm, {}), **(house or {})}
    entry = FakeEntry(data={k: v for k, v in config.items() if v is not None}, entry_id="r13freq")
    coord = entry.runtime_data = Coord(hass, entry)
    coord._mode = plants._R11AR_AUTO
    n = len(DAY)
    plan = OptimizationResult(
        timestamps=[t0 + timedelta(minutes=15 * i) for i in range(n)], power_schedule=[a for a, _ in DAY],
        dhw_power_schedule=[b for _, b in DAY], optimal_setpoints=[21.0] * n, prices=[1.0] * n,
        room_temp_trajectory=[21.0] * (n + 1), slab_temp_trajectory=[23.0] * (n + 1), predicted_cost=1.0,
        baseline_cost=1.0, predicted_savings=0.0, savings_percentage=0.0, status="optimal",
        heat_pump_on_schedule=[a + b > 0 for a, b in DAY], displace_schedule=[0.0] * n, valve_target_schedule=[22.0] * n)
    plan.duty_floor_kw = 1.0
    coord._optimization_result = plan
    for hz in range(20, 91, 2):
        for _ in range(40):
            coord._learned.observe_frequency(float(hz), hz / HZ_PER_KW, 20.0, 90.0)
    if not by_hz:
        coord._learned.observe_frequency = lambda *_a: None
    if everywhere:
        Coord._commanded_split = lambda self: self._pump_signals.plan_split(self._current_action)
    writes, views, owed, off, wrong = [], [], [], [], 0
    shown = {"word": None}

    def settle(m):
        """The devices: every write lands at once, the mode as the arm says."""
        before = hass.states.get(MODE).state
        for call in plants._r11ar_settle(hass):
            writes.append((m, call[0], call[1], json.dumps(call[2] or {}, sort_keys=True, default=str)))
        now = hass.states.get(MODE).state
        if now != before:
            if arm == "never":
                hass.states.get(MODE).state = before
            elif arm == "late":
                hass.states.get(MODE).state = before
                if shown["word"] != now:
                    shown["word"] = now
                    owed.append((m + 3, now))
        while owed and owed[0][0] <= m:
            hass.states.get(MODE).state = owed.pop(0)[1]

    take, minute = hass.services.async_call, [0]

    async def lands(*args, **kw):
        """A mode lands as its call returns, so a later writer of the same pass reads it; the meter reads the rest next minute."""
        answer = await take(*args, **kw)
        if "select" in args:
            settle(minute[0])
        return answer
    hass.services.async_call = lands

    async def day():
        nonlocal wrong
        held = arb.state_for(coord)
        for m in range(15 * n):
            minute[0] = m
            now = t0 + timedelta(minutes=m)
            clock.freeze(now)
            space, dhw = DAY[m // 15]
            for name in ("sensor.tank", "sensor.sup", "sensor.ret", "sensor.indoor", "sensor.outdoor"):
                hass.states.get(name).last_updated = now
            hass.states.set("sensor.power", FakeState(str(max(float(hass.states.get(FREQ).state) / HZ_PER_KW if by_hz and space + dhw else space + dhw, 0.05)), unit="kW", last_updated=now))
            if m % 30 == 7 and arm in ("person", "turned cool"):
                hass.states.get(MODE).state = "Heating" if arm == "person" else "Cooling"
            if m % 20 == 0:
                await coord._update_current_state()
                coord._last_optimization = now
                coord._cut_action()
                await coord._actuate_plan()
                coord._record_accuracy()
                view = coord._freq_view()
                views.append([m, repr(sorted((k, v) for k, v in view.items() if k != "map"))])
            if getattr(held.wiring, "row", None) is None:  # the row's own ticker
                await arb.apply(coord)
            settle(m)
            if held.wiring is not None:
                await ticks.supply_tick(held, held.wiring)
            settle(m)
            if space + dhw > 0 and m >= 6:
                got = float(hass.states.get(FREQ).state)
                wrong += abs(got - HZ_PER_KW * (space + dhw)) > 0.6
                off.append((m, space, dhw, got, hass.states.get(MODE).state))
    asyncio.run(day())
    stored = {"accuracy": coord._accuracy.as_dict(), "learned": coord._learned.payload(),
              "peaks": coord._peak_tracker.as_dict(), "defrost": coord._defrost.as_dict(), "pending": coord._pending_prediction}
    text = {"writes": writes, "views": views, "stored": stored}
    if os.environ.get("R13_DUMP"):
        Path(os.environ["R13_DUMP"]).write_text(json.dumps({**text, "off": off}, sort_keys=True, default=str, indent=1))
    answers = [coord._learned.freq_map.recommend(kw, 20.0, 90.0) - HZ_PER_KW * kw for kw in (1.5, 2.0, 3.0, 3.5)]
    return {"wrong": wrong, "map_off": max(map(abs, answers)), "samples": len(coord._accuracy.samples), **{
        k: hashlib.sha1(json.dumps(v, sort_keys=True, default=str).encode()).hexdigest()[:12] for k, v in text.items()}}


def taken(tree, flags=(), names=(*ARMS, *NULLS)):
    """Every arm in ``tree``, each in a process of its own, four at a time."""
    from concurrent.futures import ThreadPoolExecutor
    path = os.pathsep.join(str(Path(tree) / part) for part in ("tests/hastub", "tests", "custom_components"))

    def one(arm):
        run = subprocess.run([sys.executable, str(HERE), "--arm", arm, *flags], cwd=tree, capture_output=True, text=True,
                             env={**os.environ, "PYTHONPATH": path})
        if run.returncode:
            raise SystemExit(f"{arm}: {run.stderr[-1500:]}")
        return json.loads(run.stdout.splitlines()[-1])
    with ThreadPoolExecutor(4) as pool:
        return dict(zip(names, pool.map(one, names)))


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--before")
    ask.add_argument("--after", default=str(repo_root(HERE)))
    ask.add_argument("--arm")
    ask.add_argument("--all", action="store_true")
    ask.add_argument("--hz", action="store_true")
    ask.add_argument("--houses", action="store_true")
    args = ask.parse_args()
    if args.houses:
        rows = {name: drive(args.arm, False, False, house, plan) for name, house, plan in houses()}
        return print(json.dumps(rows))
    if args.arm:
        return print(json.dumps(drive(args.arm, args.all, args.hz)))
    before, after, wide = taken(args.before), taken(args.after), taken(args.after, ("--all",))
    metered = taken(args.after, ("--hz",))
    for arm in before:
        moved = [k for k in ("writes", "views", "stored") if before[arm][k] != after[arm][k]]
        print(f"{arm:13s} wrong {before[arm]['wrong']:4d} -> {after[arm]['wrong']:4d} min, {after[arm]['samples']} samples, moved: {', '.join(moved) or 'nothing'}"
              f"; learners on the plan's split: {'stored moves' if wide[arm]['stored'] != after[arm]['stored'] else 'the same'}")
    for arm in ARMS:
        print(f"RESULT wrong_{arm.replace(' ', '_')}={after[arm]['wrong']}")
    print(f"RESULT moved_learned={sum(before[a]['stored'] != after[a]['stored'] for a in before)}")
    print(f"RESULT map_off_hz={max(row['map_off'] for row in metered.values()):.2f}")
    quiet = ("writes", "stored", "wrong")  # "observe" publishes the plan's frequency now: its view moves, by name above
    print(f"RESULT moved_null={sum(before[a][k] != after[a][k] for a in NULLS for k in (quiet if a == 'observe' else before[a]))}")
    kinds = ("follows", *NULLS)
    was, now = taken(args.before, ("--houses",), kinds), taken(args.after, ("--houses",), kinds)
    for kind in kinds:
        moved = {name: [k for k in was[kind][name] if was[kind][name][k] != now[kind][name][k]] for name in now[kind]}
        named = [f"{name} ({', '.join(keys)})" for name, keys in moved.items() if keys]
        print(f"RESULT houses_moved_{kind.replace(' ', '_')}={len(named)} of {len(moved)}; wrong {sum(x['wrong'] for x in was[kind].values())} -> {sum(x['wrong'] for x in now[kind].values())} min")
        print("".join(f"  {line}\n" for line in named), end="")
    print(f"RESULT seen={sum(wide[a]['stored'] != after[a]['stored'] for a in before)}")


if __name__ == "__main__":
    main()
