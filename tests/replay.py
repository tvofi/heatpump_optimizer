#!/usr/bin/env python3
"""Recorded days, fed through the real coordinator one cycle at a time.

#1499 -- Heat Pump Action reading "off" all day while the pump heated the
tank -- was found by the owner in use, after seven audit rounds of synthetic
matrices had passed it. What those matrices never had was a day a real
install lives through: the inputs arriving together, in their real order, for
twenty-four hours. This lane replays such days.

A day is a fixture under ``tests/replay/``: the JSON ``tools/replay/export.py``
writes from a Home Assistant recorder (the config entry, and the state history
of every entity it maps). For each fixture, in its own interpreter with the
fixture's time zone:

* the entry goes through the integration's own migration, and the clock and
  the local times are the home's;
* between two cycles each recorded change is set at its own instant and handed
  to the listeners the integration registered, as Home Assistant hands them
  over; then the clock is frozen at the cycle's instant, and every recorded
  input holds the state it had then (``last_reported`` capped at that instant,
  so no row reports from the future);
* what the integration spawns -- store loads, saves, subscriptions -- runs as
  tasks of one loop, to its end before the next cycle (``Loop``). A one-shot timer
  (``async_call_later``) fires when it falls due between two cycles. An interval
  (``async_track_time_interval``) does not: what runs on one is not replayed;
* ``HeatPumpOptimizerCoordinator._async_update_data`` runs -- the real cycle:
  input reads, price fetch, weather fetch, solve, actuation;
* every entity the six platforms publish is read back, and judged.

WHAT IS SUBSTITUTED, and nothing else: the worker's child interpreter
(``_ensure_worker``) -- the job still goes through ``_await_optimize``, the
pickle transport and ``process_worker.run_worker``, but in this process, so
its CPU is on this process's clock (spawning the child is
``tests/deployment_shape.py``'s and ``tests/nightly_ha.py``'s subject, not this
lane's); the weather entity's ``get_forecasts`` answers from the recorded
weather itself -- the recorder keeps no forecast, so the forecast is the
weather that actually came; a Tibber install's price fetch answers from the
price sensor the export names (``price_series_entity``), and past the
recording's end from the prices the home was issued, where its download holds
them (``issued_prices``). A price-entity install needs no substitution. Learned
state starts from a fresh install: the export carries no ``.storage`` store of
this integration.

THE INVARIANTS, per cycle and per published entity:

``finite``           no NaN or infinity in a state or an attribute;
``unit``             the unit is one Home Assistant allows for the device
                     class, money is in the install's currency, an enum's
                     state is one of its options;
``no_default``       no temperature published as available that is a
                     ``ThermalState`` constructor default -- unless an input
                     read that same value this cycle, in whatever unit its
                     sensor reports (a real 21.0 is a reading, not a default);
``agreement``        Heat Pump Action and the climate entity do not say "off"
                     while the pump runs: not ``off``/``idle`` beside
                     ``heat_pump_on``, not ``off`` while the plan's current
                     step draws (space ``power`` + ``dhw_power`` clears the
                     optimizer's own on threshold), and ``hvac_action`` not
                     idle while ``heat_pump_on`` (#1499's shape);
``cycle``            every cycle returns data and no entity property raises;
``away``             while the owner's recorded command holds away (the
                     fixture's ``controls.away``, replayed through
                     ``coordinator.async_set_away``; ``controls.reloads``
                     replayed as an in-process reload handed the last
                     publish; ``controls.cold_restarts`` replayed without a
                     handover when the window holds them, recording each
                     light refresh under ``cold_restarts``), the plan's view
                     is away and holds the override, and -- not recovering --
                     its published floor is at the away target
                     (``away_offenders``);

and once per fixture:

``spawned``          no spawned task raised or was still running after
                     ``SETTLE_S`` of wall time;
``booked``           the lifetime energy and cost gained from the first cycle
                     to the last are what the recorded meter and price give
                     over that time, to 1 %, less each span a restart or a
                     reload cut open. Compared over no span at all it fails;
                     a home with no meter mapped is not judged, nor the cost
                     of one with solar, whose share of a run the meter does
                     not show (``booked_waived``; ``booked_spans`` counts);
``not_frozen``       a published number that mirrors an input -- equal to it,
                     to 0.05, on at least three cycles and half the cycles
                     both were readable -- moves when that input moves by more
                     than 0.2; a number that never moved all window is judged
                     only when it is one of the input's own readings; an
                     entity whose attributes are one closed
                     step's record (``RECORD_KEYS``) is judged only where
                     that record turned over;
``cycle_cost``       what one cycle costs (#1544: no budgeted script ran the
                     coordinator cycle). CPU is the mean process CPU of a
                     cycle -- the update and the sweep of every entity --
                     over the median ``tests/stress.py`` reference solve run
                     in the same process, so a busy or slow runner lifts
                     both; memory is the largest tracemalloc peak of one
                     cycle. Each lies in (budget / COST_DETECTION, budget]
                     of ``COST_BUDGETS``: over it is a regression, under it
                     a budget that could not see a doubling (stress.py's
                     rule). The first cycle is traced instead of timed, and
                     must run the five per-cycle files ``COST_FILES`` names.
                     ``loop_cpu_ratio`` is the event-loop thread's own share
                     (the cycle's thread CPU less its executor jobs), banded
                     the same way, because doubling a minority of the cycle
                     stays inside the whole cycle's band (R9 D9-s2-02). The lane
                     then replays the fixture three more times with the
                     cycle's CPU, its memory peak, and its loop-thread work
                     doubled in memory, and each must turn it red.

Each invariant is also driven on a hand-built bad and good record before any
fixture runs (``control:*``), so a detector that cannot fire fails here
rather than passing every night. The lane further re-runs the export's
sanitiser (and ``tests/nightly_ha.py``'s A10 coordinate rule) over every
fixture, and regenerates the synthetic fixture through
``tools/replay/synthesize.py`` and requires it byte-identical to the committed
one.

The fixture replays are nightly, and never a gate script (``tests/closure.py``
NOT_A_TEST); a pull request runs them only when its diff reaches what they
time -- ``COST_FILES``, the optimizer, this file or a fixture -- in
``tests.yml``'s unrequired ``replay`` job (``closure.replay_reach``). The cheap
half runs wider: ``tests/entities.py`` runs the controls, the sanitiser checks
and the regeneration on every pull request that touches this file, a fixture,
or ``tools/replay/``.

    python3 tests/replay.py                  # every fixture
    python3 tests/replay.py --fixture F.json --step-minutes 60
"""
from __future__ import annotations

import argparse
import asyncio
import contextlib
import dataclasses
import importlib
import functools
import io
import json
import math
import os
import pickle
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "tests" / "replay"
REPLAY_TOOLS = ROOT / "tools" / "replay"
for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components", REPLAY_TOOLS):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

MARK = "<<<replay-json>>>"
MIRROR_TOL = 0.05
MIRROR_MIN_HITS = 3
INPUT_MOVE = 0.2
#: Published entities whose attributes are one closed plan step's record, by
#: the attribute naming the step. ``duty_ledger.close`` writes a row once, so
#: while the key holds, the values are that row's and cannot move. A reload
#: drops the open row (R11-OUTSIDE-DUTY-LEDGER-KEPT's design note), and the
#: row the sensor shows then outlasts a moving tank by a step. ``not_frozen``
#: judges such an entity only on a cycle where the key turned over, so a new
#: row closed on a stale reading is still caught.
RECORD_KEYS = {"sensor.heat_pump_optimizer_duty_step": "start"}

#: Home Assistant's ``DEVICE_CLASS_UNITS`` for the device classes this
#: integration publishes, copied from upstream's sensor ``const.py``. Used only
#: when the real table is not importable (``tests/hastub`` has none).
UNITS_FALLBACK = {
    "temperature": {"°C", "°F", "K"},
    "temperature_delta": {"°C", "°F", "K"},
    "power": {"mW", "W", "kW", "MW", "GW", "TW", "BTU/h"},
    "energy": {"mWh", "Wh", "kWh", "MWh", "GWh", "TWh", "MJ", "GJ",
               "cal", "kcal", "Mcal", "Gcal"},
    "energy_storage": {"mWh", "Wh", "kWh", "MWh", "GWh", "TWh", "MJ", "GJ",
                       "cal", "kcal", "Mcal", "Gcal"},
    "battery": {"%"},
    "frequency": {"Hz", "kHz", "MHz", "GHz"},
    "irradiance": {"W/m²", "BTU/(h⋅ft²)"},
    "volume_storage": {"L", "mL", "gal", "fl. oz.", "m³", "ft³", "CCF"},
    "enum": {None},
    "timestamp": {None},
}


def units_table() -> dict:
    try:
        from homeassistant.components.sensor.const import DEVICE_CLASS_UNITS
    except ImportError:
        return UNITS_FALLBACK
    return {str(k): {None if u is None else str(u) for u in v}
            for k, v in DEVICE_CLASS_UNITS.items()}


# --- the invariants, pure over records ----------------------------------------
#
# A record is one published entity at one cycle: entity_id, available, state,
# attributes, device_class, state_class, unit, options. Each returns offenders.


def _nonfinite(node: object, path: str, out: list[str]) -> None:
    if isinstance(node, bool):
        return
    if isinstance(node, dict):
        for key, value in node.items():
            _nonfinite(value, f"{path}.{key}", out)
    elif isinstance(node, (list, tuple)):
        for i, value in enumerate(node):
            _nonfinite(value, f"{path}[{i}]", out)
    elif isinstance(node, (int, float)) and not math.isfinite(float(node)):
        out.append(f"{path}={node!r}")


def inv_finite(records: list[dict]) -> list[str]:
    out: list[str] = []
    for rec in records:
        _nonfinite(rec["state"], rec["entity_id"], out)
        _nonfinite(rec["attributes"], rec["entity_id"], out)
    return out


def inv_unit(records: list[dict], table: dict, currency: str | None = None) -> list[str]:
    """Each unit is one its device class allows; money is in ``currency``, the install's."""
    out = []
    for rec in records:
        dc = rec.get("device_class")
        if not dc or not rec["available"]:
            continue
        allowed = table.get(str(dc))
        if str(dc) == "monetary":
            unit = rec.get("unit")
            if unit is not None and unit != currency:
                out.append(f"{rec['entity_id']}: monetary unit {unit!r} on an install in {currency!r}")
            continue
        if allowed is None:
            if not rec["entity_id"].startswith("binary_sensor."):
                out.append(f"{rec['entity_id']}: device_class {dc!r} absent from units table")
            continue
        if rec.get("unit") not in allowed:
            out.append(f"{rec['entity_id']}: {dc} in {rec.get('unit')!r}")
        if str(dc) == "enum" and rec["state"] is not None:
            options = rec.get("options")
            if options is not None and rec["state"] not in options:
                out.append(f"{rec['entity_id']}: state {rec['state']!r} not in its options")
    return out


def inv_state_class(records: list[dict], table: dict | None = None) -> list[str]:
    """Check each sensor's (device_class, state_class) pair against HA's table."""
    if table is None:
        from homeassistant.components.sensor import DEVICE_CLASS_STATE_CLASSES

        table = DEVICE_CLASS_STATE_CLASSES
    out = []
    for rec in records:
        dc = rec.get("device_class")
        sc = rec.get("state_class")
        if (not rec["available"] or not rec["entity_id"].startswith("sensor.")
                or not dc or not sc):
            continue
        allowed = table.get(dc)
        if allowed is None:
            allowed = table.get(str(dc))
        if allowed is None:
            continue
        if str(sc) not in {str(item) for item in allowed}:
            out.append(f"{rec['entity_id']}: {dc}+{sc}")
    return out


def total_increasing_offenders(
    pub_series: dict[str, list[float | None]], total_increasing_ids: set[str]
) -> list[str]:
    """Flag TOTAL_INCREASING sensors that drop across cycles except reset to 0."""
    out = []
    for eid in sorted(total_increasing_ids):
        prev: float | None = None
        prev_i = -1
        for i, val in enumerate(pub_series.get(f"{eid}.state") or ()):
            if val is None:
                continue
            if prev is not None and val < prev and val != 0.0:
                out.append(f"{eid}: fell {prev} -> {val} (cycles {prev_i} -> {i})")
            prev = val
            prev_i = i
    return out


def thermal_defaults() -> list[float]:
    from heatpump_optimizer.thermal_model import ThermalState

    state = ThermalState()
    out = []
    for field in dataclasses.fields(state):
        value = getattr(state, field.name)
        if isinstance(value, (int, float)) and not isinstance(value, bool) \
                and math.isfinite(float(value)):
            out.append(float(value))
    return out


def _is(a: object, b: float, tol: float = 1e-9) -> bool:
    return isinstance(a, (int, float)) and not isinstance(a, bool) and abs(float(a) - b) <= tol


#: Temperature sensors that publish a SETPOINT the configuration supplies,
#: not a reading of the house, by translation key, with the config value each
#: is made of. Such a sensor equal to a ``ThermalState`` default is no leaked
#: default when its configured value says the same: the reporting install
#: configures ``max_temperature`` 21.0, which ``mixing_valve.recommend_target``
#: publishes as the valve target, and 21.0 is also ``room_temperature``'s
#: default (14 offenders a cycle on install-away.json before this).
#: Keyed on the entity AND the configured value, so the same 21.0 on a reading
#: entity, or the setpoint at a default the config does not hold, still fires
#: (``control:no_default:setpoint``). The climate entity's target is left out
#: of the judgement altogether, below, for the same reason.
SETPOINT_KEYS: dict[str, tuple[str, ...]] = {
    "valve_target_recommendation": ("max_temperature",),
}


def reading_c(value: float, unit: object) -> float:
    """A reading as the integration publishes it: a temperature in °C whatever unit its
    sensor reports (D14-s3-04), anything else as it is."""
    from heatpump_optimizer.inputs import normalize_temperature_c

    converted = None if unit is None else normalize_temperature_c(value, unit)
    return value if converted is None else converted


def inv_no_default(records: list[dict], defaults: list[float], readings: list[float],
                   config: dict | None = None) -> list[str]:
    """A temperature equal to a constructor default, which no input read --
    nor, for a setpoint sensor (``SETPOINT_KEYS``), the config option it is."""
    out = []
    config = config or {}

    def judge(label: str, value: object, supplied: tuple[str, ...] = ()) -> None:
        try:
            v = float(value)  # type: ignore[arg-type]
        except (TypeError, ValueError):
            return
        if any(config.get(k) is not None and _is(v, config[k]) for k in supplied):
            return
        if any(_is(v, d) for d in defaults) and not any(_is(v, r) for r in readings):
            out.append(f"{label}={v}")

    for rec in records:
        if not rec["available"]:
            continue
        if str(rec.get("device_class")) == "temperature":
            judge(rec["entity_id"], rec["state"], SETPOINT_KEYS.get(rec.get("key"), ()))
        if rec["entity_id"].startswith("climate."):
            # The readings only: a target is a setpoint the config supplies.
            judge(f"{rec['entity_id']}.current_temperature",
                  (rec["attributes"] or {}).get("current_temperature"))
    return out


POWER_TOL = 0.05


def inv_agreement(records: list[dict], plan_draws: bool | None,
                  plan_kw: float | None = None) -> list[str]:
    """Heat Pump Action and hvac_action agree with the pump actually running.

    ``plan_draws`` is whether the plan's current step clears the optimizer's
    own on threshold on space + DHW power, or None when no plan exists.
    ``plan_kw`` is that step's space + DHW draw, read from the plan's own
    space action and DHW forecast; Heat Pump Action's ``power_kw`` must equal
    it (#1499's power half: a DHW-only step published 0 kW).
    """
    out = []
    for rec in records:
        if not rec["available"]:
            continue
        attrs = rec["attributes"] or {}
        if rec.get("key") == "heat_pump_action":
            if rec["state"] in ("off", "idle") and attrs.get("heat_pump_on") is True:
                out.append(f"{rec['entity_id']}: state {rec['state']!r} "
                           "while its heat_pump_on attribute is true")
            if rec["state"] == "off" and plan_draws:
                out.append(f"{rec['entity_id']}: state 'off' while the plan's "
                           "current step draws space + DHW power")
            published = attrs.get("power_kw")
            if plan_kw is not None and isinstance(published, (int, float)) \
                    and abs(float(published) - plan_kw) > POWER_TOL:
                out.append(f"{rec['entity_id']}: power_kw {published} while the "
                           f"plan's current step draws {plan_kw:.2f} kW")
        if rec["entity_id"].startswith("climate."):
            action = attrs.get("hvac_action")
            if action in ("idle", "off") and attrs.get("_heat_pump_on") is True \
                    and rec["state"] not in ("off", None):
                out.append(f"{rec['entity_id']}: hvac_action {action!r} "
                           "while the current action has heat_pump_on")
    return out


def away_coverage_offenders(name: str, events: list | None) -> list[str]:
    """A fixture in ``AWAY_COVERED`` whose ``controls.away`` holds no active
    command: it declares coverage the recording does not carry."""
    if name not in AWAY_COVERED:
        return []
    return [] if any(e[1] for e in events or ()) else [
        f"{name} declares away coverage but records no active command"]


def away_offenders(observations: list[dict], events: list | None = None,
                   expect_commanded: bool = False) -> list[str]:
    """A cycle the owner's recorded command holds away (``controls.away``) whose
    plan was not made away: the coordinator's live view not active, the
    override not held, or -- not recovering -- the solve's published floor
    above the away target. R10-HOTFIX-AWAY-LIVE's stated behaviour: after the
    switch, a restore and a reload, the live state equals the resolved
    override and the solve's bands carry the away target. How much the plan
    then heats is not judged: a floor that outranks the setback by design
    (the mold guard's, capped at the configured target) heats an away house.

    ``events`` is the fixture's own ``controls.away``, read apart from the
    replay: every cycle at or after an active command, before the next, must
    be one the replay observed commanded, so a replay that stopped carrying
    the command is red while the events are non-empty (R10-REPLAY-REAL-DAY
    round 1: ``commanded = None`` survived). Empty events judge nothing, so
    ``expect_commanded`` -- true for a fixture in ``AWAY_COVERED`` -- also
    requires at least one commanded cycle, and ``away_coverage_offenders``
    refuses such a fixture whose events hold no active command (round 3:
    ``recorded_away = []`` survived with none).
    """
    out = []
    if expect_commanded:
        if not any(o.get("commanded_return") for o in observations):
            out.append("the fixture declares away coverage but the replay carried no "
                       "commanded cycle")
    for o in observations if events is not None else ():
        held = None
        for when, active, returns in events:
            if _ts(when) <= _ts(o["t"]):
                held = returns if active else None
        if bool(held) != bool(o.get("commanded_return")):
            out.append(f"{o['t']}: the recorded command holds away={bool(held)}, "
                       f"the replay carried away={bool(o.get('commanded_return'))}")
    for o in observations:
        if not o.get("commanded_return"):
            continue
        floor_ok = o["recovery"] or (o["floor"] is not None and o["target"] is not None
                                     and o["floor"] <= o["target"])
        if not (o["active"] and o["override"] and floor_ok):
            out.append(f"{o['t']}: commanded away, the plan's view active={o['active']} "
                       f"override={o['override']} recovery={o['recovery']} "
                       f"floor={o['floor']} target={o['target']}")
    return out


def unturned(keys: dict[str, list[object]]) -> dict[str, set[int]]:
    """Per entity of ``RECORD_KEYS``, the cycles whose record key is the cycle before's."""
    return {eid: {k for k in range(1, len(ks)) if ks[k] is not None and ks[k] == ks[k - 1]}
            for eid, ks in keys.items()}


def frozen_offenders(
    published: dict[str, list[float | None]],
    inputs: dict[str, list[float | None]],
    held: dict[str, set[int]] | None = None,
) -> list[str]:
    """A published number that mirrors an input and stayed put when it moved.

    ``held`` is :func:`unturned`'s output: a cycle at which the number's
    entity still showed the same record is not judged."""
    out = []
    for pkey, pvals in published.items():
        same = next((c for eid, c in (held or {}).items() if pkey.startswith(eid + ".")), set())
        for ikey, ivals in inputs.items():
            both = [(p, i) for p, i in zip(pvals, ivals) if p is not None and i is not None]
            # A number that never moved all window is a mirror only if it is a reading
            # the input gave: a setting that lies near the usual price is its own (D15-s2-06).
            if len({p for p, _ in both}) == 1 and not any(abs(p - i) < 1e-9 for p, i in both):
                continue
            matched = [i for p, i in both if abs(p - i) <= MIRROR_TOL]
            # Two distinct NON-ZERO matched values at least: a published 0.0
            # beside an input idling at 0.0 is a coincidence of zeros, not a
            # mirror, and so is one value met once beside those zeros (the
            # recorded day: power_ratio 1.55 = mean(0/0.5, 1.55/0.5) on the cycle
            # the pump read 1.55 kW). A mirror is seen at two values it tracked;
            # a 0/x signal that mirrors only one non-zero value is not judged.
            if len(matched) < MIRROR_MIN_HITS or len(matched) * 2 < len(both) \
                    or len({round(v, 3) for v in matched if abs(v) > MIRROR_TOL}) < 2:
                continue
            for k in range(1, len(pvals)):
                p0, p1, i0, i1 = pvals[k - 1], pvals[k], ivals[k - 1], ivals[k]
                if None in (p0, p1, i0, i1) or k in same:
                    continue
                # At the input's new value already it is ahead, not stuck: a price entity's
                # schedule turns with the hour and its own state some seconds later.
                if abs(i1 - i0) > INPUT_MOVE and abs(p1 - p0) < 1e-9 and abs(p1 - i1) > MIRROR_TOL:
                    out.append(f"{pkey} stayed {p1} at cycle {k} while {ikey} "
                               f"moved {i0} -> {i1}")
                    break
    return out


#: How far the booked energy or cost may lie from the recorded meter's own integral.
BOOKED_SHARE, BOOKED_ABS = 0.01, 0.02
BOOKED = {"energy": "sensor.heat_pump_optimizer_lifetime_total_energy.state",
          "cost": "sensor.heat_pump_optimizer_lifetime_cost_total_heating.state"}


def booked_pairs(published: dict[str, list[float | None]],
                 recorded: dict[str, list[float | None]]) -> dict[str, list[tuple[float, float]]]:
    """Per lifetime counter: what it gained from cycle to cycle beside what the recorded
    meter and price give between the two. A span the recording does not give (``None``: the
    meter read nothing for a part of it), or one of whose cycles published no count, is on
    neither side."""
    held = {name: published.get(label) or [] for name, label in BOOKED.items()}
    return {name: [(after - before, want) for before, after, want in zip(
        held[name], held[name][1:], recorded.get(name) or ()) if None not in (before, after, want)]
        for name in BOOKED}


def booked_waived(config: dict) -> dict[str, str]:
    """The lifetime counters no recording of this home can be held against, and why: its
    configuration decides, never what the recording lacks."""
    from heatpump_optimizer import const

    if not config.get(const.CONF_POWER_ENTITY):
        return dict.fromkeys(BOOKED, "the home maps no power meter")
    return ({"cost": "the home has its own solar, whose share of a run its meter does not show"}
            if config.get(const.CONF_PV_ENABLED) else {})


def booked_offenders(pairs: dict[str, list[tuple[float, float]]], waived: dict[str, str]) -> list[str]:
    """The lifetime counters whose gain is not the recorded meter's (D14-s3-03), and each
    that was compared over no span at all: a check that read nothing does not pass."""
    out = []
    for name in BOOKED.keys() - waived.keys():
        if not pairs[name]:
            out.append(f"{name}: compared over no span between two cycles: the meter, its price "
                       "or the published count is missing from every one")
            continue
        gained, want = (sum(side) for side in zip(*pairs[name]))
        if abs(gained - want) > max(BOOKED_ABS, BOOKED_SHARE * abs(want)):
            out.append(f"{name}: booked {gained:.3f}, the recorded meter gives {want:.3f}")
    return sorted(out)


#: The five files of the per-cycle path #1544 found no budgeted script ran.
COST_FILES = ("coordinator.py", "sensor.py", "process_worker.py",
              "price_model.py", "narrative.py")
#: Executor-job CPU on the loop thread (the test double runs jobs inline),
#: accumulated by run_fixture's meter so the loop thread's own share is
#: the cycle's thread CPU less this.
_EXEC_CPU = [0.0]
#: CPU the perturbation arms burnt, on the clock their metric reads, so the
#: lane can show an arm doubled the whole span its metric times (#2205).
_INJECTED_CPU = [0.0]
#: The multiple a budget must be able to see, as ``tests/stress.py``'s
#: DETECTION_TARGET: a budget is recorded at sqrt(2) x the measured cost, so
#: the measurement sits in (budget / 2, budget] and a doubled cycle is over it.
COST_DETECTION = 2.0
#: Per fixture: ``cpu_ratio`` (cycle CPU / reference-solve CPU, mean over the
#: timed cycles) and ``peak_kib`` (largest per-cycle tracemalloc peak), each
#: sqrt(2) x a clean run's figure, which the lane's ``record:`` line prints.
#: One-sided: re-record down when the cycle got cheaper; a raise is a
#: regression argued in the commit message. The commit that records a figure
#: names the machine; the band check validates it on whichever runner reads
#: it, since a run outside (budget / 2, budget] is red and prints its own.
#: Across several runs, record the largest ``record:`` value, and keep it
#: under every doubled arm's figure.
#: ``loop_cpu_ratio`` (R9 D9-s2-02): the cycle's LOOP-THREAD CPU alone --
#: its thread CPU less its executor jobs, plus the entity reads -- over the
#: PURE-PYTHON reference (``reference_loop``), recorded and banded exactly as
#: ``cpu_ratio``. The whole-cycle ratio cannot see a 2x of it: the loop is a
#: minority of the cycle, so doubling it at the band's centre moves
#: ``cpu_ratio`` inside its sqrt(2) band. Entry allowed by tvofi (card B1).
#: The ruler was changed from the BLAS solve to a pure-Python workload
#: (#2270, owner decision 2026-10-15): the numerator is interpreter-bound and
#: the solve is BLAS-bound, so the figure tracked the runner CLASS, not the
#: code -- corr(loop_cpu_ratio, ref_ms) = -0.94 over 30 nightly runs. The
#: series splits by ref_ms: ~22-34 (fast) read 0.316-0.405, ~52-55 (slow)
#: read 0.244-0.274, 1.66x overall; the class shift is the interpreter speed
#: (loop_cpu 10.0 -> 13.5 ms, 1.35x) over the BLAS speed (ref_ms 28.6 ->
#: 53.2 ms, 1.86x). Normalising by a workload of the loop's own kind, on its
#: own clock, cancels MOST of the interpreter factor, not all of it: the
#: numerator's work does not scale with the ruler's, so a runner that speeds
#: the ruler faster than the cycle's own loop still lifts the figure. The
#: scheduled slow lanes after #2339 read a tight 0.0868-0.0877 while their
#: rulers sat 1.26x apart (loop_ref_ms 128-161), and 0.1114 on a runner
#: 1.5-1.9x faster than those at the ruler (84.05 ms) whose loop CPU in
#: absolute time fell (9.36 ms) -- the runner, not loop work, over the cap.
#: ``dev/audit/harnesses/r10_replay_loopnorm.py --series`` derives the series
#: by ruler era. Ruler speed alone does not predict the figure, though: an
#: idle 4-core Linux box whose ruler is slower than either CI class (172-190
#: ms) read 0.1089-0.1236, above both CI red rows. The figure moves with the
#: box, by 1.50x over the 44 readings of the current loop code in four
#: environments -- CI at loop_ref_ms 128-161 and at 79-84, a loaded M1 and
#: that idle box, clean and memory arms -- 0.0823-0.1236. No commit from the
#: first post-#2339 row's to the tip moved it (interleaved, one box: medians
#: 0.0837-0.0918, no trend). Recorded at the CENTRE of that spread, the
#: ``cpu_ratio`` rule below: sqrt(2) x the geometric midpoint of 0.0823 and
#: 0.1236 is 0.143, each edge 13-15 % inside (floor 0.0715), the lowest
#: reading doubled 15 % over. Left out in turn, each environment falls inside
#: the cap the other three centre on (0.138-0.145), where 0.111 and 0.120,
#: each sized on fewer boxes, failed the next box. A raise (CLAUDE.md rule 2): a 2x band holds a
#: spread under 2x and no more, so a box beyond it needs a paired reference.
#: ``cpu_ratio`` re-recorded down the same way (#2205): #2142's solve memo
#: cut the cycle to 0.656x (R10-RCA-2205's interleaved medians), so all 36
#: timed slow lanes before it, 1.915-2.824, project to 1.256-1.853; the two
#: after it read 1.880 and 1.391; sqrt(2) x the geometric midpoint of 1.256
#: and 1.880 is 2.173, each edge 15.6 % inside the band (floor 1.087).
#: Re-centre at the next timed week, not on one run. Re-recorded down again
#: for 17bb738485 (one BLAS ``ThreadpoolController``, #3349), which cut the
#: synthetic cycle's CPU on CI's runners to 0.61-0.66x: every runner class,
#: not only the classes drawn since, by projecting each pre-cut draw through
#: the cut ``COST_CUTS`` declares (R10-HOTFIX-REPLAY-CLASS-CUT).
#: ``install-away.json`` (R10-REPLAY-REAL-DAY), the same rule, sqrt(2)
#: x the geometric midpoint of the readings' extremes, from the clean ``--one``
#: replays of 2026-10-31/11-01: ``cpu_ratio`` over the Linux readings -- one CI
#: ``replay`` job (249.0) and two 4-core boxes (217.8-278.7, 231.8-290.5) --
#: 217.8-290.5, each edge 18-22 % inside; a loaded M1 (177-394, load average
#: 30-200) spans more than a 2x band holds and is left out. ``peak_kib`` and
#: ``loop_cpu_ratio`` over all four environments, the M1 included: 2514-2783
#: and 0.137-0.227 at that recording. The CI ``replay`` job reads the loop
#: wider: 0.128 and 0.1339 (ref30: jobs 125240101580, 125160076828), 0.1418
#: and 0.1433 (ref46: 125097530406, 125316010511), 0.189 (ref24: 125461180429),
#: so under that recording's 0.249 budget its residual margin was the ref30
#: reading, 2.8 % over the floor 0.1245, the ceiling side 24 %; round 3 below
#: re-derives that budget.
#: Re-centred (R10-REPLAY-COST-BUDGET) on the readings the CI ``replay`` job
#: and nightly.yml ``slow`` take, from their own ``cost`` lines, and on
#: nothing a reviewer's or author's box read. Owner fixture ``cpu_ratio``
#: 235.8, 240.7 (ref_ms 30: job 125240101580 of run 41434115932, #3174; job
#: 125160076828 of run 41405222589, #3167), 241.9, 246.0 (ref_ms 46: job
#: 125097530406 of run 41389413359, #3078; job 125316010511, #3174): sqrt(2)
#: x the geometric midpoint of 235.8 and 241.9 was 337.8; round 3 re-derives
#: it, and the owner ``loop_cpu_ratio``, by ``derive_cost_classes`` over the
#: owner draws of ``COST_DRAWS`` (``cpu_ratio`` 204.2-271.2, one budget holds
#: them, so it is not keyed by class). Synthetic ``loop_cpu_ratio``
#: is one budget over every CI draw of ``COST_DRAWS``, each normalised by
#: its job's pooled loop ruler (``job_cost``), by the rule
#: ``derive_cost_classes`` states (R10-REPLAY-COST-BUDGET round 3). A box outside every class
#: reads the loop figure higher at the same code (4 cores, ``loop_ref_ms``
#: 87: 0.175; the reviewer's, 85-99: 0.152-0.191); the lane never runs on one.
#: ``peak_kib`` stays. Synthetic
#: ``cpu_ratio`` is keyed by runner class, ``COST_CLASS_BUDGETS``.
#: Owner ``cpu_ratio`` re-derived by the same rule for 2c84a85c8c (#3602), the
#: cut ``COST_CUTS`` declares: its engaged solve adds the commit stage to every
#: space solve of the clamped recorded install, and CI's clean recorded-day draws moved
#: from 204.2-271.2 to 383.1-453.8. Every draw before the cut projected by its
#: factor, the owner draws span 361.9-480.5, one budget holds them, and sqrt(2)
#: x their geometric midpoint is 589.7 (floor 294.8). ``loop_cpu_ratio`` the
#: rule leaves at 0.2154.
#: Re-derived by the same rule for 689f33e265 (#3736) and 8a3ed5e2e8 (#4070),
#: the cuts ``COST_CUTS`` declares, over the table with main's nightly
#: ``slow`` owner draws of 2026-11-18 to 2026-12-11 appended: CI's clean owner
#: draws had moved from 383.1-455.5 to 527.4-612.3 (R11-RED-4174-BISECT).
#: Every draw projected through the three owner cuts, sqrt(2) x the geometric
#: midpoint is 802.1 (floor 401.1); ``loop_cpu_ratio`` 0.2275.
#: Job 146685971237 (run 47819551238, ref_ms 24.22) read cpu_ratio 601.6347
#: on the clamped-caps head, where a cap under the floor is an Off step: inside
#: those draws, so the rule over the table including it returns the same two.
#: Owner ``cpu_ratio`` re-derived by the same rule for b392e366cd, the fourth
#: owner cut: the two-zone DHW path's first space solve runs seven starts, not
#: five (D0-s1-01). Every draw projected through the four owner cuts spans
#: 653.4-867.5, and sqrt(2) x its geometric midpoint is 1064.7 (floor 532.3);
#: ``loop_cpu_ratio`` stays 0.2275. Job 146685971237's draw, before this
#: cut's ``from``, projects to 798.6: inside that span, so the same two.
#: Both ``loop_cpu_ratio`` budgets re-derived by the same rule for the loop
#: thread's creep the cuts ``LOOP_CREEP_STEPS`` declare, measured with
#: ``entity._finite``'s exact-type fast path applied: synthetic 0.1527 ->
#: 0.1838 (floor 0.0919), owner 0.2275 -> 0.2503 (floor 0.1252). CI's clean
#: draws of 2026-12-13..16, before the fast path, read synthetic 0.1100-0.1724
#: and owner 0.1512-0.2423 on the job's loop ruler: inside both.
#: Synthetic ``cpu_ratio`` re-derived after declaring #3147 (3dd3697228) in
#: ``COST_CUTS``: all 118 projected draws span 1.4737-2.4884 (1.6885x), so
#: ``derive_cost_classes`` returns one flat budget 2.7082 (floor 1.3541).
#: Owner ``loop_cpu_ratio`` is keyed by ``loop_ref_ms`` runner class in
#: ``COST_LOOP_CLASS_BUDGETS`` (``derive_loop_cost_classes``): PR #4982 job
#: 161885683758 read ``loop_cpu_ratio`` 0.2685 at ``loop_ref_ms`` 81.76, above
#: the flat 0.2503 budget derived across all 75..174 ms runners.
COST_BUDGETS: dict[str, dict[str, float]] = {
    "synthetic-dhw-only.json": {"cpu_ratio": 2.7082, "peak_kib": 2686.0,
                                "loop_cpu_ratio": 0.1838},
    "install-away.json": {"cpu_ratio": 1064.6876, "peak_kib": 3740.0},
}
#: Runner classes, by the job's BLAS ruler: the median ``ref_ms`` over the
#: fixture's runs in one job, its clean run and its three doubled arms
#: (``job_rulers``) -- never one run's ruler, which drifts 3.66 ms inside one
#: job (127046649273: 47.28-50.94), nor a runner's name. Before #3147
#: (3dd3697228) was declared, CI's draws appeared to span 1.44-3.60 at one
#: code; 1.44-1.96 predated #3147 and 2.26-3.60 followed it. Projected through
#: #3147, #3349 and #4183, all 118 synthetic draws span 1.4737-2.4884
#: (1.6885x), so one flat budget holds them. ``derive_cost_classes`` states
#: the rule that cuts the classes from ``COST_DRAWS``, and
#: ``cycle_cost:class_rule`` refuses a table the rule does not return.
#: The bands are contiguous, half open, ``[lo, hi)``; a job ruler outside all
#: of them on a keyed fixture is graded on ``fallback_budget`` and
#: ``runner_notice`` prints it loudly. The fallback is the nearest outer class
#: (``fallback_class``), and a borrowed budget that cannot see a 2x cycle is
#: refused by name. The rule's bands are cut over every job's ruler; its
#: budgets are centred on the jobs ``superseded_jobs`` leaves. The bound
#: classes are cut from the jobs before the latest declared cut alone; a bound
#: class's pre jobs are all superseded, or none, and all only when the
#: geometric midpoint of its post jobs' clean draws lies inside its own
#: projected pre span. A class with no post draw keeps its rows.
COST_RUNNER_CLASSES: dict[str, tuple[float, float]] = {
    "ref23": (19.36, 25.63),
    "ref28": (25.63, 29.17),
    "ref31": (29.17, 35.81),
    "ref38": (35.81, 38.92),
    "ref40": (38.92, 42.96),
    "ref47": (42.96, 51.12),
    "ref53": (51.12, 57.34),
}

#: Per fixture and runner class, the budgets that differ by class, from the
#: same rule: sqrt(2) x the geometric midpoint of the class's clean draws.
#: Empty per class for ``synthetic-dhw-only.json`` once #3147 (3dd3697228) is
#: declared in ``COST_CUTS``; the fixture key stays present so base-pinned
#: ``field_coverage.mjs`` reads it cleanly while ``cpu_ratio`` sits flat in
#: ``COST_BUDGETS``.
COST_CLASS_BUDGETS: dict[str, dict[str, dict[str, float]]] = {
    "synthetic-dhw-only.json": {c: {} for c in COST_RUNNER_CLASSES},
}
#: Gap separating ``loop_ref_ms`` runner classes in ``derive_loop_cost_classes``.
COST_LOOP_CLASS_GAP_MS = 10.0
#: Loop-only CI observations whose remaining ``COST_DRAWS`` columns (run, event,
#: created, jobname, ref_ms, cpu_ratio, peak_kib) are not yet harvested.
#: Each tuple is ``(job, fixture, loop_ref_ms, loop_cpu_ratio)``.
COST_LOOP_ONLY_DRAWS: tuple[tuple[str, str, float, float], ...] = (
    ("161885683758", "install-away.json", 81.76, 0.2685),  # PR #4982
    # Every draw of class lref159 on runner image 20261220.41.1, which came in
    # beside 20261214.36.1 on 2026-12-31. The first is v12.0.0's loop code
    # (3230109 span calls against its 3230721). On the older image the class read
    # 0.2112 and 0.2122 in the two days before.
    ("164161812157", "install-away.json", 160.41, 0.2404),
    ("164347357823", "install-away.json", 157.94, 0.2482),
    ("164388469181", "install-away.json", 161.61, 0.2437),
    ("164640210358", "install-away.json", 161.91, 0.2401),
    ("164656229680", "install-away.json", 159.18, 0.2415),
    ("164918808567", "install-away.json", 158.53, 0.2561),
    ("164934336651", "install-away.json", 156.74, 0.2459),
)
#: ``loop_ref_ms`` runner classes derived by ``derive_loop_cost_classes`` for
#: ``install-away.json`` (contiguous half-open ``[lo, hi)``, 5 % outer edges).
COST_LOOP_RUNNER_CLASSES: dict[str, tuple[float, float]] = {
    "lref83": (71.42, 107.2),
    "lref116": (107.2, 125.11),
    "lref133": (125.11, 142.38),
    "lref159": (142.38, 182.56),
}
#: Per fixture and ``loop_ref_ms`` class, ``loop_cpu_ratio`` budgets derived by
#: ``derive_loop_cost_classes`` (``cost_centre`` over each class's clean draws).
COST_LOOP_CLASS_BUDGETS: dict[str, dict[str, dict[str, float]]] = {
    "install-away.json": {
        "lref83": {"loop_cpu_ratio": 0.3109},
        "lref116": {"loop_cpu_ratio": 0.2749},
        "lref133": {"loop_cpu_ratio": 0.2269},
        "lref159": {"loop_cpu_ratio": 0.2675},
    },
}
#: Every CI draw on record: one row per job, fixture and run (``clean`` or a
#: doubled arm) with its rulers and figures, harvested from the ``tests /
#: replay`` and nightly ``slow`` job logs by ``tools/audit/seat/replay_draws.py``.
#: The ``cycle_cost:draws`` control grades every job of it as the lane does; a
#: re-record appends the new jobs' rows and re-derives the tables.
COST_DRAWS = ROOT / "tests" / "replay_cost_draws.tsv"
COST_DRAW_FIGURES = ("ref_ms", "loop_ref_ms", "cpu_ratio", "peak_kib", "loop_cpu_ratio")
#: Declared level cuts: a commit that moved one fixture's figure by a factor
#: measured INTERLEAVED on one box (its parent against it, the R10-RCA-2205
#: method), and the ``created`` time from which CI draws carry it.
#: ``cost_draws`` projects every draw created before ``from`` by ``factor``,
#: so the tables ``derive_cost_classes`` cuts, and the grading of every draw
#: on record, describe the code as it now is: no class is centred on readings
#: of code that no longer runs. ``from`` is the commit's own time, not its
#: merge's: a pull request's CI draw carries its branch's code before main
#: does (job 128866186676, #3349's, read 1.5508 at 2026-11-08T21:05:57Z;
#: #3349 merged 2026-11-09T14:40:57Z). The ``cycle_cost:level_shift`` control
#: refuses a class resting wholly on draws before a shift another class shows,
#: unless a cut declared here explains it.
COST_CUTS: tuple[dict, ...] = (
    {"commit": "17bb738485", "fixture": "synthetic-dhw-only.json", "metric": "cpu_ratio",
      "from": "2026-11-08T17:14:34Z", "factor": 0.6339,
      # The CI runners' own: post-cut over the geometric midpoint of the
      # class's pre-cut clean draws, ref40 1.7266 / (2.7594, 2.8809) = 0.6124
      # (job 130240315059) and ref47 1.5508 / (2.2558, 2.4762) = 0.6562 (job
      # 128866186676); the factor is their geometric midpoint, 3.4 % from each.
      "evidence": "17bb738485^ against 17bb738485, the synthetic replay's clean "
                  "cpu_ratio, alternating order, one 4-core Linux box (ruler "
                  "26.7-31.0 ms): post/pre medians 0.87, not the CI classes' "
                  "0.61-0.66. The cut removes a per-minimize library rescan whose "
                  "cost is the runner's, not the code's, so the box bounds the "
                  "direction and the factor is CI's; "
                  "tools/audit/seat/replay_draws.py interleave re-runs the box arm"},
    {"commit": "2c84a85c8c", "fixture": "install-away.json", "metric": "cpu_ratio",
      "from": "2026-11-16T19:03:07Z", "factor": 1.7719,
      # #3602's merge (R11-OUTSIDE-HONEST-STARTS-RUNS). ``from`` is the merge's
      # time, not a branch commit's: no draw of the table carries the
      # branch's code before it, and a pull request's draw at
      # 2026-11-16T18:28:52Z (job 133524734670, another branch) read 232.98,
      # the old level. The CI runners' own factor: the geometric midpoint of
      # the clean draws after ``from`` (383.13-453.80, 26 jobs) over that of
      # the draws before it (204.23-271.15), 1.7719.
      "evidence": "the recorded install plans clamped levels, so its solve is engaged "
                  "(start_price 0.3) and every space solve adds the commit stage "
                  "(_commit_runs, _resolved_runs' L-BFGS-B per run) after the relaxed "
                  "descent; no priced stop, so the unpriced second descent never runs "
                  "(_relaxed_plans returned one plan in all 58 calls of one replay). "
                  "The factor is CI's, as 17bb738485's is; no interleaved box arm: "
                  "the recorded replay costs about 12 CPU-minutes a run"},
    {"commit": "689f33e265", "fixture": "install-away.json", "metric": "cpu_ratio",
      "from": "2026-11-20T20:03:54Z", "factor": 1.1945,
      # #3736's merge (R11-SEAM-solver), found by ordering main's nightly
      # ``slow`` owner draws on the first-parent history (R11-RED-4174-BISECT).
      # The CI runners' own factor: the geometric midpoint of main's clean
      # draws after ``from`` and before 8a3ed5e2e8 (452.97-549.79, 16 jobs)
      # over that of the draws between 2c84a85c8c's cut and ``from``
      # (383.13-455.53, 29 jobs), 1.1945.
      "evidence": "the space-only start set gains the all-off start and the "
                  "price-ranked seeds at the reference's own energy (D0-s3-02, "
                  "D0-s2-01; _space_only_starts, _lower_bound_start), and the "
                  "all-off plan rides into _commit_runs beside the descent's run. "
                  "One 4-core Linux box, the parent and the merge replayed "
                  "concurrently: cycle CPU (cpu_ratio x ref_ms) 14467 -> 17136 ms, "
                  "1.18x"},
    {"commit": "8a3ed5e2e8", "fixture": "install-away.json", "metric": "cpu_ratio",
      "from": "2026-12-04T20:25:16Z", "factor": 1.1388,
      # #4070's merge (R11-HOTFIX-SOLVE-COST), found the same way. The CI
      # runners' own factor: the geometric midpoint of main's clean draws
      # after ``from`` (527.44-612.27, 9 jobs) over that of the draws between
      # 689f33e265's cut and ``from`` (452.97-549.79, 16 jobs), 1.1388.
      "evidence": "a descent prices the capacity threshold as a softplus "
                  "(tariff.threshold_excess, DESCENT_HINGE_KW 0.002 kW), which is "
                  "positive on every window: a plan under the owner's threshold, "
                  "every window's excess under _PEAK_TIE_BAND, reads as a tied "
                  "plateau and takes _smooth_topk_sum's bisection where the hard "
                  "hinge took the no-excess exit; a 40-row peak_cost_batch of such "
                  "plans costs 2.1-2.9 ms against 0.015 ms. One 4-core Linux box, "
                  "the parent and the merge replayed concurrently twice: cycle CPU "
                  "(cpu_ratio x ref_ms) 18066 -> 20255 ms and 16650 -> 18945 ms, "
                  "1.12x and 1.14x"},
    {"commit": "b392e366cd", "fixture": "install-away.json", "metric": "cpu_ratio",
      "from": "2026-12-12T17:30:00Z", "factor": 1.3273,
      # After every draw of COST_DRAWS (the last 2026-12-11T00:58:18Z): no
      # CI draw carries the commit before its pull request merges.
      # The factor is one 4-core Linux box's, sequential and loaded pairs:
      # the geometric midpoint of the head's draws (854.838, 888.5842) over
      # main a5dbe3d3a0's (664.2844, 649.0441). CI's own is not yet drawn.
      "evidence": "the owner install is two-zone with DHW, so every initial space solve "
                  "of the DHW path refines two more starts (_dhw_space_starts: the "
                  "reference thermostat's energy at 0.35x and 0.20x); warm solves keep "
                  "one start. A code cost, not a runner's: the box bounds it as CI would"},
    {"commit": "3a96a0182a", "fixture": "synthetic-dhw-only.json", "metric": "cpu_ratio",
      "from": "2026-12-13T12:23:15Z", "factor": 1.0912,
      # #4183's merge (R11-HOTFIX-REPLAY-CYCLE-COST). ``from`` is the merge's
      # time: the table's one draw before it on the new rows is main's nightly
      # (job 150873224933). No CI pair qualifies: the pre side holds one draw
      # in [dc0facbae7^1, 3a96a0182a), job 150873224933, not a class span. So
      # the factor is the box arm 980d2c9e39 -> 3a96a0182a on one 4-core Linux
      # box, as b392e366cd's. Command: `replay_draws.py interleave --pre
      # 980d2c9e39 --post 3a96a0182a --pairs 8`. Cycle CPU (cpu_ratio x ref_ms)
      # medians read 83.9 -> 91.6 ms. CI's ref47 reads 1.8271 before and
      # 1.8963-2.0037 after.
      "evidence": "the DHW solve runs the undescended all-off arm through every stage "
                  "call, the hot-water re-plans and its published walk (_lowest_arm, "
                  "arm_through; D0-s3-02): cProfile of the synthetic --one at "
                  "d6c5338c25 against 3a96a0182a, arm_through and _co_optimize 48 -> 96 "
                  "calls, simulate_step 32303 -> 46127, _dhw_build 53 -> 58; the same "
                  "replay at 18a60ea5f6 against 689f33e265 (#3736) reads 1.0062 on the "
                  "box, so no synthetic cut is declared for it"},
    {"commit": "3dd3697228", "fixture": "synthetic-dhw-only.json", "metric": "cpu_ratio",
      "from": "2026-11-02T03:43:18Z", "factor": 1.4756,
      # #3147's merge (R10-DEPS-PIP-BUMP): numpy 2.4.6 -> 2.5.4, scipy
      # 1.17.1 -> 1.18.1, threadpoolctl 3.6.0 -> 3.7.0, multidict, pyyaml.
      # All 19 pre-merge synthetic draws sit in 1.4437-1.9586; all 97 draws
      # between #3147 and #3349 (17bb738485) sit in 2.2558-3.5974. Same-band
      # geometric-midpoint ratios: ref23 1.5046 (1 vs 17), ref28 1.4199
      # (1 vs 1), ref31 1.5334 (6 vs 27). Factor is sqrt(1.4199 * 1.5334).
      # #3147 also sped up reference_solve (ref_ms 52.2-54.6 -> 45.7-48.1 ms
      # at fixed loop_ref_ms 153-160 ms; install-away cycle_ms flat at
      # 10.9-11.4 -> 11.0-11.8 s), so ref53 drew zero jobs after it.
      "evidence": "pip bump raised threadpoolctl 3.6.0 -> 3.7.0 (rescanning "
                  "loaded libraries per minimize until #3349) and bumped numpy "
                  "and scipy. Replaying 25c46e76e2..8cdb5dd5b9 under one venv "
                  "kept cycle_ms at 135.9-137.7 ms, ruling out #3050, #3145 and "
                  "#3078; 17bb738485 cut it to 125.5 ms"},
)
#: The loop thread's creep as declared cuts (R11-HOTFIX-REPLAY-CYCLE-COST),
#: from 6715d97332, where the flat synthetic ``loop_cpu_ratio`` was recorded,
#: to 7c4763c024. A row is a named merge, its merge time, and the loop-span
#: calls before and after it. Both trees carry ``entity._finite``'s exact-type
#: fast path (``dev/audit/harnesses/r11_replay_loop_span.py count``). No single
#: step separates on one box: each merge timed against its parent read inside
#: the A/A spread. A step's factor is therefore its fixture's interleaved total
#: over the whole range, fast path applied at both ends. That total is
#: apportioned by the step's share of the listed steps' span-call growth
#: (``loop_cut_factor``). Merges under 15000 calls each are not listed.
#: Their growth is spread over the listed steps pro rata, so the steps'
#: product is the measured total. Neither is merge 98541868ad listed: with
#: the fast path its span calls fall (2659384 -> 2650312).
LOOP_CREEP_STEPS: tuple[tuple[str, str, int, int], ...] = (
    ("5bc009bc82", "2026-11-08T05:21:09Z", 2188850, 2295122),  # #3274 why-now widget
    ("3231c071b2", "2026-11-09T06:28:23Z", 2301410, 2518000),  # #3291 partload residue
    ("ebf90bd27f", "2026-11-09T16:24:34Z", 2522110, 2537758),  # #3331
    ("4ebd430fbf", "2026-11-21T22:33:24Z", 2565083, 2581695),  # #3728
    ("d664525864", "2026-11-26T13:48:59Z", 2619605, 2650492),  # #3835
    ("aab57f4d16", "2026-12-01T06:59:30Z", 2666593, 2705648),  # #3930
    ("78efa66b59", "2026-12-06T16:49:58Z", 2766399, 2783969),  # #3907
    ("ed1cfa11e5", "2026-12-10T18:30:52Z", 2806201, 2882905),  # #4201 outside thermal price
)
#: Per fixture, its loop-thread CPU (``loop_cpu_ratio`` x ``loop_ref_ms``)
#: at 7c4763c024 over 6715d97332, both with the fast path, medians on one
#: 4-core Linux box. Synthetic: 10 interleaved pairs, 11.04 -> 13.38 ms, every
#: post run over every pre run (pre 9.65-12.21, post 12.24-15.89); the same
#: tree against itself read 0.9315. Owner: two concurrent pairs of the
#: recorded replay, the pre tree's fixture under its earlier name.
LOOP_CREEP_TOTAL: dict[str, float] = {"synthetic-dhw-only.json": 1.2128,
                                      "install-away.json": 1.2095}


def loop_cut_factor(total: float, before: int, after: int) -> float:
    """One step's share of ``total``: ``total`` raised to the step's log
    span-call growth over the sum of every listed step's (4 decimals)."""
    whole = sum(math.log(b / a) for _, _, a, b in LOOP_CREEP_STEPS)
    return round(total ** (math.log(after / before) / whole), 4)


COST_CUTS += tuple(
    {"commit": commit, "fixture": fixture, "metric": "loop_cpu_ratio", "from": at,
      "factor": loop_cut_factor(total, before, after),
      "evidence": "loop-span calls with entity._finite's fast path applied "
                  f"{before} -> {after} across the merge; the fixture's total, "
                  "LOOP_CREEP_TOTAL, apportioned by that growth"}
    for fixture, total in LOOP_CREEP_TOTAL.items()
    for commit, at, before, after in LOOP_CREEP_STEPS)
#: A class border is a gap of at least this between two consecutive job
#: rulers. On the draws of ``COST_DRAWS`` the largest step the rule leaves
#: inside a class is 1.70 ms (job 126631977357 to 127046649273) and the
#: smallest it cuts is 2.10 (127046649273 to 125051003592).
COST_CLASS_GAP_MS = 2.0
#: The cost of the code between 7a8e1c659a and dc0facbae7^1 as one measurement:
#: cProfile total calls of ``tests/replay.py --one tests/replay/synthetic-dhw-only.json``
#: at dc0facbae7^1 over 7a8e1c659a, 14601119 / 13179513. Read only by
#: ``cycle_cost:lane_prints_notice``'s null: a reading scaled by it must pass.
COST_DRIFT_NULL = 14601119 / 13179513
#: Fixtures the lane replays once, clean, without the three doubled-cost
#: arms: each arm is a whole replay, and a fixture whose replay costs a large
#: share of the lane's job time cannot be run four times inside it (the
#: replay job's ``timeout-minutes``, tests.yml). The clean run still holds
#: its budget's band, (budget / 2, budget], so the budget can see a doubling;
#: the arms' own proof -- that the instrument reads a doubled cycle as one --
#: is fixture-independent and stays on the fixtures not named here, which the
#: driver requires to exist.
COST_ARMS_SKIPPED: dict[str, str] = {
    "install-away.json": "a real install's solve: 16 cycles, most of the "
    "lane's wall time (its own 'cycles over' line), so four would overrun the "
    "replay job; the arms run on the synthetic fixture",
}
#: The pull-request ``replay`` job in this file, whose ``timeout-minutes`` the
#: lane checks its own wall time against (``headroom_offenders``).
REPLAY_WORKFLOW = ROOT / ".github" / "workflows" / "tests.yml"
#: The job's cap line, matched whole against one line of it.
_REPLAY_CAP_LINE = re.compile(r"    timeout-minutes: (\d+)")
#: The job's seconds before ``tests/replay.py`` starts: checkout, Python and
#: the pinned install (about 20 s on the runs P-R11-REPLAY-TIMEOUT measured).
REPLAY_JOB_SETUP_S = 20.0
#: The share of the job's remaining time the lane may use. The nightly
#: ``slow`` job runs the same lane under a much larger cap, so the check goes
#: red there while the pull-request arm still finishes, and names the cap to
#: raise before that arm starts timing out.
REPLAY_HEADROOM_SHARE = 0.8
#: The slowest pull-request replay job on record, the cap's sizing draw. Job
#: 139918878679 (run 45821055133) landed on a ``ref47`` runner (``ref_ms``
#: 46.75). Its owner fixture read 16 cycles in 2424.3 s at ``cpu_ratio``
#: 532.0, 4.56 s a unit against the nightly ``ref31`` runs' 3.4-3.8. The rest
#: of the lane took 81.0 s. ``budget_wall_s`` scales that draw to the owner
#: fixture's ``cpu_ratio`` budget.
REPLAY_SIZING_DRAW = {"owner_s": 2424.3, "owner_cpu_ratio": 532.0176, "rest_s": 81.0}
#: Fixtures that declare away coverage: their ``controls.away`` must hold an
#: active command and their replay must carry it for at least one cycle
#: (``away_offenders``'s ``expect_commanded``). A design choice: coverage is
#: declared here, so a fixture cut without the command is refused, not passed.
AWAY_COVERED = frozenset({"install-away.json"})
#: A reference solve after every this many cycles, beside the ones before
#: and after the day, so the unit tracks the runner through the replay.
COST_REF_EVERY = 8

#: The loop figure's ruler: a fixed, pure-Python workload, the interpreter-
#: bound twin of ``stress.reference_solve``. The numerator is the cycle's
#: THREAD CPU -- interpreter work -- while ``reference_solve`` is BLAS-bound;
#: dividing one by the other made ``loop_cpu_ratio`` track the runner class,
#: corr(loop_cpu_ratio, ref_ms) = -0.94 over 30 nightly runs (R10-RCA-2205):
#: a runner whose BLAS outruns its interpreter read the loop low, and the
#: spread was 0.2441-0.405 (1.66x), the runner, not the code. Normalising by
#: work on the SAME clock and of the SAME kind cancels MOST of the interpreter
#: factor, not all of it: the ratio keeps a residual runner-class spread, so it
#: is bounded, not invariant, across runners. Fixed iterations, no numpy, no
#: data dependence, so every call
#: costs the same and no integration change can move it -- the property that
#: makes ``reference_solve`` the right ruler for the solve, for the loop.
#: SIZED to a couple of hundred ms, as ``reference_solve`` is: 1e6 steps read
#: 154 ms idle and 170-195 ms at load average 15-29, so its own variation
#: sits under the loop's rather than deciding the ratio.
_LOOP_REF_STEPS = 1_000_000
#: Lookup keys, read through a dict, so the mix carries CPython's dict load
#: beside the arithmetic -- the interpreter work a coordinator cycle is
#: mostly made of, not a bare arithmetic loop a runner's FPU could speed up.
_LOOP_REF_KEYS = ("x", "y", "z")


def _loop_reference_work() -> float:
    """A fixed pure-Python computation; the value is discarded.

    Its arithmetic is nobody's business but this file's: it must never be
    "improved", or the ruler moves and every historical ratio stops meaning
    anything (``reference_solve``'s own rule).
    """
    d = {"x": 1.5, "y": 2.5, "z": 0.75}
    kx, ky, kz = _LOOP_REF_KEYS
    acc = 0.0
    tail = [0.0, 0.0, 0.0, 0.0]
    for i in range(_LOOP_REF_STEPS):
        v = d[kx] * i + d[ky] - d[kz]
        if i & 1:
            acc += v * 0.5
        else:
            acc -= v * 0.25
        tail[i & 3] = acc
    return acc + sum(tail)


def reference_loop() -> float:
    """One pure-Python reference: this thread's CPU ms, the loop's own clock.

    ``own_loop`` is ``time.thread_time()``, so the ruler is timed on the same
    clock: a runner that runs bytecode slowly reads both high, and the ratio
    is the loop's work over this workload's, not the runner's speed.
    """
    began = time.thread_time()
    _loop_reference_work()
    return (time.thread_time() - began) * 1000.0


def cost_figures(cycle_cpu: list[float], ref_cpu: list[float],
                 peaks: list[int], loop_cpu: list[float] | None = None,
                 loop_ref: list[float] | None = None) -> dict[str, float]:
    ref = sorted(ref_cpu)[len(ref_cpu) // 2] if ref_cpu else 0.0
    out = {"cpu_ratio": round(sum(cycle_cpu) / len(cycle_cpu) / ref, 4)
           if cycle_cpu and ref > 0 else float("nan"),
           "peak_kib": round(max(peaks) / 1024.0, 1) if peaks else float("nan")}
    if loop_cpu is not None:
        # The loop figure is normalised by ``loop_ref`` (pure Python), never
        # by the BLAS solve: a solve reference that moved with the runner and
        # a thread measure that did not is exactly #2270.
        lref = sorted(loop_ref)[len(loop_ref) // 2] if loop_ref else 0.0
        out["loop_cpu_ratio"] = (round(sum(loop_cpu) / len(loop_cpu) / lref, 4)
                                 if loop_cpu and lref > 0 else float("nan"))
    return out


def cost_offenders(figures: dict[str, float], budget: dict[str, float] | None,
                   detection: float = COST_DETECTION) -> list[str]:
    """A cycle over its budget, or a budget too loose to see ``detection``x."""
    if not budget or not all(budget.get(k, 0) > 0 for k in figures):
        return [f"no recorded budget: record {k}={math.sqrt(detection) * v:.4g}"
                for k, v in figures.items()]
    out = []
    for key, value in figures.items():
        cap = budget[key]
        if not math.isfinite(value):
            out.append(f"{key} not measured")
        elif value > cap:
            out.append(f"{key} {value:.4g} over its budget {cap:.4g}")
        elif value * detection < cap:
            out.append(f"{key} {value:.4g}: budget {cap:.4g} cannot see a "
                       f"{detection:g}x cycle; re-record {math.sqrt(detection) * value:.4g}")
    return out


def runner_class(name: str, ref_ms: float) -> str | None:
    """The class of ``COST_CLASS_BUDGETS[name]`` whose band holds ``ref_ms``,
    or None: an unbanded ruler, or a fixture not keyed by class."""
    keyed = COST_CLASS_BUDGETS.get(name, {})
    return next((c for c, (lo, hi) in COST_RUNNER_CLASSES.items()
                 if lo <= ref_ms < hi and c in keyed), None)


def fallback_class(name: str, ref_ms: float) -> str | None:
    """The class whose budget a ruler in no band borrows: the nearest outer
    one, the first keyed class under the lowest edge and the last at or above
    the highest. None for a ruler inside the range but in no keyed band (a
    hole, which ``cycle_cost:class_rule`` refuses) and for a fixture with no
    keyed class."""
    keyed = COST_CLASS_BUDGETS.get(name, {})
    names = sorted((c for c in COST_RUNNER_CLASSES if c in keyed),
                   key=lambda c: COST_RUNNER_CLASSES[c][0])
    if not names:
        return None
    if ref_ms < COST_RUNNER_CLASSES[names[0]][0]:
        return names[0]
    return names[-1] if ref_ms >= COST_RUNNER_CLASSES[names[-1]][1] else None


def fallback_budget(name: str, ref_ms: float) -> dict[str, float]:
    """The budget of a ruler in no band: the nearest outer class's
    (``fallback_class``), every other metric at its one ``COST_BUDGETS``
    value (``cycle_cost:class_rule`` refuses a metric keyed both ways). A
    borrowed budget that cannot see a doubling at the job's reading is refused
    by name (``cost_offenders``); a hole has no class budget, so the keyed
    metrics have none and ``cost_offenders`` refuses the job."""
    borrowed = fallback_class(name, ref_ms)
    return {**COST_BUDGETS.get(name, {}),
            **(COST_CLASS_BUDGETS[name][borrowed] if borrowed else {})}


def loop_runner_class(name: str, loop_ref_ms: float) -> str | None:
    """The ``loop_ref_ms`` class of ``COST_LOOP_CLASS_BUDGETS[name]``, or None."""
    keyed = COST_LOOP_CLASS_BUDGETS.get(name, {})
    return next((c for c, (lo, hi) in COST_LOOP_RUNNER_CLASSES.items()
                 if lo <= loop_ref_ms < hi and c in keyed), None)


def loop_fallback_class(name: str, loop_ref_ms: float) -> str | None:
    """Nearest outer ``loop_ref_ms`` class for a ruler outside all bands."""
    keyed = COST_LOOP_CLASS_BUDGETS.get(name, {})
    names = sorted((c for c in COST_LOOP_RUNNER_CLASSES if c in keyed),
                   key=lambda c: COST_LOOP_RUNNER_CLASSES[c][0])
    if not names:
        return None
    if loop_ref_ms < COST_LOOP_RUNNER_CLASSES[names[0]][0]:
        return names[0]
    return names[-1] if loop_ref_ms >= COST_LOOP_RUNNER_CLASSES[names[-1]][1] else None


def loop_fallback_budget(name: str, loop_ref_ms: float) -> dict[str, float]:
    """Fallback ``loop_ref_ms`` class budget when ``loop_ref_ms`` lies in no band."""
    borrowed = loop_fallback_class(name, loop_ref_ms)
    return dict(COST_LOOP_CLASS_BUDGETS[name][borrowed]) if borrowed else {}


def loop_runner_notice(name: str, loop_ref_ms: float) -> str | None:
    """Loud line for a ``loop_ref_ms`` ruler in no band, graded on the fallback."""
    keyed = COST_LOOP_CLASS_BUDGETS.get(name)
    if not keyed or not any(keyed.values()) or not math.isfinite(loop_ref_ms) \
            or loop_runner_class(name, loop_ref_ms) is not None:
        return None
    return (f"WARNING loop runner class unknown: {name} loop_ref_ms {loop_ref_ms:.4g} "
            f"lies in no band of COST_LOOP_RUNNER_CLASSES; graded on the FALLBACK budget "
            f"{loop_fallback_budget(name, loop_ref_ms)} (borrowed from class "
            f"{loop_fallback_class(name, loop_ref_ms)}); append this job's rows to "
            "COST_DRAWS and re-derive the loop tables to admit it")


def class_budget(name: str, ref_ms: float,
                 loop_ref_ms: float | None = None) -> tuple[dict[str, float] | None, list[str]]:
    """``name``'s budget on the runner class ``ref_ms`` (and ``loop_ref_ms``, when
    keyed by loop class) falls in. A ruler in no band is graded against its
    fallback budget; a non-finite ruler is refused."""
    keyed = COST_CLASS_BUDGETS.get(name)
    loop_keyed = COST_LOOP_CLASS_BUDGETS.get(name)
    base: dict[str, float] | None
    if keyed is None:
        base = dict(COST_BUDGETS[name]) if name in COST_BUDGETS else None
    else:
        if not math.isfinite(ref_ms):
            return None, [f"runner class unknown: ref_ms {ref_ms} is not finite; "
                          "no budget is assumed"]
        runner = runner_class(name, ref_ms)
        if runner is None:
            base = fallback_budget(name, ref_ms)
        else:
            base = {**COST_BUDGETS.get(name, {}), **keyed[runner]}
    if loop_keyed is not None:
        if loop_ref_ms is None or not math.isfinite(loop_ref_ms):
            return None, [f"loop runner class unknown: loop_ref_ms {loop_ref_ms} "
                          "is not finite; no budget is assumed"]
        lrunner = loop_runner_class(name, loop_ref_ms)
        overlay = loop_fallback_budget(name, loop_ref_ms) if lrunner is None else loop_keyed[lrunner]
        base = {**(base or {}), **overlay}
    return base, []


def job_rulers(costs: list[dict]) -> tuple[float, float]:
    """One job's rulers: the median ``ref_ms`` and ``loop_ref_ms`` over every
    run of the lane in it, each fixture's clean run and doubled arms. Each run
    times its own ruler, and one run's drifts (job 127310664875: synthetic
    ``loop_ref_ms`` 279.78 against 158.40-161.42 on its arms; job
    125652838863: owner fixture 189.64), so the runner's speed is the job's,
    not the run's."""
    return (statistics.median(c["ref_ms"] for c in costs),
            statistics.median(c["loop_ref_ms"] for c in costs))


def pooled_figures(cost: dict, loop_ruler: float) -> dict[str, float]:
    """A run's graded figures: ``loop_cpu_ratio`` re-normalised from its own
    loop ruler to the job's, ``cpu_ratio`` and ``peak_kib`` as measured.
    Pooling the loop ruler holds the synthetic loop figure of every CI draw
    on record inside one budget (``COST_DRAWS``: 0.0883-0.1320, a 1.50x
    spread, where the runs' own rulers read 0.0594-0.1331, 2.24x); pooling
    the solve ruler would widen the ref23 class's ``cpu_ratio`` from 1.84x to
    1.92x, so the solve ruler picks the class and does not re-normalise."""
    loop = cost["loop_cpu_ratio"] * cost["loop_ref_ms"] / loop_ruler \
        if loop_ruler > 0 and math.isfinite(loop_ruler) else float("nan")
    return {"cpu_ratio": cost["cpu_ratio"], "peak_kib": cost["peak_kib"],
            "loop_cpu_ratio": round(loop, 4) if math.isfinite(loop) else loop}


def job_cost(name: str, clean: dict, arms: dict[str, dict],
             rulers: tuple[float, float]) -> dict:
    """Grade one fixture's runs in one job on the job's ``rulers``
    (``job_rulers``): the class is the job ruler's, and the clean run and every
    doubled arm are held against that one budget. ``lines`` is what the lane
    prints for it, the loud fallback notice included."""
    ruler, loop_ruler = rulers
    budget, refused = class_budget(name, ruler, loop_ref_ms=loop_ruler)

    def graded(cost: dict) -> list[str]:
        return refused or cost_offenders(pooled_figures(cost, loop_ruler), budget)

    notice = runner_notice(name, ruler)
    loop_notice = loop_runner_notice(name, loop_ruler)
    lcls = loop_runner_class(name, loop_ruler)
    lcls_label = f", loop class {lcls}" if name in COST_LOOP_CLASS_BUDGETS else ""
    return {"ruler": ruler, "loop_ruler": loop_ruler, "class": runner_class(name, ruler),
            "loop_class": lcls,
            "clean": graded(clean), "arms": {k: graded(c) for k, c in arms.items()},
            "lines": [f"graded on the job's rulers: ref_ms {ruler:.4g} (class "
                      f"{runner_class(name, ruler)}), loop_ref_ms {loop_ruler:.4g}{lcls_label}",
                      *([notice] if notice else []),
                      *([loop_notice] if loop_notice else [])]}


def _draw_rows(path: Path) -> list[dict[str, str]]:
    rows = path.read_text().splitlines()
    head = rows[0].split("\t")
    return [dict(zip(head, line.split("\t"))) for line in rows[1:]]


def cost_draws(path: Path = COST_DRAWS, cuts: tuple[dict, ...] | None = None,
               ) -> dict[tuple[str, str], dict[str, dict[str, float]]]:
    """``COST_DRAWS`` as (job, fixture) -> run -> its rulers and figures, each
    figure a declared cut covers projected by its factor in a draw created
    before the cut (``COST_CUTS``, read at the call); ``cuts=()`` reads the
    table as recorded."""
    cuts = COST_CUTS if cuts is None else cuts
    out: dict[tuple[str, str], dict[str, dict[str, float]]] = {}
    for r in _draw_rows(path):
        fig = {k: float(r[k]) for k in COST_DRAW_FIGURES}
        for cut in cuts:
            # A cut naming no figure projects nothing, and the shift it was
            # declared for stays unexplained (``level_shift_offenders``).
            if r["fixture"] == cut["fixture"] and r["created"] < cut["from"] \
                    and cut["metric"] in fig:
                fig[cut["metric"]] = round(fig[cut["metric"]] * cut["factor"], 4)
        out.setdefault((r["job"], r["fixture"]), {})[r["arm"]] = fig
    return out


def cost_draw_created(path: Path = COST_DRAWS) -> dict[str, str]:
    """Each job of ``COST_DRAWS``: its run's ``created`` time (ISO, UTC)."""
    return {r["job"]: r["created"] for r in _draw_rows(path)}


def _gap_groups(items: list, ruler, gap_ms: float) -> list[list]:
    """``items`` sorted by ``ruler`` and split at every gap of at least
    ``gap_ms`` between consecutive rulers: the one class-cutting rule."""
    items = sorted(items, key=ruler)
    groups = [[items[0]]]
    for prev, cur in zip(items, items[1:]):
        if ruler(cur) - ruler(prev) >= gap_ms:
            groups.append([])
        groups[-1].append(cur)
    return groups


def _group_bands(rs: list[list[float]]) -> list[tuple[float, float]]:
    """The bands of classes whose sorted job rulers are ``rs``: a border is
    the gap's midpoint, the outer edges the extreme rulers widened 5 %."""
    edges = ([rs[0][0] * 0.95] + [(a[-1] + b[0]) / 2 for a, b in zip(rs, rs[1:])]
             + [rs[-1][-1] * 1.05])
    return [(round(lo, 2), round(hi, 2)) for lo, hi in zip(edges, edges[1:])]


def cost_class_jobs(draws: dict, name: str, gap_ms: float = COST_CLASS_GAP_MS,
                    ) -> list[tuple[str, list[tuple[str, tuple[float, float], dict]]]]:
    """``name``'s jobs of ``draws`` holding a clean run, sorted by job ruler
    (``job_rulers``) and split into classes at every gap of at least
    ``gap_ms``: (class name, [(job, rulers, runs)]), a class named ``ref`` +
    its median job ruler."""
    rulers = draw_rulers(draws)
    jobs = [(j, rulers[j], a) for (j, f), a in draws.items() if f == name and "clean" in a]
    return [(f"ref{round(statistics.median(r for _, (r, _), _ in g))}", g)
            for g in _gap_groups(jobs, lambda t: t[1][0], gap_ms)]


def cost_centre(vals: list[float]) -> float:
    """sqrt(COST_DETECTION) x the geometric midpoint of ``vals`` (4 decimals):
    the centring rule of every budget."""
    return round(math.sqrt(COST_DETECTION * min(vals) * max(vals)), 4)


def superseded_jobs(draws: dict, name: str, created: dict[str, str],
                    cuts: tuple[dict, ...], gap_ms: float = COST_CLASS_GAP_MS) -> set[str]:
    """The jobs whose rows of ``name`` a declared cut supersedes, bounded per
    class. The anchor is the latest ``from`` of ``cuts`` for ``name``, its
    metric the anchor cut's. The bound classes are cut (as
    ``derive_cost_classes`` cuts) from the jobs created before the anchor
    alone; a job created at or after it belongs to the bound class whose bound
    band holds its ruler. A bound class's pre jobs are all superseded, or none
    are: all, when the geometric midpoint of its post jobs' clean metric draws
    lies inside [min, max] of its pre jobs' (``draws`` are already projected by
    every cut). A class with no post draw keeps its rows. Job rulers are taken
    over every row, before any skip."""
    named = [c for c in cuts if c["fixture"] == name]
    if not named:
        return set()
    anchor = max(named, key=lambda c: c["from"])
    rulers = draw_rulers(draws)
    jobs = [(j, rulers[j], a) for (j, f), a in draws.items() if f == name and "clean" in a]
    pre = [t for t in jobs if created[t[0]] < anchor["from"]]
    post = [t for t in jobs if created[t[0]] >= anchor["from"]]
    if not pre or not post:
        return set()
    bound_classes = _gap_groups(pre, lambda t: t[1][0], gap_ms)
    bound_bands = _group_bands([[t[1][0] for t in g] for g in bound_classes])

    def value(t: tuple) -> float:
        return pooled_figures(t[2]["clean"], t[1][1])[anchor["metric"]]

    out: set[str] = set()
    for g, (lo, hi) in zip(bound_classes, bound_bands):
        vals = [value(t) for t in post if lo <= t[1][0] < hi]
        span = [value(t) for t in g]
        if vals and min(span) <= math.sqrt(min(vals) * max(vals)) <= max(span):
            out |= {t[0] for t in g}
    return out


def _shift_explained(cuts: tuple[dict, ...], name: str, key: str,
                     last: str, at: str, upward: bool) -> bool:
    """True when ``cuts`` declares a matching-direction cut with evidence in ``(last, at]``."""
    return any(
        c["fixture"] == name and c["metric"] == key
        and last < c["from"] <= at and c.get("evidence")
        and isinstance(c.get("factor"), (int, float))
        and math.isfinite(float(c["factor"]))
        and (c["factor"] > 1.0 if upward else 0.0 < c["factor"] < 1.0)
        for c in cuts
    )


def level_shift_offenders(draws: dict, created: dict[str, str], name: str,
                          cuts: tuple[dict, ...] | None = None,
                          ) -> tuple[list[str], list[str]]:
    """Flag any runner class showing an unexplained upward or downward shift.

    Over ``draws`` as recorded (``cost_draws(cuts=())``), order each class's
    clean draws by ``created``. A downward shift at T has every draw at or
    after T under the floor (cap / 2) derived from the draws before T. An
    upward shift has every draw at or after T over that cap. Every other class
    must hold a draw at or after T, or ``cuts`` must explain the shift with a
    matching-direction cut and evidence in ``(last, T]``. Examines keyed
    metrics and flat CPU metrics in ``COST_BUDGETS``.
    """
    cuts = COST_CUTS if cuts is None else cuts
    classes = cost_class_jobs(draws, name)
    metrics = sorted({
        *(k for b in COST_CLASS_BUDGETS.get(name, {}).values() for k in b),
        *(k for b in COST_LOOP_CLASS_BUDGETS.get(name, {}).values() for k in b),
        *(k for k in COST_BUDGETS.get(name, {}) if k in ("cpu_ratio", "loop_cpu_ratio")),
    })
    out: list[str] = []
    for key in metrics:
        series = {c: sorted((created[j], a["clean"][key]) for j, _, a in g)
                  for c, g in classes}
        for shifted, seq in series.items():
            for i in range(1, len(seq)):
                before = [v for _, v in seq[:i]]
                cap = math.sqrt(COST_DETECTION * min(before) * max(before))
                floor = cap / 2
                down = all(v < floor for _, v in seq[i:])
                up = all(v > cap for _, v in seq[i:])
                if not (down or up):
                    continue
                at, last = seq[i][0], seq[i - 1][0]
                if _shift_explained(cuts, name, key, last, at, upward=up):
                    break
                bound = f"over its cap {cap:.4g}" if up else f"under its floor {floor:.4g}"
                out += [f"class {c} rests wholly on draws before the shift class "
                        f"{shifted} shows at {at} ({key} {bound})"
                        for c, other in series.items()
                        if c != shifted and not any(t >= at for t, _ in other)]
                break
    return [c for c, _ in classes], out


def derive_cost_classes(draws: dict, name: str, gap_ms: float = COST_CLASS_GAP_MS,
                        metrics: tuple[str, ...] = ("cpu_ratio", "loop_cpu_ratio"),
                        created: dict[str, str] | None = None,
                        cuts: tuple[dict, ...] | None = None):
    """The rule ``COST_RUNNER_CLASSES``, ``COST_CLASS_BUDGETS`` and the class-free
    budgets are cut by, over ``name``'s jobs of ``draws``:

    * the jobs sorted by ruler (``job_rulers``) split into classes at every gap
      of at least ``gap_ms``; a class is named ``ref`` + its median job ruler;
    * a border is that gap's midpoint; the outer edges are the extreme job
      rulers widened 5 %;
    * a metric whose clean draws (``pooled_figures``) one budget can hold --
      the largest under ``COST_DETECTION`` x the smallest -- takes one budget;
      any other is keyed by class;
    * every budget is sqrt(COST_DETECTION) x the geometric midpoint of the
      clean draws it holds (4 decimals), the centring rule of ``COST_BUDGETS``;
    * the bands are cut over every job's ruler, and the budgets are centred on
      the jobs ``superseded_jobs`` leaves (a class with none keeps all): a
      declared cut absorbs only what its own projected pre span already read.

    Returns (final bands, class budgets, class-free budgets)."""
    created = cost_draw_created() if created is None else created
    cuts = COST_CUTS if cuts is None else cuts
    classes = cost_class_jobs(draws, name, gap_ms)
    names = [n for n, _ in classes]
    final_bands = dict(zip(names, _group_bands([[r for _, (r, _), _ in g] for _, g in classes])))
    gone = superseded_jobs(draws, name, created, cuts, gap_ms)
    groups = [[((r, lr), a) for j, (r, lr), a in g if j not in gone]
              or [((r, lr), a) for _, (r, lr), a in g] for _, g in classes]

    def clean(group: list, key: str) -> list[float]:
        return [pooled_figures(a["clean"], lr)[key] for (_, lr), a in group]

    flat: dict[str, float] = {}
    keyed: dict[str, dict[str, float]] = {n: {} for n in names}
    for key in metrics:
        every = [v for g in groups for v in clean(g, key)]
        if max(every) < COST_DETECTION * min(every):
            flat[key] = cost_centre(every)
        else:
            for n, g in zip(names, groups):
                keyed[n][key] = cost_centre(clean(g, key))
    return final_bands, keyed, flat


def derive_loop_cost_classes(
    draws: dict,
    name: str,
    gap_ms: float = COST_LOOP_CLASS_GAP_MS,
    extra_draws: tuple[tuple[str, str, float, float], ...] = COST_LOOP_ONLY_DRAWS,
) -> tuple[dict[str, tuple[float, float]], dict[str, dict[str, float]]]:
    """Cut ``loop_ref_ms`` runner classes and ``loop_cpu_ratio`` budgets for ``name``.

    Uses ``draw_rulers`` and ``pooled_figures`` over ``draws``, plus any
    unharvested ``extra_draws`` tuples ``(job, fixture, loop_ref_ms, loop_cpu_ratio)``
    whose job id is not yet in ``draws``. Returns ``(bands, keyed_budgets)``.
    """
    rulers = draw_rulers(draws)
    seen_jobs = {j for (j, f), a in draws.items() if f == name and "clean" in a}
    rows: list[tuple[float, float]] = [
        (rulers[j][1], pooled_figures(a["clean"], rulers[j][1])["loop_cpu_ratio"])
        for (j, f), a in draws.items()
        if f == name and "clean" in a
    ]
    for job, fixture, loop_ref_ms, loop_ratio in extra_draws:
        if fixture == name and job not in seen_jobs:
            rows.append((loop_ref_ms, loop_ratio))
    if not rows:
        return {}, {}
    groups = _gap_groups(rows, lambda t: t[0], gap_ms)
    names = [f"lref{round(statistics.median(lr for lr, _ in g))}" for g in groups]
    bands = dict(zip(names, _group_bands([[lr for lr, _ in g] for g in groups])))
    keyed = {n: {"loop_cpu_ratio": cost_centre([v for _, v in g])}
             for n, g in zip(names, groups)}
    return bands, keyed


def draw_rulers(draws: dict) -> dict[str, tuple[float, float]]:
    """Each job of ``draws``: its rulers over every run of every fixture."""
    runs: dict[str, list[dict]] = {}
    for (job, _), arms in draws.items():
        runs.setdefault(job, []).extend(arms.values())
    return {job: job_rulers(costs) for job, costs in runs.items()}


def draw_offenders(draws: dict, created: dict[str, str] | None = None,
                   cuts: tuple[dict, ...] | None = None) -> list[str]:
    """Every job of ``draws`` graded as the lane grades it (``job_cost``): its
    clean run within budget, and each doubled arm over it on its own metric.
    A (job, fixture) row ``superseded_jobs`` names is not graded."""
    keys = {"cpu": "cpu_ratio", "memory": "peak_kib", "loop": "loop_cpu_ratio"}
    created = cost_draw_created() if created is None else created
    cuts = COST_CUTS if cuts is None else cuts
    gone = {f: superseded_jobs(draws, f, created, cuts) for f in {f for _, f in draws}}
    out, rulers = [], draw_rulers(draws)
    for (job, fixture), runs in sorted(draws.items()):
        if "clean" not in runs or job in gone[fixture]:
            continue
        arms = {k: v for k, v in runs.items() if k != "clean"}
        got = job_cost(fixture, runs["clean"], arms, rulers[job])
        where = f"job {job} {fixture} (ruler {got['ruler']:.4g}, class {got['class']})"
        out += [f"{where}: clean {o}" for o in got["clean"]]
        out += [f"{where}: {k} arm not over budget: {got['arms'][k][:1]}" for k in arms
                if not any(o.startswith(f"{keys[k]} ") and "over its budget" in o
                           for o in got["arms"][k])]
    return out


def runner_notice(name: str, ref_ms: float) -> str | None:
    """The loud line for a ruler in no band, graded on the fallback."""
    keyed = COST_CLASS_BUDGETS.get(name)
    if not keyed or not any(keyed.values()) or not math.isfinite(ref_ms) \
            or runner_class(name, ref_ms) is not None:
        return None
    return (f"WARNING runner class unknown: {name} ref_ms {ref_ms:.4g} lies in no band "
            f"of COST_RUNNER_CLASSES; graded on the FALLBACK budget "
            f"{fallback_budget(name, ref_ms)} (borrowed from class "
            f"{fallback_class(name, ref_ms)}); append this job's rows to COST_DRAWS "
            "(tools/audit/seat/replay_draws.py) and re-derive the tables to admit it")


def arms_skip_offenders(skipped: set[str], committed: set[str]) -> list[str]:
    """``COST_ARMS_SKIPPED`` naming a fixture not committed, or every one: the
    doubled-cost arms must still run on some fixture of the full lane."""
    out = [f"{name}: skipped but not a committed fixture"
           for name in sorted(skipped - committed)]
    if not committed - skipped:
        out.append("every committed fixture skips the doubled-cost arms")
    return out


def replay_timeout_minutes(workflow: str) -> int | None:
    """The ``replay`` job's ``timeout-minutes`` in tests.yml's text, or None
    when the job or its cap is not there (the caller reads None as red).
    Read line by line from each ``  replay:`` header in turn: the first
    newline-terminated cap line wins, and a line neither indented four spaces
    nor blank (spaces and tabs only) ends the job. No regex loops over the
    lines, so the read is linear in each job's length; a repeated-line regex
    here once backtracked exponentially over blank four-space lines."""
    header = "\n  replay:\n"
    start = workflow.find(header)
    while start != -1:
        pos = start + len(header)
        while (end := workflow.find("\n", pos)) != -1:
            line = workflow[pos:end]
            if cap := _REPLAY_CAP_LINE.fullmatch(line):
                return int(cap.group(1))
            if not line.startswith("    ") and line.strip(" \t"):
                break
            pos = end + 1
        start = workflow.find(header, start + 1)
    return None


def budget_wall_s(draw: dict[str, float] = REPLAY_SIZING_DRAW) -> float:
    """The lane's wall time on the sizing draw's runner with the owner fixture
    at its ``COST_BUDGETS`` ``cpu_ratio``: the most the lane may take before
    its cost check goes red, so the job's cap must leave headroom over it."""
    budget = COST_BUDGETS["install-away.json"]["cpu_ratio"]
    return draw["owner_s"] * budget / draw["owner_cpu_ratio"] + draw["rest_s"]


def headroom_offenders(wall_s: float, cap_minutes: int | None) -> list[str]:
    """The lane's wall time over ``REPLAY_HEADROOM_SHARE`` of what the
    pull-request job leaves it under ``cap_minutes``: the lane is growing
    toward the cap, and the job will soon be cancelled with no verdict."""
    if cap_minutes is None:
        return [f"no replay timeout-minutes in {REPLAY_WORKFLOW.name}"]
    limit = REPLAY_HEADROOM_SHARE * (cap_minutes * 60 - REPLAY_JOB_SETUP_S)
    if wall_s <= limit:
        return []
    return [f"lane wall time {wall_s:.1f} s > {REPLAY_HEADROOM_SHARE} x "
            f"({cap_minutes} min - {REPLAY_JOB_SETUP_S:.0f} s) = {limit:.1f} s; raise the "
            f"replay job's timeout-minutes to at least "
            f"{math.ceil((wall_s / REPLAY_HEADROOM_SHARE + REPLAY_JOB_SETUP_S) / 60)}"]


def away_covered_offenders(covered: frozenset[str] | set[str],
                           committed: set[str]) -> list[str]:
    """``AWAY_COVERED`` naming a fixture that is not committed: a misspelt
    name declares coverage no fixture carries, and ``away_coverage_offenders``
    would never see it."""
    return [f"{name}: declares away coverage but is not a committed fixture"
            for name in sorted(covered - committed)]


def short_doubling(injected_ratio: float) -> list[str]:
    """A perturbation arm that burnt less than the clean span its metric
    times is no doubling (#2205: the cpu arm spun the update alone, ~0.93)."""
    return [] if injected_ratio >= 1.0 else [
        f"injected {injected_ratio:.4g} x the clean span, a doubling is >= 1"]


def uncovered_files(traced: set[str]) -> list[str]:
    """COST_FILES no function of which ran in the traced cycle."""
    names = {Path(f).name for f in traced if "heatpump_optimizer" in Path(f).parts}
    return [f"{name}: no function ran in the traced cycle"
            for name in COST_FILES if name not in names]


# --- the controls: every invariant can fire, and does not fire on good data ----


def controls() -> list[tuple[str, bool, str]]:
    def rec(**kw):
        base = {"entity_id": "sensor.x", "key": "x", "available": True, "state": None,
                "attributes": {}, "device_class": None, "state_class": None,
                "unit": None, "options": None}
        base.update(kw)
        return base

    table = UNITS_FALLBACK
    defaults = [21.0, 22.0, 5.0]
    res = []

    def pair(name, bad, good):
        res.append((f"control:{name}", bool(bad) and not good,
                    f"bad={bad[:2]} good={good[:2]}"))

    pair("finite", inv_finite([rec(state=float("nan"))]),
         inv_finite([rec(state=1.0, attributes={"a": [1, 2]})]))
    pair("unit",
         inv_unit([rec(device_class="temperature", unit="kW", state=1.0),
                   rec(device_class="enum", state="hot_water", options=["off"]),
                   rec(device_class="temperature_delta", unit="W", state=1.0),
                   rec(device_class="unknown_class", unit="°C", state=1.0)], table),
         inv_unit([rec(device_class="temperature", unit="°C", state=1.0),
                   rec(device_class="enum", state="off", options=["off"]),
                   rec(device_class="temperature_delta", unit="°C", state=1.0),
                   rec(entity_id="binary_sensor.heat", device_class="heat", unit=None, state=True)],
                  table))
    money = [rec(device_class="monetary", unit=unit, state=1.0) for unit in ("SEK", "XYZ", "EUR")]
    wrong = inv_unit(money, table, "EUR")
    pair("unit:money_in_another_currency", wrong if len(wrong) == 2 else [],
         inv_unit([money[2], rec(device_class="monetary", state=1.0)], table, "EUR"))
    pair("state_class",
         inv_state_class([rec(device_class="monetary", state_class="measurement", state=1.0)]),
         inv_state_class([rec(device_class="monetary", state_class="total", state=1.0),
                          rec(device_class="temperature", state_class=None, state=21.0)]))
    pair("total_increasing",
         total_increasing_offenders(
             {"sensor.a.state": [0.83, 0.66], "sensor.b.state": [0.83, None, 0.66]},
             {"sensor.a", "sensor.b"},
         ),
         total_increasing_offenders(
             {"sensor.a.state": [0.83, 0.90], "sensor.b.state": [0.83, 0.0, 0.12]},
             {"sensor.a", "sensor.b"},
         ))
    pair("no_default",
         inv_no_default([rec(device_class="temperature", state=22.0)], defaults, [20.4]),
         inv_no_default([rec(device_class="temperature", state=21.0)], defaults, [21.0]))
    # 41.0 and 71.6 °F are 5.0 and 22.0 °C, both defaults and both read.
    published = [rec(device_class="temperature", state=v) for v in (5.0, 22.0)]
    fahrenheit = [41.0, 71.6]
    pair("no_default:a_reading_in_fahrenheit",
         inv_no_default(published, defaults, [reading_c(v, "°C") for v in fahrenheit]),
         inv_no_default(published, defaults, [reading_c(v, "°F") for v in fahrenheit]))
    kept = [reading_c(41.0, unit) for unit in ("%", None)]
    res.append(("control:no_default:another_unit_is_kept", kept == [41.0, 41.0], str(kept)))
    day = datetime(2026, 1, 15, tzinfo=timezone.utc)
    held = Recording({"sensor.price": [[(day + timedelta(hours=h)).isoformat(), str(h), None, None] for h in range(15)]})
    told = {day + timedelta(hours=14, minutes=45): 99.0, day + timedelta(hours=15): 7.0}
    until, asked = day + timedelta(hours=15), day + timedelta(hours=14)
    fetched = fetched_prices(held, "sensor.price", told, until, asked)
    morning = fetched_prices(held, "sensor.price", {}, day + timedelta(days=3), day + timedelta(hours=12))
    res.append(("control:prices:past_the_recording_only_what_was_issued",
                len(fetched) == 61 and [r["total"] for r in fetched[-3:]] == [14.0, 99.0, 7.0]
                and len(morning) == 96 and fetched_prices(held, None, {}, until, asked) == [],
                f"{len(fetched)} {fetched[-3:]} {len(morning)}"))
    runs = Recording({"switch.pump": [[(day + timedelta(minutes=m)).isoformat(), state, {"a": m}, None]
                                      for m, state in ((0, "off"), (10, "on"), (20, "on"), (30, "off"), (40, "on"))]})
    began = [int((at - day).total_seconds() // 60) for at in runs.changed.values()]
    res.append(("control:recording:a_row_of_the_same_value_keeps_its_time_of_change",
                began == [0, 10, 10, 30, 40], str(began)))
    ahead = {"sensor.a.state": [1.0, 2.0, 2.0, 3.0, 3.0]}, {"sensor.price": [1.0, 1.0, 2.0, 2.0, 3.0]}
    stuck = {"sensor.a.state": [1.0, 2.0, 2.0, 2.0, 3.0]}, {"sensor.price": [1.0, 2.0, 2.0, 3.0, 3.0]}
    pair("not_frozen:ahead_of_its_input", frozen_offenders(*stuck), frozen_offenders(*ahead))
    # A price sensor writes its row just after the quarter begins, writes none while the price
    # stands, and reads unavailable over a restart.
    def wrote(hour: int, minute: int, state: str) -> list:
        return [(day + timedelta(hours=hour, minutes=minute, milliseconds=82)).isoformat(), state, None, None]

    late = Recording({"sensor.price": [wrote(0, 0, "1.0"), wrote(0, 15, "2.0"), wrote(0, 45, "3.0"),
                                       wrote(0, 50, "unavailable"), wrote(1, 20, "5.0")]})
    solved = {day + timedelta(minutes=15 * n): price for n, price in ((1, 9.0), (3, 9.0), (4, 4.0), (6, 6.0))}
    shown = {r["starts_at"][11:16]: r["total"] for r in fetched_prices(
        late, "sensor.price", solved, day + timedelta(hours=2), day)}
    res.append(("control:prices:each_quarter_has_the_price_shown_inside_it",
                shown == {"00:00": 1.0, "00:15": 2.0, "00:30": 2.0, "00:45": 3.0, "01:00": 4.0, "01:15": 5.0,
                          "01:30": 6.0, "01:45": 5.0}, str(shown)))
    # The loop double: what a coroutine spawns runs, a callback hears its end, and one
    # that fails or never ends is named.
    class Bare(Loop, type("Base", (), {})):
        """The double without the rest of the hass."""

    loop, heard = Bare(), []

    async def second() -> None:
        heard.append("second")

    async def first() -> None:
        loop.async_create_task(second()).add_done_callback(lambda task: heard.append(task.done()))

    async def broken() -> None:
        raise ValueError("planted")

    async def stuck() -> None:
        await asyncio.Event().wait()

    loop.async_create_task(first())
    before = list(heard)
    loop.settle()
    clean = list(loop.failed)
    loop.async_create_task(broken())
    loop.settle()
    globals()["SETTLE_S"], held_s = 0.01, SETTLE_S
    loop.async_create_task(stuck())
    loop.settle()
    globals()["SETTLE_S"] = held_s
    # A timer armed by another rings in its turn; one cancelled, or due after the span, does not.
    from homeassistant.core import callback
    from homeassistant.helpers.event import async_call_later
    from homeassistant.util import dt as dt_util

    noon, rang = datetime(2026, 1, 15, 12, tzinfo=timezone.utc), []

    def ringing(label: str, then: float | None = None):
        def ring(at: datetime) -> None:
            rang.append((label, (at - noon).total_seconds(), dt_util.utcnow() == at))
            if then is not None:
                async_call_later(loop, then, ringing("then"))

        return callback(ring)

    dt_util.freeze(noon)
    async_call_later(loop, 600.0, ringing("past"))
    async_call_later(loop, 20.0, ringing("cancelled"))()
    async_call_later(loop, 90.0, ringing("second"))
    async_call_later(loop, 30.0, ringing("first", then=30.0))
    loop.ring(noon + timedelta(seconds=120))
    dt_util.freeze(None)
    res.append(("control:timers", rang == [("first", 30.0, True), ("then", 60.0, True), ("second", 90.0, True)]
                and len(loop.timers) == 1, f"{rang} {len(loop.timers)}"))
    loop.runner.close()
    res.append(("control:spawned", before == clean == [] and heard == ["second", True] and len(loop.names) == 4
                and [line.split(": ", 1)[1] for line in loop.failed] == [
                    "ValueError: planted", "still running after 0.01 s"], f"{before} {heard} {clean} {loop.failed}"))
    counters = {BOOKED["energy"]: [1.0, None, 3.0, 4.0], BOOKED["cost"]: [0.0, 1.0, 1.15, 1.15]}
    whole = {"energy": [9.0, 9.0, 1.0], "cost": [1.0, 0.15, None]}

    def booked(published: dict, recorded: dict, **config: object) -> list[str]:
        return [line.split(" ")[0] + line.split(" ")[1] for line in booked_offenders(
            booked_pairs(published, recorded), booked_waived({"heat_pump_power_entity": "sensor.power", **config}))]

    pair("booked", booked(counters, {**whole, "cost": [1.0, 0.2, None]}), booked(counters, whole)
         + booked(counters, {}, heat_pump_power_entity=None) + booked(counters, {**whole, "cost": []}, pv_enabled=True))
    flat = booked({**counters, BOOKED["energy"]: [1.0, 1.0]}, {**whole, "energy": [2.0]})
    res.append(("control:booked:a_counter_that_stands_still", flat == ["energy:booked"], str(flat)))
    unread = [booked(counters, {"energy": [None] * 3, "cost": [None] * 3}), booked({}, whole),
              booked(counters, {**whole, "cost": []}), booked(counters, {"energy": []}, pv_enabled=True)]
    res.append(("control:booked:a_mapped_meter_compared_over_no_span_fails_by_name",
                unread == [["cost:compared", "energy:compared"]] * 2 + [["cost:compared"], ["energy:compared"]],
                str(unread)))
    # A setpoint sensor at the value its config option holds is no default; the
    # same value on a reading, or the setpoint at a default the config does not
    # hold, still is (install-away.json: max_temperature 21.0).
    valve = dict(device_class="temperature", key="valve_target_recommendation",
                 entity_id="sensor.valve_target_recommendation")
    conf = {"max_temperature": 21.0}
    pair("no_default:setpoint_value_on_a_reading",
         inv_no_default([rec(device_class="temperature", key="room_temperature", state=21.0)],
                        defaults, [20.4], conf),
         inv_no_default([rec(**valve, state=21.0)], defaults, [20.4], conf))
    pair("no_default:setpoint_at_an_unconfigured_default",
         inv_no_default([rec(**valve, state=22.0)], defaults, [20.4], conf),
         inv_no_default([rec(**valve, state=21.0)], defaults, [20.4], conf))
    # The rule's preconditions: each key is a sensor the integration publishes,
    # each option one it reads, and the sensor is that option (a renamed key or
    # option would leave the exemption matching nothing, or the wrong thing).
    from heatpump_optimizer import const, mixing_valve
    sensors = json.loads((ROOT / "custom_components" / "heatpump_optimizer"
                          / "strings.json").read_text())["entity"]["sensor"]
    options = {v for k, v in vars(const).items() if k.startswith("CONF_")}
    made = mixing_valve.recommend_target(comfort_min=18.0, comfort_max=21.5).target
    res.append(("control:no_default:setpoint_keys_are_published_config",
                made == 21.5 and all(k in sensors and set(o) <= options
                                     for k, o in SETPOINT_KEYS.items()),
                f"recommend_target(comfort_max=21.5)={made}; keys {sorted(SETPOINT_KEYS)}"))
    hpa = dict(entity_id="sensor.hpa", key="heat_pump_action")
    pair("agreement:attribute",
         inv_agreement([rec(**hpa, state="off", attributes={"heat_pump_on": True})], None),
         inv_agreement([rec(**hpa, state="hot_water", attributes={"heat_pump_on": True})], None))
    pair("agreement:plan",
         inv_agreement([rec(**hpa, state="off", attributes={"heat_pump_on": False})], True),
         inv_agreement([rec(**hpa, state="off", attributes={"heat_pump_on": False})], False))
    pair("agreement:power",
         inv_agreement([rec(**hpa, state="hot_water", attributes={"power_kw": 0.0})], True, 2.0),
         inv_agreement([rec(**hpa, state="hot_water", attributes={"power_kw": 2.0})], True, 2.0))
    pair("agreement:climate",
         inv_agreement([rec(entity_id="climate.x", state="auto",
                            attributes={"hvac_action": "idle", "_heat_pump_on": True})], None),
         inv_agreement([rec(entity_id="climate.x", state="auto",
                            attributes={"hvac_action": "heating", "_heat_pump_on": True})], None))
    inp = {"sensor.in": [1.0, 3.0, 1.0, 3.0, 2.0]}
    pair("not_frozen",
         frozen_offenders({"sensor.out": [1.0, 3.0, 1.0, 3.0, 3.0]}, inp),
         frozen_offenders({"sensor.out": [1.0, 3.0, 1.0, 3.0, 2.0]}, inp)
         + frozen_offenders({"sensor.zero": [0.0] * 5}, {"sensor.idle": [0.0] * 4 + [2.0]}))
    # A fixed setting near the usual price is no frozen mirror; a number stuck from the
    # first cycle on the reading it was given is one.
    near = {"sensor.in": [0.97, 1.02, 0.98, 1.03, 1.6]}
    pair("not_frozen:a_setting_near_the_price",
         frozen_offenders({"sensor.out": [0.97] * 5}, {"sensor.in": [0.97, 0.99, 0.98, 0.96, 1.6]}),
         frozen_offenders({"sensor.setting": [1.0] * 5}, near))
    # One non-zero value met once beside idle zeros (install-away.json,
    # prediction_accuracy.power_ratio against heat_pump_power) is no mirror; a
    # value that tracked the input at two non-zero values and then stuck is.
    pair("not_frozen:one_value_beside_zeros",
         frozen_offenders({"sensor.out": [0.0, 1.0, 1.0, 3.0, 3.0, 3.0]},
                          {"sensor.in": [0.0, 1.0, 1.0, 3.0, 2.0, 0.0]}),
         frozen_offenders({"sensor.ratio": [0.0, 0.0, 1.55, 1.55, 1.55, 1.55]},
                          {"sensor.power": [0.0, 0.0, 1.55, 2.89, 3.02, 0.0]}))
    # A step record (RECORD_KEYS) that did not turn over keeps its values; one
    # that turned over onto the input's old value is stuck. The bad arm holds
    # its record at cycle 1 first, so the exemption is per held cycle: one
    # that spread to the whole entity would pass the stuck cycle 4.
    rows = {"sensor.row.tank_close": [1.0, 3.0, 1.0, 3.0, 3.0]}
    pair("not_frozen:record_held",
         frozen_offenders(rows, inp, unturned({"sensor.row": ["a", "a", "b", "c", "d"]})),
         frozen_offenders(rows, inp, unturned({"sensor.row": ["a", "b", "c", "d", "d"]})))
    from heatpump_optimizer import duty_ledger, sensor as sensor_platform
    row = duty_ledger.step_verdict({"start": datetime(2026, 1, 1, tzinfo=timezone.utc), "planned": None,
                                    "tank": 40.0, "measured": False, "ran": False, "dhw_mode": False}, 41.0)
    named = all(e.removeprefix("sensor.heat_pump_optimizer_") == sensor_platform.DutyStepSensor._key
                and a in row for e, a in RECORD_KEYS.items())
    res.append(("control:not_frozen:record_keys_name_the_ledger_row", named,
                f"DutyStepSensor key {sensor_platform.DutyStepSensor._key}; row keys {sorted(row)}"))
    ref, clean = [10.0, 11.0, 9.0], cost_figures([20.0, 22.0], [10.0, 11.0, 9.0], [4096])
    budget = {k: math.sqrt(COST_DETECTION) * v for k, v in clean.items()}
    pair("cycle_cost:cpu", cost_offenders(cost_figures([40.0, 44.0], ref, [4096]), budget),
         cost_offenders(clean, budget))
    pair("cycle_cost:memory", cost_offenders(cost_figures([20.0, 22.0], ref, [8192]), budget),
         cost_offenders(clean, budget))
    pair("cycle_cost:loose_budget",
         cost_offenders(clean, {k: 3 * v for k, v in clean.items()}),
         cost_offenders(clean, budget))
    pair("cycle_cost:unrecorded", cost_offenders(clean, {"cpu_ratio": 0.0, "peak_kib": 0.0}),
         cost_offenders(clean, budget))
    # The loop-thread figure (D9-s2-02): a doubled loop inside an unchanged
    # cycle is over its own budget, where the whole-cycle figure is not. Its
    # ruler is the pure-Python reference, so it shares no clock with the solve.
    lref = [3.0, 3.1, 3.2]
    lclean = cost_figures([20.0, 22.0], ref, [4096], [2.0, 2.4], lref)
    lbudget = {k: math.sqrt(COST_DETECTION) * v for k, v in lclean.items()}
    lhot = cost_figures([22.0, 24.4], ref, [4096], [4.0, 4.8], lref)
    pair("cycle_cost:loop_thread", cost_offenders(lhot, lbudget),
         cost_offenders(lclean, lbudget))
    # The loop figure is normalised by the pure-Python reference, not the BLAS
    # solve (#2270): moving the solve reference must not move it, and moving
    # the loop reference must. Red before the normaliser changed (the ratio
    # followed the solve), green after.
    la = cost_figures([20.0, 22.0], ref, [4096], [2.0, 2.4], lref)
    solve_moved = la["loop_cpu_ratio"] != cost_figures(
        [20.0, 22.0], [r * 3 for r in ref], [4096], [2.0, 2.4], lref)["loop_cpu_ratio"]
    lref_moved = la["loop_cpu_ratio"] != cost_figures(
        [20.0, 22.0], ref, [4096], [2.0, 2.4], [r * 2 for r in lref])["loop_cpu_ratio"]
    res.append(("control:cycle_cost:loop_normaliser",
                not solve_moved and lref_moved,
                f"ratio {la['loop_cpu_ratio']}: solve x3 moved={solve_moved}, "
                f"loop_ref x2 moved={lref_moved}"))
    # The sibling figure and the reason the two rulers differ: the whole-cycle
    # figure IS normalised by the solve (the cycle is solve-dominated), so it
    # moves with the solve reference where the loop figure does not.
    cpu_solve_moved = clean["cpu_ratio"] != cost_figures(
        [20.0, 22.0], [r * 3 for r in ref], [4096])["cpu_ratio"]
    res.append(("control:cycle_cost:cpu_normaliser", cpu_solve_moved,
                f"cpu_ratio {clean['cpu_ratio']}: solve x3 moved={cpu_solve_moved}"))
    # Runner classes (R10-REPLAY-COST-BUDGET round 3). The tables are the
    # rule's over every CI draw on record. A hand-set budget, shifted band,
    # or metric keyed both ways is named.
    syn = "synthetic-dhw-only.json"
    draws = cost_draws()
    bands, keyed, flat = derive_cost_classes(draws, syn)

    def table_offenders(classes: dict, class_budgets: dict, budgets: dict) -> list[str]:
        out = ([f"COST_RUNNER_CLASSES {classes} is not the rule's {bands}"]
               if classes != bands else [])
        out += ([f"COST_CLASS_BUDGETS[{syn!r}] {class_budgets[syn]} is not the rule's {keyed}"]
                if class_budgets[syn] != keyed else [])
        for name in budgets:
            metrics = ("cpu_ratio",) if name in COST_LOOP_CLASS_BUDGETS else ("cpu_ratio", "loop_cpu_ratio")
            got = derive_cost_classes(draws, name, metrics=metrics)
            out += [f"COST_BUDGETS[{name!r}][{k!r}] {budgets[name].get(k)} is not the rule's {v}"
                    for k, v in got[2].items() if budgets[name].get(k) != v]
            out += [f"{name}: the rule keys {k} by class" for k in
                    {k for b in got[1].values() for k in b} if name not in class_budgets]
            if name in COST_LOOP_CLASS_BUDGETS:
                lbands, lkeyed = derive_loop_cost_classes(draws, name)
                if COST_LOOP_RUNNER_CLASSES != lbands:
                    out.append(f"COST_LOOP_RUNNER_CLASSES {COST_LOOP_RUNNER_CLASSES} is not the rule's {lbands}")
                if COST_LOOP_CLASS_BUDGETS[name] != lkeyed:
                    out.append(f"COST_LOOP_CLASS_BUDGETS[{name!r}] {COST_LOOP_CLASS_BUDGETS[name]} is not the rule's {lkeyed}")
                out += [f"{name}: {k} is keyed both flat and by loop class" for k in budgets[name]
                        if any(k in b for b in COST_LOOP_CLASS_BUDGETS[name].values())]
        return out + [f"{syn}: {k} is keyed both flat and by class" for k in budgets[syn]
                      if any(k in b for b in class_budgets[syn].values())]

    first = next(iter(COST_CLASS_BUDGETS[syn]))
    hand = {syn: {**COST_CLASS_BUDGETS[syn], first: {"cpu_ratio": 3.630}}}
    both_b = {syn: {**COST_BUDGETS[syn], "cpu_ratio": 1.0}}
    nulls = [table_offenders(COST_RUNNER_CLASSES, hand, COST_BUDGETS),
             table_offenders({**COST_RUNNER_CLASSES,
                              first: (22.64, COST_RUNNER_CLASSES[first][1])},
                             COST_CLASS_BUDGETS, COST_BUDGETS),
             table_offenders(COST_RUNNER_CLASSES, hand, both_b)]
    pair("cycle_cost:class_rule",
         [o for n in nulls for o in n]
         if all(nulls) and any("both flat and by class" in o for o in nulls[2]) else [],
         table_offenders(COST_RUNNER_CLASSES, COST_CLASS_BUDGETS, COST_BUDGETS))
    owner = "install-away.json"
    owner_rulers = draw_rulers(draws)
    owner_rows = [
        (owner_rulers[j][1], pooled_figures(a["clean"], owner_rulers[j][1])["loop_cpu_ratio"],
         a["clean"], owner_rulers[j])
        for (j, f), a in draws.items() if f == owner and "clean" in a
    ]
    owner_rows += [(lr, val, {"ref_ms": 24.0, "loop_ref_ms": lr, "cpu_ratio": 900.0,
                              "peak_kib": 2900.0, "loop_cpu_ratio": val}, (24.0, lr))
                   for _, f, lr, val in COST_LOOP_ONLY_DRAWS if f == owner]
    loop_clean_ok = []
    loop_double_red = {}
    for cls, (lo, hi) in COST_LOOP_RUNNER_CLASSES.items():
        in_cls = [r for r in owner_rows if lo <= r[0] < hi]
        loop_clean_ok.append(bool(in_cls) and all(
            not job_cost(owner, r[2], {}, r[3])["clean"] for r in in_cls
        ))
        min_r = min(in_cls, key=lambda r: r[1])
        doubled = {**min_r[2], "loop_cpu_ratio": min_r[2]["loop_cpu_ratio"] * 2.0}
        got_d = job_cost(owner, doubled, {}, min_r[3])["clean"]
        loop_double_red[cls] = any(
            o.startswith("loop_cpu_ratio ") and "over its budget" in o for o in got_d
        )
    loop_fb_lo = min(lo for lo, _ in COST_LOOP_RUNNER_CLASSES.values()) / 2
    loop_fb_hi = max(hi for _, hi in COST_LOOP_RUNNER_CLASSES.values()) * 2
    loop_fb_ok = (
        class_budget(owner, 24.0, loop_ref_ms=float("nan"))[0] is None
        and class_budget(owner, 24.0, loop_ref_ms=None)[0] is None
        and loop_runner_notice(owner, loop_fb_lo) is not None
        and loop_runner_notice(owner, loop_fb_hi) is not None
        and loop_runner_notice(owner, 81.76) is None
    )
    res.append(("control:cycle_cost:loop_classes",
                all(loop_clean_ok) and all(loop_double_red.values()) and loop_fb_ok,
                f"classes={list(COST_LOOP_RUNNER_CLASSES)} clean_ok={loop_clean_ok} "
                f"2x_red={loop_double_red} fallback_ok={loop_fb_ok}"))
    # Every CI draw on record passes clean and fails each doubled arm on the
    # live flat tables. Border-crossing and fallback notices run under the
    # keyed table obtained when #3147 (3dd3697228) is omitted.
    off = draw_offenders(draws)
    per_class: dict[str, int] = {}
    for (j, f), a in draws.items():
        if f == syn and "clean" in a:
            c = runner_class(syn, draw_rulers(draws)[j][0])
            per_class[str(c)] = per_class.get(str(c), 0) + 1
    cuts_no_3147 = tuple(c for c in COST_CUTS if c["commit"] != "3dd3697228")
    cuts_no_3349 = tuple(c for c in COST_CUTS if c["commit"] != "17bb738485")
    kdraws = cost_draws(cuts=cuts_no_3147)
    kbands, kkeyed, kflat = derive_cost_classes(kdraws, syn, cuts=cuts_no_3147)

    def moved(src: dict, job: str, to: float) -> dict:
        r = draw_rulers(src)[job][0]
        return {(j, f): {k: {**c, "ref_ms": c["ref_ms"] * to / r} for k, c in a.items()}
                for (j, f), a in src.items() if j == job}

    border = COST_RUNNER_CLASSES["ref53"][0]
    lo_all = min(lo for lo, _ in COST_RUNNER_CLASSES.values())
    hi_all = max(hi for _, hi in COST_RUNNER_CLASSES.values())
    by_lo = sorted(kkeyed, key=lambda c: kbands[c][0])
    first_b, last_b = kkeyed[by_lo[0]]["cpu_ratio"], kkeyed[by_lo[-1]]["cpu_ratio"]

    def lane(src: dict, job: str, to: float | None) -> tuple[int, str]:
        import contextlib
        import io
        from harness import Results
        runs = src[(job, syn)]
        r = draw_rulers(src)[job][0]
        cost = {k: {**c, "ref_ms": c["ref_ms"] * (to / r if to else 1.0),
                    "injected_ratio": 1.0} for k, c in runs.items()}
        ran = [(Path(syn), {"cost": cost["clean"], "cycles": 1, "entities": 1,
                            "results": {"cycle_cost": []}, "counts": {}},
                {k: {"cost": c} for k, c in cost.items() if k != "clean"})]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rep = Results("control")
            grade_ran(rep, ran)
        return rep.failures, buf.getvalue()

    flat_notice = runner_notice(syn, lo_all / 2)
    nj = draws[("127046649273", syn)]["clean"]
    nr = draw_rulers(draws)["127046649273"]
    null = [job_cost(syn, {**nj, "cpu_ratio": nj["cpu_ratio"] * x}, {}, nr)["clean"]
            for x in (1.0, COST_DRIFT_NULL, 2.0)]
    saved_t = (dict(COST_RUNNER_CLASSES), COST_CLASS_BUDGETS.get(syn), COST_BUDGETS.get(syn))
    COST_RUNNER_CLASSES.clear()
    COST_RUNNER_CLASSES.update(kbands)
    COST_CLASS_BUDGETS[syn] = kkeyed
    COST_BUDGETS[syn] = {k: v for k, v in saved_t[2].items() if k != "cpu_ratio"} | kflat
    try:
        nulls_d = (draw_offenders(moved(kdraws, "127046649273", border + 1.0), cuts=cuts_no_3147),
                   draw_offenders(moved(kdraws, "125051003592", COST_RUNNER_CLASSES["ref47"][0] - 1.0),
                                  cuts=cuts_no_3147))
        some = next(a for (_, f), a in kdraws.items() if f == syn)["clean"]
        lines = job_cost(syn, some, {}, (lo_all / 2, some["loop_ref_ms"]))["lines"]
        banded = job_cost(syn, some, {}, (some["ref_ms"], some["loop_ref_ms"]))
        fb = {x: fallback_budget(syn, x) for x in (lo_all / 2, hi_all, hi_all * 2)}
        fb_ok = (all(class_budget(syn, x) == (fb[x], []) and runner_notice(syn, x)
                     for x in fb)
                 and fb[lo_all / 2]["cpu_ratio"] == first_b
                 and fb[hi_all]["cpu_ratio"] == fb[hi_all * 2]["cpu_ratio"] == last_b
                 and first_b != last_b
                 and fb[hi_all]["loop_cpu_ratio"] == COST_BUDGETS[syn]["loop_cpu_ratio"]
                 and class_budget(syn, float("nan"))[0] is None
                 and any(ln.startswith("WARNING runner class unknown") for ln in lines)
                 and not any(ln.startswith("WARNING") for ln in banded["lines"])
                 and flat_notice is None)
        held, over, under = (lane(kdraws, "127046649273", None),
                             lane(kdraws, "127046649273", border + 1.0),
                             lane(kdraws, "127046649273", lo_all / 2))
        ref53_job = next(j for (j, f), _ in sorted(kdraws.items()) if f == syn
                         and runner_class(syn, draw_rulers(kdraws)[j][0]) == "ref53")
        loose = lane(kdraws, ref53_job, lo_all / 2)
    finally:
        COST_RUNNER_CLASSES.clear()
        COST_RUNNER_CLASSES.update(saved_t[0])
        COST_CLASS_BUDGETS[syn], COST_BUDGETS[syn] = saved_t[1], saved_t[2]
    res.append(("control:cycle_cost:draws",
                not off and all(any(j in o for o in n) for j, n in
                                zip(("127046649273", "125051003592"), nulls_d)),
                f"{len({j for j, _ in draws})} jobs, {sum(len(a) for a in draws.values())} "
                f"runs; {syn} jobs by class {per_class}; offenders {off[:4]}; "
                f"nulls named {[n[:1] for n in nulls_d]}"))
    # A level shift one class shows -- downward or upward -- is drawn by every
    # other class or explained by a matching-direction cut with evidence
    # (R10-RCA-REPLAY-CLASS-RERECORD). Nulls cover both directions, omitted
    # #3147/#3349 cuts, wrong-direction factors, NaN, Inf, and non-numeric factors.
    created = cost_draw_created()
    raw_draws = cost_draws(cuts=())
    examined, shifts = level_shift_offenders(raw_draws, created, syn)
    _, owner_shifts = level_shift_offenders(raw_draws, created, "install-away.json")
    low_jobs = cost_class_jobs(raw_draws, syn)[0][1]
    low = low_jobs[0]
    when = max(created.values()) + "+"
    plant_down = {**raw_draws, ("plant", syn): {"clean": {
        **low[2]["clean"], "cpu_ratio": min(a["clean"]["cpu_ratio"] for _, _, a in low_jobs) / 2}}}
    plant_up = {**raw_draws, ("plant", syn): {"clean": {
        **low[2]["clean"], "cpu_ratio": max(a["clean"]["cpu_ratio"] for _, _, a in low_jobs) * 3}}}
    planted = [o for o in level_shift_offenders(plant_down, {**created, "plant": when},
                                                syn, cuts=())[1] if f"shows at {when}" in o]
    planted_up = [o for o in level_shift_offenders(plant_up, {**created, "plant": when},
                                                   syn, cuts=())[1] if f"shows at {when}" in o]
    miss_3147 = level_shift_offenders(raw_draws, created, syn, cuts=cuts_no_3147)[1]
    miss_3349 = level_shift_offenders(raw_draws, created, syn, cuts=cuts_no_3349)[1]
    wrong_3147 = tuple({**c, "factor": 0.5} if c["commit"] == "3dd3697228" else c for c in COST_CUTS)
    wrong_3349 = tuple({**c, "factor": 1.5} if c["commit"] == "17bb738485" else c for c in COST_CUTS)
    flip_3147 = level_shift_offenders(raw_draws, created, syn, cuts=wrong_3147)[1]
    flip_3349 = level_shift_offenders(raw_draws, created, syn, cuts=wrong_3349)[1]
    bad_factors = (
        not _shift_explained(({**COST_CUTS[0], "factor": float("nan")},), syn, "cpu_ratio",
                             "2026-11-01T00:00:00Z", "2026-11-12T00:00:00Z", upward=False)
        and not _shift_explained(({**COST_CUTS[0], "factor": float("inf")},), syn, "cpu_ratio",
                                 "2026-11-01T00:00:00Z", "2026-11-12T00:00:00Z", upward=True)
        and not _shift_explained(({**COST_CUTS[0], "factor": "1.5"},), syn, "cpu_ratio",
                                 "2026-11-01T00:00:00Z", "2026-11-12T00:00:00Z", upward=True)
    )
    res.append(("control:cycle_cost:level_shift",
                not shifts and not owner_shifts
                and len(planted) == len(examined) - 1
                and len(planted_up) == len(examined) - 1
                and any("ref31" in o and "over its cap" in o for o in miss_3147)
                and any("ref28" in o and "over its cap" in o for o in miss_3147)
                and any("ref40" in o and "under its floor" in o for o in miss_3349)
                and any("ref47" in o and "under its floor" in o for o in miss_3349)
                and any("ref31" in o for o in flip_3147)
                and any("ref40" in o for o in flip_3349)
                and bad_factors,
                f"classes examined {examined}; offenders {shifts}; owner {owner_shifts}; "
                f"down {len(planted)}/{len(examined) - 1}; up {len(planted_up)}/{len(examined) - 1}; "
                f"miss_3147={len(miss_3147)} miss_3349={len(miss_3349)} "
                f"flip_3147={len(flip_3147)} flip_3349={len(flip_3349)} bad_factors={bad_factors}"))
    # Each band is half open: its low edge is in it and its high edge is not.
    res.append(("control:cycle_cost:band_edges",
                all(runner_class(syn, lo) == c and runner_class(syn, hi) != c
                    for c, (lo, hi) in COST_RUNNER_CLASSES.items()),
                str(COST_RUNNER_CLASSES)))
    res.append(("control:cycle_cost:runner_class_fallback", fb_ok,
                f"fallback {fb}; lines {lines}; flat_notice={flat_notice!r}"))
    res.append(("control:cycle_cost:lane_prints_notice",
                held[0] == 0 and "WARNING" not in held[1] and over[0] > 0
                and under[0] == 0 and "WARNING runner class unknown" in under[1]
                and f"borrowed from class {by_lo[0]}" in under[1]
                and loose[0] > 0 and "cannot see" in loose[1]
                and 1.0 < COST_DRIFT_NULL < COST_DETECTION
                and not null[0] and not null[1]
                and any("cpu_ratio" in o and "over its budget" in o for o in null[2]),
                f"failures held {held[0]}, over the ref53 border {over[0]}, unbanded "
                f"{under[0]}; unbanded notice printed "
                f"{'WARNING runner class unknown' in under[1]}; ref53 job {ref53_job} "
                f"unbanded {loose[0]} failures, refused by name "
                f"{'cannot see' in loose[1]}; null as drawn/x{COST_DRIFT_NULL:.4f}/x2 "
                f"{null}"))
    # Bounded per-class supersession, on a CONSTRUCTED table (the committed
    # rows are all before the anchor, so a check on them would be vacuous).
    # The cut's anchor is later than every ``COST_CUTS`` entry. Reading the
    # module's cuts instead of the argument finds another anchor. Its factor
    # is 2.0, so projecting a pre row is exact and a span edge is hit to the bit.
    # The pre rows alone cut five bound classes, each with its own post set.
    # Pooling the post jobs across classes changes a verdict.
    #   A {a1, a2} span 1.0-1.6, post {1.3, 1.9}: midpoint 1.57, inside -> gone.
    #     p1, created at the anchor itself, is post: without it 1.9, outside.
    #   B {b1, b2} span 1.0-1.1, post {1.8, 1.8}: 1.8, outside -> kept.
    #   C {c1, c2} span 1.0-1.35, post {1.0, 1.8}: the geometric midpoint 1.342
    #     is inside -> gone. The arithmetic 1.4 and the pooled post's 1.378 are
    #     outside. q1 sits on C's lower border (35.5): a post job at a band's
    #     lower edge belongs to it.
    #   E {e1, e2} span 1.0-1.5, post {1.5}: the midpoint is the span's top
    #     edge -> gone (the edge is inside).
    #   D {d1, d2} span 1.0-1.95, post {1.0}, the bottom edge -> gone. Every job
    #     of D is superseded, so D keeps all of them and d2 = 1.95 sets the
    #     flat budget's top.
    # a1 is a loop outlier, so budgets centred on it would key
    # ``loop_cpu_ratio`` by class.
    anchor = "2030-01-01T00:00:00Z"
    cut = {"commit": "ctl", "fixture": syn, "metric": "cpu_ratio", "from": anchor,
           "factor": 2.0, "evidence": "constructed"}
    pre_t, post_t = "2029-12-01T00:00:00Z", "2030-01-02T00:00:00Z"
    rows = [("a1", pre_t, 20.0, 1.00, 0.5), ("a2", pre_t, 21.0, 1.60, 0.1),
            ("b1", pre_t, 30.0, 1.00, 0.1), ("b2", pre_t, 31.0, 1.10, 0.1),
            ("c1", pre_t, 40.0, 1.00, 0.1), ("c2", pre_t, 41.0, 1.35, 0.1),
            ("e1", pre_t, 50.0, 1.00, 0.1), ("e2", pre_t, 51.0, 1.50, 0.1),
            ("d1", pre_t, 60.0, 1.00, 0.1), ("d2", pre_t, 60.5, 1.95, 0.1),
            ("p1", anchor, 22.5, 1.30, 0.1), ("p2", post_t, 24.0, 1.90, 0.1),
            ("p3", post_t, 26.0, 1.80, 0.1), ("p4", post_t, 28.0, 1.80, 0.1),
            ("q1", post_t, 35.5, 1.00, 0.1), ("q2", post_t, 43.0, 1.80, 0.1),
            ("r2", post_t, 53.0, 1.50, 0.1), ("r1", post_t, 63.0, 1.00, 0.1)]
    with tempfile.TemporaryDirectory() as td:
        tsv = Path(td) / "draws.tsv"
        tsv.write_text("\n".join(["\t".join(("job run event created jobname fixture arm ref_ms "
                                              "loop_ref_ms cpu_ratio peak_kib loop_cpu_ratio").split())]
                                 + ["\t".join(map(str, (j, 1, "push", c, "replay", syn, "clean", r,
                                                        100.0, (v / cut["factor"] if c < anchor else v),
                                                        2000.0, lv)))
                                    for j, c, r, v, lv in rows]) + "\n")
        sdraws, screated = cost_draws(tsv, cuts=(cut,)), cost_draw_created(tsv)
    sup = superseded_jobs(sdraws, syn, screated, (cut,))
    sbands, skeyed, sflat = derive_cost_classes(sdraws, syn, created=screated, cuts=(cut,))
    sval = {j: sdraws[(j, syn)]["clean"]["cpu_ratio"] for j, *_ in rows}
    # d1, d2 are superseded too, yet their class holds nothing else: it keeps both.
    dropped = {"a1", "a2", "c1", "c2", "e1", "e2"}
    kept = tuple(j for j, *_ in rows if j not in dropped)
    saved = (dict(COST_RUNNER_CLASSES), COST_CLASS_BUDGETS.get(syn), COST_BUDGETS.get(syn))
    COST_RUNNER_CLASSES.clear()
    COST_RUNNER_CLASSES.update(sbands)
    COST_CLASS_BUDGETS[syn] = skeyed
    COST_BUDGETS[syn] = {**saved[2], **sflat}
    try:
        graded = draw_offenders(sdraws, screated, (cut,))
        outlier = {k: {**a, "clean": {**a["clean"], "loop_cpu_ratio": 0.5}} if k == ("b2", syn)
                   else a for k, a in sdraws.items()}
        named = draw_offenders(outlier, screated, (cut,))
        ungated = draw_offenders(sdraws, screated, ())
    finally:
        COST_RUNNER_CLASSES.clear()
        COST_RUNNER_CLASSES.update(saved[0])
        COST_CLASS_BUDGETS[syn], COST_BUDGETS[syn] = saved[1], saved[2]
    _, _, with_a1 = derive_cost_classes(sdraws, syn, created=screated, cuts=())
    res.append(("control:cycle_cost:supersession",
                sup == dropped | {"d1", "d2"}
                and {25.0, 27.0, 29.0} <= {hi for _, hi in sbands.values()}
                and any(lo <= 20.0 < hi for lo, hi in sbands.values())
                and sflat["cpu_ratio"] == cost_centre([sval[j] for j in kept])
                and "loop_cpu_ratio" in sflat and "loop_cpu_ratio" not in with_a1
                and not any(skeyed.values())
                and not graded and not any(j in o for o in named for j in ("a1", "a2"))
                and any("job b2 " in o for o in named)
                and any("job a1 " in o for o in ungated)
                and superseded_jobs(sdraws, syn, screated, ()) == set(),
                f"superseded {sorted(sup)}; bands {sbands}; flat {sflat}, flat without the "
                f"cut {with_a1}; graded {graded}; kept outlier named {named[:1]}; "
                f"no anchor names a1 {ungated[:1]}"))
    # Confirmation: single CPU/loop ceiling spike recovers; persistent 2x regression fails.
    # Non-spike failures, clean passes, short doublings, zero counts, and skipped arms never confirm.
    def confirm_run(first_clean: dict, second_clean: dict | None, *,
                    extra_results: dict | None = None, drop_arm: str | None = None,
                    arm_injected: dict[str, float] | None = None,
                    arm_over: dict[str, dict] | None = None,
                    cycles: int = 1, entities: int = 1) -> tuple[int, int]:
        import contextlib
        import io
        from harness import Results
        runs = draws[("127046649273", syn)]
        arms = {k: {"cost": {**c, "injected_ratio": (arm_injected or {}).get(k, 1.0),
                             **((arm_over or {}).get(k) or {})}}
                for k, c in runs.items() if k != "clean" and k != drop_arm}
        results = {"cycle_cost": [], **(extra_results or {})}
        first = {"cost": dict(first_clean), "cycles": cycles, "entities": entities,
                 "results": results, "counts": {k: len(v) for k, v in results.items()}}
        ran = [(Path(syn), first, arms)]
        calls = 0

        def remeasure(_path: Path) -> dict | None:
            nonlocal calls
            calls += 1
            if second_clean is None:
                return None
            return {"cost": dict(second_clean), "cycles": 1, "entities": 1, "seconds": 1.0,
                    "results": {"cycle_cost": []}, "counts": {"cycle_cost": 0}}

        with contextlib.redirect_stdout(io.StringIO()):
            rep = Results("control")
            grade_ran(rep, ran, remeasure=remeasure)
        return rep.failures, calls

    base_clean = draws[("127046649273", syn)]["clean"]
    spike_cpu = {**base_clean, "cpu_ratio": base_clean["cpu_ratio"] * 2.0}
    spike_loop = {**base_clean, "loop_cpu_ratio": base_clean["loop_cpu_ratio"] * 2.0}
    spike_mem = {**base_clean, "peak_kib": base_clean["peak_kib"] * 2.0}
    too_loose = {**base_clean, "cpu_ratio": base_clean["cpu_ratio"] * 0.1}
    c_clean = confirm_run(base_clean, base_clean)
    c_cpu_ok = confirm_run(spike_cpu, base_clean)
    c_loop_ok = confirm_run(spike_loop, base_clean)
    c_cpu_2x = confirm_run(spike_cpu, spike_cpu)
    c_loop_2x = confirm_run(spike_loop, spike_loop)
    c_none = confirm_run(spike_cpu, None)
    c_mem = confirm_run(spike_mem, base_clean)
    c_cpu_mem = confirm_run({**spike_cpu, "peak_kib": spike_mem["peak_kib"]}, base_clean)
    c_floor = confirm_run(too_loose, base_clean)
    c_func = confirm_run(spike_cpu, base_clean, extra_results={"comfort": ["excursion"]})
    c_arm = all(r[0] > 0 and r[1] == 0 for r in (
        confirm_run(spike_cpu, base_clean, drop_arm="cpu"),
        confirm_run(spike_cpu, base_clean, drop_arm="memory"),
        confirm_run(spike_cpu, base_clean, drop_arm="loop")))
    c_arm_miss = confirm_run(spike_cpu, base_clean, arm_over={"cpu": {"cpu_ratio": base_clean["cpu_ratio"]}})
    c_short_cpu = confirm_run(spike_cpu, base_clean, arm_injected={"cpu": 0.5})
    c_short_loop = confirm_run(spike_cpu, base_clean, arm_injected={"loop": 0.5})
    c_zero_cyc = confirm_run(spike_cpu, base_clean, cycles=0)
    c_zero_ent = confirm_run(spike_cpu, base_clean, entities=0)
    skip_name = next(iter(COST_ARMS_SKIPPED))
    skip_hots = {k: {"cost": {"injected_ratio": 1.0}} for k in ("cpu", "memory", "loop")}
    skip_graded = {
        "clean": ["cpu_ratio 99 over its budget 1"],
        "arms": {"cpu": ["cpu_ratio 2 over its budget 1"],
                 "memory": ["peak_kib 2 over its budget 1"],
                 "loop": ["loop_cpu_ratio 2 over its budget 1"]},
    }
    skip_base_ok = should_confirm_cpu_spike(
        syn, {"cycles": 1, "entities": 1, "results": {}}, skip_hots, skip_graded)
    skip_blocked = not should_confirm_cpu_spike(
        skip_name, {"cycles": 1, "entities": 1, "results": {}}, skip_hots, skip_graded)
    res.append(("control:cycle_cost:cpu_spike_confirmation",
                c_clean == (0, 0)
                and c_cpu_ok == (0, 1) and c_loop_ok == (0, 1)
                and c_cpu_2x[0] > 0 and c_cpu_2x[1] == 1
                and c_loop_2x[0] > 0 and c_loop_2x[1] == 1
                and c_none[0] > 0 and c_none[1] == 1
                and c_mem[0] > 0 and c_mem[1] == 0
                and c_cpu_mem[0] > 0 and c_cpu_mem[1] == 0
                and c_floor[0] > 0 and c_floor[1] == 0
                and c_func[0] > 0 and c_func[1] == 0
                and c_arm
                and c_arm_miss[0] > 0 and c_arm_miss[1] == 0
                and c_short_cpu[0] > 0 and c_short_cpu[1] == 0
                and c_short_loop[0] > 0 and c_short_loop[1] == 0
                and c_zero_cyc[0] > 0 and c_zero_cyc[1] == 0
                and c_zero_ent[0] > 0 and c_zero_ent[1] == 0
                and skip_base_ok and skip_blocked,
                f"clean={c_clean}, cpu_ok={c_cpu_ok}, loop_ok={c_loop_ok}, "
                f"cpu_2x={c_cpu_2x}, loop_2x={c_loop_2x}, none={c_none}, "
                f"mem={c_mem}, cpu_mem={c_cpu_mem}, floor={c_floor}, func={c_func}, "
                f"arm={c_arm}, arm_miss={c_arm_miss}, short_cpu={c_short_cpu}, "
                f"short_loop={c_short_loop}, zero_cyc={c_zero_cyc}, zero_ent={c_zero_ent}, "
                f"skip_base_ok={skip_base_ok}, skip_blocked={skip_blocked}"))
    pair("cycle_cost:arms_skipped_never_everywhere",
         arms_skip_offenders({"a.json", "b.json"}, {"a.json", "b.json"}),
         arms_skip_offenders({"a.json"}, {"a.json", "b.json"}))
    pair("cycle_cost:arms_skipped_committed_only",
         arms_skip_offenders({"gone.json"}, {"a.json"}),
         arms_skip_offenders({"a.json"}, {"a.json", "b.json"}))
    # Nightly lane wall times (P-R11-REPLAY-TIMEOUT): 1798.0 s on 2026-11-25
    # is over the 30-minute job's headroom and inside 45's; 836.1 s on
    # 2026-11-16 is inside both. A cap the workflow does not carry is red.
    pair("headroom:over_the_cap", headroom_offenders(1798.0, 30),
         headroom_offenders(1798.0, 45) + headroom_offenders(836.1, 30))
    # The cap covers the lane at its cost budget on the slowest runner on
    # record; 57, which covers that draw's own wall time and not the rest of
    # the lane at budget, does not.
    pair("headroom:cap_covers_the_budget", headroom_offenders(budget_wall_s(), 57),
         headroom_offenders(budget_wall_s(),
                            replay_timeout_minutes(REPLAY_WORKFLOW.read_text())))
    pair("headroom:cap_unread", headroom_offenders(1.0, None), headroom_offenders(1.0, 30))
    job = "\n  replay:\n    needs: [x]\n\n    timeout-minutes: 45\n  next:\n"
    res.append(("control:headroom:reads_the_replay_job",
                replay_timeout_minutes(job) == 45
                and replay_timeout_minutes(job.replace("  replay:", "  other:")) is None
                and replay_timeout_minutes(job.replace("    timeout", "      timeout")) is None
                and replay_timeout_minutes(job.replace("    timeout-minutes: 45\n  next:\n",
                                                       "  next:\n    timeout-minutes: 45\n")) is None
                and replay_timeout_minutes(job.replace("\n\n", "\n\t\n  \t \n    \n")) == 45
                and replay_timeout_minutes("\n  replay:\n  other:\n" + job[1:]) == 45,
                f"read {replay_timeout_minutes(job)}"))
    # Blank four-space lines before a missing cap: one parse per line keeps
    # the search linear; two parses per line (an overlapping blank arm) take
    # seconds at this length and double with each line added.
    t0 = time.perf_counter()
    unread = replay_timeout_minutes("\n  replay:\n" + "    \n" * 23 + "x")
    took_s = time.perf_counter() - t0
    res.append(("control:headroom:cap_read_is_linear", unread is None and took_s < 0.25,
                f"read {unread} in {took_s:.3f} s"))
    pair("away:covered_names_are_committed",
         away_covered_offenders({"install-awya.json"},
                                {"install-away.json"}),
         away_covered_offenders({"install-away.json"},
                                {"install-away.json"}))
    pair("cycle_cost:short_doubling", short_doubling(0.93), short_doubling(1.0001))
    pair("cycle_cost:unmetered_doubling", short_doubling(float("nan")), short_doubling(1.0))
    held = {"t": "t", "commanded_return": "r", "active": True, "override": True,
            "recovery": False, "floor": 15.0, "target": 15.0}
    good_away = away_offenders([held, {**held, "recovery": True, "floor": 18.0},
                                {**held, "commanded_return": None, "active": False}])
    for broken, values in (("view", {"active": False}), ("override", {"override": False}),
                           ("floor", {"floor": 18.0})):
        pair(f"away:{broken}", away_offenders([{**held, **values}]), good_away)
    # The command replayed at all: an observation the recorded events hold
    # away but the replay did not carry is red (the reviewer's surviving
    # ``commanded = None``), and one after the command ended is not.
    events = [["2026-01-01T10:00:00+00:00", True, "r"], ["2026-01-01T11:00:00+00:00", False, None]]
    seen = [{**held, "t": "2026-01-01T10:15:00+00:00"},
            {**held, "t": "2026-01-01T11:15:00+00:00", "commanded_return": None, "active": False}]
    pair("away:replayed",
         away_offenders([{**o, "commanded_return": None} for o in seen], events),
         away_offenders(seen, events))
    covered = next(iter(AWAY_COVERED))
    pair("away:coverage_needs_a_command",
         away_coverage_offenders(covered, []), away_coverage_offenders(covered, events))
    pair("away:coverage_needs_a_commanded_cycle",
         away_offenders([{**o, "commanded_return": None} for o in seen], [], True),
         away_offenders(seen, events, True))
    pkg = "/x/custom_components/heatpump_optimizer/"
    pair("cycle_cost:coverage", uncovered_files({pkg + f for f in COST_FILES[1:]}),
         uncovered_files({pkg + f for f in COST_FILES}))
    return res + cold_restart_checks()


#: The tree's placeholder location (central Stockholm, ``tests/debug_collect.py``'s
#: pair) at the export's two decimals: the only location a committed fixture holds.
PLACEHOLDER_LOCATION = (59.33, 18.06)
#: A calendar date in a file name.
DATED_NAME = re.compile(r"\d{4}-\d{2}-\d{2}")


def fixture_identity_offenders(name: str, fixture: dict) -> list[str]:
    """What ties a committed fixture to one household: a date in its name (the
    name is quoted wherever the fixture is cited), or an entry location other
    than ``PLACEHOLDER_LOCATION``. The export keeps that location to two
    decimals whoever's install it is. A quick-setup building answer other than
    the questionnaire's own default (``config_flow._QUESTIONNAIRE_DEFAULTS``)
    also ties it. The export keeps the answers -- ``presets.house_grade``
    grades against them -- so a real day has both replaced before it is
    committed."""
    from heatpump_optimizer.config_flow import _QUESTIONNAIRE_DEFAULTS

    out = [f"{name}: a date in the name"] if DATED_NAME.search(name) else []
    entry = fixture.get("entry") or {}
    for section in ("data", "options"):
        values = entry.get(section) or {}
        loc = values.get("solar_location")
        if loc is not None and (not isinstance(loc, dict) or (
                loc.get("latitude"), loc.get("longitude")) != PLACEHOLDER_LOCATION):
            out.append(f"{name}: entry.{section}.solar_location is not the placeholder")
        out += [f"{name}: entry.{section}.{key} is not the questionnaire default"
                for key, default in _QUESTIONNAIRE_DEFAULTS.items()
                if key in values and values[key] != default]
    return out


def sanitiser_checks(paths: list[Path]) -> list[tuple[str, bool, str]]:
    """The export's rules, and nightly_ha's A10 coordinate rule, on each fixture."""
    import export
    import nightly_ha

    res = []
    for path in paths:
        found = export.check_file(path)
        res.append((f"sanitised:{path.name}", not found, "; ".join(found[:3])))
        checks = nightly_ha.Checks()
        nightly_ha.check_a10_no_precise_location(checks, json.loads(path.read_text()))
        res.append((f"a10_location:{path.name}", not checks.failures(),
                    str(checks.results)))
        events = (json.loads(path.read_text()).get("controls") or {}).get("away") or []
        res.append((f"away_coverage:{path.name}",
                    not away_coverage_offenders(path.name, events),
                    f"{len(events)} away event(s)"))
        wrong = fixture_identity_offenders(path.name, json.loads(path.read_text()))
        res.append((f"fixture_identity:{path.name}", not wrong, "; ".join(wrong)))
    # The null control: a dated name, a location off the placeholder and a
    # building answer off the questionnaire default are each named.
    off = fixture_identity_offenders(
        "install-" + "2026-01-02" + "-away.json",
        {"entry": {"options": {"solar_location": {"latitude": 59.0, "longitude": 18.06},
                               "building_era": "pre_1960"}}})
    res.append(("control:fixture_identity_names_each", len(off) == 3, "; ".join(off)))
    # The null control: an unsanitised payload is refused by the same rules.
    raw = {"format": export.FORMAT, "entry": {"data": {"tibber_token": "abc123xyz",
           "solar_location": {"latitude": 59.334591}}, "options": {}},
           "states": {"camera.x": [["t", "idle", {"entity_picture": "/p?token=q"}, None]]}}
    found = export.violations(raw)
    joined = "; ".join(found)
    res.append(("control:sanitiser_refuses",
                all(k in joined for k in ("tibber_token", "latitude", "entity_picture")),
                joined))
    dropped: list[str] = []
    conf = export.entry_keys(*export.default_const_paths())
    res.append(("control:sanitise_clears",
                not export.violations(export.sanitise(raw, conf, dropped), conf),
                f"dropped {len(dropped)} value(s)"))
    return res + leak_probes() + tibber_price_checks() + declared_checks() + away_toggle_checks() + recorder_checks() + mask_checks() + leak_copy_checks() + cut_day_checks() + pv_forecast_checks()


def pv_forecast_checks() -> list[tuple[str, bool, str]]:
    """Replay canonicalisation round-trip (g2), by-path load, and r3c tuple *_entities redaction."""
    from datetime import datetime, timedelta, timezone
    import importlib.util
    import numpy as np
    import export
    from heatpump_optimizer import diagnostics, pv_forecast

    t0 = datetime(2026, 6, 15, 0, 0, tzinfo=timezone.utc)
    starts = [t0 + timedelta(minutes=15 * i) for i in range(4)]
    raw_cases = {
        "detailedForecast": {
            "detailedForecast": [
                {"period_start": t0.isoformat(), "pv_estimate": 1.2},
                {"period_start": (t0 + timedelta(minutes=30)).isoformat(), "pv_estimate": 2.4},
            ]
        },
        "detailedHourly": {
            "detailedHourly": [
                {"period_start": t0.isoformat(), "pv_estimate": 1.5},
                {"period_start": (t0 + timedelta(minutes=60)).isoformat(), "pv_estimate": 2.0},
            ]
        },
        "watts": {
            "watts": {
                t0.isoformat(): 0.0,
                (t0 + timedelta(minutes=30)).isoformat(): 600.0,
                (t0 + timedelta(minutes=60)).isoformat(): 1200.0,
            }
        },
        "canonical_wh": {
            "unit_of_measurement": "Wh",
            "forecast": [
                {"start": t0.isoformat(), "end": (t0 + timedelta(minutes=30)).isoformat(), "value": 500.0},
                {"start": (t0 + timedelta(minutes=30)).isoformat(), "end": (t0 + timedelta(minutes=60)).isoformat(), "value": 1000.0},
            ],
        },
    }
    conf = export.entry_keys(*export.default_const_paths())
    res: list[tuple[str, bool, str]] = []
    for name, raw_attrs in raw_cases.items():
        dropped: list[str] = []
        raw_doc = {
            "format": export.FORMAT,
            "entry": {"data": {"pv_forecast_entities": ["sensor.pv_fc"]}, "options": {}},
            "states": {"sensor.pv_fc": [[t0.isoformat(), "0", raw_attrs, None]]},
        }
        san = export.sanitise(raw_doc, conf, dropped)
        san_attrs = san["states"]["sensor.pv_fc"][0][2]
        v_bad = export.violations(san, conf)
        r_raw, u_raw, k_raw, _ = export._doc.parse_pv_forecast_attributes(raw_attrs)
        r_san, u_san, k_san, _ = export._doc.parse_pv_forecast_attributes(san_attrs)
        s_raw, c_raw, _ = pv_forecast.map_to_grid(r_raw, u_raw, k_raw, starts, 15)
        s_san, c_san, _ = pv_forecast.map_to_grid(r_san, u_san, k_san, starts, 15)
        eq = (not v_bad and list(c_raw) == list(c_san) and np.allclose(s_raw, s_san, atol=1e-9))
        res.append((f"pv_forecast:roundtrip_{name}", bool(eq), f"violations={v_bad} c={list(c_san)}"))

    # By-path load of replay_doc.py runs with no sibling imports in its module namespace.
    doc_path = Path(export._doc.__file__)
    spec = importlib.util.spec_from_file_location("_standalone_replay_doc", doc_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    rows, unit, kind, err = mod.parse_pv_forecast_attributes(raw_cases["detailedForecast"])
    res.append((
        "pv_forecast:bypath_replay_doc",
        err is None and len(rows) == 2 and unit == "kW" and kind == "period",
        f"rows={len(rows or ())} unit={unit} kind={kind} err={err}",
    ))

    # r3c: diagnostics._without_private_ids and replay_doc._entry_shape handle tuple *_entities.
    redacted = diagnostics._without_private_ids({
        "room_temperature_entities": ("person.alice", "sensor.room_1"),
        "pv_forecast_entities": ("calendar.work", "sensor.pv_fc"),
    })
    res.append((
        "pv_forecast:r3c_tuple_entities_redacted",
        list(redacted["room_temperature_entities"]) == [diagnostics.REDACTED, "sensor.room_1"]
        and list(redacted["pv_forecast_entities"]) == [diagnostics.REDACTED, "sensor.pv_fc"]
        and export._doc._entry_shape("pv_forecast_entities", ("sensor.a", "bad id")) == ["sensor.a"],
        repr(redacted),
    ))
    return res


#: The review of #1508's leak probe (the first eleven): shapes of private data a recorder
#: row or a config entry can carry, each of which passed the first exporter.
#: Every one must be dropped by the export AND refused by ``--check`` when it
#: is put back into a committed fixture by hand.
LEAK_PROBES = {
    "capital_Latitude": {"Latitude": 59.334591, "Longitude": 18.063240},
    "lat_lon_short": {"lat": 59.334591, "lon": 18.063240},
    "coord_list": {"location": [59.334591, 18.063240]},
    "coord_string": {"gps": "59.334591,18.063240"},
    "basic_auth_url": {"stream_source": "rtsp://admin:hunter2pass@192.168.1.5/live"},
    "apikey_query": {"url": "https://api.example.com/v1?apikey=ABCDEF0123456789"},
    "pin_code": {"pin": "482913", "access_code": "771234"},
    "psk": {"wifi_psk": "correct-horse-battery",
            "private_key": "-----BEGIN PRIVATE KEY-----MIIE"},
    "email": {"account_email": "owner@example.com"},
    "serial_mac": {"serial_number": "SN-0098-7766", "mac": "aa:bb:cc:dd:ee:ff"},
    "entry_address": {"tibber_home": "Storgatan 12, 111 22 Stockholm"},
    # Two more, each in a place the key allowlist lets through, so only the
    # value rule (``export.text_ok``) stands between them and the file.
    "entry_url_in_allowed_key": {"ecl110_state_topic": "mqtt://ecl:s3cretpw@10.0.0.7/ecl"},
    "state_address": {"state": "Storgatan 12, 111 22 Stockholm"},
    # The review's second probe (leakprobe2, round 2 of #1508): the right key
    # holding the wrong shape, a host without a scheme, a MAC without colons.
    "n1_options_dict": {"options": {"home_owner": "Anna Exempel", "street": "Storgatan"}},
    "n2_currency_name": {"currency": "Anna Exempel"},
    "n3_options_address": {"options": ["Storgatan 12", "Sodermalm 11"]},
    "n4_token_in_series": {"today": ["abcDEFghiJKLmnoPQRstu9vWX7yz"]},
    "state_n10_host_path": {"state": "nas.exempel.se/cam/front"},
    "n11_host_path_unit": {"unit_of_measurement": "home.local/api/x"},
    "entry_n13_text_in_entity_key": {"weather_entity": "Storgatan 12 Stockholm"},
    "n14_mac_no_colons": {"options": ["aabbccddeeff"]},
    # A street address (R10-REPLAY-REAL-DAY): a street and its house number as
    # a text state, and free text in an entry key the allowlist keeps.
    "state_street_number": {"state": "Exempelgatan 12B"},
    "entry_free_text": {"ecl110_state_topic": "Anna Exempel"},
}
PROBE_ENTITY = "sensor.heat_pump_power"


def _probe_texts(values: object) -> list[str]:
    """Every leaf string of a probe, which must not appear in the export."""
    if isinstance(values, dict):
        return [t for v in values.values() for t in _probe_texts(v)]
    if isinstance(values, list):
        return [t for v in values for t in _probe_texts(v)]
    return [str(values)]


def leak_probes() -> list[tuple[str, bool, str]]:
    import export
    import synthesize

    res = []
    committed = json.loads((FIXTURES / "synthetic-dhw-only.json").read_text())
    conf = export.entry_keys(*export.default_const_paths())
    for name, values in LEAK_PROBES.items():
        in_entry = name.startswith("entry_")
        in_state = name.startswith("state_")
        series, data = synthesize._series, synthesize.ENTRY_DATA
        if in_entry:
            synthesize.ENTRY_DATA = {**data, **values}
        else:
            def patched(values=values, series=series, in_state=in_state):
                out = series()
                out[PROBE_ENTITY] = [
                    (t, values["state"], a) if in_state else (t, st, {**a, **values})
                    for t, st, a in out[PROBE_ENTITY]]
                return out
            synthesize._series = patched
        try:
            with tempfile.TemporaryDirectory() as tmp:
                db = synthesize.write_install(Path(tmp))
                payload = export.build_export(
                    Path(tmp), db, 1, (synthesize.DAY + timedelta(days=1)).date().isoformat(),
                    None, [], None)
            blob = json.dumps(payload)
            survived = [t for t in _probe_texts(values) if t in blob]
            outcome = f"written, survived={survived}"
        except SystemExit as err:
            survived, outcome = [], f"refused: {err}"
        finally:
            synthesize._series, synthesize.ENTRY_DATA = series, data
        res.append((f"leak_probe:{name}:export_drops", not survived, outcome))
        # Put back by hand into a committed fixture: --check must refuse it.
        planted = json.loads(json.dumps(committed))
        if in_entry:
            planted["entry"]["data"].update(values)
        elif in_state:
            planted["states"][PROBE_ENTITY][0][1] = values["state"]
        else:
            planted["states"][PROBE_ENTITY][0][2] = {
                **(planted["states"][PROBE_ENTITY][0][2] or {}), **values}
        found = export.violations(planted, conf)
        res.append((f"leak_probe:{name}:check_refuses", bool(found), "; ".join(found[:3])))
    return res


#: A Tibber install's registry rows, as Home Assistant core's Tibber
#: integration writes them (``export.py``'s TIBBER_* cite the source): the
#: price sensor's unique id is the bare home id; every other Tibber sensor's
#: is ``<home id>_<key>`` or ``<home id>_rt_<key>``.
_HOME_A = "96a14971-525a-4420-aae9-e5aedaa129ff"
_HOME_B = "4c1e6f3b-0d2a-4b7e-9a51-2f8c3d4e5a6b"
_TIBBER_PRICE_A = ("sensor.electricity_price_home_a", _HOME_A, "electricity_price")
_TIBBER_PRICE_B = ("sensor.electricity_price_home_b", _HOME_B, "electricity_price")
#: Entities that are not the price, each recorded with numeric states, one
#: per rule of ``export.tibber_price_candidates``: the month's cost (once with
#: no translation key, as an older registry stores it) and a real-time power
#: reading; Tibber's notify entity, keyed on the bare config-entry id; a
#: template sensor keyed on a bare UUID; and a Tibber sensor keyed on a bare
#: id under another translation key, which core does not publish today.
_TIBBER_DECOYS = (
    ("sensor.home_a_monthly_cost", f"{_HOME_A}_month_cost", "month_cost"),
    ("sensor.home_a_monthly_cost_2", f"{_HOME_A}_month_cost", None),
    ("sensor.home_a_power", f"{_HOME_A}_rt_power", "power"),
    ("notify.tibber", "01JTIBBERENTRY00000000000", None),
    ("sensor.template_price", "0b6a7d2e-3f41-4c5a-9e8d-7c6b5a4f3e2d", None, None, "template"),
    ("sensor.home_a_price_level", "e2b1c0d9-8f7e-4a6b-9c5d-4e3f2a1b0c9d", "price_level"),
)


def _tibber_export(rows: list[tuple], entry: dict, price_entity: str | None = None,
                   unrecorded: tuple[str, ...] = (),
                   unavailable: tuple[str, ...] = ()) -> str:
    """``price_series_entity`` of a Tibber install exported with ``rows`` in
    its registry, with its row count, or ``refused: <message>``. A row is
    (entity id, unique id, translation key[, disabled_by[, platform]]), the
    platform "tibber" unless given; each is recorded with an hourly numeric
    price, unless ``unrecorded`` names it (no rows) or ``unavailable`` does
    (rows, every one ``unavailable``)."""
    import export
    import synthesize

    series, data = synthesize._series, synthesize.ENTRY_DATA
    synthesize.ENTRY_DATA = {**{k: v for k, v in data.items() if k != "price_entity"},
                             "price_source": "tibber", **entry}

    def patched(series=series):
        out = series()
        # Each sensor's prices sit a whole krona apart, so the masked document's
        # ``sensor.price`` rows name the sensor they were read from.
        for i, row in enumerate(rows):
            if row[0] not in unrecorded:
                out[row[0]] = [(synthesize.DAY + timedelta(hours=h),
                                "unavailable" if row[0] in unavailable
                                else f"{i + 1 + h / 100:.3f}",
                                {"unit_of_measurement": "SEK/kWh",
                                 "state_class": "measurement"}) for h in range(-1, 24)]
        return out

    synthesize._series = patched
    try:
        with tempfile.TemporaryDirectory() as tmp:
            db = synthesize.write_install(Path(tmp))
            reg_path = Path(tmp) / ".storage" / "core.entity_registry"
            reg = json.loads(reg_path.read_text())
            reg["data"]["entities"] += [
                {"entity_id": r[0], "platform": r[4] if len(r) > 4 else "tibber",
                 "unique_id": r[1],
                 "translation_key": r[2], "config_entry_id": "01JTIBBER",
                 "disabled_by": r[3] if len(r) > 3 else None} for r in rows]
            reg_path.write_text(json.dumps(reg))
            with contextlib.redirect_stderr(io.StringIO()):
                payload = export.build_export(
                    Path(tmp), db, 1, (synthesize.DAY + timedelta(days=1)).date().isoformat(),
                    None, [], price_entity)
        chosen = payload["price_series_entity"]
        series_rows = payload["states"].get(chosen) or [] if chosen else []
        prices = [float(r[1]) for r in series_rows if _num(r[1]) is not None]
        source = rows[int(prices[-1]) - 1][0] if prices else chosen
        return f"{source} rows={len(series_rows)}"
    except SystemExit as err:
        return f"refused: {err}"
    finally:
        synthesize._series, synthesize.ENTRY_DATA = series, data


def declared_checks() -> list[tuple[str, bool, str]]:
    """An exported set-point has the range and step the registry keeps of it, as the recorder
    stores neither; without the registry's copy the export names them. A grid tariff is stated
    by its kind and year alone."""
    from unittest.mock import patch

    import export
    import synthesize

    eid, caps = "number.tank_target", {"min": 35, "max": 60, "step": 0.5, "mode": "box"}
    rows = [(synthesize.DAY + timedelta(hours=h), "47.5", {"unit_of_measurement": "°C"}) for h in range(-1, 24)]
    found = {}
    for held in (caps, None):
        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(synthesize, "ENTRY_DATA", {**synthesize.ENTRY_DATA, "dhw_setpoint_entity": eid,
                                                        "dso_product": "exempelnat_villa_effekt_2026"}), \
                patch.object(synthesize, "_series", lambda series=synthesize._series: {**series(), eid: rows}), \
                contextlib.redirect_stderr(io.StringIO()) as said:
            db = synthesize.write_install(Path(tmp))
            path = Path(tmp) / ".storage" / "core.entity_registry"
            registry = json.loads(path.read_text())
            registry["data"]["entities"].append({"entity_id": eid, "platform": "pump", "capabilities": held})
            path.write_text(json.dumps(registry))
            doc = export.build_export(Path(tmp), db, 1, (synthesize.DAY + timedelta(days=1)).date().isoformat(),
                                      None, [], None)
        found[held is caps] = (doc["states"]["number.dhw_setpoint"][0][2],
                               [line for line in said.getvalue().splitlines() if line.startswith("number.")])
    return [("export:a_set_point_keeps_its_range_and_step", found == {
        True: ({"unit_of_measurement": "°C", "min": 35, "max": 60, "step": 0.5}, []),
        False: ({"unit_of_measurement": "°C"}, ["number.dhw_setpoint: the file does not carry its max, min, step"])},
        str(found)),
        ("export:a_grid_tariff_is_stated_by_kind_and_year",
         doc["entry"]["data"].get("dso_product") == "effekt_2026" and "exempelnat" not in json.dumps(doc),
         str(doc["entry"]["data"].get("dso_product")))]


def tibber_price_checks() -> list[tuple[str, bool, str]]:
    """With the Tibber source and no ``--price-entity``, the export picks the
    one Tibber price sensor the registry and the recorder agree on, and
    refuses -- naming the candidates -- when there is none or more than one."""
    a, b = _TIBBER_PRICE_A[0], _TIBBER_PRICE_B[0]
    decoys = list(_TIBBER_DECOYS)
    both = [_TIBBER_PRICE_A, _TIBBER_PRICE_B]

    def picked(eid: str):
        return lambda out: out.startswith(f"{eid} rows=") and not out.endswith("rows=0")

    cases = {
        # One home: its price sensor, not the cost or power sensor beside it.
        "one_home_picked": (_tibber_export([_TIBBER_PRICE_A] + decoys, {}), picked(a)),
        "none_refused": (_tibber_export(decoys, {}),
                         lambda o: o.startswith("refused") and "--price-entity" in o),
        "two_homes_refused": (_tibber_export(both + decoys, {}),
                              lambda o: o.startswith("refused") and a in o and b in o
                              and "--price-entity" in o),
        "flag_overrides_two": (_tibber_export(both, {}, price_entity=b), picked(b)),
        "flag_overrides_one": (_tibber_export([_TIBBER_PRICE_A, (*_TIBBER_PRICE_B[:2], "x")],
                                              {}, price_entity=_TIBBER_PRICE_B[0]), picked(b)),
        "entry_names_one": (_tibber_export(both, {"price_entity": b}), picked(b)),
        "disabled_skipped": (_tibber_export([_TIBBER_PRICE_A, (*_TIBBER_PRICE_B, "user")], {}),
                             picked(a)),
        "unrecorded_skipped": (_tibber_export(both, {}, unrecorded=(a,)), picked(b)),
        # A second home whose subscription ended: its row stays enabled and
        # the recorder holds only ``unavailable`` for it -- rows, no number.
        "unavailable_skipped": (_tibber_export(both, {}, unavailable=(b,)), picked(a)),
        # The entity source is untouched: no series entity is invented.
        "entity_source_untouched": (
            _tibber_export([_TIBBER_PRICE_A], {"price_source": "entity",
                                               "price_entity": "sensor.nordpool_kwh_se3_sek"}),
            lambda o: o.startswith("None rows=")),
    }
    res = [(f"tibber_price:{name}", ok(out), out) for name, (out, ok) in cases.items()]
    # The refusal itself names no candidate, two homes undecided or one home
    # unrecorded: the debug bundle carries its text (``debug.manifest.replay``),
    # and a Tibber price sensor's id is derived from the home's address. Only
    # the export's exit lists them (``two_homes_refused`` above, the control).
    import export

    reg = [{"entity_id": r[0], "platform": "tibber", "unique_id": r[1],
            "translation_key": r[2]} for r in both]
    said = []
    for rows, recorded in ((reg, lambda eid: True), (reg[:1], lambda eid: False)):
        try:
            said.append(f"chose {export._doc.choose_price_entity({}, rows, recorded)}")
        except export._doc.Refused as err:
            said.append(str(err))
    res.append(("tibber_price:refusal_names_no_candidate",
                all(t.startswith("the Tibber price source") and a not in t and b not in t
                    for t in said), " | ".join(said)))
    return res


def away_toggle_checks() -> list[tuple[str, bool, str]]:
    """A binary_sensor chosen as the away toggle leaves the export only by its role
    (``mask_ids``): its id, which can follow one person, appears nowhere in the
    document, while its readings are carried under ``binary_sensor.away_presence``."""
    import export
    import synthesize

    toggle = "binary_sensor.annas_phone_home"
    series, data = synthesize._series, synthesize.ENTRY_DATA
    synthesize.ENTRY_DATA = {**data, "away_presence_entity": toggle}

    def patched(series=series):
        out = series()
        out[toggle] = [(synthesize.DAY + timedelta(hours=h), "on" if h % 2 else "off", {})
                       for h in range(-1, 24)]
        return out

    synthesize._series = patched
    try:
        with tempfile.TemporaryDirectory() as tmp:
            db = synthesize.write_install(Path(tmp))
            with contextlib.redirect_stderr(io.StringIO()):
                payload = export.build_export(
                    Path(tmp), db, 1, (synthesize.DAY + timedelta(days=1)).date().isoformat(),
                    None, [], None)
        text = json.dumps(payload)
        return [("away_toggle:export_carries_role_not_id",
                 "annas_phone" not in text and "binary_sensor.away_presence" in text,
                 f"id present={'annas_phone' in text}")]
    finally:
        synthesize._series, synthesize.ENTRY_DATA = series, data


# --- the recorder a ``recorder: db_url`` names, and the masked document --------
#
# R10-REPLAY-REAL-DAY: the owner's recorder is MariaDB, named by
# configuration.yaml's ``recorder: db_url``, beside a stale SQLite file; the
# export read the SQLite file and wrote a near-empty day its own check passed.
# These drive ``export.build_export`` over the synthetic install with the
# MySQL driver replaced by a DB-API double over the same rows: no server.

#: Invented credentials; the checks below require that neither leaves the export.
_CANARY_USER, _CANARY_KEY = "hpo_reader", "Invented-Pa55word-91"
_DB_URL = f"mysql://{_CANARY_USER}:{_CANARY_KEY}@core-mariadb/homeassistant?charset=utf8mb4"
_CONFIGURATION_YAML = (
    "homeassistant:\n  name: Exempel\n\n"
    "recorder:\n  purge_keep_days: 10\n  db_url: !secret recorder_db_url  # MariaDB add-on\n"
    "\nhistory:\n"
)


class _FakeMySQL:
    """A DB-API module standing in for ``MySQLdb``: each connection runs its
    ``%s`` statements on a SQLite copy of the recorder, opened read-only, and
    records them; anything but a SELECT or the read-only session is an error."""

    def __init__(self, backing: Path, fail: str | None = None) -> None:
        self.backing, self.fail = backing, fail
        self.statements: list[str] = []
        self.kwargs: dict = {}

    def connect(self, **kwargs):
        self.kwargs = kwargs
        if self.fail:
            raise RuntimeError(self.fail)
        return _FakeConnection(self, _sqlite_ro(self.backing))


def _sqlite_ro(path: Path):
    import sqlite3

    return sqlite3.connect(f"file:{path}?mode=ro", uri=True)


class _FakeConnection:
    def __init__(self, module: _FakeMySQL, conn) -> None:
        self.module, self.conn = module, conn

    def cursor(self):
        return _FakeCursor(self)

    def close(self) -> None:
        self.conn.close()


class _FakeCursor:
    READ_ONLY = ("SET SESSION TRANSACTION READ ONLY", "START TRANSACTION READ ONLY")

    def __init__(self, conn: _FakeConnection) -> None:
        self.conn, self.description, self._rows = conn, None, []

    def execute(self, sql: str, params=()) -> None:
        self.conn.module.statements.append(sql)
        if sql in self.READ_ONLY:
            return
        if not sql.lstrip().upper().startswith("SELECT") or "?" in sql:
            raise RuntimeError("the double runs SELECTs in the %s paramstyle only")
        cur = self.conn.conn.execute(sql.replace("%s", "?"), tuple(params))
        self.description, self._rows = cur.description, cur.fetchall()

    def fetchall(self):
        return list(self._rows)

    def close(self) -> None:
        pass


def _mariadb_install(tmp: Path, *, url_line: str | None = "!secret recorder_db_url",
                     empty_window: bool = False) -> Path:
    """The owner's layout, invented: a synthetic recorder moved to where the
    MariaDB double reads it, a stale SQLite file of two early-2025 rows left at
    ``home-assistant_v2.db``, and configuration.yaml naming the database."""
    import shutil
    import sqlite3
    import synthesize

    db = synthesize.write_install(tmp)
    backing = tmp / "mariadb-backing.db"
    shutil.copy(db, backing)
    stale = sqlite3.connect(db)
    stale.execute("DELETE FROM states WHERE state_id NOT IN "
                  "(SELECT MIN(state_id) FROM states GROUP BY metadata_id LIMIT 2)")
    stale.execute("UPDATE states SET last_updated_ts = 1736500000.0, last_reported_ts = NULL")
    stale.commit()
    stale.close()
    if empty_window:
        conn = sqlite3.connect(backing)
        start = synthesize.DAY.timestamp()
        conn.execute("DELETE FROM states WHERE last_updated_ts >= ?", (start,))
        conn.execute("UPDATE states SET last_reported_ts = NULL")
        conn.commit()
        conn.close()
    if url_line is not None:
        (tmp / "configuration.yaml").write_text(
            _CONFIGURATION_YAML.replace("!secret recorder_db_url", url_line))
        (tmp / "secrets.yaml").write_text(f'recorder_db_url: "{_DB_URL}"\nother: x\n')
    return backing


def _export_mariadb(fake: _FakeMySQL | None, tmp: Path, db: Path | None = None,
                    db_url: str | None = None) -> tuple[dict | None, str]:
    """``export.main`` over ``tmp`` with ``MySQLdb`` (and ``pymysql``) replaced
    by ``fake``, None for neither installed: the document and every line it
    printed, or None and the refusal."""
    import export
    import synthesize

    saved = {m: sys.modules.get(m) for m in ("MySQLdb", "pymysql")}
    sys.modules["MySQLdb"] = fake  # type: ignore[assignment]
    sys.modules["pymysql"] = None  # type: ignore[assignment]
    out = tmp / "out.json"
    argv = ["--config-dir", str(tmp), "--days", "1",
            "--end", (synthesize.DAY + timedelta(days=1)).date().isoformat(), "--out", str(out)]
    argv += ["--db", str(db)] if db else []
    argv += ["--db-url", db_url] if db_url else []
    printed = io.StringIO()
    try:
        with contextlib.redirect_stdout(printed), contextlib.redirect_stderr(printed):
            export.main(argv)
        return json.loads(out.read_text()), printed.getvalue()
    except SystemExit as err:
        return None, printed.getvalue() + f"refused: {err}"
    finally:
        for name, module in saved.items():
            if module is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = module


def _in_window(doc: dict) -> dict[str, int]:
    """Rows of each input stamped inside the window, updated or reported."""
    start = _ts(doc["window"]["start"])
    return {eid: sum(1 for r in doc["states"].get(eid, [])
                     if _ts(r[0]) >= start or (r[3] and _ts(r[3]) >= start))
            for eid in doc["inputs"]}


def _open_line_branches(tmp: Path, fake: "_FakeMySQL", marked: Path) -> list[tuple[str, bool, str]]:
    """``export.open_recorder`` on each of its three branches, the stderr line
    each prints: the kind by a constant, the path only on ``--db``, never a
    value from the URL (code-scanning alert 47). The default branch has no
    other pin: its line deleted, made constant or called MySQL stays green."""
    import export

    saved = {m: sys.modules.get(m) for m in ("MySQLdb", "pymysql")}
    sys.modules["MySQLdb"] = fake  # type: ignore[assignment]
    sys.modules["pymysql"] = None  # type: ignore[assignment]
    canaries = (_CANARY_KEY, _CANARY_USER, "core-mariadb", "hadb")
    got: dict[str, list[str]] = {}
    try:
        install = tmp / "default-install"
        install.mkdir()
        shutil.copy(tmp / "mariadb-backing.db", install / "home-assistant_v2.db")
        for name, cfg, db, url in (
                ("default", install, None, None),
                ("db_path", install, marked, None),
                ("mysql_url", install, None, _DB_URL),
                ("sqlite_url", install, None, "sqlite:///home-assistant_v2.db")):
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                export.open_recorder(cfg, db, url).close()
            got[name] = err.getvalue().splitlines()
    finally:
        for name, module in saved.items():
            if module is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = module
    want = {"default": ["reading the recorder: SQLite database"],
            "db_path": [f"reading the recorder: SQLite database {marked}"],
            "mysql_url": ["reading the recorder: MySQL/MariaDB database"],
            "sqlite_url": ["reading the recorder: SQLite database"]}
    res = [(f"recorder:open_recorder_line:{name}", got.get(name) == line, str(got.get(name)))
           for name, line in want.items()]
    leaked = [c for c in canaries if any(c in l for ls in got.values() for l in ls)]
    res.append(("recorder:open_recorder_lines_carry_no_url_value",
                not leaked and len(_CANARY_KEY) > 3, f"leaked {leaked}"))
    return res


def recorder_checks() -> list[tuple[str, bool, str]]:
    import export

    res = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        fake = _FakeMySQL(_mariadb_install(tmp))
        doc, printed = _export_mariadb(fake, tmp)
        counts = _in_window(doc) if doc else {}
        res.append(("recorder:db_url_whole_day_read",
                    bool(counts) and all(counts.values()) and sum(counts.values()) > 500,
                    printed[-300:] if doc is None else f"in-window rows {sorted(counts.items())}"))
        passed = [s for s in fake.statements if s not in _FakeCursor.READ_ONLY]
        res.append(("recorder:db_url_read_only_session_selects_only",
                    fake.statements[:1] == [_FakeCursor.READ_ONLY[0]] and bool(passed)
                    and all(s.lstrip().upper().startswith("SELECT") for s in passed),
                    f"{len(fake.statements)} statement(s), first {fake.statements[:1]}"))
        res.append(("recorder:db_url_secret_resolved",
                    fake.kwargs.get("user") == _CANARY_USER
                    and fake.kwargs.get("password") == _CANARY_KEY
                    and fake.kwargs.get("host") == "core-mariadb"
                    and fake.kwargs.get("database") == "homeassistant",
                    f"keys {sorted(fake.kwargs)}"))
        written = (tmp / "out.json").read_text() if doc else ""
        res.append(("recorder:db_url_credentials_never_printed",
                    doc is not None and "reading the recorder: MySQL/MariaDB database" in printed
                    and not any(c in printed + written for c in (_CANARY_KEY, _CANARY_USER)),
                    "printed and written text searched for the user and the password"))
        failed, why = _export_mariadb(_FakeMySQL(tmp / "mariadb-backing.db",
                                                 fail=f"denied for {_CANARY_USER}:{_CANARY_KEY}"), tmp)
        res.append(("recorder:db_url_connect_refusal_names_no_credential",
                    failed is None and "MySQL/MariaDB database" in why
                    and not any(c in why for c in (_CANARY_KEY, _CANARY_USER)), why[-200:]))
        # The open line names the kind by a constant per branch, and the path
        # only on --db (the person's own argument); a recorder label is never
        # interpolated into stderr (code-scanning alert 47).
        marked = tmp / "label-canary-recorder.db"
        shutil.copy(tmp / "mariadb-backing.db", marked)
        _, said = _export_mariadb(None, tmp, db=marked)
        _, said_url = _export_mariadb(fake, tmp)
        opened = lambda t: [l for l in t.splitlines() if l.startswith("reading the recorder")]
        res.append(("recorder:open_line_names_kind_and_db_path",
                    opened(said) == [f"reading the recorder: SQLite database {marked}"]
                    and opened(said_url) == ["reading the recorder: MySQL/MariaDB database"],
                    f"{opened(said)} {opened(said_url)}"))
        res.append(("recorder:open_line_url_branch_carries_no_url_value",
                    _CANARY_KEY not in said_url and _CANARY_USER not in said_url
                    and "core-mariadb" not in said_url and marked.name not in said_url
                    and len(_CANARY_KEY) > 3 and len(_CANARY_USER) > 3,
                    "the URL branch's stderr searched for the user, password and host"))
        res.extend(_open_line_branches(tmp, fake, marked))
        # The unsupported-scheme refusal names neither the URL nor any part of
        # it; a URL without credentials reads the same text (the null).
        _, bad = _export_mariadb(None, tmp, db_url=f"ftp://{_CANARY_USER}:{_CANARY_KEY}@core-mariadb/x")
        _, plain = _export_mariadb(None, tmp, db_url="ftp://core-mariadb/x")
        res.append(("recorder:unsupported_scheme_refusal_prints_none_of_the_url",
                    "neither SQLite nor" in bad
                    and not any(c in bad for c in (_CANARY_KEY, _CANARY_USER, "core-mariadb", "ftp:"))
                    and bad == plain, bad[-200:]))
        # A password holding a URL delimiter, raw as SQLAlchemy's grammar admits
        # (password: anything up to the first `@`), reaches the driver whole and
        # is printed nowhere: urlsplit would end the host at it and print the rest
        # as a port. A delimiter-free password is the control.
        for name, key in (("slash", "Kq7/zrT2vB"), ("hash", "Kq7#zrT2vB"),
                          ("query", "Kq7?zrT2vB"), ("plain", "Kq7zrT2vBx")):
            try:
                delim, said = _export_mariadb(fake, tmp, db_url=_DB_URL.replace(_CANARY_KEY, key))
            except ValueError as err:
                delim, said = None, f"uncaught {err}"
            res.append((f"recorder:db_url_password_with_delimiter_read:{name}",
                        delim is not None and fake.kwargs.get("password") == key
                        and fake.kwargs.get("host") == "core-mariadb"
                        and "zrT2" not in said, "password fragment printed or not passed whole"))
        flag, _ = _export_mariadb(fake, tmp, db_url=_DB_URL.replace("homeassistant", "hadb"))
        res.append(("recorder:db_url_flag_read", flag is not None
                    and fake.kwargs.get("database") == "hadb", str(fake.kwargs.get("database"))))
        # A SQLite recorder named by a db_url (which may come from secrets.yaml)
        # is named by its kind; its path is printed only where the person typed it.
        shutil.copy(tmp / "mariadb-backing.db", tmp / "url-named-recorder.db")
        lite, said = _export_mariadb(None, tmp, db_url="sqlite:///url-named-recorder.db")
        res.append(("recorder:sqlite_db_url_named_by_kind_not_path",
                    lite is not None and "reading the recorder: SQLite database\n" in said
                    and "url-named-recorder" not in said, said[-200:]))
        missing, why = _export_mariadb(None, tmp)
        res.append(("recorder:db_url_driver_missing_refused_by_name",
                    missing is None and "MySQLdb" in why and "pymysql" in why, why[-200:]))
        # The owner's layout read the old way: the stale SQLite file alone.
        stale, why = _export_mariadb(fake, tmp, db=tmp / "home-assistant_v2.db")
        res.append(("recorder:stale_sqlite_near_empty_day_refused",
                    stale is None and "home-assistant_v2.db" in why
                    and "sensor.outdoor_temp" in why, why[-300:]))
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        fake = _FakeMySQL(_mariadb_install(tmp, empty_window=True))
        doc, why = _export_mariadb(fake, tmp)
        res.append(("recorder:db_url_emptied_window_refused_naming_inputs_and_recorder",
                    doc is None and "MySQL/MariaDB database" in why
                    and "sensor.outdoor_temp" in why and "sensor.price" in why, why[-300:]))
        # The label that no longer prints on opening still names the recorder in
        # a refusal: by kind for a SQLite recorder a db_url names, never its path.
        shutil.copy(tmp / "mariadb-backing.db", tmp / "url-named-recorder.db")
        none, said = _export_mariadb(None, tmp, db_url="sqlite:///url-named-recorder.db")
        res.append(("recorder:sqlite_db_url_refusal_names_kind_not_path",
                    none is None and "SQLite database" in said
                    and "url-named-recorder" not in said, said[-200:]))
    # A key the integration no longer reads (``heat_pump_entity``, dropped in
    # v3.8.0 as never read) still in an old entry, its entity long unrecorded:
    # not an input, so neither exported nor refused -- while an unrecorded
    # entity under a key it does read is refused (the null control).
    import synthesize

    for name, key, refused in (("retired_key_left_out", "heat_pump_entity", False),
                               ("read_key_unrecorded_refused", "heat_pump_switch_entity", True)):
        data = synthesize.ENTRY_DATA
        synthesize.ENTRY_DATA = {**data, key: "climate.retired_pump"}
        try:
            with tempfile.TemporaryDirectory() as tmp:
                tmp = Path(tmp)
                _mariadb_install(tmp, url_line=None)
                doc, why = _export_mariadb(None, tmp, db=tmp / "mariadb-backing.db")
        finally:
            synthesize.ENTRY_DATA = data
        blob = json.dumps(doc) if doc else ""
        ok = (doc is None and "1 of" in why) if refused else (
            doc is not None and "retired_pump" not in blob and "climate." not in blob
            .replace('"climate.e_', "") and key in why)
        res.append((f"recorder:{name}", ok, why[-300:]))
    # configuration.yaml's spellings of the URL, and an install without one.
    cases = {
        "inline_quoted": ("recorder:\n  db_url: 'mysql://u:p@h/db'\n", None, "mysql://u:p@h/db"),
        "inline_plain": ("recorder:\n    auto_purge: true\n    db_url: mysql://u:p@h/db # x\n",
                         None, "mysql://u:p@h/db"),
        "secret": ("recorder:\n  db_url: !secret rec\n", "rec: mysql://u:p@h/db\n",
                   "mysql://u:p@h/db"),
        "include": ("recorder: !include recorder.yaml\n", None, "mysql://u:p@h/inc"),
        "nested_key_ignored": ("other:\n  recorder:\n    db_url: mysql://u:p@h/no\n", None, None),
        "no_db_url": ("recorder:\n  purge_keep_days: 3\nlogger:\n  db_url: x\n", None, None),
        "no_file": (None, None, None),
    }
    for name, (config, secrets, want) in cases.items():
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            if config is not None:
                (tmp / "configuration.yaml").write_text(config)
            if secrets is not None:
                (tmp / "secrets.yaml").write_text(secrets)
            (tmp / "recorder.yaml").write_text("db_url: \"mysql://u:p@h/inc\"\n")
            got = export.recorder_url(tmp) if hasattr(export, "recorder_url") else "absent"
            res.append((f"recorder:url_from_configuration:{name}", got == want,
                        "matched" if got == want else "differs"))
    return res


#: An invented street address, in every place the owner's real one can hide.
_STREET = "exempelgatan_12"


def mask_checks() -> list[tuple[str, bool, str]]:
    import export
    import synthesize

    res = []
    fixture = json.loads((FIXTURES / "synthetic-dhw-only.json").read_text())
    ids = set(fixture["states"]) | set(fixture["inputs"]) | set(fixture["published"])
    entry_ids = {k: v for k, v in fixture["entry"]["data"].items() if k.endswith("_entity")}
    res.append(("mask:entry_entities_renamed_to_their_role",
                entry_ids.get("price_entity") == "sensor.price"
                and entry_ids.get("outdoor_temp_entity") == "sensor.outdoor_temp"
                and entry_ids.get("heat_pump_mode_entity") == "select.heat_pump_mode"
                and set(entry_ids.values()) <= ids, str(sorted(entry_ids.values()))))
    res.append(("mask:published_ids_hashed",
                all(re.match(r"^[a-z_]+\.e_[0-9a-f]{10}$", p) for p in fixture["published"])
                and len(fixture["published"]) == 2, str(fixture["published"])))

    # An install whose ids carry the street: the price sensor and a published entity.
    series, data, published = synthesize._series, synthesize.ENTRY_DATA, synthesize.PUBLISHED
    price_id, pub_id = f"sensor.nordpool_{_STREET}", f"sensor.{_STREET}_heat_pump_action"

    def patched(series=series):
        out = series()
        out[price_id] = out.pop("sensor.nordpool_kwh_se3_sek")
        out[pub_id] = out.pop("sensor.heat_pump_optimizer_heat_pump_action")
        for eid, rows in out.items():
            out[eid] = [(t, st, {**a, "friendly_name": "Exempelgatan 12 " + eid[:6]})
                        for t, st, a in rows]
        return out

    synthesize._series = patched
    synthesize.ENTRY_DATA = {**data, "price_entity": price_id}
    synthesize.PUBLISHED = (pub_id, published[1])
    try:
        with tempfile.TemporaryDirectory() as tmp:
            db = synthesize.write_install(Path(tmp))
            payload = export.build_export(
                Path(tmp), db, 1, (synthesize.DAY + timedelta(days=1)).date().isoformat(),
                None, [], None)
        blob = json.dumps(payload).lower()
        outcome = "written"
    except SystemExit as err:
        payload, blob, outcome = None, "", f"refused: {err}"
    finally:
        synthesize._series, synthesize.ENTRY_DATA, synthesize.PUBLISHED = series, data, published
    res.append(("mask:street_in_entity_ids_and_names_absent_from_export",
                payload is not None and "exempelgatan" not in blob
                and payload["entry"]["data"]["price_entity"] == "sensor.price"
                and "sensor.price" in payload["states"], outcome))

    # Put back by hand: the check refuses, naming the class and never the token.
    planted = json.loads(json.dumps(fixture))
    planted["states"][f"sensor.{_STREET}_power"] = planted["states"].pop("sensor.heat_pump_power")
    planted["entry"]["data"]["heat_pump_power_entity"] = f"sensor.{_STREET}_power"
    # A broken rule inside that state, so a message's path carries the id itself.
    planted["states"][f"sensor.{_STREET}_power"][0][2] = {"colour": "red"}
    found = export.check_file(_written(planted), export.entry_keys(*export.default_const_paths()))
    joined = "; ".join(found)
    res.append(("mask:check_refuses_unmapped_id_naming_class_not_token",
                "not masked" in joined and "address-like" in joined
                and "exempelgatan" not in joined.lower(), joined[:300]))
    texted = json.loads(json.dumps(fixture))
    texted["states"][sorted(texted["states"])[0]][0][1] = "Exempelgatan 12"
    found = export.check_file(_written(texted), export.entry_keys(*export.default_const_paths()))
    joined = "; ".join(found)
    res.append(("mask:check_refuses_address_text_naming_class_not_token",
                "address-like" in joined and "exempelgatan" not in joined.lower(), joined[:300]))
    # seal() on a document that skipped the mask.
    unmasked = json.loads(json.dumps(planted))
    try:
        export._doc.seal(unmasked, export.entry_keys(*export.default_const_paths()))
        why = "sealed"
    except export._doc.Refused as err:
        why = str(err)
    res.append(("mask:seal_refuses_unmapped_id_naming_class_not_token",
                why != "sealed" and "not masked" in why and "exempelgatan" not in why.lower(),
                why[:300]))
    # A document whose times a writer nulled (the 2026-10-31 export) is refused.
    nulled = json.loads(json.dumps(fixture))
    nulled["window"]["start"] = None
    for rows in nulled["states"].values():
        for r in rows:
            r[0] = None
    found = export.check_file(_written(nulled))
    res.append(("mask:check_refuses_a_document_with_its_times_nulled",
                "window.start: not an ISO time" in found
                and any(f.startswith("states: ") and "no ISO update time" in f for f in found),
                "; ".join(found[-2:])))
    res.append(("mask:null_committed_fixture_passes_the_check",
                not export.check_file(FIXTURES / "synthetic-dhw-only.json"), "check_file"))
    return res + mask_seam_checks()


def _sealed_options(states: dict, options: dict, plant: bool = False,
                    extra_conf: tuple[str, ...] = ()) -> tuple[dict | None, str]:
    """``document`` then ``seal`` over ``options``; ``plant`` skips the mask."""
    import export

    conf = export.entry_keys(*export.default_const_paths()) | frozenset(extra_conf)
    raw = export._doc.document(
        time_zone="UTC", window=("2026-01-15T00:00:00+00:00", "2026-01-16T00:00:00+00:00"),
        recorder_schema=48, entry={"entry_id": "01JX", "data": {}, "options": options},
        inputs=[k for k in states if k != "sensor.hpo_out"], published=["sensor.hpo_out"],
        price_series_entity=None, states=states, conf=conf)
    if plant:
        raw["states"]["sensor.planted_unmasked"] = []
    try:
        return export._doc.seal(raw, conf), ""
    except export._doc.Refused as err:
        return None, str(err)


def _conf_reaches_writers_checks() -> list[tuple[str, bool, str]]:
    """``build_export`` (tools) and ``debugger.replay_document`` (the integration)
    each seal an entry holding ``legacy_probe_entity``, a key off the allowlist,
    beside the key that rightly names the same sensor; deleting ``conf=conf`` at
    either ``document`` call refuses the replay."""
    import export
    import synthesize

    sys.path.insert(0, str(ROOT / "custom_components"))
    from heatpump_optimizer import debugger

    outdoor = synthesize.ENTRY_DATA["outdoor_temp_entity"]
    probed = {**synthesize.ENTRY_DATA, "legacy_probe_entity": outdoor}
    saved = synthesize.ENTRY_DATA
    synthesize.ENTRY_DATA = probed
    try:
        with tempfile.TemporaryDirectory() as tmp:
            db = synthesize.write_install(Path(tmp))
            payload = export.build_export(
                Path(tmp), db, 1, (synthesize.DAY + timedelta(days=1)).date().isoformat(),
                None, [], None)
        tool, why_tool = payload is not None and outdoor not in json.dumps(payload), "written"
    except SystemExit as err:
        tool, why_tool = False, f"refused: {err}"
    finally:
        synthesize.ENTRY_DATA = saved
    start = datetime(2026, 1, 15, tzinfo=timezone.utc)
    wants = {"inputs": [outdoor], "candidates": None, "config": {}, "published": [],
             "entry": {"entry_id": "01JX", "data": {}, "options": {
                 "legacy_probe_entity": outdoor, "outdoor_temp_entity": outdoor}}}
    wants["stored"] = wants["entry"]
    try:
        doc = debugger.replay_document(
            wants, [], debugger.Recorded({outdoor: []}), (start, start + timedelta(days=1)), "UTC", 48,
            export.entry_keys(*export.default_const_paths()))
        integ, why_int = outdoor not in json.dumps(doc), "sealed"
    except Exception as err:  # noqa: BLE001 -- the refusal is the finding
        integ, why_int = False, f"{type(err).__name__}: {err}"
    return [("mask:build_export_passes_conf_to_document", tool, why_tool),
            ("mask:debugger_replay_document_passes_conf_to_document", integ, why_int)]


def mask_seam_checks() -> list[tuple[str, bool, str]]:
    """Every place an id can sit, each alone: ``mask_ids`` renames it and
    ``mask_violations`` refuses it unrenamed -- a dict key anywhere (an
    attribute keyed by entity id, not only ``states``), a list item, a
    ``states`` key; an ``_entities`` list's ids take their numbered role; a
    payload that is not a document has no id to refuse; and a credential's copy
    inside a list is dropped. R10-REPLAY-REAL-DAY round 2 (the seven sites
    ``mutation-autofix`` left unpinned at 4c994241d)."""
    from heatpump_optimizer import replay_doc as doc_mod

    res = []
    street = f"sensor.{_STREET}"
    keyed = {"entry": {"data": {}}, "states": {},
             "attrs": {f"{street}_a": {"state": "on"}}}
    masked = doc_mod.mask_ids(keyed, "01JX")
    res.append(("mask:id_as_any_dict_key_renamed_and_refused_unrenamed",
                _STREET not in json.dumps(masked) and not doc_mod.mask_violations(masked)
                and bool(doc_mod.mask_violations(keyed)),
                f"masked keys {sorted(masked['attrs'])}; unrenamed refused "
                f"{len(doc_mod.mask_violations(keyed))}"))
    for name, alone in (("list_item", {"entry": {}, "attrs": [f"{street}_b"]}),
                        ("states_key", {"entry": {}, "states": {f"{street}_c": []}})):
        res.append((f"mask:id_only_as_a_{name}_refused",
                     bool(doc_mod.mask_violations(alone)) and not doc_mod.mask_violations(
                         doc_mod.mask_ids(alone, "01JX")), name))
    roles = doc_mod.entity_roles({"data": {"room_sensor_entities": ["sensor.a", "sensor.b"]}},
                                 None)
    res.append(("mask:entities_list_ids_take_their_numbered_role",
                roles == {"sensor.a": "sensor.room_sensor_n1", "sensor.b": "sensor.room_sensor_n2"},
                str(roles)))
    try:
        stray = doc_mod.mask_violations([f"{street}_d"])
    except Exception as err:  # noqa: BLE001 - a raise is the observation
        stray = [f"raised {type(err).__name__}"]
    res.append(("mask:a_payload_that_is_no_document_has_no_violation", stray == [],
                f"a list payload: {stray}"))
    # R10-FLY-REPLAY-MASK: an id configured under an entry key ``sanitise`` drops
    # (a key off the allowlist) or inside a list beside a non-id item took a role
    # ``seal`` could not re-derive, and refused the whole replay.
    ts = "2026-01-15T00:00:00+00:00"
    rows = {"sensor.in": [[ts, "1", None, None]], "sensor.off_list": [[ts, "2", None, None]],
            "sensor.late": [[ts, "3", None, None]], "sensor.hpo_out": [[ts, "4", None, None]]}
    for name, opts in (("key_off_the_allowlist", {"legacy_probe_entity": "sensor.off_list"}),
                       ("list_beside_a_non_id", {"room_sensor_entities": ["", "sensor.late"]})):
        sealed, why = _sealed_options(rows, opts)
        res.append((f"mask:id_under_{name}_seals_masked",
                    sealed is not None and bool(sealed["states"])
                    and not any(i in json.dumps(sealed) for i in ("off_list", "late")),
                    why or f"{len(sealed['states'])} states"))
    # A list under a key that does not end ``_entities`` is kept whole by
    # ``sanitise`` (``_entry_shape``), so a non-id item beside an id must not
    # refuse; under an ``_entities`` key (none is in the installed allowlist, so
    # a synthetic one) the non-id item is dropped on both sides, never refused.
    for name, key, extra in (("list_under_a_kept_key_beside_a_non_id", "after_save", ()),
                             ("list_under_an_entities_key_beside_a_non_id", "zone_entities",
                              ("zone_entities",))):
        sealed, why = _sealed_options(rows, {key: ["abc", "sensor.late"]}, extra_conf=extra)
        res.append((f"mask:id_in_{name}_seals_masked",
                    sealed is not None and bool(sealed["states"])
                    and "late" not in json.dumps(sealed),
                    why or f"{len(sealed['states'])} states"))
    # ``conf`` must reach ``document`` from both writers: an entry key off the
    # allowlist holding an id another key also holds takes the earlier role, which
    # ``seal`` cannot re-derive, unless ``document`` was given the allowlist.
    res += _conf_reaches_writers_checks()
    plain, why = _sealed_options(rows, {"outdoor_temp_entity": "sensor.in"})
    res.append(("mask:clean_export_writes_a_non_empty_replay",
                plain is not None and len(plain["states"]) == 4, why))
    planted, _ = _sealed_options(rows, {}, plant=True)
    res.append(("mask:planted_unmasked_id_still_refused", planted is None, "planted id"))
    # Carry 12 (D15-s1-04): a bool under a credential-named key carries no
    # credential -- ``_collect_strings`` already skips it, and ``_walk`` must
    # agree -- while a string under one still does (the null).
    flag, token = (doc_mod.violations({"tibber_reauth_started": v}) for v in (True, False)), \
        doc_mod.violations({"tibber_token": "abc123xyz"})
    flags = [f for found_ in flag for f in found_]
    res.append(("leak_copy:bool_under_a_credential_key_is_no_credential",
                flags == [] and any("credential-named" in f for f in token),
                f"bool {flags}; string {token}"))
    found: dict[str, set[int]] = {}
    scanned = doc_mod._scan({"attrs": {"options": ["off", _TOKEN]}}, "", found,
                            [doc_mod._copy(_TOKEN)])
    res.append(("leak_copy:copy_inside_a_list_dropped",
                scanned == {"attrs": {"options": ["off", None]}} and not found, str(scanned)))
    return res


#: An invented Tibber token: letters first, no run of four digits, short enough
#: to pass as a unit -- so a copy of it in a kept attribute is not dropped by its
#: shape, only by the leak check.
_TOKEN = "Tk9xQzR2bXcK"


def _sealed(states: dict, entry_data: dict) -> tuple[dict | None, str]:
    """``replay_doc.document`` then ``seal``, as both writers call them."""
    import export

    raw = export._doc.document(
        time_zone="UTC", window=("2026-01-15T00:00:00+00:00", "2026-01-16T00:00:00+00:00"),
        recorder_schema=48, entry={"entry_id": "01JX", "data": entry_data, "options": {}},
        inputs=[k for k in states if k != "sensor.hpo_out"], published=["sensor.hpo_out"],
        price_series_entity=None, states=states,
        conf=export.entry_keys(*export.default_const_paths()))
    try:
        return export._doc.seal(raw, export.entry_keys(*export.default_const_paths())), ""
    except export._doc.Refused as err:
        return None, str(err)


def leak_copy_checks() -> list[tuple[str, bool, str]]:
    """A value dropped as a credential, with a copy elsewhere: a copy in a kept
    string is dropped too; one that cannot be dropped (a number) is refused,
    naming where it sits and never the value; and a dropped word Home
    Assistant uses as a state is not a credential to search for."""
    t = "2026-01-15T01:00:00+00:00"
    row = lambda state, attrs: [t, state, attrs, None]  # noqa: E731
    base = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}
    res = []
    # The token in the entry and, by an integration that copies it, in a unit.
    doc, why = _sealed({"sensor.indoor": [row("21.5", {"unit_of_measurement": _TOKEN})],
                        "sensor.outdoor": [row("-3.0", None)], "sensor.hpo_out": []},
                       {**base, "tibber_token": _TOKEN})
    res.append(("leak_copy:string_copy_in_attribute_dropped",
                doc is not None and _TOKEN not in json.dumps(doc)
                and doc["states"]["sensor.indoor_temp"][0][2] == {"unit_of_measurement": None},
                why or "sealed"))
    # A numeric PIN, its number also a recorded attribute: refused with the place.
    doc, why = _sealed({"sensor.indoor": [row("21.5", {"temperature": 4829137})],
                        "sensor.outdoor": [row("-3.0", None)], "sensor.hpo_out": []},
                       {**base, "door_pin": 4829137})
    res.append(("leak_copy:number_copy_refused_naming_its_place_not_its_value",
                doc is None and "states[sensor.indoor_temp].attributes.temperature" in why
                and "4829137" not in why, why))
    # The null control: the number inside a longer one is no copy of it.
    doc, why = _sealed({"sensor.indoor": [row("21.5", {"temperature": 14829137.5})],
                        "sensor.outdoor": [row("-3.0", None)], "sensor.hpo_out": []},
                       {**base, "door_pin": 4829137})
    res.append(("leak_copy:null_number_inside_a_longer_one_sealed", doc is not None, why))
    # A text state dropped for its shape ("2026-01", a firmware date) is no
    # credential: its copy inside every ISO time must neither refuse nor null them.
    doc, why = _sealed({"sensor.indoor": [row("21.5", None)],
                        "sensor.outdoor": [row("2026-01", None), row("-3.0", None)],
                        "sensor.hpo_out": []}, base)
    res.append(("leak_copy:dropped_text_inside_timestamps_keeps_them",
                doc is not None and doc["window"]["start"] is not None
                and all(r[0] == t for rows in doc["states"].values() for r in rows)
                and doc["states"]["sensor.outdoor_temp"][0][1] is None, why or "sealed"))
    # The same text under a credential key: its copy in a time is chance, not a leak.
    doc, why = _sealed({"sensor.indoor": [row("21.5", {"serial": "2026-01"})],
                        "sensor.outdoor": [row("-3.0", None)], "sensor.hpo_out": []}, base)
    res.append(("leak_copy:credential_text_inside_timestamps_keeps_them",
                doc is not None and doc["window"]["start"] is not None
                and all(r[0] == t for rows in doc["states"].values() for r in rows),
                why or "sealed"))
    # A device's serial attribute reading "unavailable", and states that do.
    doc, why = _sealed({"sensor.indoor": [row("unavailable", {"serial_number": "unavailable"})],
                        "sensor.outdoor": [row("unknown", {"serial": "unknown"})],
                        "sensor.hpo_out": []}, base)
    res.append(("leak_copy:state_words_under_a_credential_key_not_searched",
                doc is not None and doc["states"]["sensor.indoor_temp"][0][1] == "unavailable",
                why or "sealed"))
    return res


#: The return time ``_week_doc``'s away command sets.
_WEEK_RETURN = "2026-11-02T08:00:00+00:00"


def _week_doc() -> dict:
    """Two invented days of a sealed export: a thermometer every five minutes
    with its unit on the first row only, the away switch and its return time
    set together on day two (a restart's ``unavailable`` between), and a
    second switch the user toggled on its own."""
    tz = "Europe/Stockholm"
    t0 = datetime(2026, 10, 29, tzinfo=timezone(timedelta(hours=1)))

    def at(minutes: float) -> str:
        return (t0 + timedelta(minutes=minutes)).isoformat()

    thermo = [[at(m), f"{20 + (m % 60) / 100:.2f}", {"unit_of_measurement": "°C"} if m == 0
               else None, None] for m in range(-30, 48 * 60, 5)]
    away_on, other_on = 24 * 60 + 9 * 60 + 7.4, 20 * 60 + 59
    return {"format": "hpo-replay/1", "time_zone": tz, "recorder_schema": 53,
            "window": {"start": t0.isoformat(), "end": (t0 + timedelta(days=2)).isoformat()},
            "entry": {"data": {"indoor_temp_entity": "sensor.indoor_temp"}, "options": {}},
            "inputs": ["sensor.indoor_temp", "sensor.price"], "price_series_entity": "sensor.price",
            "published": ["datetime.e_00000000aa", "switch.e_00000000bb", "switch.e_00000000cc"],
            "states": {
                "sensor.indoor_temp": thermo,
                "sensor.price": [[at(h * 60), f"{1 + h / 100:.2f}", None, None]
                                 for h in range(-1, 48)],
                "datetime.e_00000000aa": [[at(-30), "unknown", None, None],
                                          [at(away_on), _WEEK_RETURN, None, None],
                                          [at(away_on + 60), "unavailable", None, None],
                                          [at(away_on + 61), _WEEK_RETURN, None, None],
                                          [at(away_on + 131), "unknown", None, None]],
                "switch.e_00000000bb": [[at(-30), "off", None, None], [at(away_on), "on", None, None],
                                        [at(away_on + 60), "unavailable", None, None],
                                        [at(away_on + 61), "on", None, None],
                                        [at(away_on + 131), "off", None, None]],
                "switch.e_00000000cc": [[at(-30), "off", None, None], [at(other_on), "on", None, None],
                                        [at(other_on + 123), "off", None, None],
                                        [at(away_on + 60), "unavailable", None, None],
                                        [at(away_on + 61), "off", None, None]]}}


def cut_day_checks() -> list[tuple[str, bool, str]]:
    """``tools/replay/cut_day.py``: the cut answers every cycle instant as the
    whole export does, keeps no published entity, and replays the owner's away
    command from the one switch that turned on with the return time."""
    import cut_day

    doc, res = _week_doc(), []
    day = cut_day.cut(doc, "2026-10-30")
    whole, cut = Recording(doc["states"]), Recording(day["states"])
    instants = cut_day.grid(_ts(day["window"]["start"]), _ts(day["window"]["end"]))
    same = [whole.at("sensor.indoor_temp", t) == cut.at("sensor.indoor_temp", t)
            for t in instants]
    rows = len(day["states"]["sensor.indoor_temp"])
    res.append(("cut_day:every_cycle_instant_reads_as_the_whole_export",
                len(instants) == 96 and all(same) and rows <= 97
                and day["states"]["sensor.indoor_temp"][0][2] == {"unit_of_measurement": "°C"},
                f"{sum(same)}/{len(instants)} instants equal, {rows} rows kept of "
                f"{len(doc['states']['sensor.indoor_temp'])}"))
    first = cut_day.cut(doc, "2026-10-29")
    ahead = [whole.at("sensor.price", t) == Recording(first["states"]).at("sensor.price", t)
             for t in cut_day.grid(_ts(first["window"]["start"]), _ts(doc["window"]["end"]))]
    res.append(("cut_day:price_series_kept_to_the_export_end",
                len(ahead) == 192 and all(ahead), f"{sum(ahead)}/{len(ahead)} quarters equal"))
    res.append(("cut_day:no_published_entity_kept",
                day["published"] == [] and set(day["states"]) == {"sensor.indoor_temp",
                                                                  "sensor.price"},
                str(sorted(day["states"]))))
    events = day["controls"]["away"]
    res.append(("cut_day:away_command_from_the_paired_switch_restart_skipped",
                [e[1:] for e in events] == [[True, _WEEK_RETURN], [False, None]]
                and _ts(events[0][0]) == _ts("2026-10-30T09:15:00+01:00"), str(events)))
    # The minute every published entity went away, as recorded (off the grid).
    t0_day2 = _ts(doc["states"]["switch.e_00000000bb"][2][0]).replace(second=0, microsecond=0)
    res.append(("cut_day:reload_is_every_published_entity_gone_and_no_input",
                day["controls"]["reloads"] == [cut_day.on_grid(t0_day2, _ts(day["window"]["start"]))
                                               .isoformat()],
                str(day["controls"]["reloads"])))
    # A control keeps no time finer than the lane reads: each sits on the cut's
    # grid (or its end), the instant the lane first applies it. The null: the
    # recorded switch-on time itself is off the grid, so the check can fail.
    on_grid = set(instants) | {_ts(day["window"]["end"])}
    times = [e[0] for e in events] + day["controls"]["reloads"]
    recorded_on = _ts(doc["states"]["switch.e_00000000bb"][1][0])
    res.append(("cut_day:control_times_on_the_lane_grid",
                bool(times) and all(_ts(t) in on_grid for t in times)
                and recorded_on not in on_grid, str(times)))
    restart = json.loads(json.dumps(doc))
    restart["states"]["sensor.indoor_temp"].append(
        [t0_day2.isoformat(), "unavailable", None, None])
    restart["states"]["sensor.indoor_temp"].sort(key=lambda r: r[0])
    res.append(("cut_day:null_restart_with_inputs_gone_is_no_reload",
                cut_day.cut(restart, "2026-10-30")["controls"]["reloads"] == [],
                str(cut_day.cut(restart, "2026-10-30")["controls"]["reloads"])))
    res.append(("cut_day:null_day_without_a_command_has_none",
                cut_day.cut(doc, "2026-10-29")["controls"] == {"away": [], "reloads": []},
                str(cut_day.cut(doc, "2026-10-29")["controls"])))
    twin = json.loads(json.dumps(doc))
    twin["states"]["switch.e_00000000cc"] = doc["states"]["switch.e_00000000bb"]
    try:
        cut_day.cut(twin, "2026-10-30")
        why = "cut"
    except SystemExit as err:
        why = str(err)
    res.append(("cut_day:two_paired_switches_refused", "expected exactly one" in why, why))
    return res


def cold_restart_checks() -> list[tuple[str, bool, str]]:
    """``run_fixture``'s ``controls.cold_restarts`` arm: no unload handover, so
    setup's light refresh publishes the not-run payload; ``controls.reloads``
    hands the previous solved payload over and records none."""
    src = json.loads((FIXTURES / _SYNTHETIC).read_text())
    t0 = _ts(src["window"]["start"])
    t1 = t0 + timedelta(minutes=30)
    src["window"]["end"] = (t0 + timedelta(minutes=60)).isoformat()
    tz = src.get("time_zone") or "UTC"
    cases = {
        "cold": {**src, "controls": {"cold_restarts": [t1.isoformat()]}},
        "cold_t0": {**src, "controls": {"cold_restarts": [t0.isoformat()]}},
        "reload": {**src, "controls": {"reloads": [t1.isoformat()]}},
    }
    with tempfile.TemporaryDirectory() as tmp:
        procs = {}
        for name, doc in cases.items():
            path = Path(tmp) / f"{name}.json"
            path.write_text(json.dumps(doc))
            procs[name] = subprocess.Popen(
                [sys.executable, str(Path(__file__).resolve()), "--one", str(path),
                 "--step-minutes", "30"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                env=child_env(tz), cwd=ROOT)
        runs: dict[str, dict | None] = {}
        errs: dict[str, str] = {}
        for name, proc in procs.items():
            out, err = proc.communicate()
            line = next((ln for ln in out.splitlines() if ln.startswith(MARK)), None)
            runs[name] = None if line is None else json.loads(line[len(MARK):])
            errs[name] = f"rc={proc.returncode}: {err.strip()[-400:]}"

    def _unsolved_row(run: dict | None, expected_t: str) -> bool:
        rows = (run or {}).get("cold_restarts")
        if not isinstance(rows, list) or len(rows) != 1:
            return False
        row = rows[0]
        return (run["cycles"] == 2 and run["counts"].get("cycle", 1) == 0
                and _ts(row.get("t")) == _ts(expected_t)
                and row.get("optimization_status") == "not_run"
                and row.get("solve_time_ms") == 0
                and row.get("action_mode") is None
                and row.get("first_solve_pending") is True
                and row.get("inputs_read") is True)

    cold, cold0, rel = runs["cold"], runs["cold_t0"], runs["reload"]
    # Every minute from an hour before a one-hour window to an hour after it, newest
    # first, each written in one of three offsets.
    end = t0 + timedelta(hours=1)
    zones = [timezone(timedelta(hours=h)) for h in (0, 1, -5)]
    minutes = [t0 + timedelta(minutes=m) for m in range(120, -61, -1)]
    held = cold_restarts_in_window(
        [m.astimezone(zones[i % 3]).isoformat() for i, m in enumerate(minutes)], t0, end)
    return [
        ("control:cold_restart:only_the_windows_own_in_order",
         held == [t0 + timedelta(minutes=m) for m in range(60)],
         f"{len(held)} of {len(minutes)}: {held[:1]} to {held[-1:]}"),
        ("control:cold_restart:after_solved_cycle_publishes_not_run",
         _unsolved_row(cold, t1.isoformat()),
         errs["cold"] if cold is None else f"cold_restarts={cold.get('cold_restarts')} counts={cold.get('counts')}"),
        ("control:cold_restart:at_cycle_zero_publishes_not_run",
         _unsolved_row(cold0, t0.isoformat()),
         errs["cold_t0"] if cold0 is None else f"cold_restarts={cold0.get('cold_restarts')} counts={cold0.get('counts')}"),
        ("control:cold_restart:null_reload_records_none",
         rel is not None and rel["cycles"] == 2 and rel["counts"].get("cycle", 1) == 0
         and rel.get("cold_restarts") == [],
         errs["reload"] if rel is None else f"cold_restarts={rel.get('cold_restarts')} counts={rel.get('counts')}"),
    ]


def _written(doc: dict) -> Path:
    """``doc`` in a file of its own, for ``export.check_file``."""
    handle = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    with handle:
        json.dump(doc, handle)
    return Path(handle.name)


def synthetic_reproduces() -> tuple[str, bool, str]:
    """In this process, so a recorder of this interpreter sees both files read."""
    import synthesize

    committed = FIXTURES / "synthetic-dhw-only.json"
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "again.json"
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                rc = synthesize.main(["--out", str(out)])
        except (SystemExit, Exception) as err:  # noqa: BLE001 - one red check
            # The exporter refuses with SystemExit; inside tests/entities.py
            # that would end the whole run, not fail this one check.
            rc = f"{type(err).__name__}: {err}"
        same = rc == 0 and out.read_bytes() == committed.read_bytes()
        size = out.stat().st_size if out.exists() else None
    return ("synthetic_reproduces", same,
            f"rc={rc} regenerated={size} B committed={committed.stat().st_size} B")


# --- one fixture, in this interpreter -----------------------------------------


def _ts(raw: str | None) -> datetime | None:
    return datetime.fromisoformat(raw) if raw else None


def cold_restarts_in_window(raw: list[str], start: datetime, end: datetime) -> list[datetime]:
    """The restarts a replay of ``[start, end)`` owes, in order. ``trim_replay`` moves
    the window and leaves ``controls`` whole, so one outside it is not this run's."""
    return sorted(at for at in map(datetime.fromisoformat, raw) if start <= at < end)


class Recording:
    """The fixture's state rows, answerable as 'what was true at t'."""

    def __init__(self, states: dict[str, list[list]]) -> None:
        self.rows: dict[str, list[tuple[datetime, str, dict, datetime | None]]] = {}
        #: When the value a row holds was first written: one whose attributes alone changed keeps it.
        self.changed: dict[tuple[str, datetime], datetime] = {}
        for entity_id, rows in states.items():
            attrs: dict = {}
            out = []
            for updated, state, maybe_attrs, reported in rows:
                if maybe_attrs is not None:
                    attrs = maybe_attrs
                at, last = _ts(updated), out[-1] if out else None
                self.changed[entity_id, at] = (
                    self.changed[entity_id, last[0]] if last and last[1] == state else at)
                out.append((at, state, attrs, _ts(reported)))
            self.rows[entity_id] = out

    def at(self, entity_id: str, t: datetime):
        chosen = None
        for row in self.rows.get(entity_id, ()):
            if row[0] <= t:
                chosen = row
            else:
                break
        return chosen

    def shown(self, entity_id: str, since: datetime, until: datetime) -> tuple[float | None, float | None]:
        """The last number ``entity_id`` wrote inside ``[since, until)``, and the one it stood
        at as ``since`` came; each ``None`` where there is none."""
        written = standing = None
        for at, state, *_rest in self.rows.get(entity_id, ()):
            if at >= until:
                break
            if at < since:
                standing = _num(state)
            else:
                written = written if (read := _num(state)) is None else read
        return written, standing

    def changes(self, entity_ids, since: datetime, until: datetime) -> list[tuple]:
        """``(entity_id, row)`` of every row written in ``(since, until]``, oldest first."""
        return sorted(((eid, row) for eid in entity_ids for row in self.rows.get(eid, ())
                       if since < row[0] <= until), key=lambda item: item[1][0])

    def newest(self) -> datetime | None:
        """When the last row of any entity was written: the recording knows nothing after it."""
        return max((rows[-1][0] for rows in self.rows.values() if rows), default=None)

    def after(self, entity_id: str, t: datetime):
        """The rows from the one in force at ``t`` onwards."""
        rows = self.rows.get(entity_id, [])
        first = max(0, sum(1 for r in rows if r[0] <= t) - 1)
        return rows[first:]


def fetched_prices(rec: Recording, series: str | None, issued: dict[datetime, float],
                   known_until: datetime, now: datetime) -> list[dict]:
    """The quarters Tibber has published at ``now``, as the integration stores them: today,
    and tomorrow from 13:00, each at the price its sensor showed inside it: the sensor writes
    a new price just after its quarter begins, so the row at the first instant is the last one's.

    Past ``known_until``, the recording's last row, that sensor says nothing, and its last
    price would stand for the rest of the horizon (D15-s3-74). A quarter there, or any other
    the sensor wrote nothing in (unavailable, Home Assistant off, a price that stood), takes
    the price the home's own solves were ``issued``; then the one that stood, where the
    recording reaches; else it has no row, as one not published."""
    from homeassistant.util import dt as dt_util

    day0 = now.replace(hour=0, minute=0, second=0, microsecond=0)
    span = 2 if now.hour >= 13 else 1
    rows = []
    # The day's quarters walked in UTC: a wall-clock walk invents the
    # spring gap's four quarters and folds the autumn hour onto one.
    t = dt_util.as_utc(day0)
    while t < day0 + timedelta(days=span):
        after = t + timedelta(minutes=15)
        written, standing = rec.shown(series, t, after) if series and t < known_until else (None, None)
        value = next((price for price in (written, issued.get(t), standing) if price is not None), None)
        if value is not None:
            rows.append({"total": value, "starts_at": dt_util.as_local(t).isoformat(), "level": "NORMAL"})
        t = after
    return rows


def _num(value: object) -> float | None:
    try:
        v = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


class _PipeEnd:
    """A worker pipe's parent end that runs ``on_use`` as its descriptor is taken."""

    def __init__(self, fd: int, on_use) -> None:
        self.fd, self.on_use = fd, on_use

    def fileno(self) -> int:
        self.on_use()
        return self.fd

    def close(self) -> None:
        os.close(self.fd)


class InProcessWorker:
    """``_ensure_worker``'s child, as ``process_worker.run_worker`` in this process.

    ``_run_in_process`` writes the pickled job into ``stdin``'s pipe. A thread
    reads it there. Taking ``stdout``'s descriptor hands that one job to the
    worker's own loop on the calling thread (so it is traced and metered),
    which returns at the end of its input, as the child does at EOF. Another
    thread writes its answer into ``stdout``'s pipe.
    """

    def __init__(self) -> None:
        job_r, job_w = os.pipe()
        reply_r, reply_w = os.pipe()
        self._jobs = os.fdopen(job_r, "rb")
        self._reply = os.fdopen(reply_w, "wb")
        self._reader: threading.Thread | None = None
        self._job = b""
        self.stdin = _PipeEnd(job_w, self._take)
        self.stdout = _PipeEnd(reply_r, self._answer)

    def _take(self) -> None:
        def read() -> None:
            self._job = pickle.dumps(pickle.load(self._jobs))

        self._reader = threading.Thread(target=read, daemon=True)
        self._reader.start()

    def _answer(self) -> None:
        reader, self._reader = self._reader, None
        if reader is not None:
            reader.join()
            self.serve(self._job)

    def poll(self) -> None:
        return None

    def serve(self, job: bytes) -> None:
        from types import SimpleNamespace
        from heatpump_optimizer import process_worker

        reply = io.BytesIO()
        saved = sys.stdin, sys.stdout
        sys.stdin = SimpleNamespace(buffer=io.BytesIO(job))  # type: ignore[assignment]
        sys.stdout = SimpleNamespace(buffer=reply)  # type: ignore[assignment]
        try:
            process_worker.run_worker()
        finally:
            sys.stdin, sys.stdout = saved

        def write() -> None:
            self._reply.write(reply.getvalue())
            self._reply.flush()

        threading.Thread(target=write, daemon=True).start()


#: How long (wall time) a replayed install's spawned work may take to finish.
SETTLE_S = 20.0


class Timers(list):
    """What ``async_call_later`` has armed, and the instant each falls due."""

    def __init__(self) -> None:
        super().__init__()
        self.due: dict[int, datetime] = {}

    def append(self, entry: list) -> None:
        from homeassistant.util import dt as dt_util

        super().append(entry)
        self.due[id(entry)] = dt_util.utcnow() + timedelta(seconds=entry[0])


class Loop:
    """The loop a replayed install runs on, laid over ``harness.FakeHass``: a spawned
    coroutine is a real task of it, so the caller's ``add_done_callback`` and
    ``cancel`` are ``asyncio.Task``'s own. None is closed unrun (D14-s3-78).

    The task starts at the loop's next turn. Upstream starts it at once, and a
    store's load then waits for its disk read; the stub's never waits, so a start
    at once would run the whole load inside the coordinator's constructor."""

    def __init__(self) -> None:
        super().__init__()
        self.runner = asyncio.Runner()
        self.names: list[str] = []
        self.failed: list[str] = []
        self._live: set[asyncio.Task] = set()
        self.timers = Timers()

    def async_create_task(self, coro, name=None, eager_start=True):
        task = self.runner.get_loop().create_task(coro, name=name)
        self.names.append(getattr(coro, "__qualname__", repr(coro)))
        self._live.add(task)
        return task

    def run(self, coro):
        """``coro``'s result; what it spawned has ended by the next :meth:`settle`."""
        return self.runner.run(coro)

    async def _ended(self) -> None:
        from homeassistant.util import dt as dt_util

        deadline = time.monotonic() + SETTLE_S
        while self._live:
            done, _ = await asyncio.wait(self._live, timeout=max(0.0, deadline - time.monotonic()))
            for task in done or set(self._live):
                self._live.discard(task)
                name = f"{dt_util.utcnow().isoformat()} {getattr(task.get_coro(), '__qualname__', task)}"
                if not done:
                    task.cancel()
                    self.failed.append(f"{name}: still running after {SETTLE_S:g} s")
                elif not task.cancelled() and (err := task.exception()) is not None:
                    self.failed.append(f"{name}: {type(err).__name__}: {err}")

    def settle(self) -> None:
        """Run every spawned task to its end, and what those spawn, as an idle loop does."""
        if self._live:
            self.run(self._ended())

    def fire(self, entity_id: str, old, new) -> None:
        """A state change as the state-change tracker delivers it: every listener of
        ``entity_id``, then the work they spawned."""
        from types import SimpleNamespace

        event = SimpleNamespace(data={"entity_id": entity_id, "old_state": old, "new_state": new})
        self._call([action for entity_ids, action in list(getattr(self, "state_listeners", ()))
                    if entity_id in ([entity_ids] if isinstance(entity_ids, str) else entity_ids)], event)

    def ring(self, until: datetime) -> None:
        """Fire each armed timer that falls due by ``until``, in turn and at its own instant."""
        from homeassistant.util import dt as dt_util

        while ready := [timer for timer in self.timers if self.timers.due[id(timer)] <= until]:
            timer = min(ready, key=lambda one: self.timers.due[id(one)])
            due = self.timers.due.pop(id(timer))
            self.timers[:] = [one for one in self.timers if one is not timer]
            dt_util.freeze(due)
            self._call([timer[1]], due)

    def _call(self, actions: list, argument) -> None:
        async def call() -> None:
            for action in actions:
                if asyncio.iscoroutine(result := action(argument)):
                    self.async_create_task(result)

        self.run(call())
        self.settle()


def _spin(clock, seconds: float) -> None:
    """The perturbation: burn ``seconds`` more of ``clock`` on this thread."""
    began = clock()
    while clock() < began + seconds:
        pass
    _INJECTED_CPU[0] += clock() - began


def inject_cost(cm, kind: str | None) -> None:
    """The perturbation: double one cycle's memory peak, in memory.

    Wraps ``_async_update_data`` rather than editing ``coordinator.py`` on
    disk, which a concurrent run in the same tree would import.
    """
    if kind != "memory":  # the cpu and loop arms are spun in run_fixture
        return
    import tracemalloc

    real = cm.HeatPumpOptimizerCoordinator._async_update_data

    async def doubled(self):
        out = await real(self)
        if tracemalloc.is_tracing():
            current, peak = tracemalloc.get_traced_memory()
            ballast = bytearray(max(0, 2 * peak - current))
            del ballast
        return out

    cm.HeatPumpOptimizerCoordinator._async_update_data = doubled


def run_fixture(path: Path, step_minutes: int | None, inject: str | None = None) -> dict:
    import tracemalloc
    from stress import reference_solve  # first: it pins BLAS threads before numpy loads
    from homeassistant.util import dt as dt_util
    from homeassistant.helpers.update_coordinator import UpdateFailed
    from harness import FakeEntry, FakeHass, FakeState
    import heatpump_optimizer as integration
    from heatpump_optimizer import const
    from heatpump_optimizer import coordinator as cm
    import home_download

    fixture = json.loads(path.read_text())
    # The home's own zone, whoever calls: a tool run from a shell carries none (D15-s3-04).
    # The stub's disk is the caller's: what it holds is what this home has stored.
    callers_zone = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = zone = ZoneInfo(fixture.get("time_zone") or "UTC")
    rec = Recording(fixture["states"])
    recorded = fixture["entry"]
    entry = FakeEntry(data=recorded["data"], options=recorded["options"])
    entry.version = recorded.get("version") or entry.version
    entry.minor_version = recorded.get("minor_version") or entry.minor_version
    start = _ts(fixture["window"]["start"])
    end = _ts(fixture["window"]["end"])

    worker = InProcessWorker()
    cm._ensure_worker = lambda: worker
    inject_cost(cm, inject)
    probe = None
    if fixture.get("measure"):  # tools/replay/install_replay.py's figures
        import install_replay

        probe = install_replay.Probe(cm)
    plan = None

    class ReplayHass(Loop, FakeHass):
        """The install's hass."""

    hass = ReplayHass()
    # Home Assistant migrates an older release's entry before it sets it up.
    if not hass.run(integration.async_migrate_entry(hass, entry)):
        raise RuntimeError("the recorded entry is from a newer release than this tree's")
    config = {**entry.data, **entry.options}
    step = timedelta(minutes=step_minutes or int(
        config.get(const.CONF_OPTIMIZATION_INTERVAL, const.DEFAULT_OPTIMIZATION_INTERVAL)))
    # Executor jobs run inline on this thread in the double, so the loop
    # thread's own work is the cycle's thread CPU less theirs.
    _EXEC_CPU[0] = 0.0
    _INJECTED_CPU[0] = 0.0
    _real_exec = hass.async_add_executor_job

    async def _metered_exec(func, *args):
        began_job = time.thread_time()
        try:
            return await _real_exec(func, *args)
        finally:
            _EXEC_CPU[0] += time.thread_time() - began_job

    hass.async_add_executor_job = _metered_exec
    weather_id = config.get(const.CONF_WEATHER_ENTITY)

    async def forecasts(call):
        now = dt_util.now()
        rows = rec.after(weather_id, now)
        out = []
        for h in range(48):
            # Walked in UTC (round-9 D14-s4-01): ``+`` on a zoned clock adds
            # wall time, doubling or dropping a forecast hour on a DST day.
            t = dt_util.as_utc(now) + timedelta(hours=h)
            row = next((r for r in reversed(rows) if r[0] <= t), rows[0] if rows else None)
            if row is None:
                break
            attrs = row[2]
            out.append({"datetime": t.isoformat(),
                        "temperature": attrs.get("temperature"),
                        "wind_speed": attrs.get("wind_speed", 0.0),
                        "precipitation": attrs.get("precipitation", 0.0),
                        "condition": row[1]})
        return {weather_id: {"forecast": out}} if out else {}

    if weather_id:
        hass.services.async_register("weather", "get_forecasts", forecasts)

    price_series = fixture.get("price_series_entity")

    async def build(**kwargs):
        """The coordinator and its entities, as ``async_setup_entry`` builds them;
        a reload passes ``skip_first_solve`` and the last publish as the handover."""
        coord = cm.HeatPumpOptimizerCoordinator(hass, entry, **kwargs)
        entry.runtime_data = coord

        async def no_solar_fetch() -> None:
            # A fixture records no irradiance, and the lane opens no socket: an
            # install on the Open-Meteo source replays with no solar forecast.
            coord._open_meteo = None

        coord._fetch_solar_forecast = no_solar_fetch
        from heatpump_optimizer.price_model import entity_priced

        if not entity_priced(config):
            known_until = max(filter(None, (rec.newest(), end)))
            issued = {_ts(at): price for at, price in fixture.get("issued_prices") or ()}

            async def recorded_prices() -> None:
                rows = fetched_prices(rec, price_series, issued, known_until, dt_util.now())
                if not rows:
                    raise UpdateFailed("the fixture records no price series")
                coord._prices = rows

            coord._fetch_tibber_prices = recorded_prices

        entities: list = []
        for platform in integration.PLATFORM_LIST:
            module = importlib.import_module(f"heatpump_optimizer.{str(platform)}")
            await module.async_setup_entry(hass, entry, entities.extend)
        return coord, entities

    def set_up(**kwargs):
        """``build``, then what it spawned (the store loads, the session restore) to its end."""
        built = hass.run(build(**kwargs))
        hass.settle()
        return built


    table = units_table()
    defaults = thermal_defaults()
    results: dict[str, list[str]] = {
        k: [] for k in
        ("finite", "unit", "state_class", "no_default", "agreement", "cycle")
    }
    total_increasing_ids: set[str] = set()
    pub_series: dict[str, list[float | None]] = {}
    record_keys: dict[str, list[object]] = {}
    inp_series: dict[str, list[float | None]] = {}
    cycles = 0
    # The cycle clock steps in UTC (round-9 D14-s4-02, G3-V2): a fixture's
    # stamps read in its zone would otherwise step by wall time and skip the
    # autumn day's repeated hour.
    t = dt_util.as_utc(start)
    dt_util.freeze(t)  # setup runs at the window's start, as the install's did
    coord, entities = set_up()
    started = time.monotonic()
    reference_solve()  # scipy's first-call costs, thrown away as stress.py does
    ref_cpu = [reference_solve()[1] for _ in range(3)]
    reference_loop()  # the loop ruler warms the adaptive interpreter the same way
    loop_ref_cpu = [reference_loop() for _ in range(3)]
    cycle_cpu: list[float] = []
    loop_cpu: list[float] = []
    injected: list[tuple[float, float]] = []
    peaks: list[int] = []
    traced: set[str] = set()
    recorded_away = list((fixture.get("controls") or {}).get("away") or [])
    away_events = list(recorded_away)
    reloads = list((fixture.get("controls") or {}).get("reloads") or [])
    cold_restarts = cold_restarts_in_window(
        (fixture.get("controls") or {}).get("cold_restarts") or [], start, end)
    cut_open: set[int] = set()  # the cycles before which a restart or a reload fell
    away_seen: list[dict] = []
    cold_seen: list[dict] = []
    last: datetime | None = None  # the cycle before

    def stood(entity_id: str, at: datetime, state: FakeState) -> FakeState:
        state.last_changed = rec.changed[entity_id, at]
        return state

    def deliver(since: datetime, until: datetime) -> None:
        """Each change recorded in ``(since, until]``, at its own instant, to who listens (D14-s3-03),
        and each timer that falls due among them."""
        for entity_id, (at, state, attrs, _reported) in rec.changes(fixture["inputs"], since, until):
            hass.ring(at)
            dt_util.freeze(at)
            new = stood(entity_id, at, FakeState(state, last_updated=at, attributes=attrs))
            old = hass.states.get(entity_id)
            hass.states.set(entity_id, new)
            hass.fire(entity_id, old, new)
        hass.ring(until)

    commanded: str | None = None  # the return time while the owner's command holds away
    while t < end:
        if last is not None:
            deliver(last, t)
        last = t
        dt_util.freeze(t)
        while away_events and _ts(away_events[0][0]) <= t:
            # The owner's command, as the away switch and return-time entity give it.
            _when, active, returns = away_events.pop(0)
            commanded = returns if active else None
            hass.run(coord.async_set_away(active=active, return_time=returns, refresh=False)
                     if active else coord.async_set_away(active=False, refresh=False))
        while reloads and _ts(reloads[0]) <= t:
            # The integration reloaded in process (an options save): the unload
            # hands the last publish to the new entry, which publishes it first.
            reloads.pop(0)
            cut_open.add(cycles)
            coord, entities = set_up(skip_first_solve=True, reload_handover=coord.data)
            # Setup's first refresh publishes without solving; the cycle's own
            # update below is the background solve setup schedules after it.
            coord.data = hass.run(coord._async_update_data())
        readings: list[float] = []
        for entity_id in fixture["inputs"]:
            row = rec.at(entity_id, t)
            if row is None:
                continue
            updated, state, attrs, reported = row
            last_reported = min(t, reported) if reported else updated
            hass.states.set(entity_id, stood(entity_id, updated, FakeState(
                state, last_updated=updated, last_reported=last_reported, attributes=attrs)))
            v = _num(state)
            inp_series.setdefault(entity_id, [None] * cycles)
            inp_series[entity_id].append(v)
            if v is not None:
                readings.append(reading_c(v, attrs.get("unit_of_measurement")))
        for series in inp_series.values():
            if len(series) < cycles + 1:
                series.append(None)
        while cold_restarts and cold_restarts[0] <= t:
            # A cold restart (no unload handover): setup's first refresh reads
            # inputs and publishes the not-run payload; the cycle's own update
            # below is the background solve setup schedules after it.
            cold_restarts.pop(0)
            cut_open.add(cycles)
            coord, entities = set_up(skip_first_solve=True, reload_handover=None)
            first = hass.run(coord._async_update_data())
            coord.data = first
            cold_seen.append({
                "t": t.isoformat(),
                "optimization_status": first.get("optimization_status"),
                "solve_time_ms": first.get("solve_time_ms"),
                "action_mode": (first.get("current_action") or {}).get("mode"),
                "first_solve_pending": "first_solve_pending_since" in first,
                "inputs_read": any((first.get("reading_ok") or {}).values()),
            })
        # Cycle 0 is traced for coverage, odd cycles for memory, even ones
        # timed: a tracer or tracemalloc inside a timed cycle would be timed.
        mode = "trace" if cycles == 0 else ("memory" if cycles % 2 else "cpu")
        if mode == "trace":
            sys.setprofile(lambda frame, event, arg: traced.add(frame.f_code.co_filename)
                           if event == "call" else None)
        elif mode == "memory":
            tracemalloc.start()
        began = time.process_time()
        began_thread, exec_before = time.thread_time(), _EXEC_CPU[0]
        injected_before = _INJECTED_CPU[0]
        try:
            data = hass.run(coord._async_update_data())
            coord.data = data
            coord.last_update_success = True
        except Exception as err:  # noqa: BLE001 - a raise is the observation
            results["cycle"].append(f"{t.isoformat()}: {type(err).__name__}: {err}")
            coord.last_update_success = False
            data = coord.data or {}

        if probe:  # the newest plan, once the coordinator has settled
            plan = install_replay.plan_figures(data, config.get(const.CONF_DHW_WINDOWS, "")) or plan
        away_seen.append({**away_observation(data, t), "commanded_return": commanded})
        action = data.get("current_action") or {}
        records = sweep(entities, action, results["cycle"], t)
        own_loop = (time.thread_time() - began_thread) - (_EXEC_CPU[0] - exec_before)
        # The arm's metric span before this point's spin, less any spin in it.
        clean_span = ((own_loop if inject == "loop" else time.process_time() - began)
                      - (_INJECTED_CPU[0] - injected_before))
        if inject in ("cpu", "loop"):
            # The perturbation: exactly that span again -- the loop thread's
            # own work, or the whole cycle's update, jobs and entity sweep.
            _spin(time.thread_time if inject == "loop" else time.process_time, clean_span)
        if mode == "cpu":
            cycle_cpu.append((time.process_time() - began) * 1000.0)
            loop_cpu.append(((time.thread_time() - began_thread)
                             - (_EXEC_CPU[0] - exec_before)) * 1000.0)
            injected.append((_INJECTED_CPU[0] - injected_before, clean_span))
        elif mode == "memory":
            peaks.append(tracemalloc.get_traced_memory()[1])
            tracemalloc.stop()
        else:
            sys.setprofile(None)
        if cycles % COST_REF_EVERY == COST_REF_EVERY - 1:
            ref_cpu.append(reference_solve()[1])
            loop_ref_cpu.append(reference_loop())
        results["finite"] += inv_finite(records)
        results["unit"] += inv_unit(records, table, coord.currency)
        results["state_class"] += inv_state_class(records)
        results["no_default"] += inv_no_default(records, defaults, readings, config)
        results["agreement"] += [f"{t.isoformat()} {o}" for o in
                                 inv_agreement(records, plan_draws(coord, data, t),
                                               plan_draw_kw(data, t))]
        for r in records:
            if r["available"] and str(r.get("state_class") or "") == "total_increasing":
                total_increasing_ids.add(r["entity_id"])
            if r["entity_id"] in RECORD_KEYS:
                record_keys.setdefault(r["entity_id"], [None] * cycles).append(
                    (r["attributes"] or {}).get(RECORD_KEYS[r["entity_id"]]) if r["available"] else None)
            for key, value in [("state", r["state"])] + list((r["attributes"] or {}).items()):
                label = f"{r['entity_id']}.{key}"
                pub_series.setdefault(label, [None] * cycles)
                pub_series[label].append(_num(value) if r["available"] else None)
        for series in [*pub_series.values(), *record_keys.values()]:
            if len(series) < cycles + 1:
                series.append(None)
        cycles += 1
        hass.settle()
        t += step
    hass.runner.close()
    dt_util.freeze(None)
    dt_util.DEFAULT_TIME_ZONE = callers_zone
    ref_cpu += [reference_solve()[1] for _ in range(3)]
    loop_ref_cpu += [reference_loop() for _ in range(3)]
    results["spawned"] = hass.failed
    spans = home_download.metered_spans({**fixture, "entry": {"data": config}},
                                        [dt_util.as_utc(start) + step * n for n in range(cycles)])
    # The interval open at a restart or a reload is booked by neither coordinator.
    gave = {name: [None if at in cut_open else span[n] for at, span in enumerate(spans, start=1)]
            for n, name in enumerate(BOOKED)}
    compared, waived = booked_pairs(pub_series, gave), booked_waived(config)
    results["booked"] = booked_offenders(compared, waived)
    results["state_class"] += total_increasing_offenders(pub_series, total_increasing_ids)
    results["not_frozen"] = frozen_offenders(pub_series, inp_series, unturned(record_keys))
    results["away"] = away_offenders(
        away_seen, recorded_away, path.name in AWAY_COVERED
    ) + away_coverage_offenders(path.name, recorded_away)
    figures = cost_figures(cycle_cpu, ref_cpu, peaks, loop_cpu, loop_ref_cpu)
    clean = sum(c for _, c in injected)
    share = ({"injected_ratio": round(sum(i for i, _ in injected) / clean, 4)}
             if inject in ("cpu", "loop") and clean > 0 else {})
    ref_ms = sorted(ref_cpu)[len(ref_cpu) // 2]
    # The budget is the job's, graded in main() over every run (``job_cost``).
    results["cycle_cost"] = uncovered_files(traced)
    measured = {} if probe is None else {
        "plan": plan, "read": sorted(probe.read),
        "config": config,
        "held": install_replay.held(probe.solved[-1], config) if probe.solved else {}}
    return {**measured, "fixture": path.name, "cycles": cycles, "entities": len(entities),
            "cost": {**figures, **share, "timed": len(cycle_cpu), "traced": len(peaks),
                     "ref_ms": ref_ms,
                     "loop_ref_ms": sorted(loop_ref_cpu)[len(loop_ref_cpu) // 2]},
            "seconds": round(time.monotonic() - started, 1),
            "results": {k: v[:12] + ([f"... {len(v) - 12} more"] if len(v) > 12 else [])
                        for k, v in results.items()},
            "counts": {k: len(v) for k, v in results.items()},
            "spawned": len(hass.names), "time_zone": str(zone),
            "booked_spans": {name: [len(compared[name]), len(spans)] for name in BOOKED},
            "booked_waived": waived,
            "away": away_seen,
            "cold_restarts": cold_seen,
            # In the window, after its last cycle: no cycle was left to replay them at.
            "cold_restarts_not_replayed": [at.isoformat() for at in cold_restarts]}


def away_observation(data: dict, t: datetime) -> dict:
    """One cycle's away view and the space heating its plan buys."""
    from heatpump_optimizer import plan_rows  # the tree under replay's own

    schedule = plan_rows.schedule_rows(plan_rows.horizon_of(data))
    step_h = 0.25
    if len(schedule) > 1:
        step_h = (_ts(schedule[1]["time"]) - _ts(schedule[0]["time"])).total_seconds() / 3600
    return {"t": t.isoformat(), "active": bool(data.get("away_active")),
            "recovery": bool(data.get("away_recovery_active")),
            "target": data.get("away_target_temperature"),
            "floor": data.get("min_temperature"),
            "override": bool(data.get("away_override_active")),
            "space_kwh": round(sum(float(r.get("power") or 0.0) for r in schedule) * step_h, 2),
            "space_slots": sum(1 for r in schedule if float(r.get("power") or 0.0) > 0.1),
            "room_min": min((r["room_temp"] for r in schedule), default=None),
            "horizon_h": round(len(schedule) * step_h, 2)}


def _plan_step(data: dict, t: datetime) -> tuple[float, float] | None:
    """(space, DHW) kW of the plan's step covering ``t``: space from the
    current action, DHW from the plan's own DHW forecast -- not the action's
    ``dhw_power``, which is what the published power reads."""
    from heatpump_optimizer import plan_rows  # the tree under replay's own

    forecast = plan_rows.dhw_forecast(plan_rows.horizon_of(data))
    dhw = 0.0
    for row in forecast:
        start = _ts(row.get("t"))
        if start is not None and start <= t:
            dhw = float(row.get("dhw_power") or 0.0)
    action = data.get("current_action") or {}
    if "power" not in action:
        return None
    return float(action.get("power") or 0.0), dhw


def plan_draws(coord, data: dict, t: datetime) -> bool | None:
    """Whether the plan's step covering ``t`` runs the pump, by the optimizer's
    own helper -- the same call ``_build_result`` makes for its on schedule."""
    step = _plan_step(data, t)
    if step is None:
        return None
    from heatpump_optimizer.optimizer import HeatPumpOptimizer  # the tree under replay's own

    optimizer = HeatPumpOptimizer(coord._thermal_model, coord._opt_config)
    return bool(optimizer._power_to_heat_pump_schedule([step[0]], [step[1]])[0])


def plan_draw_kw(data: dict, t: datetime) -> float | None:
    step = _plan_step(data, t)
    return None if step is None else step[0] + step[1]


def sweep(entities: list, action: dict, errors: list[str], t: datetime) -> list[dict]:
    records = []
    for e in entities:
        entity_id = getattr(e, "entity_id", None) or getattr(e, "_attr_unique_id", repr(e))
        try:
            available = bool(e.available)
            if entity_id.startswith("climate."):
                state = e.hvac_mode
                attrs = dict(e.extra_state_attributes or {})
                attrs.update({"hvac_action": e.hvac_action,
                              "current_temperature": e.native_current_temperature,
                              "target_temperature": e.native_target_temperature,
                              # Not published: the value the climate entity is
                              # judged against, carried under a private key.
                              "_heat_pump_on": action.get("heat_pump_on")})
                unit = None
            elif hasattr(e, "native_value"):
                state = e.native_value
                attrs = dict(getattr(e, "extra_state_attributes", None) or {})
                unit = getattr(e, "native_unit_of_measurement", None)
            elif hasattr(e, "is_on"):
                state = e.is_on
                attrs = dict(getattr(e, "extra_state_attributes", None) or {})
                unit = None
            else:
                continue
            if isinstance(state, datetime):
                state = state.isoformat()
            records.append({
                "entity_id": entity_id,
                "key": getattr(e, "_attr_translation_key", None)
                or getattr(e, "translation_key", None),
                "available": available,
                "state": state,
                "attributes": attrs,
                "device_class": getattr(e, "device_class", None)
                or getattr(e, "_attr_device_class", None),
                "state_class": getattr(e, "state_class", None)
                or getattr(e, "_attr_state_class", None),
                "unit": unit,
                "options": getattr(e, "options", None) or getattr(e, "_attr_options", None),
            })
        except Exception as err:  # noqa: BLE001 - a raise is the observation
            errors.append(f"{t.isoformat()} {entity_id}: {type(err).__name__}: {err}")
    return records


# --- the driver ---------------------------------------------------------------


def child_env(tz: str) -> dict[str, str]:
    """A replay interpreter's environment: the stub, the zone, BLAS on one thread."""
    env = {**os.environ, "HASTUB_TZ": tz,
           "PYTHONPATH": os.pathsep.join(
               [str(ROOT / "tests" / "hastub"), os.environ.get("PYTHONPATH", "")])}
    for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
        env.setdefault(var, "1")
    return env


def replay_one(R, path: Path, step_minutes: int | None, inject: str | None,
               label_suffix: str = "") -> dict | None:
    """One fixture in its own interpreter, BLAS pinned to one thread."""
    env = child_env(json.loads(path.read_text()).get("time_zone") or "UTC")
    cmd = [sys.executable, str(Path(__file__).resolve()), "--one", str(path)]
    if step_minutes:
        cmd += ["--step-minutes", str(step_minutes)]
    if inject:
        cmd += ["--inject-cost", inject]
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env, cwd=ROOT)
    line = next((ln for ln in proc.stdout.splitlines() if ln.startswith(MARK)), None)
    suffix = f" ({inject} doubled)" if inject else (f" ({label_suffix})" if label_suffix else "")
    label = f"{path.name}: the replay ran to the end{suffix}"
    if not R.check(label, line is not None,
                   f"rc={proc.returncode}: {proc.stderr.strip()[-600:]}"):
        return None
    return json.loads(line[len(MARK):])


# --- P10 (#1658): model kernels stay off the event loop ---------------------
#
# Home Assistant runs the update cycle and every entity property read on the
# event loop, and gives CPU work no boundary by default; seven rounds found
# the class again (#199, #290, #783, #1337, #1399, #1658 twice). The rule this
# barrier holds: on a replayed day, a model kernel called in this interpreter
# outside ``process_worker.run_worker`` is zero. Counts, not time: no BLAS or
# load dependence, so an instance present when a budget is recorded is still
# seen (the ``loop_cpu_ratio`` gap). A kernel is every public
# ``ThermalModel.simulate_*`` method (derived, not listed) and the sysid
# experiment's CPU entry points; each call is counted once, at its outermost
# kernel, and attributed to the route it ran on. FakeHass runs an executor job
# inline, so the thread-local flags below see the route it was handed to.

#: The sysid experiment's CPU: the fit and the step-time sizing and gate.
SYSID_KERNELS = ("identify", "identify_slab", "_size_step_power", "_unadoptable")
#: The arms: ``base`` is the tree as it is; ``fallback`` makes the process
#: route unusable (the #511 degrade, whose work must land on the executor,
#: never the loop); ``sysid`` arms an experiment on the replayed night;
#: ``away`` holds the set_away override with a return ahead and the house
#: below its recovery target (D14-s1-01: the recovery estimate); ``learner``
#: opens the space-heating learners' gates, which the DHW-only fixture keeps
#: shut, so the interval replay runs; ``whatif`` replays the recorded day,
#: whose steady plan prices the fuse advisor's what-if reference days
#: (``whatif.reference_days``), a seam the DHW-only day never reaches
#: (D14-s3-03). It starts past its first plan, whose cycle runs no what-if, so
#: half an hour (one cycle at the 30-minute step) reaches the seam. Each arm:
#: (fixture, hours replayed).
_SYNTHETIC = "synthetic-dhw-only.json"
KERNEL_ARMS = {"base": (_SYNTHETIC, 3.0), "fallback": (_SYNTHETIC, 3.0),
               "sysid": (_SYNTHETIC, 6.0), "away": (_SYNTHETIC, 3.0),
               "learner": (_SYNTHETIC, 3.0),
               "whatif": ("install-away.json", 0.5)}


def kernel_routes(arm: str, fixture: str, hours: float) -> dict:
    """Kernel calls per route over ``hours`` of ``fixture``'s day, in this process."""
    from collections import Counter
    from contextvars import ContextVar

    import harness
    from heatpump_optimizer import coordinator as cm
    from heatpump_optimizer import process_worker as pw
    from heatpump_optimizer import sysid
    from heatpump_optimizer import thermal_model as tm

    flags: ContextVar[dict] = ContextVar("flags", default={})

    class _Flags:
        """The route's flags, by context: a thread the solver starts takes its starter's (``lockstep``)."""
        def __getattr__(self, name):
            try:
                return flags.get()[name]
            except KeyError:
                raise AttributeError(name) from None

        def __setattr__(self, name, value):
            flags.set({**flags.get(), name: value})

    tl = _Flags()
    counts: Counter = Counter()
    sites: Counter = Counter()
    worker_sites: Counter = Counter()

    def site() -> str:
        f = sys._getframe(2)
        while f is not None:
            fn = f.f_code.co_filename.replace("\\", "/")
            if "/heatpump_optimizer/" in fn and not fn.endswith(("thermal_model.py", "sysid.py")):
                return f"{Path(fn).name}:{f.f_code.co_name}"
            f = f.f_back
        return "?"

    def callers() -> set[str]:
        # Every package frame below the kernel: the parent's frames stay on
        # this stack through the in-process worker, so a job shipped by name
        # (``_replay_step``) still names the function that handed it over.
        out, f = set(), sys._getframe(2)
        while f is not None:
            fn = f.f_code.co_filename.replace("\\", "/")
            if "/heatpump_optimizer/" in fn:
                out.add(f"{Path(fn).name}:{f.f_code.co_name}")
            f = f.f_back
        return out

    def counted(real):
        def wrap(*a, **k):
            if not getattr(tl, "inside", 0):
                route = ("worker" if getattr(tl, "worker", 0)
                         else "executor" if getattr(tl, "executor", 0) else "loop")
                counts[route] += 1
                counts[f"{route}:{real.__name__}"] += 1
                if route != "worker":
                    sites[f"{route} {site()} {real.__name__}"] += 1
                else:  # the arm's witness that it reached its seam
                    worker_sites.update(callers())
            tl.inside = getattr(tl, "inside", 0) + 1
            try:
                return real(*a, **k)
            finally:
                tl.inside -= 1
        return wrap

    def flagged(name, real):
        def wrap(*a, **k):
            setattr(tl, name, getattr(tl, name, 0) + 1)
            try:
                return real(*a, **k)
            finally:
                setattr(tl, name, getattr(tl, name) - 1)
        return wrap

    kernels = [(tm.ThermalModel, n) for n in dir(tm.ThermalModel) if n.startswith("simulate_")]
    kernels += [(sysid.SystemIdentification, n) for n in SYSID_KERNELS]
    for owner, name in kernels:
        setattr(owner, name, counted(getattr(owner, name)))
    pw.run_worker = flagged("worker", pw.run_worker)
    real_ex = harness.FakeHass.async_add_executor_job

    async def executor(self, func, *args):
        tl.executor = getattr(tl, "executor", 0) + 1
        try:
            return await real_ex(self, func, *args)
        finally:
            tl.executor -= 1

    harness.FakeHass.async_add_executor_job = executor
    if arm == "fallback":
        async def unusable(hass, fn, *args):
            raise cm.ProcessWorkerUnavailable("forced by the P10 fallback arm")

        cm._await_process = unusable
    elif arm == "sysid":
        # The night's own gates (the window, cheap prices, a thawed learner, a
        # mode that heats, the comfort excursion) are the experiment's
        # business, not this arm's: forced open, so the fit is reached. The
        # fixture's pump sits in hot-water-only mode, so the mode gate opens
        # for the experiment alone and the plan keeps its own (and its cost).
        from heatpump_optimizer import pump_signals

        blocked = pump_signals.PumpSignals.space_blocked
        pump_signals.PumpSignals.space_blocked = property(
            lambda self: not getattr(tl, "sysid", 0) and blocked.fget(self))
        real_run = cm.HeatPumpOptimizerCoordinator._run_system_identification

        if asyncio.iscoroutinefunction(real_run):
            async def run_sysid(self, prices):
                tl.sysid = 1
                try:
                    return await real_run(self, prices)
                finally:
                    tl.sysid = 0
        else:  # the tree before #1658 stepped the experiment synchronously
            def run_sysid(self, prices):
                tl.sysid = 1
                try:
                    return real_run(self, prices)
                finally:
                    tl.sysid = 0

        cm.HeatPumpOptimizerCoordinator._run_system_identification = run_sysid
        sysid.SystemIdentification.conditions_met = lambda self, *a, **k: (True, "ready")
        sysid.SystemIdentification._over_excursion = lambda self, room: False
        cm.HeatPumpOptimizerCoordinator._learning_frozen = lambda self, *a, **k: None
        real_update = cm.HeatPumpOptimizerCoordinator._async_update_data

        async def armed(self):
            if self._sysid.phase == sysid.PHASE_IDLE:
                self._sysid.config.min_days_between_runs = 0.0
                self._sysid.arm(cm.dt_util.now(), plant=self._thermal_params)
            out = await real_update(self)
            counts[f"phase:{self._sysid.phase}"] = 1
            if self._sysid.phase == sysid.PHASE_ABORTED:
                counts[f"why:{self._sysid.result.reason}"] = 1
            return out

        cm.HeatPumpOptimizerCoordinator._async_update_data = armed
    elif arm == "away":
        # The set_away override with a return 12 h out, and a house 2 K below
        # what recovery must reach (the fixture's sits above its comfort): the
        # override and the recovery target are the away module's own inputs,
        # so the solve's comfort is untouched.
        from heatpump_optimizer import away as away_mode

        away_mode.expire_override = lambda active, ret, now: (True, now + timedelta(hours=12))
        real_resolve = away_mode.resolve

        def resolve(config, **kw):
            orig = kw["comfort_at"]
            kw["comfort_at"] = lambda t: orig(t) + 2.0
            return real_resolve(config, **kw)

        away_mode.resolve = resolve
    elif arm == "learner":
        # The learners' own gates (a frozen input, no trustworthy interval
        # power on a DHW-only day) are their business, not this arm's.
        cm.HeatPumpOptimizerCoordinator._learning_frozen = lambda self, *a, **k: None
        cm.HeatPumpOptimizerCoordinator._interval_space_power = lambda self: 3.0
    elif arm == "whatif":
        cm.solve_gate.SolveGate = functools.partial(cm.solve_gate.SolveGate, landed=True)
    src = json.loads((FIXTURES / fixture).read_text())
    start = datetime.fromisoformat(src["window"]["start"])
    src["window"]["end"] = (start + timedelta(hours=hours)).isoformat()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "day.json"
        path.write_text(json.dumps(src))
        with contextlib.redirect_stdout(io.StringIO()):
            run = run_fixture(path, 30)
    return {"arm": arm, "cycles": run["cycles"], "counts": dict(counts),
            "sites": dict(sites.most_common(8)), "worker_sites": dict(worker_sites)}


def kernel_checks(arms: tuple[str, ...] = tuple(KERNEL_ARMS)) -> list[tuple[str, bool, str]]:
    """Each arm in its own interpreter (patches never leak), run side by side;
    ``arms`` narrows the run to those arms' checks (``--kernel-checks``)."""
    def tz(fixture):
        return json.loads((FIXTURES / fixture).read_text()).get("time_zone") or "UTC"

    procs = {arm: subprocess.Popen(
        [sys.executable, str(Path(__file__).resolve()), "--kernels", arm],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        env=child_env(tz(KERNEL_ARMS[arm][0])), cwd=ROOT) for arm in arms}
    runs: dict[str, dict | None] = {}
    for arm, proc in procs.items():
        out, err = proc.communicate()
        line = next((ln for ln in out.splitlines() if ln.startswith(MARK)), None)
        runs[arm] = None if line is None else json.loads(line[len(MARK):])
        if line is None:
            print(f"  P10 arm {arm}: rc={proc.returncode}: {err.strip()[-600:]}")
    verdicts = kernel_verdicts(runs)
    return [verdicts[arm] for arm in arms]


def kernel_verdicts(runs: dict[str, dict | None]) -> dict[str, tuple[str, bool, str]]:
    """The P10 barrier over the arms' counts (``None``: the arm did not run), by arm."""
    def got(arm, key):
        return ((runs.get(arm) or {}).get("counts") or {}).get(key, 0)

    def detail(arm):
        run = runs.get(arm)
        return "did not run" if run is None else f"{run['counts']} {run['sites']}"

    def reached(arm, seam):
        # The worker witness: a seam the arm never drives reads green on
        # any route, so an arm whose scenario stopped reaching it is red.
        run = runs.get(arm) or {}
        return seam in (run.get("worker_sites") or {}) or any(
            k.split(" ")[1] == seam for k in run.get("sites") or {})

    return {
        "base": (
            "P10: on a replayed day no model kernel runs on the event loop or an "
            "executor thread; every one runs in the process worker",
            runs.get("base") is not None and got("base", "worker") > 0
            and got("base", "loop") == 0 and got("base", "executor") == 0,
            detail("base")),
        "fallback": (
            "P10: with the process route unusable the kernels land on the executor "
            "(the #511 trade, counted), never on the loop",
            runs.get("fallback") is not None and got("fallback", "executor") > 0
            and got("fallback", "loop") == 0,
            detail("fallback")),
        "sysid": (
            "P10: an armed system identification sizes, gates and fits its night "
            "in the process worker, never on the loop",
            runs.get("sysid") is not None and got("sysid", "phase:done") == 1
            and got("sysid", "loop") == 0 and got("sysid", "executor") == 0
            and got("sysid", "worker:identify") + got("sysid", "worker:identify_slab") > 0,
            detail("sysid")),
        "away": (
            "P10: an away override's recovery estimate simulates the ramp in the "
            "process worker, never on the loop (D14-s1-01)",
            reached("away", "away.py:estimate_recovery_hours")
            and got("away", "loop") == 0 and got("away", "executor") == 0,
            detail("away")),
        "learner": (
            "P10: the space-heating learners replay the elapsed interval in the "
            "process worker, never on the loop",
            reached("learner", "thermal_learning.py:_replay_interval")
            and got("learner", "loop") == 0 and got("learner", "executor") == 0,
            detail("learner")),
        "whatif": (
            "P10: the fuse advisor's what-if prices its reference days in the "
            "process worker, never on the loop (D14-s3-03)",
            reached("whatif", "whatif.py:reference_days")
            and got("whatif", "loop") == 0 and got("whatif", "executor") == 0,
            detail("whatif")),
    }


#: Calls on the event-loop thread per cycle, Python's and C's, over the first
#: ``LOOP_CALL_HOURS`` of the synthetic day after its first cycle.
#: ``loop_cpu_ratio`` is a clock: it moves with the runner's image, and its band
#: lets a creep of a few percent a release through. A count does neither.
LOOP_CALL_HOURS = 6.0
#: Per Python version, since each counts its built-ins differently: the count
#: recorded, and v12.0.0's. This lane runs 3.13, the fast lane 3.14.
LOOP_CALLS = {"3.13": (66068.3, 68253.6), "3.14": (61029.4, 63571.6)}
#: What a count may read over the recorded one, as a share of it.
LOOP_CALLS_SLACK = 0.02


def loop_calls() -> dict:
    """The profiler's call count inside each cycle's loop span, in this process.

    The span is ``loop_cpu_ratio``'s: the update and the entity sweep, paused
    across every executor job, which the double runs inline on this thread.
    """
    import cProfile
    import pstats
    import types

    import harness

    prof, on, cycles = cProfile.Profile(), [False], [0]

    def switch(to: bool) -> None:
        (prof.enable if to else prof.disable)()
        on[0] = to

    def off_loop(func):
        def run(*args):
            was = on[0]
            if was:
                switch(False)
            try:
                return func(*args)
            finally:
                if was:
                    switch(True)
        return run

    def span(func):
        def run(*args, **kwargs):
            if not cycles[0]:  # the first cycle fills what later ones keep, and is traced
                return func(*args, **kwargs)
            switch(True)
            try:
                return func(*args, **kwargs)
            finally:
                switch(False)
        return run

    real_job = harness.FakeHass.async_add_executor_job

    async def job(self, func, *args):
        return await real_job(self, off_loop(func), *args)

    plain_run, counted_run, counted_sweep = asyncio.run, span(asyncio.run), span(sweep)

    def run(coro, *args, **kwargs):
        cycle = getattr(coro, "__name__", "").startswith("_async_update_data")
        return (counted_run if cycle else plain_run)(coro, *args, **kwargs)

    def swept(*args, **kwargs):
        try:
            return counted_sweep(*args, **kwargs)
        finally:
            cycles[0] += 1

    harness.FakeHass.async_add_executor_job = job
    globals().update(asyncio=types.SimpleNamespace(**{**vars(asyncio), "run": run}), sweep=swept)
    src = json.loads((FIXTURES / _SYNTHETIC).read_text())
    start = datetime.fromisoformat(src["window"]["start"])
    src["window"]["end"] = (start + timedelta(hours=LOOP_CALL_HOURS)).isoformat()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "day.json"
        path.write_text(json.dumps(src))
        with contextlib.redirect_stdout(io.StringIO()):
            run_fixture(path, 30)
    return {"cycles": cycles[0] - 1, "calls": round(pstats.Stats(prof).total_calls / (cycles[0] - 1), 1)}


def loop_calls_check() -> tuple[str, bool, str]:
    """``loop_calls`` in its own interpreter, against ``LOOP_CALLS``."""
    zone = json.loads((FIXTURES / _SYNTHETIC).read_text()).get("time_zone") or "UTC"
    proc = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--loop-calls"],
                          capture_output=True, text=True, cwd=ROOT, env=child_env(zone))
    line = next((ln for ln in proc.stdout.splitlines() if ln.startswith(MARK)), None)
    calls = json.loads(line[len(MARK):])["calls"] if line else 0.0
    version = "{}.{}".format(*sys.version_info)
    recorded, v12 = LOOP_CALLS.get(version, (0.0, 0.0))
    return (f"a cycle's calls on the event loop are within {LOOP_CALLS_SLACK:.0%} of the count recorded, "
            "and v12.0.0's are over",
            0.5 * recorded < calls <= (1.0 + LOOP_CALLS_SLACK) * recorded < v12,
            f"{calls} a cycle on Python {version}, recorded {recorded}, v12.0.0 {v12}"
            if line else proc.stderr.strip()[-600:])


def cpu_spike_only(offenders: list[str]) -> bool:
    """True when every clean offender is a cpu_ratio or loop_cpu_ratio ceiling overrun."""
    return bool(offenders) and all(
        o.startswith(("cpu_ratio ", "loop_cpu_ratio ")) and " over its budget " in o
        for o in offenders)


def arms_detected(hots: dict[str, dict], graded_arms: dict[str, list[str]]) -> bool:
    """True when every present doubled arm fired over budget on its metric."""
    for kind, key in (("cpu", "cpu_ratio"), ("memory", "peak_kib"),
                      ("loop", "loop_cpu_ratio")):
        if kind not in hots:
            return False
        offenders = graded_arms.get(kind, [])
        if not any(o.startswith(f"{key} ") and "over its budget" in o for o in offenders):
            return False
        if kind != "memory" and short_doubling(hots[kind]["cost"].get("injected_ratio", float("nan"))):
            return False
    return True


def should_confirm_cpu_spike(name: str, out: dict, hots: dict[str, dict],
                             graded: dict) -> bool:
    """True when only a clean CPU/loop ceiling spike failed and arms still detect."""
    if name in COST_ARMS_SKIPPED:
        return False
    if not (out.get("cycles", 0) > 0 and out.get("entities", 0) > 0):
        return False
    if any(out.get("results", {}).values()):
        return False
    return cpu_spike_only(graded["clean"]) and arms_detected(hots, graded["arms"])


def grade_ran(R, ran: list[tuple[Path, dict, dict[str, dict]]], remeasure=None) -> None:
    """Grade every fixture the lane replayed on the job's rulers (``job_cost``).
    Print grading lines and check clean runs within budget and doubled arms over it.
    Confirm a single clean CPU/loop ceiling spike once (never loops)."""
    rulers = job_rulers([r["cost"] for _, out, hots in ran for r in (out, *hots.values())]) \
        if ran else (float("nan"), float("nan"))
    final = list(ran)
    if remeasure is not None:
        changed = False
        for idx, (path, out, hots) in enumerate(final):
            initial = job_cost(path.name, out["cost"], {k: h["cost"] for k, h in hots.items()},
                               rulers)
            if should_confirm_cpu_spike(path.name, out, hots, initial):
                print(f"  {path.name}: CPU/loop ceiling spike ({' | '.join(initial['clean'])}); "
                      "confirming with 1x re-measure")
                confirm = remeasure(path)
                if confirm is not None:
                    print(f"  {confirm['cycles']} cycles over {confirm['entities']} entities "
                          f"in {confirm.get('seconds', '?')} s; cost {confirm['cost']}")
                    final[idx] = (path, confirm, hots)
                    changed = True
        if changed:
            rulers = job_rulers([r["cost"] for _, out, hots in final for r in (out, *hots.values())])
    for path, out, hots in final:
        R.section(f"graded {path.name}")
        graded = job_cost(path.name, out["cost"], {k: h["cost"] for k, h in hots.items()},
                          rulers)
        for line in graded["lines"]:
            print(f"  {line}")
        out["results"]["cycle_cost"] += graded["clean"]
        out["counts"]["cycle_cost"] = len(out["results"]["cycle_cost"])
        R.check(f"{path.name}: at least one cycle and one entity",
                out["cycles"] > 0 and out["entities"] > 0, str(out["cycles"]))
        for name, offenders in out["results"].items():
            R.check(f"{path.name}: {name}", not offenders,
                    f"{out['counts'][name]} offender(s): " + " | ".join(offenders[:6]))
        for kind, key in (("cpu", "cpu_ratio"), ("memory", "peak_kib"),
                          ("loop", "loop_cpu_ratio")):
            if kind not in hots:
                continue
            hot, offenders = hots[kind], graded["arms"][kind]
            fired = [o for o in offenders if o.startswith(f"{key} ") and "over its budget" in o]
            R.check(f"{path.name}: cycle_cost sees a doubled cycle {kind}", bool(fired),
                    f"{key} {hot['cost'][key]} against clean {out['cost'][key]}: "
                    + " | ".join(offenders[:3]))
            if kind != "memory":
                short = short_doubling(hot["cost"].get("injected_ratio", float("nan")))
                R.check(f"{path.name}: the {kind} arm doubles the whole span {key} times",
                        not short, " | ".join(short))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--fixture", action="append", type=Path)
    ap.add_argument("--step-minutes", type=int)
    ap.add_argument("--one", type=Path, help=argparse.SUPPRESS)
    ap.add_argument("--inject-cost", choices=("cpu", "memory", "loop"), help=argparse.SUPPRESS)
    ap.add_argument("--kernels", choices=tuple(KERNEL_ARMS), help=argparse.SUPPRESS)
    ap.add_argument("--kernel-checks", nargs="+", choices=tuple(KERNEL_ARMS), metavar="ARM",
                    help="run only these P10 arms' checks; rc 1 when one fails")
    ap.add_argument("--loop-calls", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args(argv)

    if args.loop_calls:
        print(MARK + json.dumps(loop_calls()))
        return 0

    if args.kernel_checks:
        verdicts = kernel_checks(tuple(args.kernel_checks))
        for name, ok, detail in verdicts:
            print(f"{'ok  ' if ok else 'FAIL'} {name}  [{detail}]")
        return 0 if all(ok for _, ok, _ in verdicts) else 1

    if args.kernels:
        print(MARK + json.dumps(kernel_routes(args.kernels, *KERNEL_ARMS[args.kernels])))
        return 0

    if args.one:
        print(MARK + json.dumps(run_fixture(args.one, args.step_minutes, args.inject_cost)))
        return 0

    from harness import Results

    R = Results("Replay: recorded days through the real coordinator")
    began = time.monotonic()
    paths = args.fixture or sorted(FIXTURES.glob("*.json"))
    R.check("at least one fixture", bool(paths), str(FIXTURES))

    R.section("controls: each invariant fires on bad data and not on good")
    for name, ok, detail in controls():
        R.check(name, ok, detail)

    R.section("sanitising: the export's rules and nightly_ha's A10 rule")
    for name, ok, detail in sanitiser_checks(paths):
        R.check(name, ok, detail)
    name, ok, detail = synthetic_reproduces()
    R.check("the synthetic fixture is what synthesize.py + export.py write", ok, detail)

    R.section("the event loop's calls a cycle")
    R.check(*loop_calls_check())

    perturbed: list[str] = []
    ran: list[tuple[Path, dict, dict[str, dict]]] = []
    for path in paths:
        R.section(f"replay {path.name}")
        out = replay_one(R, path, args.step_minutes, None)
        if out is None:
            continue
        print(f"  {out['cycles']} cycles over {out['entities']} entities "
              f"in {out['seconds']} s; cost {out['cost']}")
        print(f"  booked compared over [spans, of] {out['booked_spans']}; not judged: {out['booked_waived'] or 'none'}")
        print(f"  record: {path.name} " + " ".join(
            f"{k}={math.sqrt(COST_DETECTION) * out['cost'][k]:.4g}"
            for k in ("cpu_ratio", "peak_kib", "loop_cpu_ratio")))
        # The perturbation, every night: a doubled cycle must be over budget.
        hots: dict[str, dict] = {}
        if path.name in COST_ARMS_SKIPPED:
            print(f"  doubled arms not run: {COST_ARMS_SKIPPED[path.name]}")
        else:
            perturbed.append(path.name)
            for kind in ("cpu", "memory", "loop"):
                hot = replay_one(R, path, args.step_minutes, kind)
                if hot is not None:
                    print(f"  {kind} doubled: cost {hot['cost']}")
                    hots[kind] = hot
        ran.append((path, out, hots))
    grade_ran(R, ran, remeasure=lambda p: replay_one(R, p, args.step_minutes, None, "confirmation"))
    # The arms prove the instrument sees a doubling: the skip list names only
    # committed fixtures and leaves at least one to them, so the full lane
    # (nightly, and every pull request that reaches it) always runs them.
    committed = {f.name for f in FIXTURES.glob("*.json")}
    wrong = away_covered_offenders(AWAY_COVERED, committed)
    R.check("AWAY_COVERED names committed fixtures", not wrong, " | ".join(wrong))
    wrong = arms_skip_offenders(set(COST_ARMS_SKIPPED), committed)
    R.check("the doubled-cost arms are skipped on committed fixtures only, never all",
            not wrong, " | ".join(wrong) + f"; this run perturbed {perturbed}")
    wall_s = time.monotonic() - began
    print(f"\nreplay lane wall time {wall_s:.1f} s")
    cap = replay_timeout_minutes(REPLAY_WORKFLOW.read_text())
    wrong = headroom_offenders(wall_s, cap)
    R.check("lane wall time within the pull-request replay job's headroom", not wrong,
            " | ".join(wrong) or f"{wall_s:.1f} s under timeout-minutes {cap}")
    return R.close("replay checks")


if __name__ == "__main__":
    sys.exit(main())
