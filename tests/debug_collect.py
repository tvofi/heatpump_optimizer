#!/usr/bin/env python3
"""The debug collector's guards, driven without the feature suite (#1939).

tests/features.py already runs this behaviour at the end of a suite whose
baseline is red on this host (R9-F2.1 P3). Its recorded cost, with every
other driver importing the package, exceeds the mutation job's 35-minute pin
budget. CI's pin drive therefore started none of the new sites (run 37473761833:
"52 not started for --budget-minutes"). This script is the driver that kills
them: one check per guard, on the production functions.

    PYTHONPATH=tests/hastub python3 tests/debug_collect.py
"""
from __future__ import annotations

import asyncio
import json
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import homeassistant.helpers.storage as storage
from homeassistant.exceptions import ServiceValidationError
from homeassistant.util import dt as dt_util
from harness import FakeCoordinator, FakeEntry, FakeHass, Results
from heatpump_optimizer import button as button_mod
from heatpump_optimizer import debugger
from heatpump_optimizer.const import CONF_DEBUG_COLLECT, DOMAIN, LOCATION_KEYS
from heatpump_optimizer.store_schema import (
    Domain,
    _scalar_domain,
    admitted,
    stored_fields,
)

R = Results("debug collection guards (#1939)")
T0 = datetime(2026, 1, 12, tzinfo=timezone.utc)
NEEDS = {"t"}


class _Coord:
    """A coordinator stand-in the collector can key a weak reference on."""

    def __init__(self, **kw):
        self.accuracy = type("A", (), {"samples": []})()
        self.solve_failures = 0
        self.price_rows = 0
        self.optimization_running = False
        self.data = None
        self.integration_version = None
        for key, value in kw.items():
            setattr(self, key, value)


def _coord(**kw):
    return _Coord(**kw)


def _collector():
    spawned: list = []

    def spawn(coro):
        spawned.append(coro)
        coro.close()

    return debugger.DebugCollector(FakeHass(), "dbg", spawn), spawned


def _row(**extra):
    return {"t": T0.isoformat(), "mode": "auto", **extra}


# -- wire, row, repair -------------------------------------------------------
R.check(
    "the debug store opens at version 1",
    debugger.DEBUG_STORE_VERSION == 1
    and debugger._store(FakeHass(), "dbg")._major == 1,
)
when = datetime(2026, 1, 12, 3, 4, tzinfo=timezone.utc)
R.check(
    "a datetime in a payload is its ISO text, and a set is a list",
    json.loads(debugger._dumps(when)) == when.isoformat()
    and json.loads(debugger._dumps({1})) == [1]
    and json.loads(debugger._dumps(Path("x"))) == "x",
)


def _reject_nonfinite(tok):
    raise ValueError(f"non-finite token {tok}")


_nf_raw = debugger._dumps({
    "peak_threshold_kw": float("inf"),
    "free_headroom_threshold_kw": float("-inf"),
    "bad_nan": float("nan"),
    "nested": [1.5, float("inf"), {"x": float("-inf")}],
    "ok": 2.0,
})
try:
    _nf_loaded = json.loads(_nf_raw, parse_constant=_reject_nonfinite)
except ValueError as _nf_err:
    _nf_loaded = str(_nf_err)
_nf_parsed_old = debugger._parsed(
    '{"peak_threshold_kw": Infinity, "free_headroom_threshold_kw": -Infinity, "x": NaN, "ok": 2.0}'
)
R.check(
    "#4466: debugger._dumps and _parsed map non-finite floats to None so strict JSON accepts them",
    _nf_loaded == {
        "peak_threshold_kw": None,
        "free_headroom_threshold_kw": None,
        "bad_nan": None,
        "nested": [1.5, None, {"x": None}],
        "ok": 2.0,
    }
    and _nf_parsed_old == {
        "peak_threshold_kw": None,
        "free_headroom_threshold_kw": None,
        "x": None,
        "ok": 2.0,
    },
    f"raw={_nf_raw!r} loaded={_nf_loaded!r} parsed_old={_nf_parsed_old!r}",
)
bare = debugger.cycle_row(_coord(), {"mode": "auto"}, T0, None)
R.check(
    "a cycle row omits fields the cycle did not carry",
    bare == {"t": T0.isoformat(), "mode": "auto", "solve_failures": 0, "prices_rows": 0},
    str(bare),
)
stamped = debugger.cycle_row(_coord(integration_version="7.0.0"), {"mode": "auto"}, T0, None)
R.check(
    "a cycle row carries the release that wrote it, and the debug store admits it (#2209)",
    stamped.get("version") == "7.0.0"
    and debugger._repair({**stamped}, "rows", NEEDS) == stamped
    and debugger._repair({**stamped, "version": 7}, "rows", NEEDS) is None,
    str(stamped),
)
good = _row(prices_rows=5)
R.check(
    "a stored row inside its domain is kept, and one outside it is dropped",
    debugger._repair(good, "rows", NEEDS) == good
    and debugger._repair({**good, "prices_rows": -1}, "rows", NEEDS) is None
    and debugger._repair(_row(), "rows", NEEDS) is not None,
)
R.check(
    "a row whose only field is its stamp is inside the domain",
    debugger._repair({"t": T0.isoformat()}, "rows", NEEDS) == {"t": T0.isoformat()},
)
R.check(
    "a row whose stamp does not parse is dropped",
    debugger._repair({"t": "nope", "mode": "auto"}, "rows", NEEDS) is None,
)
absent = debugger._repair(_row(), "rows", NEEDS)
empty_sample = debugger._repair(_row(accuracy_sample={}), "rows", NEEDS)
listed = debugger._repair(_row(accuracy_sample=[]), "rows", NEEDS)
kept_sample = debugger._repair(
    _row(accuracy_sample={"t": T0.isoformat(), "predicted_cost": 1.0}), "rows", NEEDS)
R.check(
    "a row with no accuracy sample is kept; an empty or non-dict sample is dropped; "
    "a sample's stamp is stored aware",
    absent is not None and "accuracy_sample" not in absent
    and empty_sample is None and listed is None
    and kept_sample["accuracy_sample"]["t"] == T0.isoformat()
    and kept_sample["accuracy_sample"]["predicted_cost"] == 1.0,
    f"absent={absent} empty={empty_sample} listed={listed} kept={kept_sample}",
)
kept_ring = debugger._kept({"rows": [1, good]}, "rows", NEEDS)
R.check(
    "a stored item that is not a dict is dropped and does not stop the ring loading",
    kept_ring == [good],
    str(kept_ring),
)
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    (folder / "k").write_text(
        json.dumps({"version": 1, "data": {"a": 1}}), encoding="utf-8")
    (folder / "bad").write_text("not-json", encoding="utf-8")
    found = debugger._read_stores(folder, ["k", "bad", "missing"])
R.check(
    "a store document on disk is its version and data; a bad file is skipped",
    found == {"k": (1, {"a": 1})},
    str(found),
)


# -- the ring: span, snapshot, save, solve wall ------------------------------
def _arm(running, data, stamp):
    coord = _coord(optimization_running=running, data=data)
    collector, spawned = _collector()
    debugger._COLLECTORS[coord] = collector
    return coord, collector, spawned


coord, collector, spawned = _arm(False, {"mode": "auto"}, T0)
dt_util.freeze(T0)
collector.observe(coord)
idle_started = collector._solve_started
R.check(
    "an update that is not a running solve does not start the solve clock",
    idle_started is None and len(collector.rows) == 1,
    f"started={idle_started} rows={len(collector.rows)}",
)
clock = {"t": 0.0}
# ``debugger.time`` is the process's one ``time`` module, and asyncio's loop
# clock reads its ``monotonic``: the real one is put back after this check.
real_monotonic = debugger.time.monotonic
debugger.time.monotonic = lambda: clock["t"]
coord.optimization_running = True
collector.observe(coord)
clock["t"] = 10.0
collector.observe(coord)
clock["t"] = 30.0
coord.optimization_running = False
coord.data = {"mode": "heat"}
dt_util.freeze(T0 + timedelta(minutes=30))
collector.observe(coord)
wall = collector.rows[-1].get("solve_wall_ms")
R.check(
    "a solve's wall is the span from the running edge to the stopped edge",
    wall == 30000.0 and len(collector.rows) == 2,
    f"wall={wall} rows={len(collector.rows)}",
)
debugger.time.monotonic = real_monotonic
same = len(collector.rows)
collector.observe(coord)
R.check(
    "a listener call that publishes no new payload adds no row",
    len(collector.rows) == same,
)
none_data = _coord(data=None)
none_collector, _ = _collector()
none_collector.observe(none_data)
R.check(
    "a listener call with no payload adds no row",
    none_collector.rows == [],
)
collector.final = True
frozen_rows = len(collector.rows)
coord.data = {"mode": "off"}
collector.observe(coord)
R.check(
    "a final collection records nothing more",
    len(collector.rows) == frozen_rows and collector.final,
)

span, span_spawned = _collector()
span.record(_coord(), {"mode": "auto"}, T0)
span.record(_coord(), {"mode": "heat"}, T0 + debugger.COLLECT_SPAN)
R.check(
    "a collection stops at exactly seven days and does not store the row past the span",
    span.final and len(span.rows) == 1,
    f"final={span.final} rows={len(span.rows)}",
)
shot, _ = _collector()
shot.record(_coord(), {"mode": "auto"}, T0)
shot.record(_coord(), {"mode": "heat"}, T0 + debugger.SNAPSHOT_EVERY)
R.check(
    "a payload snapshot is taken on the first row and again at exactly one day",
    len(shot.snapshots) == 2 and shot.snapshots[1]["cycle"] == 1,
    str([s["cycle"] for s in shot.snapshots]),
)
saved, save_spawned = _collector()
saved.record(_coord(), {"mode": "auto"}, T0)
first_save = len(save_spawned)
saved.record(_coord(), {"mode": "heat"}, T0 + debugger.SAVE_EVERY)
R.check(
    "the ring is saved on the first row and again at exactly one hour",
    first_save == 1 and len(save_spawned) == 2,
    f"saves={len(save_spawned)}",
)


async def _load_without_start():
    storage._DISK.clear()
    storage._VERSIONS.clear()
    key = f"{DOMAIN}_dbg_debug"
    storage._DISK[key] = json.dumps({"final": True, "rows": [_row()], "snapshots": []})
    storage._VERSIONS[key] = 1
    collector, _ = _collector()
    await collector.async_load()
    return collector.final, collector.rows, collector.started_at


no_start = asyncio.run(_load_without_start())
R.check(
    "a ring with no start stays empty even when the document says it is final",
    no_start == (False, [], None),
    str(no_start),
)


async def _option_off():
    storage._DISK.clear()
    storage._VERSIONS.clear()
    key = f"{DOMAIN}_off_debug"
    storage._DISK[key] = json.dumps({"started_at": T0.isoformat(), "final": False,
                                      "rows": [], "snapshots": []})
    storage._VERSIONS[key] = 1
    entry = FakeEntry(entry_id="off", options={CONF_DEBUG_COLLECT: False})
    coord = FakeCoordinator()
    await debugger.async_setup_debugger(FakeHass(), entry, coord)
    return debugger.collector_for(coord), key in storage._DISK


off = asyncio.run(_option_off())
R.check(
    "with the option off nothing collects and a stored ring is deleted",
    off == (None, False),
    str(off),
)


async def _unload():
    collector, _ = _collector()
    coord = FakeCoordinator()
    debugger._COLLECTORS[coord] = collector
    await debugger.async_unload_debugger(coord)
    return collector._closed, debugger.collector_for(coord)


unloaded = asyncio.run(_unload())
R.check(
    "unload closes the collector and drops it",
    unloaded == (True, None),
    str(unloaded),
)


# -- the action and the finalize button --------------------------------------
def _bound(entry_id, rows=0, final=False):
    coord = FakeCoordinator()
    entry = FakeEntry(entry_id=entry_id, options={CONF_DEBUG_COLLECT: True})
    entry.runtime_data = coord
    collector, spawned = _collector()
    collector._entry_id = entry_id
    collector.rows = [_row()] * rows
    collector.final = final
    collector.started_at = T0
    debugger._COLLECTORS[coord] = collector
    return entry, collector, spawned


hass = FakeHass()
live, live_collector, _ = _bound("live", rows=2)
hass.config_entries.entries.append(live)
absent_entry = FakeEntry(entry_id="absent", options={CONF_DEBUG_COLLECT: False})
absent_entry.runtime_data = FakeCoordinator()
status_idle = debugger.async_command(hass, absent_entry, "status")
started = debugger.async_command(hass, absent_entry, "start")
live_status = debugger.async_command(hass, live, "status")
R.check(
    "status with no collection is idle, and start on that entry turns the option on",
    status_idle == {"active": False, "final": False, "rows": 0, "bytes": 0, "started_at": None}
    and started["active"] is True and started["rows"] == 0
    and absent_entry.options[CONF_DEBUG_COLLECT] is True,
    f"idle={status_idle} started={started}",
)
R.check(
    "status of a live collection reports its rows",
    live_status["active"] is True and live_status["rows"] == 2 and live_status["final"] is False,
    str(live_status),
)
final_entry, final_collector, _ = _bound("final", rows=3, final=True)
final_status = debugger.async_command(hass, final_entry, "status")
R.check(
    "status of a final collection reports it and does not clear it",
    final_status["final"] is True and final_status["rows"] == 3 and len(final_collector.rows) == 3,
    str(final_status),
)
stopped = debugger.async_command(hass, live, "stop")
R.check(
    "stop finalizes the live collection",
    stopped["final"] is True and live_collector.final,
    str(stopped),
)
restarted = debugger.async_command(hass, live, "start")
R.check(
    "start on a final collection clears it",
    restarted["final"] is False and restarted["rows"] == 0 and live_collector.rows == [],
    str(restarted),
)
try:
    debugger.async_command(hass, absent_entry, "stop")
    refused = None
except ServiceValidationError as err:
    refused = err.translation_key
R.check(
    "stop with no collection is refused",
    refused == "debug_collect_inactive",
    str(refused),
)

button_coord = FakeCoordinator()
button_entry = FakeEntry(entry_id="btn")
button = button_mod.DebugFinalizeButton(button_coord, button_entry)
dark = button.extra_state_attributes
held, held_collector, _ = _bound("btn", rows=1)
# The button reads the collector for its own coordinator, not the bound entry's.
debugger._COLLECTORS.pop(held.runtime_data, None)
debugger._COLLECTORS[button_coord] = held_collector
lit = button.extra_state_attributes
available = button.available
asyncio.run(button.async_press())
R.check(
    "the finalize button is available while a collection is open, names why it is "
    "dark otherwise, and a press finalizes",
    dark == {"waiting_for": "debug_collect"}
    and lit == {}
    and available is True
    and held_collector.final
    and button.available is False,
    f"dark={dark} lit={lit} available={available} final={held_collector.final}",
)
# #2809: a finished collection with the option on is dark for another reason
# than the option-off case -- it waits for the action's start, not the option
# it already has. Perturbation: the same collector not final names nothing.
final_reason = button.extra_state_attributes
held_collector.final = False
open_reason = button.extra_state_attributes
held_collector.final = True
R.check(
    "the finalize button on a finished collection names the action's start, "
    "not the option that is already on",
    final_reason == {"waiting_for": "debug_collect_start"}
    and final_reason != dark
    and open_reason == {},
    f"final={final_reason} open={open_reason} off={dark}",
)


# -- a scalar domain is one value, not a container walked in its place --------
flag = Domain("flag")
R.check(
    "a node that declares one value is that domain, and one with another key is not",
    _scalar_domain({"": flag}) is flag
    and _scalar_domain({"": flag, "extra": {}}) is None,
)
fields = stored_fields("debug", {"final": {"nested": True}})
R.check(
    "a dict stored where one value belongs is that value, not a walk of its keys",
    any(path == ("final",) and domain is not None and value == {"nested": True}
        for path, _key, domain, value in fields),
    str(fields),
)
walked = stored_fields("debug", {"final": True})
R.check(
    "a real flag still reaches its declared domain",
    any(path == ("final",) and value is True for path, _key, _domain, value in walked),
    str(walked),
)

# -- the self-tests (R9-DBG-2, #1940) -----------------------------------------
from heatpump_optimizer import diagnostics as diagnostics_mod
from heatpump_optimizer.accuracy import AccuracySample, AccuracyTracker


def _accuracy_row(minutes, predicted, actual):
    # A cost is always written: the domain declares predicted_cost not nullable.
    return AccuracySample(when=T0 + timedelta(minutes=minutes), predicted_cost=1.0,
                          predicted_temp=predicted, actual_temp=actual).as_dict()


acc_key = debugger.store_keys("dbg")["accuracy"]
clean = {acc_key: (1, {"accuracy": {"samples": [_accuracy_row(0, 21.0, 20.5)]}})}
nan = {acc_key: (1, {"accuracy": {"samples": [
    {**_accuracy_row(0, 21.0, 20.5), "predicted_temp": float("nan")}]}})}
off = {acc_key: (1, {"accuracy": {"samples": [_accuracy_row(0, 21.0, 20.5)]}, "junk": 1})}
reports = [debugger.store_report(s)[acc_key] for s in (clean, nan, off)]
R.check(
    "the store self-test names a field off its domain and a leaf the quarantine scrubs, "
    "and reports neither on a clean document",
    reports[0]["off_domain"] == [] and reports[0]["quarantined"] is False
    and reports[1]["quarantined"] is True
    and reports[2]["off_domain"] == ["junk"] and reports[2]["quarantined"] is False,
    str(reports),
)
live = AccuracyTracker()
for minutes in range(3):
    live.samples.append(AccuracySample.from_dict(_accuracy_row(minutes, 21.0, 21.0)))
stored_acc = {"accuracy": {"samples": [
    _accuracy_row(0, 21.0, 20.0), _accuracy_row(15, 21.0, 20.0), {"t": "nope"}]}}
monitor = debugger.accuracy_report(stored_acc, live)
R.check(
    "the monitor self-test re-derives bias from the stored window beside the live one, "
    "and counts the stored samples the loader drops",
    monitor["store"]["temperature_bias"] == 1.0 and monitor["live"]["temperature_bias"] == 0.0
    and monitor["stored_samples"] == 3 and monitor["restored_samples"] == 2,
    str(monitor),
)
R.check(
    "the monitor self-test of an install with no accuracy store reads an empty tracker",
    debugger.accuracy_report(None, live)["stored_samples"] == 0,
)
R.check(
    "a spread is count, min, median and max, and nothing for no values",
    debugger.spread([3.0, 1.0, 2.0]) == {"n": 3, "min": 1.0, "median": 2.0, "max": 3.0}
    and debugger.spread([]) is None,
)
week = [_row(indoor_temp=21.0, prices_rows=96, solve_failures=1),
        _row(indoor_temp=21.0, prices_rows=0, weather_stale_h=3.0, solve_failures=1),
        _row(indoor_temp=21.0, prices_rows=96, solve_failures=3),
        _row(indoor_temp=20.5, prices_rows=96, weather_stale_h=0.0, solve_failures=3),
        _row(prices_rows=96, solve_failures=3)]
sensor_report = debugger.sensor_sanity(week, {"problem_inputs": ["sensor.x"], "mode": "auto"})
R.check(
    "the sensor self-test counts a missing reading and the longest unchanged run per input, "
    "and reads the live input-health view",
    sensor_report["indoor_temp"]["missing"] == 1 and sensor_report["indoor_temp"]["longest_flat"] == 3
    and sensor_report["outdoor_temp"]["missing"] == 5 and sensor_report["outdoor_temp"]["longest_flat"] == 0
    and sensor_report["now"] == {"problem_inputs": ["sensor.x"], "input_ages_minutes": None,
                           "learners_frozen": None},
    str(sensor_report),
)
feeds = debugger.feed_health(week)
R.check(
    "the feed self-test counts cycles with no prices, cycles with a stale forecast, and the "
    "solve failures the week added",
    feeds["cycles"] == 5 and feeds["no_prices"] == 1 and feeds["weather_stale_cycles"] == 1
    and feeds["weather_stale_h_max"] == 3.0 and feeds["solve_failures_added"] == 2,
    str(feeds),
)
R.check(
    "the feed self-test of an empty ring adds no failures",
    debugger.feed_health([])["solve_failures_added"] == 0,
)
# A week whose price feed failed for twelve cycles: the fetch raises, so the
# coordinator publishes nothing and the ring simply has a hole in it (#1940).
SILENT = [_row(t=(T0 + timedelta(minutes=30 * i)).isoformat(), prices_rows=96)
          for i in range(6)]
SILENT += [_row(t=(T0 + timedelta(hours=8, minutes=30 + 30 * i)).isoformat(),
                prices_rows=96) for i in range(6)]
SILENT_ROWS = [{**row, "weather_stale_h": 0.0} for row in SILENT]
holey = debugger.feed_health(SILENT_ROWS)
R.check(
    "the feed self-test names the hole the ring shows when cycles published nothing, "
    "where its price and forecast counters read clean",
    holey["row_gaps_h"] == {"n": 11, "min": 0.5, "median": 0.5, "max": 6.0}
    and holey["no_prices"] == 0 and holey["weather_stale_cycles"] == 0
    and holey["weather_stale_h_max"] == 0.0,
    str(holey),
)
R.check(
    "the feed self-test of an even ring reports its cadence, not a hole",
    feeds["row_gaps_h"] == {"n": 4, "min": 0.0, "median": 0.0, "max": 0.0},
    str(feeds),
)
R.check(
    "the feed self-test reports the outage streak the collection ended in, and none "
    "when it was not told",
    debugger.feed_health(SILENT, outage_cycles=12)["tibber_outage_cycles"] == 12
    and holey["tibber_outage_cycles"] is None,
    str(debugger.feed_health(SILENT, outage_cycles=12)),
)
R.check(
    "the feed self-test of a ring whose stamps do not parse reports no gaps",
    debugger.feed_health([])["row_gaps_h"] is None
    and debugger.feed_health([{"mode": "auto"}, _row(t="not a stamp")])["row_gaps_h"] is None,
)


async def _boom():
    raise RuntimeError("bad store")


async def _slow():
    await asyncio.sleep(5)


async def _fine():
    return {"ok": True}


ran = asyncio.run(debugger.run_self_tests(
    [("boom", _boom), ("fine", _fine), ("slow", _slow), ("late", _fine)], 0.2))
R.check(
    "a self-test that raises is recorded and the next still runs; one past the budget is "
    "cut off, and those after it are skipped",
    "bad store" in ran["boom"]["error"] and ran["fine"]["result"] == {"ok": True}
    and ran["slow"]["error"] == "timeout" and ran["late"] == {"skipped": "budget"},
    str(ran),
)
# A frozen clock reaches the budget's boundary exactly; restored at once,
# because asyncio's loop clock reads the same ``time.monotonic``.
debugger.time.monotonic = lambda: 100.0
try:
    spent = asyncio.run(debugger.run_self_tests([("fine", _fine)], 0.0))
finally:
    debugger.time.monotonic = real_monotonic
R.check(
    "a budget with exactly nothing left starts no further self-test",
    spent == {"fine": {"skipped": "budget"}},
    str(spent),
)
R.check(
    "the self-tests' budget is the owner's fifteen minutes",
    debugger.SELF_TEST_BUDGET == timedelta(minutes=15),
)


class _SimCoord(_Coord):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.accuracy = live
        self.simulated = []
        self.integration_version = "0.0.0"
        self.outage = 12

    async def async_simulate(self, overrides, *, limited=True, base=None, steady=False):
        self.simulated.append((overrides, limited))
        return {"cost_delta": 0.0, "baseline_cost": 12.5}

    def diagnostics_state(self):
        """The published view (#1739): the caller names no private member."""
        return type("V", (), {"tibber_outage_cycles": self.outage})()


def _disk_hass(folder):
    hass = FakeHass()
    hass.config.path = lambda *parts: str(Path(folder, *parts))
    return hass


async def _finish(folder):
    storage._DISK.clear()
    storage._VERSIONS.clear()
    (Path(folder) / ".storage").mkdir()
    (Path(folder) / ".storage" / acc_key).write_text(
        json.dumps({"version": 1, "data": stored_acc}), encoding="utf-8")
    pending: list = []
    collector = debugger.DebugCollector(_disk_hass(folder), "dbg", pending.append)
    coord = _SimCoord(data={"problem_inputs": []})
    collector.record(coord, {"mode": "auto"}, T0)
    collector.rows[-1]["payload_solve_time_ms"] = 40.0
    collector.finalize(coord)
    final_now = collector.final
    for coro in pending:
        await coro
    reloaded = debugger.DebugCollector(_disk_hass(folder), "dbg", lambda c: c.close())
    await reloaded.async_load()
    bundle = await collector.async_bundle(coord)
    return final_now, collector, coord, reloaded, bundle


with tempfile.TemporaryDirectory() as tmp:
    final_now, finished, sim_coord, reloaded, bundle = asyncio.run(_finish(tmp))
tests = finished.self_tests or {}
R.check(
    "finalizing stops the collection at once and runs the six self-tests after it",
    final_now and set(tests) == {"stores", "accuracy", "solver", "sensors", "setup", "feeds"}
    and all("result" in tests[name] for name in tests),
    str(tests),
)
R.check(
    "the solver self-test solves once without the user's limiter and reports the week's "
    "solve times beside it",
    sim_coord.simulated == [({}, False)]
    and tests["solver"]["result"]["cost_delta"] == 0.0
    and tests["solver"]["result"]["week_solve_ms"]["max"] == 40.0,
    str(tests.get("solver")),
)
R.check(
    "the self-tests read the entry's own store documents from disk",
    acc_key in tests["stores"]["result"]
    and tests["accuracy"]["result"]["stored_samples"] == 3,
    str(tests.get("stores")),
)
R.check(
    "the self-test results survive a reload and ride the bundle's manifest",
    reloaded.self_tests == json.loads(json.dumps(tests))
    and bundle["manifest"]["self_tests"] is finished.self_tests,
    str(reloaded.self_tests)[:200],
)
R.check(
    "a ring carrying its self-test results is inside the debug store's domain",
    admitted("debug", finished.as_dict()),
)
R.check(
    "the feed self-test reads the outage streak through the coordinator's published view",
    tests["feeds"]["result"]["tibber_outage_cycles"] == 12,
    str(tests.get("feeds"))[:200],
)


async def _stale_finish():
    pending: list = []
    collector = debugger.DebugCollector(FakeHass(), "dbg", pending.append)
    collector._read = lambda: _no_stores()
    coord = _SimCoord()
    collector.record(coord, {"mode": "auto"}, T0)
    collector.finalize(coord)
    collector.restart()
    for coro in pending:
        await coro
    return collector


async def _no_stores():
    return {}


stale = asyncio.run(_stale_finish())
R.check(
    "self-test results that finish after the collection restarted are discarded",
    stale.self_tests is None and stale.final is False,
    str(stale.self_tests)[:200],
)


async def _no_view_finish():
    pending: list = []
    collector = debugger.DebugCollector(FakeHass(), "dbg", pending.append)
    collector._read = lambda: _no_stores()
    coord = _Coord()
    collector.record(coord, {"mode": "auto"}, T0)
    collector.finalize(coord)
    for coro in pending:
        await coro
    return collector


no_view = asyncio.run(_no_view_finish())
R.check(
    "the feed self-test of a coordinator that publishes no view reports no streak, "
    "not an error",
    "result" in no_view.self_tests["feeds"]
    and no_view.self_tests["feeds"]["result"]["tibber_outage_cycles"] is None,
    str(no_view.self_tests.get("feeds"))[:200],
)
async def _overtaken():
    pending: list = []
    collector = debugger.DebugCollector(FakeHass(), "dbg", pending.append)
    collector._read = lambda: _no_stores()
    coord = _SimCoord()
    collector.record(coord, {"mode": "auto"}, T0)
    collector.finalize(coord)
    first = pending[-1]
    collector.restart()
    collector.record(coord, {"mode": "auto"}, T0 + timedelta(days=1))
    collector.finalize(coord)
    await first
    for coro in pending:
        if coro is not first:
            coro.close()
    return collector


overtaken = asyncio.run(_overtaken())
R.check(
    "the first collection's self-tests, finishing after a second collection was also "
    "finalized, are discarded",
    overtaken.final and overtaken.self_tests is None,
    str(overtaken.self_tests)[:200],
)
cleared, _ = _collector()
cleared.started_at, cleared.final, cleared.self_tests = T0, True, {"feeds": {"ms": 1.0}}
cleared.restart()
R.check(
    "starting a finished collection again clears its self-test results",
    cleared.self_tests is None and "self_tests" not in cleared.as_dict(),
)
R.check(
    "a loaded ring whose self-test text does not parse carries no results",
    debugger._parsed("{") is None,
)
_DEEP_JSON = "[" * 200_000 + "]" * 200_000
R.check(
    "a stored text nested past the parser's depth is refused, not raised (#4498)",
    debugger._parsed(_DEEP_JSON) is None and debugger._parsed("[[1]]") == [[1]],
)
with tempfile.TemporaryDirectory() as _deep_dir:
    (Path(_deep_dir) / "deep").write_text(_DEEP_JSON, encoding="utf-8")
    (Path(_deep_dir) / "fine").write_text('{"version": 1, "data": {}}', encoding="utf-8")
    _deep_found = debugger._read_stores(Path(_deep_dir), ["deep", "fine"])
R.check("a store file nested that deep is skipped, the next one still read", _deep_found == {"fine": (1, {})}, repr(_deep_found))

# -- the inline cap -----------------------------------------------------------
small = {"schema": debugger.BUNDLE_SCHEMA, "manifest": {"cycles": 1}, "cycle_rows": [_row()]}
size = debugger.download_bytes(small) + debugger.DOWNLOAD_HEADROOM_BYTES
inline = debugger.capped(small, "k", cap=size)
capped_summary = debugger.capped(small, "k", cap=size - 1)
R.check(
    "a bundle at the cap is carried inline, and one byte over it is the summary",
    inline is small
    and capped_summary == {"schema": debugger.BUNDLE_SCHEMA, "manifest": {"cycles": 1},
                    "inline": False, "bytes": size, "cap_bytes": size - 1,
                    "store_file": ".storage/k"},
    str(capped_summary),
)
R.check(
    "the inline cap is the pre-study's 8 MB",
    debugger.INLINE_CAP_BYTES == 8 * 1024 * 1024,
)


async def _download(cap):
    coord = FakeCoordinator()
    coord.integration_version = "0.0.0"
    entry = FakeEntry(entry_id="dl", options={CONF_DEBUG_COLLECT: True})
    entry.runtime_data = coord
    hass = _disk_hass(tempfile.gettempdir())
    collector = debugger.DebugCollector(hass, "dl", lambda c: c.close())
    collector.started_at = T0
    collector.rows = [_row()] * 50
    debugger._COLLECTORS[coord] = collector
    saved = debugger.INLINE_CAP_BYTES
    debugger.INLINE_CAP_BYTES = cap
    try:
        return (await diagnostics_mod.async_get_config_entry_diagnostics(hass, entry))["debug"]
    finally:
        debugger.INLINE_CAP_BYTES = saved
        debugger._COLLECTORS.pop(coord, None)


def _ha_download(payload):
    """The diagnostics file as Home Assistant 2025.2.0 writes it: ``json.dumps``
    with ``indent=2`` of its own sections and the entry's payload under ``data``."""
    return len(json.dumps({"home_assistant": {"installation_type": "Home Assistant OS",
                                              "version": "2025.2.0"},
                           "custom_components": {}, "integration_manifest": {},
                           "setup_times": {}, "data": payload},
                          indent=2, default=str).encode())


def _sections(payload):
    """A download's keys beside the debug bundle, as ``rest_bytes`` measures them."""
    return {key: value for key, value in payload.items() if key != "debug"}


def _entry_file(payload):
    """The entry's part of the download, before Home Assistant's own sections."""
    return len(json.dumps({"data": payload}, indent=2, default=debugger._wire).encode())


async def _near_cap():
    """A bundle carried inline at exactly its cap: the bundle, the entry's other
    keys as measured, and the headroom set to Home Assistant's own share of the
    file. The downloaded file must then fit the cap."""
    dt_util.freeze(T0)
    coord = FakeCoordinator()
    coord.integration_version = "0.0.0"
    entry = FakeEntry(entry_id="near", options={CONF_DEBUG_COLLECT: True})
    entry.runtime_data = coord
    hass = _disk_hass(tempfile.gettempdir())
    collector = debugger.DebugCollector(hass, "near", lambda c: c.close())
    collector.started_at = T0
    collector.rows = [_row(indoor_temp=21.0, prices_rows=96, accuracy_sample=_accuracy_row(0, 21.0, 20.5))
                      for _ in range(300)]
    debugger._COLLECTORS[coord] = collector
    saved = debugger.INLINE_CAP_BYTES, debugger.DOWNLOAD_HEADROOM_BYTES
    try:
        debugger._COLLECTORS.pop(coord)
        bare = await diagnostics_mod.async_get_config_entry_diagnostics(hass, entry)
        rest = debugger.rest_bytes(_sections(bare))
        debugger._COLLECTORS[coord] = collector
        bundle = await collector.async_bundle(
            coord, diagnostics_mod._coordinator_snapshot(coord), entry)
        debugger.DOWNLOAD_HEADROOM_BYTES = _ha_download(bare) - _entry_file(bare)
        debugger.INLINE_CAP_BYTES = (debugger.download_bytes(bundle) + rest
                                     + debugger.DOWNLOAD_HEADROOM_BYTES)
        payload = await diagnostics_mod.async_get_config_entry_diagnostics(hass, entry)
        exact = (debugger.download_bytes(payload["debug"])
                 + debugger.rest_bytes(_sections(payload)) == _entry_file(payload))
        again = diagnostics_mod._without_values(diagnostics_mod.async_redact_data(
            diagnostics_mod._without_private_ids(_sections(payload)),
            diagnostics_mod.TO_REDACT), frozenset(diagnostics_mod._private_values(
                [dict(entry.data), dict(entry.options)])))
        growth = debugger.download_bytes(payload["debug"]) - debugger.download_bytes(bundle)
        return (payload["debug"], _ha_download(payload), debugger.INLINE_CAP_BYTES,
                exact, again == _sections(payload) and rest > 0,
                (growth, debugger.DOWNLOAD_HEADROOM_BYTES, saved[1]))
    finally:
        debugger.INLINE_CAP_BYTES, debugger.DOWNLOAD_HEADROOM_BYTES = saved
        debugger._COLLECTORS.pop(coord, None)
        dt_util.freeze(None)


near, near_file, near_cap, near_exact, near_idem, near_unmeasured = asyncio.run(_near_cap())
R.check(
    "a bundle carried inline at exactly its cap gives a download, written with indent=2 "
    "as Home Assistant writes it, that fits the cap",
    "inline" not in near and len(near["cycle_rows"]) == 300 and near_file <= near_cap,
    f"download {near_file}B against the cap {near_cap}B",
)
R.check(
    "the bundle's bytes and the other sections' sum to the entry's part of the file "
    "exactly, and redacting the redacted sections again changes nothing",
    near_exact and near_idem,
    f"exact={near_exact} idempotent={near_idem}",
)
print(f"RESULT near_cap_redaction_growth={near_unmeasured[0]} "
      f"home_assistant_share={near_unmeasured[1]} headroom={near_unmeasured[2]} unit=byte")
R.check(
    "what the cap does not measure, the bundle's growth under redaction and Home "
    "Assistant's own sections, fits the headroom on the near-cap download",
    near_unmeasured[0] + near_unmeasured[1] <= near_unmeasured[2],
    str(near_unmeasured),
)
R.check(
    "the headroom for the rest of the download is 256 KiB",
    debugger.DOWNLOAD_HEADROOM_BYTES == 256 * 1024,
)

big = asyncio.run(_download(40000))
whole = asyncio.run(_download(debugger.INLINE_CAP_BYTES))
R.check(
    "Download diagnostics carries the summary and the store file when the bundle is over "
    "the cap, and the whole bundle under it",
    big.get("inline") is False and big["store_file"] == f".storage/{DOMAIN}_dl_debug"
    and "cycle_rows" not in big
    and len(whole["cycle_rows"]) == 50 and "inline" not in whole,
    str(big)[:300],
)

# -- the replay half (#2271): the export's document, from the recorder -------
import ast  # noqa: E402
import importlib.util  # noqa: E402
import re  # noqa: E402
import types  # noqa: E402

from homeassistant.components import recorder as ha_recorder  # noqa: E402
from homeassistant.components.recorder import history as ha_history  # noqa: E402
from homeassistant.helpers import entity_registry as er  # noqa: E402
from heatpump_optimizer import const as const_mod  # noqa: E402
from heatpump_optimizer import replay_doc  # noqa: E402
from heatpump_optimizer.const import PRICE_SOURCE_ENTITY  # noqa: E402
from heatpump_optimizer.coordinator import CoordinatorDiagnostics, HeatPumpOptimizerCoordinator  # noqa: E402

_price_rows = [HeatPumpOptimizerCoordinator.price_rows.fget(types.SimpleNamespace(_prices=held))
               for held in ([{"total": 1.0}] * 3, [], None)]
R.check("the coordinator's price_rows counts the price rows it holds, none before the first fetch",
        _price_rows == [3, 0, 0], str(_price_rows))

_export_spec = importlib.util.spec_from_file_location(
    "hpo_export_under_test", Path("tools/replay/export.py"))
export = importlib.util.module_from_spec(_export_spec)
_export_spec.loader.exec_module(export)
CONF = export.entry_keys(*export.default_const_paths())
TOKEN = "tibber-secret-0123456789abcdef"


def _state(value, at, attrs=None, reported=None):
    return types.SimpleNamespace(state=value, attributes=dict(attrs or {}), last_updated=at,
                                 last_reported=reported)


def _replay_install(*, recorder=True, price_source=PRICE_SOURCE_ENTITY, tibber=(), plant=None,
                    plant_entry=None, plant_state=None):
    """An entry reading two thermometers and a price entity, with a token, an exact
    coordinate and a family calendar in its config, a day of recorded states, and
    one entity it publishes."""
    hass = _disk_hass(tempfile.gettempdir())
    hass.config.time_zone = "Europe/Stockholm"
    if recorder:
        ha_recorder.install(hass)
    entry = FakeEntry(entry_id="rp", data={
        "tibber_token": TOKEN, "price_source": price_source,
        "price_entity": "sensor.nordpool", "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor", "solar_location": {"latitude": 59.334591,
                                                                   "longitude": 18.063240},
        "away_calendar": "calendar.family", **(plant_entry or {}),
    }, options={CONF_DEBUG_COLLECT: True})
    entry.minor_version = 1  # a real entry carries one; harness.FakeEntry does not
    reg = er.async_get(hass)
    reg.add("sensor.hpo_plan", unique_id="p", config_entry_id="rp", platform=DOMAIN)
    for entity_id, home in tibber:
        reg.add(entity_id, unique_id=home, platform="tibber", translation_key="electricity_price")
    # A minute past each hour: upstream returns a state stamped exactly at the
    # window's start in neither of its two queries.
    hours = [T0 + timedelta(hours=h, minutes=1) for h in range(24)]
    attrs = {"unit_of_measurement": "°C", "friendly_name": "Anna's room",
             "entity_picture": "/api/camera?token=abcdef0123456789"}
    ha_history.record(hass, "sensor.indoor", [
        _state(plant_state or str(20 + h % 3), at, {**attrs, **(plant or {})})
        for h, at in enumerate(hours)])
    ha_history.record(hass, "sensor.outdoor", [_state("-3.5", T0 - timedelta(days=1), attrs)])
    ha_history.record(hass, "sensor.nordpool", [_state("1.25", at) for at in hours])
    ha_history.record(hass, "calendar.family", [_state("on", T0)])
    ha_history.record(hass, "sensor.hpo_plan", [_state("auto", at) for at in hours])
    for entity_id, _home in tibber:
        ha_history.record(hass, entity_id, [_state("0.9", at) for at in hours])
    coord = FakeCoordinator()
    coord.integration_version = "7.0.0"
    entry.runtime_data = coord
    collector = debugger.DebugCollector(hass, "rp", lambda c: c.close())
    collector.started_at = T0
    collector.rows = [_row()]
    debugger._COLLECTORS[coord] = collector
    return hass, entry, coord, collector


async def _replay_download(cap=None, raw=False, **kw):
    """The download, or with ``raw`` the bundle as the cap measures it, before the
    download's own redaction."""
    hass, entry, coord, collector = _replay_install(**kw)
    dt_util.freeze(T0 + timedelta(days=1))
    saved = debugger.INLINE_CAP_BYTES
    debugger.INLINE_CAP_BYTES = saved if cap is None else cap
    try:
        if raw:
            return await collector.async_bundle(
                coord, diagnostics_mod._coordinator_snapshot(coord), entry)
        return await diagnostics_mod.async_get_config_entry_diagnostics(hass, entry)
    finally:
        debugger.INLINE_CAP_BYTES = saved
        debugger._COLLECTORS.pop(coord, None)
        dt_util.freeze(None)


def _check_download(replay):
    """``tests/replay.py``'s check mode -- ``export.check_file`` -- on the replay half
    as the download carries it."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp, "replay.json")
        path.write_text(json.dumps(replay))
        return export.check_file(path, CONF)


download = asyncio.run(_replay_download())
replay = download["debug"]["replay"]
blob = json.dumps(download)
R.check(
    "Download diagnostics fills the bundle's replay half with an hpo-replay/1 document "
    "that the export's check mode passes",
    isinstance(replay, dict) and replay["format"] == replay_doc.FORMAT
    and _check_download(replay) == [],
    str(_check_download(replay) if isinstance(replay, dict) else download["debug"]["manifest"]),
)
def _location_keys(node):
    """Every key of ``LOCATION_KEYS`` in ``node``, at any depth."""
    if isinstance(node, dict):
        return {k for k in node if k in LOCATION_KEYS} | set().union(
            *map(_location_keys, node.values()))
    return set().union(*map(_location_keys, node)) if isinstance(node, list) else set()


R.check(
    "the download's replay half carries no part of the home location: no location key at "
    "any depth, and the install's coordinate at neither the replay's two places nor one",
    not _location_keys(replay)
    and not any(t in json.dumps(replay) for t in ("59.3", "18.06", "18.1")),
    f"{sorted(_location_keys(replay))} {json.dumps(replay.get('entry'))[:300]}",
)
R.check(
    "the replay half carries the entry's inputs and what it publishes, read through the "
    "recorder's history API: the state in force at the window's start, then the window; "
    "every id masked to its role, and what it publishes to the entry-keyed hash",
    set(replay["states"]) == {"sensor.indoor_temp", "sensor.outdoor_temp", "sensor.price",
                              replay_doc.hashed_id("sensor.hpo_plan", "rp")}
    and replay["published"] == [replay_doc.hashed_id("sensor.hpo_plan", "rp")]
    and replay["price_series_entity"] is None
    and [row[1] for row in replay["states"]["sensor.outdoor_temp"]] == ["-3.5"]
    and len(replay["states"]["sensor.indoor_temp"]) == 24
    and replay["recorder_schema"] == ha_recorder.Recorder.schema_version
    and replay["time_zone"] == "Europe/Stockholm",
    str({k: replay.get(k) for k in ("published", "price_series_entity", "window")}),
)
R.check(
    "the replay half's window is the collection's: from its start to the download",
    replay["window"] == {"start": T0.isoformat(), "end": (T0 + timedelta(days=1)).isoformat()}
    and download["debug"]["manifest"]["replay"] == (
        f"{T0.isoformat()} .. {(T0 + timedelta(days=1)).isoformat()}"),
    str(replay["window"]),
)
R.check(
    "the replay half drops the token, the friendly name and the tokenised picture, "
    "cuts the coordinate, and carries no person or calendar id anywhere",
    TOKEN not in blob and "Anna" not in blob and "abcdef0123456789" not in blob
    and "59.334591" not in blob and "calendar.family" not in blob
    and replay["entry"]["data"].get("away_calendar") is None,
    str(replay["entry"]),
)
import nightly_ha  # noqa: E402

a10 = nightly_ha.Checks()
nightly_ha.check_a10_payload(a10, download, (TOKEN,))
R.check(
    "nightly_ha's A10 rule passes the whole download the replay half rides in",
    not a10.failures(), str(a10.results),
)
planted = json.loads(json.dumps(replay))
planted["states"]["sensor.indoor_temp"][0][2] = {"access_token": TOKEN}
planted_found = export.violations(planted, CONF)
R.check(
    "the null control: a credential planted back into the generated replay half is "
    "refused by the same check",
    bool(planted_found) and _check_download(planted) != [],
    "; ".join(planted_found[:2]),
)


def _leak(name, values):
    """``values`` planted where ``tests/replay.py`` plants them: the entry, a recorded
    state, or a recorded state's attributes."""
    if name.startswith("entry_"):
        return asyncio.run(_replay_download(plant_entry=values))["debug"]
    if name.startswith("state_"):
        return asyncio.run(_replay_download(plant_state=values["state"]))["debug"]
    return asyncio.run(_replay_download(plant=values))["debug"]


import replay as replay_lane  # noqa: E402

probe_outcomes = {"written": 0, "refused": 0}
for name, values in replay_lane.LEAK_PROBES.items():
    probed = _leak(name, values)
    probed_blob = json.dumps(probed["replay"])
    texts = [t for t in replay_lane._probe_texts(values) if t in probed_blob]
    probe_outcomes["refused" if probed["replay"] is None else "written"] += 1
    R.check(
        f"the nightly leak probe {name} does not survive into the replay half, which "
        "is either written and passes check mode or refused with the reason in the manifest",
        not texts and (_check_download(probed["replay"]) == [] if probed["replay"] is not None
                       else bool(probed["manifest"]["replay"])),
        f"survived={texts} manifest={probed['manifest'].get('replay')}",
    )
print(f"RESULT leak_probes_through_download={len(replay_lane.LEAK_PROBES)} "
      f"written={probe_outcomes['written']} refused={probe_outcomes['refused']} unit=count")

refused = asyncio.run(_replay_download(recorder=False))
R.check(
    "with no recorder set up the replay half is empty and the manifest says why",
    refused["debug"]["replay"] is None
    and refused["debug"]["manifest"]["replay"] == "no recorder is set up",
    str(refused["debug"]["manifest"].get("replay")),
)
tibber = asyncio.run(_replay_download(
    price_source="tibber", tibber=[("sensor.electricity_price_home", "96a14971")]))
R.check(
    "with the Tibber source the replay half takes the price series from the Tibber "
    "price sensor, the export's own choice, masked as the price series (the entry's "
    "own price_entity holds sensor.price)",
    tibber["debug"]["replay"]["price_series_entity"] == "sensor.price_series"
    and "sensor.price_series" in tibber["debug"]["replay"]["states"]
    and "electricity_price_home" not in json.dumps(tibber["debug"]["replay"]),
    str(tibber["debug"]["manifest"].get("replay")),
)
# R10-REPLAY-REAL-DAY: the home's name or street address rides in entity ids (the
# Tibber price sensor's id is derived from the home's address), in friendly names
# and in text. Invented here; the sealed replay half must carry none of it.
street = asyncio.run(_replay_download(
    price_source="tibber", tibber=[("sensor.electricity_price_exempelgatan_12", "96a14971")],
    plant={"friendly_name": "Exempelgatan 12 vardagsrum"}, plant_state="Exempelgatan 12B"))
street_replay = street["debug"]["replay"]
R.check(
    "Download diagnostics seals a recorder holding an address-like home name masked: no "
    "id, name or text of it survives in the replay half, the Tibber series is the price "
    "series role, and the half passes the export's check mode",
    street_replay is not None
    and "exempelgatan" not in json.dumps(street_replay).lower()
    and street_replay["price_series_entity"] == "sensor.price_series"
    and _check_download(street_replay) == [],
    str(street["debug"]["manifest"].get("replay")),
)
# The away option's entity, whatever its domain, leaves no copy of its id. The
# presence picker admits a binary_sensor, which away.py reads either by a
# presence/occupancy device class or as a generic away toggle, and either can
# follow one person. PRIVATE_ENTITY_ID keys on the domain and keeps every
# other binary_sensor. A binary_sensor under another option (the wood furnace's
# heat input) is the over-redaction control: it still reaches the download.
_AWAY_TOGGLE, _WOOD_ON = "binary_sensor.annas_phone_home", "binary_sensor.wood_burner_on"
_away_kw = {"plant_entry": {"away_presence_entity": _AWAY_TOGGLE,
                            "external_heat_entity": _WOOD_ON}}
_away_dl = asyncio.run(_replay_download(**_away_kw))
_away_blob = json.dumps(_away_dl, default=str)
R.check(
    "a binary_sensor chosen as the away toggle leaves the download redacted wherever it sat, "
    "while another option's binary_sensor survives",
    _AWAY_TOGGLE not in _away_blob and _WOOD_ON in _away_blob
    and _away_dl["config"]["away_presence_entity"] == diagnostics_mod.REDACTED,
    f"download={_AWAY_TOGGLE in _away_blob} control={_WOOD_ON in _away_blob}",
)
no_price = asyncio.run(_replay_download(price_source="tibber"))
R.check(
    "with the Tibber source and no price sensor the replay half is refused as the export "
    "refuses, with the reason in the manifest",
    no_price["debug"]["replay"] is None
    and "Tibber price source needs a recorded price sensor"
    in no_price["debug"]["manifest"]["replay"],
    str(no_price["debug"]["manifest"].get("replay")),
)
whole = asyncio.run(_replay_download(raw=True))
# The file's cap: the bundle, the headroom, and the entry's other keys as measured.
_replay_rest = debugger.rest_bytes(_sections(asyncio.run(_replay_download())))
whole_size = debugger.download_bytes(whole) + debugger.DOWNLOAD_HEADROOM_BYTES + _replay_rest
short = asyncio.run(_replay_download(cap=whole_size - 1))
R.check(
    "a replay half that would take the download past the inline cap gives way to the "
    "newest shorter window that fits, and the bundle stays inline",
    "inline" not in short["debug"] and short["debug"]["replay"] is not None
    and short["debug"]["replay"]["window"]["start"] == (T0 + timedelta(hours=18)).isoformat()
    and len(short["debug"]["replay"]["states"]["sensor.indoor_temp"]) == 7
    and debugger.download_bytes(short["debug"]) + debugger.DOWNLOAD_HEADROOM_BYTES
    + _replay_rest <= whole_size - 1,
    str(short["debug"].get("manifest", {}).get("replay")),
)
bare_size = debugger.download_bytes({**whole, "replay": None,
                                     "manifest": {**whole["manifest"],
                                                  "replay": "over the inline cap at every "
                                                  "window tried", "dropped": [
                                                      "replay: over the inline cap at every "
                                                      "window tried"]}})
none_fit = asyncio.run(_replay_download(
    cap=bare_size + debugger.DOWNLOAD_HEADROOM_BYTES + _replay_rest + 10))
R.check(
    "when no window fits the inline cap the replay half is empty, the manifest says so, "
    "and the rest of the bundle stays inline",
    "inline" not in none_fit["debug"] and none_fit["debug"]["replay"] is None
    and none_fit["debug"]["manifest"]["replay"] == "over the inline cap at every window tried",
    str(none_fit["debug"].get("manifest", {}).get("replay")),
)
at_cap = asyncio.run(_replay_download(cap=whole_size))
R.check(
    "a download landing exactly on the inline cap keeps the whole window",
    at_cap["debug"]["replay"] is not None
    and at_cap["debug"]["replay"]["window"]["start"] == T0.isoformat(),
    str(at_cap["debug"].get("manifest", {}).get("replay")),
)
R.check(
    "a person or calendar id leaves a list as well as a value, at any depth",
    debugger._public({"x": ["sensor.a", "calendar.family", "person.anna"],
                      "y": {"z": "person.anna"}, "n": 3})
    == {"x": ["sensor.a"], "y": {"z": None}, "n": 3},
)
_seen, _hour = T0 + timedelta(minutes=5), timedelta(hours=1)


def _reports(*written, live=None, history=None, start=T0):
    """The reported cell of each recorded row: ``written`` is ``(at, last reported)``."""
    rows = history or [_state(str(i), at, reported=at) for i, (at, _last) in enumerate(written)]
    return [row[3] for row in debugger.Recorded(
        {"s": rows}, {"s": list(written)}, {"s": live} if live else {}).records("s", start)]


R.check(
    "a recorded row carries last_reported only when it is later than last_updated",
    _reports((T0, T0)) == [None] and _reports((T0, _seen)) == [_seen.isoformat()]
    and _reports(history=[_state("1", T0)]) == [None]
    and _reports(history=[_state("1", T0, reported=_seen)]) == [_seen.isoformat()],
)


class _CountedRows(list):
    """Recorded reports that count how often one of them is looked at."""

    looks = 0

    def __iter__(self):
        for row in super().__iter__():
            self.looks += 1
            yield row

    def __getitem__(self, index):
        self.looks += 1
        return super().__getitem__(index)


def _report_cost(days: int) -> tuple[int, float, bool]:
    """A sensor written each five minutes, its recorder older than the window, each fourth
    row reported again two minutes on: (rows, looks a row, every cell right)."""
    every, again = timedelta(minutes=5), timedelta(minutes=2)
    begin = T0 - timedelta(days=days)
    written = [begin + every * n for n in range(2 * days * 288)]
    reported = _CountedRows((at, at + again * (n % 4 == 0)) for n, at in enumerate(written))
    states = [types.SimpleNamespace(state="1", attributes={}, last_updated=at) for at in written if at >= T0]
    rows = debugger.Recorded({"s": states}, {"s": reported}).records("s", T0)
    looks = reported.looks
    want = {at.isoformat(): later.isoformat() if later > at else None for at, later in reported}
    return len(rows), looks / len(rows), all(row[3] == want[row[0]] for row in rows)


_report_costs = {days: _report_cost(days) for days in (1, 8)}
R.check(
    "each row's last report is found in a handful of looks however long the recorder's list is, "
    "so a sensor written each few seconds does not hold up the download",
    all(right and looks < 20 for _rows, looks, right in _report_costs.values())
    and [rows for rows, _looks, _right in _report_costs.values()] == [288, 2304],
    f"days: (rows, looks a row, right) {_report_costs}",
)
R.check(
    "the state opening the window, stamped at its start, takes the last report of the "
    "row written before it; a row written later takes none of it",
    _reports((T0 - 5 * _hour, T0 + _hour), (T0 + 2 * _hour, T0 + 2 * _hour), history=[
        _state("0", T0), _state("1", T0 + 2 * _hour)]) == [(T0 + _hour).isoformat(), None],
)
R.check(
    "the row in force at the download takes the live state's last report; an older row, a "
    "live state that has changed since, or one written since, lends it none",
    [_reports((T0, T0), (T0 + _hour, T0 + _hour), live=_state(value, at, reported=T0 + 9 * _hour))
     for value, at in (("1", T0 + _hour), ("2", T0 + _hour), ("1", T0 + 8 * _hour))]
    == [[None, (T0 + 9 * _hour).isoformat()], [None, None], [None, None]],
)
later = debugger.replay_window(T0, T0 + timedelta(days=30))
fresh = debugger.replay_window(None, T0)
R.check(
    "a finished collection's replay window is its own week, and one with no start is "
    "the week before the download",
    later == (T0, T0 + debugger.COLLECT_SPAN) and fresh == (T0 - debugger.REPLAY_SPAN, T0)
    and debugger.REPLAY_SPAN == timedelta(days=7),
    str((later, fresh)),
)
R.check(
    "one copy of the rules: the export's allowlist, sanitiser and violations are the "
    "integration's replay_doc, loaded from the package's own file",
    Path(export._doc.__file__).resolve() == Path(replay_doc.__file__).resolve()
    and export.violations.__code__.co_filename == replay_doc.violations.__code__.co_filename
    and not re.search(r"^def (violations|sanitise|text_ok|clean_value|tibber_price_candidates)\b",
                      Path("tools/replay/export.py").read_text(), re.M),
)
_tree = ast.parse(Path(replay_doc.__file__).read_text())
_imports = {(n.module if isinstance(n, ast.ImportFrom) else a.name).split(".")[0]
            for n in ast.walk(_tree) if isinstance(n, (ast.Import, ast.ImportFrom))
            for a in n.names} | {"." for n in ast.walk(_tree)
                                 if isinstance(n, ast.ImportFrom) and n.level}
R.check(
    "replay_doc imports the standard library alone, so the export loads it by path "
    "inside the Home Assistant container",
    _imports <= set(sys.stdlib_module_names) | {"__future__"}, str(sorted(_imports)),
)
R.check(
    "replay_doc's price-source literal is const's",
    replay_doc.PRICE_SOURCE_ENTITY == PRICE_SOURCE_ENTITY,
)
R.check(
    "the download's entry allowlist is the one the export reads out of const.py, values "
    "wrapped onto a second line included",
    replay_doc.conf_keys(vars(const_mod)) == CONF and len(CONF) > 50
    and {"heat_pump_capacity_limited_entity", "internal_gains_learning_enabled"} <= CONF,
    f"{len(replay_doc.conf_keys(vars(const_mod)))} against {len(CONF)}",
)


# -- the replay keeps what the house grade reads ---------------------------------
# ``presets.house_grade`` (the coordinator's house score) grades the learned
# house against the typical house of the entry's own building answers, so a
# replayed document that dropped one would grade against the default. The keys
# are those the grade itself reads off the entry, recorded at the call, never a
# list written here; answers away from every default make each read matter.
from heatpump_optimizer import presets as presets_mod  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402


class _ReadKeys(dict):
    """A config that records every key read through ``get`` or ``[]``."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.read: set[str] = set()

    def get(self, key, default=None):
        self.read.add(key)
        return super().get(key, default)

    def __getitem__(self, key):
        self.read.add(key)
        return super().__getitem__(key)


_hg_answers = {
    const_mod.CONF_BUILDING_STRUCTURE: presets_mod.STRUCTURE_MASONRY,
    const_mod.CONF_BUILDING_ERA: presets_mod.ERA_PRE_1960,
    const_mod.CONF_BUILDING_FOUNDATION: presets_mod.FOUNDATION_BASEMENT,
    const_mod.CONF_HEATED_AREA: 230.0,
}
_hg_cfg = _ReadKeys(_hg_answers)
_hg_params = ThermalParameters.from_config(dict(_hg_cfg))
_hg_full = presets_mod.house_grade(_hg_params, 1.0, _hg_cfg)
_hg_conf_names = {v for k, v in vars(const_mod).items() if k.startswith("CONF_") and isinstance(v, str)}
_hg_read = _hg_cfg.read & _hg_conf_names
_hg_kept = replay_doc.conf_keys(vars(const_mod))
R.check(
    "every entry key the house grade reads travels in the replay document's allowlist",
    bool(_hg_read) and set(_hg_answers) <= _hg_read and _hg_read <= _hg_kept,
    f"read {sorted(_hg_read)}; missing {sorted(_hg_read - _hg_kept)}",
)
_hg_replayed = presets_mod.house_grade(
    _hg_params, 1.0, {k: v for k, v in _hg_cfg.items() if k in _hg_kept})
_hg_bare = presets_mod.house_grade(
    _hg_params, 1.0, {k: v for k, v in _hg_cfg.items() if k not in _hg_read})
R.check(
    "so the replayed entry grades the house as the install does; the null: without "
    "the answers it grades otherwise",
    _hg_replayed == _hg_full and _hg_bare[0] != _hg_full[0],
    f"install {_hg_full[0]:.2f}, replayed {_hg_replayed[0]:.2f}, without {_hg_bare[0]:.2f}",
)


# -- replay_doc's rules, each at the inputs that separate its branches ----------
# The download above drives the rules with one install. These drive the edges
# it never reaches (a non-dict payload, a malformed series row, a refusal by
# ``seal``), so a rule changed in the shared copy fails here, in the gate,
# rather than only in the nightly lane's tests/replay.py.

_D = replay_doc._DROP


def _unrecorded(want: list, got: list) -> str:
    """A leak check's detail: which expected values, by position, were not recorded,
    and how many were recorded beyond them.

    Like ``seal``'s refusal it counts and never echoes a value: one expected under a
    credential key is a credential, and a check's detail is a CI log.
    """
    missing = [i for i, w in enumerate(want) if w not in got]
    extra = sum(1 for g in got if g not in want)
    return f"expected value(s) {missing} not recorded; {extra} recorded beyond them"


R.check(
    "replay_doc.numeric admits a number or its spelling and nothing else",
    [replay_doc.numeric(v) for v in ("1.5", 3, 2.5, "warm", None, ["1"])]
    == [True, True, True, False, False, False],
)
# Round-11 D7-s3-04: numeric is const.finite_float's domain, written out because
# replay_doc imports no sibling; the census drives both with the same probes,
# among them the three this copy once admitted (a bool, "nan", "inf").
_numeric_probes = ("1.5", " 7 ", 3, 2.5, -0.0, True, False, "warm", "", None, ["1"],
                   float("nan"), float("inf"), "nan", "inf", "-inf", "1e400")
_numeric_split = [(v, replay_doc.numeric(v), const_mod.finite_float(v) is not None) for v in _numeric_probes]
R.check(
    "replay_doc.numeric answers exactly as const.finite_float on every probe, "
    "refusing a bool, NaN and infinity in any spelling",
    all(a == b for _, a, b in _numeric_split)
    and not any(replay_doc.numeric(v) for v in (True, "nan", "inf", float("nan"))),
    f"{[(v, a, b) for v, a, b in _numeric_split if a != b]}",
)
# Round-11 D7-s3-04: _pv_time matches drift.utc_instant across naive and zoned instants,
# even when the host timezone is not UTC.
import os as _pv_os, time as _pv_time_mod  # noqa: E402
from heatpump_optimizer import drift as _pv_drift  # noqa: E402
_pv_time_probes = (
    datetime(2026, 6, 15, 10, 0),
    datetime(2026, 6, 15, 10, 0, tzinfo=timezone.utc),
    datetime(2026, 6, 15, 12, 0, tzinfo=timezone(timedelta(hours=2))),
    "2026-06-15T10:00:00",
    "2026-06-15T12:00:00+02:00",
)
_pv_old_tz = _pv_os.environ.get("TZ")
_pv_os.environ["TZ"] = "Asia/Tokyo"
if hasattr(_pv_time_mod, "tzset"):
    _pv_time_mod.tzset()
try:
    _pv_time_got = [
        (v, replay_doc._pv_time(v),
         _pv_drift.utc_instant(datetime.fromisoformat(v) if isinstance(v, str) else v))
        for v in _pv_time_probes
    ]
    _pv_time_bad = [
        replay_doc._pv_time(v)
        for v in (
            "not-a-time",
            "",
            None,
            123,
            "0001-01-01T00:00:00+05:00",
            "9999-12-31T23:00:00-05:00",
            datetime(1, 1, 1, 0, 0, tzinfo=timezone(timedelta(hours=5))),
        )
    ]
finally:
    if _pv_old_tz is None:
        _pv_os.environ.pop("TZ", None)
    else:
        _pv_os.environ["TZ"] = _pv_old_tz
    if hasattr(_pv_time_mod, "tzset"):
        _pv_time_mod.tzset()
R.check(
    "replay_doc._pv_time matches drift.utc_instant on every probe",
    all(a == b and a is not None and a.tzinfo is timezone.utc for _, a, b in _pv_time_got)
    and _pv_time_bad == [None] * 7,
    f"{[(v, a, b) for v, a, b in _pv_time_got if a != b]} bad={_pv_time_bad}",
)
# R11-LATE-P2-REPLAY-FINITE: _number is the shape of every numeric attribute
# and price-series value. It keeps a real number exactly when numeric does.
# Its text and bool refusals are its own shape's: the probes compare numbers.
_number_split = [(v, replay_doc._number(v) is not _D,
                  isinstance(v, (int, float)) and replay_doc.numeric(v))
                 for v in _numeric_probes if v is not None]
_nan_rows = [{"start": "2026-10-18T00:00:00+00:00", "value": v}
             for v in (float("nan"), float("inf"), float("-inf"), 1.5)]
R.check(
    "replay_doc._number keeps a value exactly when it is a number replay_doc.numeric "
    "admits, so a NaN or infinite attribute or series value is cut",
    all(a == b for _, a, b in _number_split)
    and replay_doc._number(None) is None
    and [replay_doc._number(v) for v in (float("nan"), float("inf"), float("-inf"))]
    == [_D, _D, _D]
    and replay_doc._series(_nan_rows) == [{"start": "2026-10-18T00:00:00+00:00", "value": 1.5}],
    f"{[(v, a, b) for v, a, b in _number_split if a != b]} {replay_doc._series(_nan_rows)}",
)
R.check(
    "replay_doc.json_decimal_places counts the JSON spelling's decimals, a string's as "
    "written, and answers None for a bool, a word or a non-number",
    [replay_doc.json_decimal_places(v) for v in
     (True, 1.25, 3, "59.334591", "5", "north", None, [1.5])]
    == [None, 2, 0, 6, 1, None, None, None],
)
_dropped: list = []
_cleaned = replay_doc.clean_value(
    {"api_key": "s3cret-value", "Bad Key": "x", "latitude": "north", "lat": "59.334591",
     "longitude": 18.063240, "rows": ["auto", "https://nas.example.se/cam", 7], "on": True},
    _dropped)
R.check(
    "replay_doc.clean_value drops a credential-named or malformed key, cuts a coordinate "
    "or nulls one that is no number, recurses into lists, and records what it dropped",
    _cleaned == {"latitude": None, "lat": 59.33, "longitude": 18.06,
                 "rows": ["auto", None, 7], "on": True}
    and _dropped == ["s3cret-value", "north", "https://nas.example.se/cam"],
    f"kept keys {sorted(_cleaned)}; "
    + _unrecorded(["s3cret-value", "north", "https://nas.example.se/cam"], _dropped),
)
_coord_drop: list = []
R.check(
    "replay_doc.clean_value nulls a coordinate replay_doc.numeric refuses, NaN and "
    "an infinity in any spelling, and records the text it nulled",
    replay_doc.clean_value({"latitude": "nan", "lat": float("inf"), "longitude": "1e400",
                            "lon": float("-inf"), "lng": "north"}, _coord_drop)
    == {"latitude": None, "lat": None, "longitude": None, "lon": None, "lng": None}
    and _coord_drop == ["nan", "1e400", "north"],
    f"{_coord_drop}",
)
_secret_drop: list = []
replay_doc.clean_value({"api_key": None, "password": True, "auth": {"user": "bob123456"},
                        "token": ["abc123456", 42]}, _secret_drop)
R.check(
    "everything under a credential-named key is recorded for the leak check, in a nested "
    "object or a list too, and a null or a bool under one is not",
    _secret_drop == ["bob123456", "abc123456", "42"],
    _unrecorded(["bob123456", "abc123456", "42"], _secret_drop),
)
_shape_drop: list = []
_shape_cut = replay_doc._keep_keys(
    {"x_entities": ["sensor.a", "https://nas.example.se/cam"]}, frozenset({"x_entities"}),
    _shape_drop, replay_doc._entry_shape)
R.check(
    "a value its shape cut down has what was cut recorded for the leak check",
    _shape_cut == {"x_entities": ["sensor.a"]} and _shape_drop == ["https://nas.example.se/cam"],
    f"{_shape_cut} dropped={_shape_drop}",
)
_series_in = [{"start": "2026-10-18T00:00:00+00:00", "value": 1.2, "note": "spot"},
              "junk", {"start": "2026-10-18T01:00:00+00:00"},
              {"starts_at": "2026-10-18", "total": True},
              {"end": "2026-10-18T02:00:00Z", "price": 3}]
R.check(
    "each attribute keeps only its shape: a number, a snake_case word, word-like "
    "options, a series of time-and-number rows, an ISO time",
    [replay_doc._number(v) for v in (None, 1.5, 2, True, "1")] == [None, 1.5, 2, _D, _D]
    and [replay_doc._snake(v) for v in (None, "heat", "Heat Mode", 4)] == [None, "heat", _D, _D]
    and [replay_doc._unit(v) for v in (None, "°C", "abcdefghijklmnop", "abcdefghijklmnopq", 3)]
    == [None, "°C", "abcdefghijklmnop", _D, _D]
    and replay_doc._options(None) is None and replay_doc._options("Eco") is _D
    and replay_doc._options(["Eco", "Mode 2", "x@y", 5]) == ["Eco"]
    and replay_doc._series(None) is None and replay_doc._series("x") is _D
    and replay_doc._series(_series_in) == [
        {"start": "2026-10-18T00:00:00+00:00", "value": 1.2},
        {"end": "2026-10-18T02:00:00Z", "price": 3}]
    and [replay_doc._time(v) for v in (None, "2026-10-18", "tomorrow", 5)]
    == [None, "2026-10-18", _D, _D],
    str(replay_doc._series(_series_in)),
)
R.check(
    "an entry key naming entities holds entity ids only: a bad id leaves the list, "
    "a single string or a name in an _entity key is refused, other keys pass as they are",
    replay_doc._entry_shape("x_entities", ["sensor.a", "Bad", 3]) == ["sensor.a"]
    and replay_doc._entry_shape("x_entities", "sensor.a") is _D
    and replay_doc._entry_shape("x_entity", "Anna") is _D
    and [replay_doc._entry_shape("x_entity", v) for v in (None, "", "sensor.a")]
    == [None, "", "sensor.a"]
    and replay_doc._entry_shape("mode", "Anna") == "Anna",
)
_bad = {"entry": {"data": {"not_a_conf_key": 1, "Bad Key": 2,
                           "indoor_temp_entity": "Anna's room"}, "options": None},
        "states": {"plainkey": [["t", "1", None, None]],
                   "sensor.a": [["t", "1", "attrs", None], ["t", "1", {"colour": "red"}, None],
                                ["t", "1", {"unit_of_measurement": 3}, None], "short"]},
        "loc": {"Latitude": 59.334591, "lon": 18.06}}
_found = replay_doc.violations(_bad, CONF)
R.check(
    "replay_doc.violations names each broken rule: a coordinate past two decimals, an "
    "entry key outside the allowlist or malformed, an entity key holding a name, a "
    "state key that is no entity id, attributes that are no object, outside the "
    "allowlist or the wrong shape",
    sorted(_found) == sorted([
        "loc.Latitude=59.334591: 6 decimals",
        "entry.data.not_a_conf_key: not an entry key of this integration",
        "entry.data.Bad Key: not an entry key of this integration",
        "entry.data.indoor_temp_entity: must hold entity ids only",
        "states.plainkey: not an entity id",
        "states.sensor.a[0]: attributes are not an object",
        "states.sensor.a[1].colour: attribute outside the allowlist",
        "states.sensor.a[2].unit_of_measurement: not the shape this attribute has",
        "entry.data.indoor_temp_entity: text outside the allowlist",
    ]) and replay_doc.violations(["auto", "https://nas.example.se/cam"]) == [
        "[1]: text outside the allowlist"]
    and "entry.data.not_a_conf_key: not an entry key of this integration"
    not in replay_doc.violations({"entry": {"data": {"not_a_conf_key": 1}}})
    and replay_doc.violations({"states": {"sensor.b": [["t", "1"]]}}) == [],
    "; ".join(_found),
)
R.check(
    "replay_doc.mapped_entities finds entity ids at any depth, in lists too",
    replay_doc.mapped_entities({"a": ["sensor.x", {"b": "climate.y"}], "c": "Anna",
                                "d": ("sensor.z",)}) == {"sensor.x", "climate.y"},
)


def _sealed(raw):
    try:
        return replay_doc.seal(raw, CONF)
    except replay_doc.Refused as err:
        return err


def _raw_doc(token="secretvalue123", **states):
    return replay_doc.document(
        time_zone="UTC", window=("a", "b"), recorder_schema=None,
        entry={"data": {"tibber_token": token}}, inputs=(), published=(),
        price_series_entity=None, states=states)


# A copy in a string is dropped with it; a number cannot be, so its copy refuses.
_copied = _sealed(_raw_doc(**{"sensor.a": [["t", "secretvalue123", None, None]]}))
_leaked = _sealed(_raw_doc(123456789, **{"sensor.a": [["t", 123456789, None, None]]}))
# Six characters is the shortest dropped value the leak check looks for again.
_leaked_six = _sealed(_raw_doc(123456, **{"sensor.a": [["t", 123456, None, None]]}))
_short = _sealed(_raw_doc(12345, **{"sensor.a": [["t", 12345, None, None]]}))
_unfit = _sealed(_raw_doc(plainkey=[["t", "1", None, None]]))
_ok = _sealed(_raw_doc(**{"sensor.a": [["t", "1", None, None]]}))
R.check(
    "replay_doc.seal drops a string copy of a dropped credential, refuses a document "
    "where a copy survives as a number (naming its place, not its value), and one whose "
    "sanitised form still breaks a rule, and writes a clean one",
    isinstance(_copied, dict) and "secretvalue123" not in json.dumps(_copied)
    and isinstance(_leaked, replay_doc.Refused) and "1 dropped credential value(s)" in str(_leaked)
    and ".state" in str(_leaked) and "123456789" not in str(_leaked)
    and isinstance(_leaked_six, replay_doc.Refused) and isinstance(_short, dict)
    and isinstance(_unfit, replay_doc.Refused)
    and "states.plainkey: not an entity id" in str(_unfit)
    and isinstance(_ok, dict) and _ok["entry"]["data"] == {}
    and _ok["states"] == {replay_doc.hashed_id("sensor.a", ""): [["t", "1", None, None]]},
    f"{_leaked if isinstance(_leaked, replay_doc.Refused) else type(_leaked).__name__} "
    f"{_unfit!r}",
)
from heatpump_optimizer import diagnostics as _pv_diag  # noqa: E402
_pv_diag_red = _pv_diag._without_private_ids(("person.alice", ["device_tracker.bob"]))
_pv_sealed_bad_attr = _sealed(_raw_doc(**{"sensor.a": [["t", "0", 123, None]]}))
_pv_sealed_empty_fc = _sealed(_raw_doc(**{"sensor.fc": [["t", "0", {"forecast": [], "forecast_unit": "kW"}, None]]}))
_pv_sealed_non_fc = _sealed(_raw_doc(**{"sensor.fc": [["t", "0", {"unit_of_measurement": "kW"}, None]]}))
_pv_sealed_good_fc = _sealed(_raw_doc(**{
    "sensor.fc": [["t", "0", {"detailedForecast": [
        {"period_start": "2026-06-15T10:00:00+00:00", "pv_estimate": 2.0},
        {"period_start": "2026-06-15T10:30:00+00:00", "pv_estimate": 3.0},
    ]}, None]]
}))
_pv_p_rows, _pv_p_u, _pv_p_k, _pv_p_err = replay_doc.parse_pv_forecast_attributes({
    "forecast": [
        {"start": "2026-06-15T10:00:00+00:00", "end": "2026-06-15T10:00:00+00:00", "value": 1.0},
        {"start": "2026-06-15T11:00:00+00:00", "end": "bad-end", "value": 2.0},
        {"start": "2026-06-15T12:00:00+00:00", "end": "2026-06-15T12:30:00+00:00", "value": 4.0},
    ],
    "forecast_unit": "kW",
})
R.check(
    "replay_doc PV forecast parser, seal canonicalisation, and diagnostics tuple redaction enforce every shape edge",
    _pv_diag_red == ["**REDACTED**", ["**REDACTED**"]]
    and replay_doc.parse_pv_forecast_attributes(None) == (None, None, None, "no_forecast_attribute")
    and replay_doc.parse_pv_forecast_attributes(123) == (None, None, None, "no_forecast_attribute")
    and replay_doc.parse_pv_forecast_attributes({"watts": [1, 2]}) == (None, None, None, "invalid_series")
    and replay_doc.parse_pv_forecast_attributes({"forecast": "bad", "forecast_unit": "kW"}) == (None, None, None, "invalid_series")
    and replay_doc.parse_pv_forecast_attributes({"forecast": 123, "forecast_unit": "kW"}) == (None, None, None, "invalid_series")
    and replay_doc.parse_pv_forecast_attributes({"forecast": [{"start": "2026-06-15T10:00:00+00:00", "end": "2026-06-15T11:00:00+00:00", "value": 2.0}]}) == (None, None, None, "no_unit")
    and replay_doc.parse_pv_forecast_attributes({"forecast": [{"start": "2026-06-15T10:00:00+00:00", "value": 2.0}], "forecast_unit": "kW", "forecast_kind": 123}) == (None, None, None, "invalid_series")
    and replay_doc.parse_pv_forecast_attributes({"forecast": [{"start": "2026-06-15T10:00:00+00:00", "value": 2.0}], "forecast_unit": "kW", "forecast_kind": "bogus"}) == (None, None, None, "invalid_series")
    and replay_doc.parse_pv_forecast_attributes({"forecast": [{"start": "2026-06-15T10:00:00+00:00", "value": 2.0}], "forecast_unit": "kW", "forecast_kind": "sample"})[1:] == ("kW", "sample", None)
    and replay_doc.parse_pv_forecast_attributes({"detailedForecast": [{"period_start": "2026-06-15T10:00:00+00:00", "pv_estimate": 1.0}]}) == (None, None, None, "invalid_series")
    and _pv_p_err is None and _pv_p_u == "kW" and _pv_p_k == "period" and len(_pv_p_rows or ()) == 1 and _pv_p_rows[0][2] == 4.0
    and isinstance(_pv_sealed_bad_attr, dict)
    and isinstance(_pv_sealed_empty_fc, dict) and "forecast_kind" not in (_pv_sealed_empty_fc["states"][replay_doc.hashed_id("sensor.fc", "")][0][2] or {})
    and isinstance(_pv_sealed_non_fc, dict)
    and isinstance(_pv_sealed_good_fc, dict) and (_pv_sealed_good_fc["states"][replay_doc.hashed_id("sensor.fc", "")][0][2] or {}).get("forecast_kind") == "period",
    f"diag={_pv_diag_red!r} rows={_pv_p_rows!r} sealed={(type(_pv_sealed_bad_attr).__name__, type(_pv_sealed_good_fc).__name__)}",
)
_homes = [{"entity_id": f"sensor.price_{h}", "platform": "tibber", "unique_id": h,
           "translation_key": "electricity_price"} for h in ("home1", "home2")]
try:
    _none_chosen = replay_doc.choose_price_entity({}, _homes, lambda e: True)
except replay_doc.Refused as err:
    _none_chosen = err
R.check(
    "with two live Tibber homes the entry's own price_entity decides, and without one "
    "the choice is refused by count, naming neither candidate (the bundle carries the "
    "text; tests/replay.py pins the export's exit listing both)",
    replay_doc.choose_price_entity({"price_entity": "sensor.price_home2"}, _homes,
                                   lambda e: True) == "sensor.price_home2"
    and replay_doc.choose_price_entity({"price_entity": "sensor.price_home2"}, _homes,
                                       lambda e: e.endswith("home1")) == "sensor.price_home1"
    and isinstance(_none_chosen, replay_doc.Refused)
    and "found 2 usable of 2" in str(_none_chosen)
    and "price_home" not in str(_none_chosen),
    repr(_none_chosen),
)


# -- the nightly lane's judge of the same two downloads (A16) ----------------


def _a16(inline_payload, capped_payload,
         encode=lambda o: json.dumps({"data": o}, indent=2).encode(), cap=40000):
    checks = nightly_ha.Checks()
    nightly_ha.check_a16(checks, {"debug": inline_payload}, {"debug": capped_payload},
                         cap, encode)
    return {name: ok for name, (ok, _detail) in checks.results.items()}


def _refuse(_obj):
    raise TypeError("not serializable")


R.check(
    "the nightly A16 judge passes a whole bundle and a summary past the cap, and fails "
    "each swapped, and a bundle its serializer refuses",
    _a16(whole, big) == {"a16:debug_inline": True, "a16:debug_capped": True}
    and _a16(big, whole) == {"a16:debug_inline": False, "a16:debug_capped": False}
    and _a16(whole, big, _refuse) == {"a16:debug_inline": False, "a16:debug_capped": False},
)
R.check(
    "the nightly A16 judge fails a bundle carried whole whose download is over the cap",
    _a16(whole, big, cap=100)["a16:debug_inline"] is False,
)
R.check(
    "the nightly A16 judge fails a download over the cap that does not say it is a summary",
    _a16(whole, {k: v for k, v in big.items() if k != "inline"})["a16:debug_capped"] is False,
)
R.check(
    "the nightly lane demands both A16 checks by name",
    {"a16:debug_inline", "a16:debug_capped"} <= set(nightly_ha.INSIDE_CHECKS),
)

# -- A16's download writer, against Home Assistant's two writer signatures ----
# Run 37753990323 at 816547ef: 2025.2.0's writer returns a StringPayload body,
# which has no len(); stable's inserts data_issues before filename, so the
# five positional arguments left d_id unbound. Both stand-ins below copy those
# two shapes; the body type is aiohttp's: bytes reach it only through write().
import threading  # noqa: E402
import types  # noqa: E402


class _StringPayload:
    def __init__(self, text: str):
        self._bytes = text.encode()

    async def write(self, writer) -> None:
        await writer.write(self._bytes)


class _Response:
    def __init__(self, body, status: int = 200):
        self.body, self.status = body, status


async def _writer_2025_2(hass, data, filename, domain, d_id, sub_id=None):
    return _Response(_StringPayload(json.dumps({"data": data}, indent=2)))


async def _writer_2025_10(hass, data, data_issues, filename, domain, d_id, sub_id=None):
    body = {"data": data} if data_issues is None else {"data": data, "issues": data_issues}
    return _Response(_StringPayload(json.dumps(body, indent=2)))


async def _writer_bytes(hass, data, filename, domain, d_id, sub_id=None):
    return _Response(json.dumps({"data": data}).encode())


async def _writer_500(hass, data, filename, domain, d_id, sub_id=None):
    return _Response(None, status=500)


async def _writer_unknown(hass, data, filename, domain, d_id, mystery):
    return _Response(_StringPayload("{}"))


def _written(fn, payload=None):
    """``ha_download_writer``'s bytes with ``fn`` as HA's writer, or the refusal."""
    import homeassistant.components.diagnostics as ha_diag

    helpers_json = types.ModuleType("homeassistant.helpers.json")
    helpers_json.ExtendedJSONEncoder = json.JSONEncoder
    saved = sys.modules.get("homeassistant.helpers.json")
    sys.modules["homeassistant.helpers.json"] = helpers_json
    ha_diag._async_get_json_file_response = fn
    loop = asyncio.new_event_loop()
    thread = threading.Thread(target=loop.run_forever, daemon=True)
    thread.start()
    try:
        writer, name = nightly_ha.ha_download_writer(
            types.SimpleNamespace(loop=loop), DOMAIN, "e1")
        return writer({"k": 1} if payload is None else payload), name
    except Exception as exc:  # noqa: BLE001 - the refusal is the result
        return exc, None
    finally:
        loop.call_soon_threadsafe(loop.stop)
        thread.join(5)
        loop.close()
        del ha_diag._async_get_json_file_response
        if saved is None:
            sys.modules.pop("homeassistant.helpers.json", None)
        else:
            sys.modules["homeassistant.helpers.json"] = saved


for _label, _fn in (("2025.2.0", _writer_2025_2), ("2025.10", _writer_2025_10)):
    _got, _name = _written(_fn)
    R.check(
        f"A16's download writer returns the bytes of HA's {_label} writer, whose "
        "body is a payload with no len()",
        isinstance(_got, bytes) and json.loads(_got)["data"] == {"k": 1}
        and _name == "diagnostics._async_get_json_file_response",
        repr(_got)[:200],
    )
_got, _ = _written(_writer_2025_10)
R.check(
    "A16 passes data_issues as the list HA passes, so the file carries its issues section",
    isinstance(_got, bytes) and json.loads(_got).get("issues") == [],
    repr(_got)[:200],
)
_got, _ = _written(_writer_bytes)
R.check(
    "A16's download writer returns a bytes body as it is",
    _got == json.dumps({"data": {"k": 1}}).encode(),
    repr(_got)[:200],
)
_got, _ = _written(_writer_500)
R.check(
    "A16's download writer refuses a response HA's writer failed (status 500, no body)",
    isinstance(_got, Exception) and "500" in str(_got),
    repr(_got)[:200],
)
_got, _ = _written(_writer_unknown)
R.check(
    "A16's download writer refuses a writer parameter it cannot bind, naming it",
    isinstance(_got, Exception) and "mystery" in str(_got),
    repr(_got)[:200],
)

dt_util.freeze(None)
debugger._COLLECTORS.clear()
# -- R10-DIAG-REDACT: a redacted value is redacted wherever else it reaches ---
# The download's redaction is keyed: ``tibber_token`` and ``name`` are blanked
# and ``latitude``/``longitude`` and ``solar_location`` blanked. D15's
# production triage found dropped credential values surviving elsewhere in the
# same payload. Each value the keyed passes remove is planted below in every
# section of the download -- under an unredacted key, inside a message, as a
# key, and as an unkeyed number -- and none may come back.
NAME = "Villa Solbacken"
EXACT = ("59.334591", "18.06324")  # the install's solar_location, as text
OPTIONS_TOKEN = "tibber-options-fedcba9876543210"  # a token reauth saved in options
PRIVATE = (TOKEN, OPTIONS_TOKEN, NAME, *EXACT)


def _leak_text(tag):
    return f"{tag}: {TOKEN} {OPTIONS_TOKEN} for {NAME} at {EXACT[0]},{EXACT[1]}"


def _value_pass(on):
    """``diagnostics._without_values`` as it is, or switched off (the control)."""
    saved = diagnostics_mod.__dict__.get("_without_values")
    if not on and saved is not None:
        diagnostics_mod._without_values = lambda value, private: value
    return saved


def _value_pass_restore(saved):
    if saved is not None:
        diagnostics_mod._without_values = saved


async def _planted_download(value_pass=True):
    """The replay install with every private value planted in every section."""
    hass, entry, coord, collector = _replay_install(plant_entry={
        "name": NAME, "ecl110_state_topic": f"ecl/{TOKEN}/state"})
    entry.options = {**entry.options, "tibber_token": OPTIONS_TOKEN}
    folder = tempfile.mkdtemp()
    (Path(folder) / ".storage").mkdir()
    hass.config.path = lambda *parts: str(Path(folder, *parts))
    (Path(folder) / ".storage" / debugger.store_keys("rp")["accuracy"]).write_text(
        json.dumps({"version": 1, "data": {"note": _leak_text("store"),
                                           "lat": float(EXACT[0])}}))
    # Diagnostics reads the mode from the published view (ADR-005), so the plant goes there.
    coord.diagnostics_state = lambda: CoordinatorDiagnostics(mode=_leak_text("mode"))
    coord.data = {"insight": {"last_diagnosis": _leak_text("diagnosis")},
                  "problem_messages": [_leak_text("input")],
                  "current_action": _leak_text("plan"),
                  "dhw_cooling_rate": _leak_text("learning")}
    collector.rows = [_row(note=_leak_text("row"), lon=float(EXACT[1]), **{TOKEN: 1})]
    collector.snapshots = [{"t": T0.isoformat(), "cycle": 1,
                            "data": json.dumps({"msg": _leak_text("snapshot")})}]
    collector.self_tests = {"feeds": {"error": _leak_text("self-test")}}
    # Part F's sections: a trace cell and a lifecycle row, each carrying the text.
    collector.trace = [{"start": T0.isoformat(), "n": 1, "gap": "0",
                        "cols": {"heat_pump_mode_entity": _leak_text("trace")}}]
    collector.lifecycle = [{"t": T0.isoformat(), "event": "load", "version": _leak_text("life")}]
    collector.issued_forecasts = [{
        "t": T0.isoformat(), "n": 1, "step_minutes": 15, "price_source": "tibber",
        "cols": {"prices": _leak_text("forecast"), "price_known": "1",
                 "outdoor_temps": "0.00", "wind_speeds": "0.00",
                 "precipitation": "0.00", "solar_radiation": "0.0", "humidity": "50.0"},
    }]
    dt_util.freeze(T0 + timedelta(days=1))
    saved = _value_pass(value_pass)
    try:
        return await diagnostics_mod.async_get_config_entry_diagnostics(hass, entry)
    finally:
        _value_pass_restore(saved)
        debugger._COLLECTORS.pop(coord, None)
        dt_util.freeze(None)


async def _clean_download(value_pass):
    saved = _value_pass(value_pass)
    try:
        return await _replay_download()
    finally:
        _value_pass_restore(saved)


def _walk_leaves(node, path=""):
    """``(path, key or value)`` for every key and every leaf of ``node``."""
    if isinstance(node, dict):
        for key, value in node.items():
            yield f"{path}.{key}", key
            yield from _walk_leaves(value, f"{path}.{key}")
    elif isinstance(node, (list, tuple)):
        for i, value in enumerate(node):
            yield from _walk_leaves(value, f"{path}[{i}]")
    else:
        yield path, node


def _private(text):
    return any(value in str(text) for value in PRIVATE)


def _carrying(download):
    """Every path of ``download`` whose key or value still holds a private value."""
    return sorted({path for path, leaf in _walk_leaves(download) if _private(leaf)})


planted_dl = asyncio.run(_planted_download())
planted_open = asyncio.run(_planted_download(value_pass=False))
planted_paths = _carrying(planted_open)
# The census of sections is the download's own keys, and the bundle's, so a
# section a later change adds is refused here until the fixture plants in it.
# The exempt ones carry no text the install supplies: a constant, config key
# names, version stamps, and the export's clock. The replay half is exempt
# because ``seal`` refuses to write a dropped value in it (checked above). The
# heat-curve record is numbers and the restore hook's own consumer keys: its
# entity is the config section's (heat_curve.diagnostics).
EXEMPT = {".exported_at", ".entry", ".config_overridden_by_options", ".domain",
          ".debug.schema", ".debug.replay", ".heat_curve"}
SECTIONS = {f".{key}" for key in planted_open if key != "debug"} | {
    f".debug.{key}" for key in planted_open["debug"]}
_unplanted = sorted(section for section in SECTIONS - EXEMPT if not any(
    path == section or path.startswith((f"{section}.", f"{section}[")) for path in planted_paths))
R.check(
    "the fixture plants a private value in every section of the download and of its "
    "debug bundle, bar the exempt ones, and every exempt one is still a section",
    _unplanted == [] and EXEMPT <= SECTIONS,
    f"unplanted={_unplanted} exempt-gone={sorted(EXEMPT - SECTIONS)}",
)
R.check(
    "Download diagnostics carries none of the values its redaction removes -- the "
    "token, the entry name, the exact coordinate -- in any section, under any key",
    _carrying(planted_dl) == [],
    "; ".join(_carrying(planted_dl)),
)
_untouched = {(path, repr(leaf)) for path, leaf in _walk_leaves(planted_dl)}
_moved = [path for path, leaf in _walk_leaves(planted_open)
          if not _private(path) and not _private(leaf) and (path, repr(leaf)) not in _untouched]
R.check(
    "the null control: every field of the planted download that holds no private value "
    "comes out as it would without the value pass",
    _moved == [],
    "; ".join(_moved[:5]),
)
R.check(
    "the null control: with nothing private planted elsewhere, the value pass leaves the "
    "download byte-identical",
    json.dumps(asyncio.run(_clean_download(True)), sort_keys=True)
    == json.dumps(asyncio.run(_clean_download(False)), sort_keys=True),
)

_six = "x" * replay_doc.LEAK_MIN_CHARS
R.check(
    "the value pass searches for a removed value at the leak check's shortest length and "
    "not one character under it, for a coordinate as for any other, and "
    "never for a flag",
    diagnostics_mod._private_values([{"name": _six, "x": [{"name": _six[1:]}],
                                      "tibber_token": True,
                                      "solar_location": {"latitude": -123.4,
                                                         "longitude": float(EXACT[1])}}])
    == {_six, "-123.4", EXACT[1]},
    str(diagnostics_mod._private_values([{"name": _six, "x": [{"name": _six[1:]}]}])),
)
R.check(
    "the value pass redacts a private value inside text, as a key, and as a number, in a "
    "tuple too, and leaves a flag and any other number alone",
    diagnostics_mod._without_values(
        {"a": ("x abcdef y", 18.06324, True, 7), "abcdef": 1}, frozenset({"abcdef", "18.06324"}))
    == {"a": ["x **REDACTED** y", "**REDACTED**", True, 7], "**REDACTED**": 1},
)
_odd_leaf = T0 + timedelta(minutes=7)  # a leaf neither text nor a number
R.check(
    "a removed leaf of any other type is searched for and redacted by its text, as a "
    "number is, and a None, shorter than any value searched for, is left alone",
    diagnostics_mod._private_values({"name": _odd_leaf, "tibber_token": None}) == {str(_odd_leaf)}
    and diagnostics_mod._without_values({"at": _odd_leaf, "none": None, "n": f"{_odd_leaf}"},
                                        frozenset({str(_odd_leaf)}))
    == {"at": "**REDACTED**", "none": None, "n": "**REDACTED**"},
    str(diagnostics_mod._private_values({"name": _odd_leaf, "tibber_token": None})),
)

# -- #2814, P119: the download says when it was taken, and how old each part is --
#
# The payload's ``plan_age_minutes`` is the plan's age when the payload was
# built; the live bundle read 0.8 for a plan 14 minutes old at the export.
# The finished collection's rows are as old as the collection's end, which the
# manifest did not say: ``days`` is the configured length.
from heatpump_optimizer import drift  # noqa: E402

PUBLISHED = T0 + timedelta(days=10)


async def _aged_download(after, rows=()):
    """The download ``after`` past a plan solved at ``PUBLISHED`` whose payload
    still says 0.8 minutes, with ``rows`` in a finished collection."""
    coord = FakeCoordinator({"last_optimization": PUBLISHED, "plan_age_minutes": 0.8})
    coord.integration_version = "0.0.0"
    entry = FakeEntry(entry_id="aged", options={CONF_DEBUG_COLLECT: True})
    entry.runtime_data = coord
    hass = _disk_hass(tempfile.gettempdir())
    collector = debugger.DebugCollector(hass, "aged", lambda c: c.close())
    collector.started_at, collector.final, collector.rows = T0, True, list(rows)
    debugger._COLLECTORS[coord] = collector
    dt_util.freeze(PUBLISHED + after)
    try:
        return await diagnostics_mod.async_get_config_entry_diagnostics(hass, entry)
    finally:
        debugger._COLLECTORS.pop(coord, None)
        dt_util.freeze(None)


_rows = [{"t": (T0 + timedelta(hours=h)).isoformat(), "mode": "auto"} for h in (0, 3, 1)]
aged = asyncio.run(_aged_download(timedelta(minutes=14), _rows))
fresh = asyncio.run(_aged_download(timedelta(minutes=1)))
ahead = asyncio.run(_aged_download(timedelta(minutes=-5)))
R.check(
    "the download's plan age is measured at the export: 14 minutes after the solve it "
    "reads 14, whatever the payload said when it was published",
    aged["plan"]["plan_age_minutes"] == 14.0,
    str(aged["plan"]["plan_age_minutes"]),
)
R.check(
    "the null control: a plan solved a minute before the export reads 1",
    fresh["plan"]["plan_age_minutes"] == 1.0,
    str(fresh["plan"]["plan_age_minutes"]),
)
R.check(
    "a plan stamped ahead of the export clock has an unknowable age, never 0, and a "
    "payload with no solve has none",
    ahead["plan"]["plan_age_minutes"] is None
    and diagnostics_mod._plan_summary({}, PUBLISHED)["plan_age_minutes"] is None,
    f'{ahead["plan"]["plan_age_minutes"]}',
)
R.check(
    "the download carries its own export time, outside the debug half, read from the "
    "clock the debug manifest's generated_at reads",
    aged["exported_at"] == (PUBLISHED + timedelta(minutes=14)).isoformat()
    == aged["debug"]["manifest"]["generated_at"],
    f'{aged.get("exported_at")} / {aged["debug"]["manifest"]["generated_at"]}',
)
_manifest_window = {key: aged["debug"]["manifest"].get(key)
           for key in ("first_row_at", "last_row_at", "span_hours", "age_hours")}
R.check(
    "the manifest labels the finished collection: its first and last row, the 3 h the "
    "rows span, and the last row's age at the export, not the configured 7 days",
    _manifest_window == {"first_row_at": T0.isoformat(),
                "last_row_at": (T0 + timedelta(hours=3)).isoformat(),
                "span_hours": 3.0,
                "age_hours": round((timedelta(days=10, minutes=14)
                                    - timedelta(hours=3)).total_seconds() / 3600.0, 1)},
    str(_manifest_window),
)
R.check(
    "a collection with no row has no window, and a row stamped ahead of the export "
    "clock has an unknowable age, never 0",
    set(fresh["debug"]["manifest"][key] for key in _manifest_window) == {None}
    and debugger.collection_window(_rows, T0)["age_hours"] is None,
    str(debugger.collection_window(_rows, T0)),
)
R.check(
    "a stored instant's age is the seconds to now, none for text that does not parse, "
    "and none for an instant ahead of now",
    drift.stored_age_seconds(T0.isoformat(), T0 + timedelta(minutes=2)) == 120.0
    and drift.stored_age_seconds(T0, T0) == 0.0
    and drift.stored_age_seconds("garbage", T0) is None
    and drift.stored_age_seconds(T0 + timedelta(seconds=1), T0) is None,
)

# -- #2814's residue: the input ages, the stale flag and the self-tests' run time --
#
# The payload's input ages are their ages when the inputs were read and its
# ``plan_stale`` is judged then too; the stored self-test results carried no time.


async def _published_download(after, solved_before, interval=None):
    """The download ``after`` past a payload published at ``PUBLISHED``, for a plan
    solved ``solved_before`` that, and inputs read at the publish instant."""
    coord = FakeCoordinator({
        "last_optimization": PUBLISHED - solved_before, "plan_stale": False,
        "input_ages_minutes": {"indoor": 2.0}, "input_ages_at": PUBLISHED,
        "input_problems": [{"input": "indoor", "age_minutes": 2.0}],
    }, **({"_config": {"optimization_interval": interval}} if interval else {}))
    entry = FakeEntry(entry_id="published", options={})
    entry.runtime_data = coord
    dt_util.freeze(PUBLISHED + after)
    try:
        return await diagnostics_mod.async_get_config_entry_diagnostics(FakeHass(), entry)
    finally:
        dt_util.freeze(None)


from heatpump_optimizer.inputs import (  # noqa: E402
    InputHealth, InputReader, InputReading, health_summary, stale_summary,
)

R.check(
    "an input reader stamps its health with the instant its ages are measured from",
    InputReader(FakeHass(), {}, now=lambda: PUBLISHED).health.read_at == PUBLISHED,
)
_late = asyncio.run(_published_download(timedelta(minutes=14), timedelta(minutes=1)))
_at_publish = asyncio.run(_published_download(timedelta(0), timedelta(minutes=1)))
_overdue = asyncio.run(_published_download(timedelta(minutes=95), timedelta(minutes=1)))
# At a 15-minute interval three missed cycles are 45 minutes, under the
# 90-minute floor, so a plan solved 60 minutes ago is fresh: this tells the
# floor from the cycles (the default interval's 3 cycles are exactly the floor).
_at_floor = asyncio.run(_published_download(timedelta(0), timedelta(minutes=60), interval=15))
R.check(
    "the download's input ages are re-based to the export: read 2 minutes old and "
    "exported 14 minutes later, they read 16",
    _late["inputs"]["input_ages_minutes"] == {"indoor": 16.0}
    and _late["inputs"]["input_problems"][0]["age_minutes"] == 16.0,
    str(_late["inputs"]),
)
R.check(
    "the null control: a download taken at the publish instant reads the published ages",
    _at_publish["inputs"]["input_ages_minutes"] == {"indoor": 2.0}
    and _at_publish["inputs"]["input_problems"][0]["age_minutes"] == 2.0,
    str(_at_publish["inputs"]),
)
R.check(
    "input ages with no read instant, or one ahead of the export, stay as published",
    diagnostics_mod._inputs_at({"input_ages_minutes": {"x": 1.0}}, PUBLISHED)
    == {"input_ages_minutes": {"x": 1.0}}
    and diagnostics_mod._inputs_at(
        {"input_ages_minutes": {"x": 1.0}, "input_ages_at": PUBLISHED},
        PUBLISHED - timedelta(minutes=1))["input_ages_minutes"] == {"x": 1.0},
)

# One age, one input: the message is an age-bearing field too, and the two
# verdicts beside it are judged at the same instant as the numbers. A payload
# that said "20 min" and, exported 40 minutes later, reports a 60-minute age
# beside it states two ages for one input (#2873's fix review, R8b).

_WATCHDOG = {
    "input_ages_minutes": {"indoor": 20.0},
    "input_ages_at": PUBLISHED,
    "input_problems": [{"input": "indoor", "entity_id": "sensor.indoor",
                        "problem": "stale", "age_minutes": 20.0,
                        "max_age_minutes": 30.0}],
    "problem_inputs": [],
    "problem_messages": ["sensor.indoor: stale (last report 20 min)"],
    "input_health": "ok",
    "stale_inputs": [],
}


async def _watchdog_download(after):
    coord = FakeCoordinator(dict(_WATCHDOG))
    entry = FakeEntry(entry_id="watchdog", options={})
    entry.runtime_data = coord
    dt_util.freeze(PUBLISHED + after)
    try:
        return await diagnostics_mod.async_get_config_entry_diagnostics(FakeHass(), entry)
    finally:
        dt_util.freeze(None)


def _message_age(message):
    """The age a ``(last report N min)`` problem message states."""
    return float(message.rsplit("last report ", 1)[1].split(" min", 1)[0])


_crossed = asyncio.run(_watchdog_download(timedelta(minutes=40)))
_at_read = asyncio.run(_watchdog_download(timedelta(0)))
R.check(
    "one export states one age for one input: the problem message, the problem's "
    "age_minutes and input_ages_minutes all read 60 after a 40-minute-late "
    "export, and both verdicts are judged at that same instant",
    _message_age(_crossed["inputs"]["problem_messages"][0]) == 60.0
    and _crossed["inputs"]["input_problems"][0]["age_minutes"] == 60.0
    and _crossed["inputs"]["input_ages_minutes"] == {"indoor": 60.0}
    and _crossed["inputs"]["stale_inputs"] == ["indoor"]
    and _crossed["inputs"]["input_health"] == "1 stale",
    str(_crossed["inputs"]),
)
R.check(
    "the null control for the same payload: exported at the publish instant, the "
    "message reads the published 20 minutes, the ages do not move, and the "
    "verdicts stay as published",
    _message_age(_at_read["inputs"]["problem_messages"][0]) == 20.0
    and _at_read["inputs"]["input_problems"][0]["age_minutes"] == 20.0
    and _at_read["inputs"]["input_ages_minutes"] == {"indoor": 20.0}
    and _at_read["inputs"]["stale_inputs"] == []
    and _at_read["inputs"]["input_health"] == "ok",
    str(_at_read["inputs"]),
)
# The other direction: a reading that was a problem but not stale at publication
# crosses its own limit as the export slides away from it, so it becomes stale
# there and both its message and the verdicts follow. The boundary is the
# input's own limit exactly: at it the reading is fresh, a minute past it stale.
_UNIT_PROBLEM = {
    "input_ages_minutes": {"power": 29.0},
    "input_ages_at": PUBLISHED,
    "input_problems": [{"input": "power", "entity_id": "sensor.power",
                        "problem": "unknown_unit", "age_minutes": 29.0,
                        "max_age_minutes": 30.0}],
    "problem_messages": ["sensor.power: unknown unit"],
    "input_health": "1 missing",
    "stale_inputs": [],
}


async def _unit_download(after):
    coord = FakeCoordinator(dict(_UNIT_PROBLEM))
    entry = FakeEntry(entry_id="unit", options={})
    entry.runtime_data = coord
    dt_util.freeze(PUBLISHED + after)
    try:
        return await diagnostics_mod.async_get_config_entry_diagnostics(FakeHass(), entry)
    finally:
        dt_util.freeze(None)


_at_limit = asyncio.run(_unit_download(timedelta(minutes=1)))
_past_limit = asyncio.run(_unit_download(timedelta(minutes=2)))
R.check(
    "an input's own limit is the boundary: at it the reading is not stale, a "
    "minute past it the export makes it stale and its verdicts follow the age",
    _at_limit["inputs"]["input_problems"][0]["age_minutes"] == 30.0
    and _at_limit["inputs"]["stale_inputs"] == []
    and _at_limit["inputs"]["input_health"] == "1 missing"
    and _at_limit["inputs"]["problem_messages"] == ["sensor.power: unknown unit"]
    and _past_limit["inputs"]["input_problems"][0]["age_minutes"] == 31.0
    and _past_limit["inputs"]["input_problems"][0]["problem"] == "stale"
    and _past_limit["inputs"]["stale_inputs"] == ["power"]
    and _past_limit["inputs"]["input_health"] == "1 stale"
    and _past_limit["inputs"]["problem_messages"] == ["sensor.power: stale (last report 31 min)"],
    str([_at_limit["inputs"], _past_limit["inputs"]]),
)
# The verdict the export publishes is this summary, so its two classes and its
# empty case are pinned here too: the cheap driver for a shared function.
_health = InputHealth(readings={
    "a": InputReading(key="a", entity_id="sensor.a", problem="stale"),
    "b": InputReading(key="b", entity_id="sensor.b", problem="unavailable"),
})
_only_missing = InputHealth(readings={
    "b": InputReading(key="b", entity_id="sensor.b", problem="unavailable"),
})
R.check(
    "the diagnostic entity's summary counts each failure class, and reads ok with "
    "neither",
    stale_summary(_health) == "1 stale, 1 missing"
    and stale_summary(_only_missing) == "1 missing"
    and stale_summary(InputHealth()) == "ok",
    str([stale_summary(_health), stale_summary(_only_missing),
         stale_summary(InputHealth())]),
)
# The export renders its own `input_health` from the same function, off the two
# sets it judges, so all four combinations of the shared wording are pinned.
R.check(
    "the shared summary wording names each class present and ok for neither",
    health_summary(set(), set()) == "ok"
    and health_summary({"a"}, set()) == "1 stale"
    and health_summary(set(), {"b"}) == "1 missing"
    and health_summary({"a"}, {"b"}) == "1 stale, 1 missing",
    str([health_summary(set(), set()), health_summary({"a"}, set()),
         health_summary(set(), {"b"}), health_summary({"a"}, {"b"})]),
)
R.check(
    "the download judges plan_stale at the export with the coordinator's limit: at "
    "a 15-minute interval a plan solved 60 minutes ago is fresh, under the "
    "90-minute floor, and stale 96 minutes after it",
    _overdue["plan"]["plan_stale"] is True and _late["plan"]["plan_stale"] is False
    and _at_publish["plan"]["plan_stale"] is False
    and _at_floor["plan"]["plan_stale"] is False,
    f'{_overdue["plan"]["plan_stale"]} {_late["plan"]["plan_stale"]} {_at_floor["plan"]["plan_stale"]}',
)
# An instant ahead of the export cannot be dated, so the payload's verdict is
# the only evidence: re-judging it there would invent "fresh" from no age.
_ahead_plan = {"last_optimization": PUBLISHED + timedelta(minutes=5)}
R.check(
    "a plan the export clock cannot date keeps the payload's plan_stale, and one the "
    "payload never judged publishes none",
    diagnostics_mod._plan_summary({**_ahead_plan, "plan_stale": True}, PUBLISHED, 90.0)
    ["plan_stale"] is True
    and diagnostics_mod._plan_summary(_ahead_plan, PUBLISHED, 90.0)["plan_stale"] is None
    and diagnostics_mod._plan_summary(
        {"last_optimization": PUBLISHED - timedelta(minutes=95), "plan_stale": False},
        PUBLISHED, 90.0)["plan_stale"] is True,
    str([diagnostics_mod._plan_summary({**_ahead_plan, "plan_stale": True},
                                       PUBLISHED, 90.0)["plan_stale"],
         diagnostics_mod._plan_summary(_ahead_plan, PUBLISHED, 90.0)["plan_stale"]]),
)
with tempfile.TemporaryDirectory() as tmp:
    dt_util.freeze(T0 + timedelta(hours=5))
    try:
        _, _timed, _, _timed_reload, _ = asyncio.run(_finish(tmp))
        _timed_bundle = asyncio.run(_timed.async_bundle(_coord(integration_version="0")))
    finally:
        dt_util.freeze(None)
R.check(
    "the self-tests' run time is stored with them, survives a reload, and the manifest "
    "states it and its age at the export",
    _timed.self_tests_at == T0 + timedelta(hours=5)
    and _timed_reload.self_tests_at == _timed.self_tests_at
    and admitted("debug", _timed.as_dict())
    and _timed_bundle["manifest"]["self_tests_at"] == (T0 + timedelta(hours=5)).isoformat()
    and _timed_bundle["manifest"]["self_tests_age_hours"] == 0.0,
    f"{_timed.self_tests_at} {_timed_reload.self_tests_at}",
)
_cleared_at, _ = _collector()
_cleared_at.started_at, _cleared_at.final = T0, True
_cleared_at.self_tests, _cleared_at.self_tests_at = {"feeds": {"ms": 1.0}}, T0
_cleared_at.restart()
R.check(
    "starting a finished collection again clears its self-tests' run time",
    _cleared_at.self_tests_at is None and "self_tests_at" not in _cleared_at.as_dict(),
)
from heatpump_optimizer import coordinator as coordinator_mod  # noqa: E402

_limit = coordinator_mod.plan_stale_limit_minutes
R.check(
    "a stale limit needs a numeric interval: a bool is no interval, a string is no "
    "interval, and zero is a number the 90-minute floor still lifts",
    _limit(types.SimpleNamespace(optimization_interval=True)) is None
    and _limit(types.SimpleNamespace(optimization_interval="15")) is None
    and _limit(types.SimpleNamespace(optimization_interval=0)) == 90.0,
    # Only the bool read is reported: the string read raises under a guard
    # that admits it, and a detail built from it would hide the check's name.
    f"{_limit(types.SimpleNamespace(optimization_interval=True))!r}",
)
# The coordinator's own predicate, called unbound over the two reads it makes:
# at three 30-minute cycles the limit is exactly 90 minutes, so an age exactly
# at it is the boundary the comparison owns.
_at_limit = types.SimpleNamespace(
    effective_config=types.SimpleNamespace(optimization_interval=30),
    _plan_age_minutes=lambda: 90.0,
)
_past_limit = types.SimpleNamespace(
    effective_config=_at_limit.effective_config,
    _plan_age_minutes=lambda: 90.1,
)
_stale = coordinator_mod.HeatPumpOptimizerCoordinator._plan_is_stale
R.check(
    "a plan exactly at the limit is not stale, and a tenth of a minute past it is",
    _stale(_at_limit) is False and _stale(_past_limit) is True,
    f"{_stale(_at_limit)} {_stale(_past_limit)}",
)
# The stored run time and the stored results travel together: a collector
# holding an instant without the results writes neither, rather than a
# timestamp with nothing it stamps.
_only_instant, _ = _collector()
_only_instant.self_tests, _only_instant.self_tests_at = None, T0
R.check(
    "a stored run time with no stored results is left out of the document: the two "
    "are written together or not at all",
    "self_tests_at" not in _only_instant.as_dict(),
    str(sorted(_only_instant.as_dict())),
)
R.check(
    "a plan exactly at the limit is fresh at the export, and one a minute past it "
    "is stale",
    diagnostics_mod._plan_summary(
        {"last_optimization": PUBLISHED - timedelta(minutes=90)}, PUBLISHED, 90.0
    )["plan_stale"] is False
    and diagnostics_mod._plan_summary(
        {"last_optimization": PUBLISHED - timedelta(minutes=91)}, PUBLISHED, 90.0
    )["plan_stale"] is True,
)

# -- The export re-judges staleness by the reader's own precedence (#2873, round 3) --
#
# A fault code outranks staleness at the reader (D1-s5-52). ``read`` records
# the age before setting ``implausible``, so an implausible entry carries an age
# and a limit; an export re-basing that age past the limit must not mark it
# stale. Every other class a reader sets after its age gate defers to stale.
# Pinned as a census: the production reader reads each class, and the
# coordinator's view publishes it. It is exported a minute past its limit and
# compared with what the same reader says at that instant.

_IMPLAUSIBLE = {
    "input_ages_minutes": {"indoor": 10.0},
    "input_ages_at": PUBLISHED,
    "input_problems": [{"input": "indoor", "entity_id": "sensor.indoor",
                        "problem": "implausible", "age_minutes": 10.0,
                        "max_age_minutes": 30.0}],
    "problem_messages": ["sensor.indoor: outside its plausible range"],
    "input_health": "1 missing",
    "stale_inputs": [],
}


async def _implausible_download(after):
    coord = FakeCoordinator(dict(_IMPLAUSIBLE))
    entry = FakeEntry(entry_id="implausible", options={})
    entry.runtime_data = coord
    dt_util.freeze(PUBLISHED + after)
    try:
        return await diagnostics_mod.async_get_config_entry_diagnostics(FakeHass(), entry)
    finally:
        dt_util.freeze(None)


def _renders_implausible(download, age):
    got = download["inputs"]
    return (
        got["input_problems"][0]["problem"] == "implausible"
        and got["input_problems"][0]["age_minutes"] == age
        and got["stale_inputs"] == []
        and got["input_health"] == "1 missing"
        and got["problem_messages"] == ["sensor.indoor: outside its plausible range"]
    )


_implausible_past = asyncio.run(_implausible_download(timedelta(minutes=40)))
_implausible_within = asyncio.run(_implausible_download(timedelta(minutes=10)))
R.check(
    "an implausible input re-based past its own limit stays implausible at the "
    "export: out of stale_inputs, counted missing, and worded as a fault, not an age",
    _renders_implausible(_implausible_past, 50.0),
    str(_implausible_past["inputs"]),
)
R.check(
    "the null control: the same implausible entry exported inside its limit reads "
    "the same, so the check above is about the age crossing the limit",
    _renders_implausible(_implausible_within, 20.0),
    str(_implausible_within["inputs"]),
)

from harness import FakeState  # noqa: E402
from heatpump_optimizer import inputs as inputs_mod  # noqa: E402
from heatpump_optimizer.learner_progress import FreezeRecord  # noqa: E402
from heatpump_optimizer.const import (  # noqa: E402
    CONF_FLOW_METER_ENTITY, CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY,
    CONF_POWER_ENTITY, CONF_SOLAR_RADIATION_ENTITY,
)

# (published class, config key, state, unit, the reader call) -- one row per class
# a reader sets after its age gate. The reader runs at ``at``.
_PRECEDENCE_ROWS = [
    ("implausible", CONF_INDOOR_TEMP_ENTITY, "-127", "°C",
     lambda r, k: r.read(k)),
    ("implausible", CONF_FLOW_METER_ENTITY, "-1", "kg/s",
     lambda r, k: r.read_flow_kg_s(k)),
    ("no_flow", CONF_FLOW_METER_ENTITY, "0", "kg/s",
     lambda r, k: r.read_flow_kg_s(k, min_kg_s=0.02)),
    ("unknown_unit", CONF_POWER_ENTITY, "2", "furlong",
     lambda r, k: r.read_power_kw(k)),
    ("unknown_value", CONF_OUTDOOR_TEMP_ENTITY, "banana", None,
     lambda r, k: r.read_state(k, valid={"heat"})),
    ("not_boolean", CONF_SOLAR_RADIATION_ENTITY, "maybe", None,
     lambda r, k: r.read_bool(k, strict=True)),
]
# A row whose key has no age limit cannot age at the export or at a re-read, so
# it is held to publishing no limit: the day it gains one, its comparison runs and
# it leaves this set. Every row above polls and has one.
_UNBOUNDED_ROWS: set[str] = set()
# Classes set before the age gate: their reading carries no age, so the export has
# nothing to re-base (``not_configured`` has no entity and is never published).
_PRE_GATE = {"not_configured", "missing_entity", "unavailable", "not_numeric"}
_REPORTED = PUBLISHED - timedelta(minutes=5)


def _published(key, state, unit, read, at):
    # A source that re-reports an unchanged value polls, so it is held to
    # ``INPUT_MAX_AGE_MINUTES``; its age runs from the last report.
    hass = FakeHass({f"sensor.{key}": FakeState(
        state, last_updated=_REPORTED - timedelta(hours=1), last_reported=_REPORTED,
        unit=unit)})
    reader = InputReader(hass, {key: f"sensor.{key}"}, now=lambda: at)
    read(reader, key)
    view = coordinator_mod.HeatPumpOptimizerCoordinator._input_health_view(
        types.SimpleNamespace(_input_health=reader.health, _learner_freezes=FreezeRecord()))
    return view


def _literal_classes(tree):
    """Every class literal ``inputs.py`` assigns to a reading's ``problem``."""
    found = set()
    for node in ast.walk(tree):
        values = []
        if isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Attribute) and t.attr == "problem" for t in node.targets):
            values.append(node.value)
        if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "_set_problem":
            values.extend(node.args[1:])
        for value in values:
            found.update(c.value for c in ast.walk(value)
                         if isinstance(c, ast.Constant) and isinstance(c.value, str))
    return found


_census = []
for _cls, _key, _reading, _unit, _read in _PRECEDENCE_ROWS:
    _pub = _published(_key, _reading, _unit, _read, PUBLISHED)
    _entry = (_pub["input_problems"] or [{}])[0]
    _limit = _entry.get("max_age_minutes")
    _census_row = f"{_cls}/{_key}"
    _bounded = isinstance(_limit, (int, float))
    _ok_pre = (_entry.get("problem") == _cls and _entry.get("age_minutes") == 5.0
               and _bounded == (_census_row not in _UNBOUNDED_ROWS))
    if not _bounded:
        _census.append({"row": _census_row, "pre": _ok_pre, "unbounded": True})
        continue
    _at = PUBLISHED + timedelta(minutes=(_limit if _ok_pre else 0) - 5 + 1)
    _exported = diagnostics_mod._inputs_at(_pub, _at)
    _reread = _published(_key, _reading, _unit, _read, _at)
    _at_read = diagnostics_mod._inputs_at(_pub, PUBLISHED)
    _census.append({
        "row": _census_row, "pre": _ok_pre, "unbounded": False,
        "exported": _exported["input_problems"][0]["problem"] if _ok_pre else None,
        "reread": _reread["input_problems"][0]["problem"] if _ok_pre else None,
        "stale_agree": _ok_pre and _exported["stale_inputs"] == _reread["stale_inputs"],
        "health_agree": _ok_pre and _exported["input_health"] == _reread["input_health"],
        "null": _ok_pre and _at_read["input_problems"][0]["problem"] == _cls,
    })
_bounded_rows = [row for row in _census if not row["unbounded"]]
_found = _literal_classes(ast.parse(Path(inputs_mod.__file__).read_text()))
_driven = {row[0] for row in _PRECEDENCE_ROWS}
R.check(
    "the precedence census covers every class inputs.py sets: each is driven past "
    "its age gate, set before it, or stale itself, and PROBLEM_WORDS, which the "
    "card enumerates its wording by, names exactly the published ones",
    _found == _driven | _PRE_GATE | {"stale"}
    and set(inputs_mod.PROBLEM_WORDS) == _found - {"not_configured"}
    and all(row["pre"] for row in _census),
    str([sorted(_found), sorted(set(inputs_mod.PROBLEM_WORDS) ^ (_found - {"not_configured"})),
         [row["row"] for row in _census if not row["pre"]]]),
)
R.check(
    "exported a minute past its own limit, every class reads what the reader says "
    "re-reading the same state then: a fault code stays itself, every other class "
    "ages into stale, and stale_inputs and input_health agree with the re-read",
    all(row["exported"] == row["reread"] and row["stale_agree"] and row["health_agree"]
        for row in _bounded_rows)
    and {row["exported"] for row in _bounded_rows} == {"implausible", "stale"},
    str([row for row in _bounded_rows
         if not (row["exported"] == row["reread"] and row["stale_agree"]
                 and row["health_agree"])]),
)
R.check(
    "the census's null control: exported at the publish instant, every class reads "
    "as published",
    all(row["null"] for row in _bounded_rows),
    str([row["row"] for row in _bounded_rows if not row["null"]]),
)
# D15-s3-01: the not-run publish after a restart carries solve_time_ms 0, an
# inert value, never a duration; the solver self-test's week spread is over
# the rows where a solve ran. The real bundle read min 0 ms and n 662 where
# 652 solves ran. The control row with no recorded time is left out alike.
_smoke_rows = [{"payload_solve_time_ms": 9806.0}, {"payload_solve_time_ms": 0},
               {"payload_solve_time_ms": 12000.0}, {"mode": "auto"}]
_smoke = asyncio.run(debugger._solver_smoke(_SimCoord(data={}), _smoke_rows))["week_solve_ms"]
R.check(
    "the solver self-test spreads only rows where a solve ran: a not-run 0 is no duration (D15-s3-01)",
    _smoke is not None and _smoke["n"] == 2 and _smoke["min"] == 9806.0,
    str(_smoke),
)
# -- part F (R10-DRAW-MAP-EVIDENCE): the minute trace, lifecycle rows, schema 2 --
sys.path.insert(0, "tools/replay")
import dataclasses  # noqa: E402
from heatpump_optimizer import draw_range  # noqa: E402

import debug_ingest  # noqa: E402

_cols = debugger.trace_columns({
    "indoor_temp_entity": "sensor.indoor", "price_source": "entity",
    "away_calendar": "calendar.family", "presence": ["person.anna", "sensor.b", "sensor.c"],
    "zones": {"floor": "sensor.floor"}, "boost_minutes": 30})
R.check(
    "the trace's columns are the config keys holding an entity id, a list's indexed and a "
    "mapping's by its sub-key; a person and a calendar are never a column, and no key "
    "is spelled like an entity id",
    _cols == {"indoor_temp_entity": "sensor.indoor", "presence[0]": "sensor.b",
              "presence[1]": "sensor.c", "zones/floor": "sensor.floor"}
    and not any("." in key for key in _cols),
    str(_cols),
)
_cells = {
    ("sensor.t", "21.456"): "21.46", ("sensor.t", "21.0"): "21", ("sensor.t", "-0.001"): "0",
    ("sensor.t", "nan"): "~", ("sensor.t", "inf"): "~", ("sensor.t", None): "~",
    ("sensor.t", "unavailable"): "unavailable", ("sensor.t", "cloudy"): "~",
    ("select.m", "heat"): "heat", ("switch.b", "on"): "on", ("input_select.m", "Eco mode"): "Eco mode",
    ("input_boolean.x", "off"): "off", ("binary_sensor.d", "on"): "on",
    ("select.m", "59.334591"): "59.33", ("select.m", "59.334591,18.063240"): "~",
    ("select.m", "person.anna"): "~", ("select.m", "Storgatan 12"): "~",
    ("select.m", "tibber-secret-0123456789abcdef"): "~", ("select.m", ""): "~",
    ("climate.c", "heat"): "~",
}
_got = {key: debugger.trace_cell(*key) for key in _cells}
R.check(
    "a trace cell: a number at two decimals (a full-precision coordinate leaves as the "
    "replay half's), text only from an on/off or selector entity and only as the export "
    "passes it, a gap for no state, a non-finite number, a comma, a person id, an "
    "address, a token, empty text or another domain's text",
    _got == _cells, str({k: v for k, v in _got.items() if v != _cells[k]}),
)
_trace_eve = T0.replace(hour=23, minute=55)
_block = debugger.trace_open(_trace_eve)
_trace_steps = [debugger.trace_add(_block, _trace_eve, {"a": "1", "b": "x"}),
          debugger.trace_add(_block, _trace_eve, {"a": "9", "b": "x"}),
          debugger.trace_add(_block, _trace_eve + timedelta(minutes=2), {"a": "1", "b": "y", "c": "5"}),
          debugger.trace_add(_block, _trace_eve + timedelta(minutes=3), {"a": "2", "c": "5"}),
          debugger.trace_add(_block, _trace_eve + timedelta(minutes=5), {"a": "2"})]
_enc = debugger.trace_encode(_block)
R.check(
    "a trace block: an unchanged cell is empty, a minute already written is skipped, a "
    "skipped minute is counted in the gap column, a column new to the block opens with "
    "a gap, one gone from it reads a gap, and the next UTC day opens a new block",
    _trace_steps == [True, True, True, True, False]
    and _enc == {"start": _trace_eve.isoformat(), "n": 3, "gap": "0,1,",
                 "cols": {"a": "1,,2", "b": "x,y,~", "c": "~,5,"}},
    f"{_trace_steps} {_enc}",
)
_summary = debugger.trace_summary([_enc, {**_enc, "start": (_trace_eve + timedelta(minutes=10)).isoformat()}])
R.check(
    "the manifest's trace summary counts the minutes held and the minutes between the "
    "first and the last that are not, and says the arbiter column is absent",
    _summary["minutes"] == 6 and _summary["missing_minutes"] == 14 - 6
    and _summary["first_minute"] == _trace_eve.isoformat() and _summary["columns"] == ["a", "b", "c"]
    and _summary["arbiter"].startswith("absent")
    and debug_ingest.decode_trace([_enc, {**_enc, "start": (_trace_eve + timedelta(minutes=10)).isoformat()}])[
        "missing"] == _summary["missing_minutes"],
    str(_summary),
)
def _passed(record):
    """The arbiter cells one fired minute of the trace holds, from a setup whose
    coordinator's arbiter state has ``record`` as its last pass."""
    async def run():
        timers = []
        saved = debugger.async_track_time_interval
        debugger.async_track_time_interval = lambda hass, action, every: (
            timers.append(action) or (lambda: None))
        coord = _coord()
        try:
            coord.async_add_listener = lambda listener: (lambda: None)
            coord.integration_version = "9.9.9"
            debugger.pump_arbiter.state_for(coord).last_pass = record
            await debugger.async_setup_debugger(
                FakeHass(), FakeEntry(entry_id="arb", options={CONF_DEBUG_COLLECT: True}), coord)
            collector = debugger.collector_for(coord)
            collector.record(coord, {"mode": "auto"}, T0)
            timers[-1](T0 + timedelta(seconds=30))
            return {key: cell for block in collector.trace_blocks()
                    for key, cell in block["cols"].items()}
        finally:
            debugger.async_track_time_interval = saved
            debugger._COLLECTORS.pop(coord, None)
    return asyncio.run(run())


_none = _passed(None)
_arb = debugger.arbiter_cells({
    "origin": "sweep", "written_c": 41.234, "defrost": True, "held": False, "t": T0,
    "note": "Storgatan 12"})
_PassRecord = dataclasses.make_dataclass("_PassRecord", [("origin", str), ("kw", float)])
_arb_dc = _passed(_PassRecord("gate", 1.005))
_arb_cls = _passed(_PassRecord)
# The arbiter's own record, as a Control pass leaves it on ``ArbiterState``.
_real_pass = draw_range.PassRecord(
    at=T0, written_c=41.234, gate_c=20.0, ceiling_c=55.0, floor_c=None, level_kw=1.5,
    band_low_kw=0.6, band_high_kw=3.0, heat_ceiling_c=55.0, inlet_c=30.126, drawn_kw=None,
    outdoor_c=-2.0, duty="space", mode="heat", defrost=True, origin="sweep")
_arb_real = _passed(_real_pass)
_arb_summary = debugger.trace_summary([{"start": T0.isoformat(), "n": 1, "gap": "0",
                                        "cols": _arb_real}])
R.check(
    "the arbiter's pass record, a mapping or a dataclass instance, becomes prefixed columns "
    "where the arbiter publishes one, through the same cell rules; none where it does not "
    "(nor for a dataclass type), and the manifest says which",
    _none == {} and _arb == {"arbiter/origin": "sweep", "arbiter/written_c": "41.23",
                             "arbiter/defrost": "1", "arbiter/held": "0", "arbiter/t": "~",
                             "arbiter/note": "~"}
    and _arb_summary["arbiter"] == "present"
    and _arb_dc == {"arbiter/origin": "gate", "arbiter/kw": "1"} and _arb_cls == {},
    f"{_none} {_arb} {_arb_dc} {_arb_cls}",
)
R.check(
    "the trace's hook reads the arbiter's own state: a pass record on ArbiterState.last_pass "
    "lands as arbiter cells, its defrost flag 1, its mode, duty and origin as text, its "
    "instant and an unread value as gaps; no record, no cells (carry 3)",
    _arb_real.get("arbiter/defrost") == "1" and _arb_real.get("arbiter/mode") == "heat"
    and _arb_real.get("arbiter/duty") == "space" and _arb_real.get("arbiter/origin") == "sweep"
    and _arb_real.get("arbiter/written_c") == "41.23" and _arb_real.get("arbiter/at") == "~"
    and _arb_real.get("arbiter/floor_c") == "~"
    and set(_arb_real) == {f"arbiter/{f.name}" for f in dataclasses.fields(draw_range.PassRecord)}
    and _none == {},
    str(_arb_real),
)

# Carry 6: the download's draw-range view carries the rows a band fit reads, taken
# from the store record itself, so a plain download (no debug week) can run the fit.
from types import SimpleNamespace as _NS  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402

_dv_cap = _NS(plan_writes_power=lambda: False, can_duty_cycle=lambda: False)
_dv_params = ThermalParameters(max_electrical_power=4.0, min_electrical_power=0.5)
_dv_draw = draw_range.DrawRange()
_dv_draw.map.rows.append((29563210, 2) + (None,) * 13 + ("hold", "space"))
_dv_draw.map.rows.append((29563240, 24, 41.5, 25.0, 55.0, 38.2, 1.38, 0.5, 4.0, 55.0, 30.5,
                          0.6, -2.3, 1.75, 0.18, "plan", "space"))
_dv_draw.observe(2.0, 2.0, 0.5, 4.0, (35.0, 45.0))
_dv_draw.observe(1.25, 1.5, 0.5, 4.0, None)
_dv_view = draw_range.diagnostics_view(_dv_draw, _dv_params, _dv_cap, 0.0)
_dv_stored = _dv_draw.as_dict()
_dv_window = _dv_view.get("window_rows") or {}
_dv_empty = draw_range.diagnostics_view(draw_range.DrawRange(), _dv_params, _dv_cap, 0.0)
_dv_old = draw_range.DrawRange.from_dict({"samples": [[2.0, 2.0]], "config": [0.5, 4.0]})
R.check(
    "the draw-range view carries the map rows as the store record's column strings and "
    "the running window as one string per column, equal cell for cell to the stored "
    "samples; a window stored before its commands has only its two columns; an empty "
    "store has neither key (carry 6)",
    _dv_view.get("map_rows") == _dv_stored["map_rows"]
    and _dv_stored["map_rows"]["origin"] == "hold,plan"
    and _dv_window == {"drawn_kw": "2.0,1.25", "asked_kw": "2.0,1.5",
                       "written_c": "35.0,", "ceiling_c": "45.0,"}
    and [[float(c) if c else None for c in row] for row in zip(
        *(col.split(",") for col in _dv_window.values()))] == _dv_stored["samples"]
    and tuple(_dv_window) == draw_range.WINDOW_COLUMNS
    and draw_range.diagnostics_view(_dv_old, _dv_params, _dv_cap, 0.0).get("window_rows")
    == {"drawn_kw": "2.0", "asked_kw": "2.0"}
    and "map_rows" not in _dv_empty and "window_rows" not in _dv_empty,
    f"{_dv_view.get('window_rows')} / {sorted(_dv_empty)}",
)


def _states(**values):
    hass = FakeHass()
    for entity_id, state in values.items():
        hass.states.set(entity_id.replace("__", "."), types.SimpleNamespace(state=state))
    return hass


async def _traced():
    """Setup with the option on and off; the minute callback, a reload, the store."""
    storage._DISK.clear()
    storage._VERSIONS.clear()
    timers = []
    saved = debugger.async_track_time_interval
    debugger.async_track_time_interval = lambda hass, action, every: (
        timers.append((action, every)) or (lambda: None))
    try:
        hass = _states(sensor__indoor="21.04", select__mode="heat")
        off = FakeEntry(entry_id="toff", options={CONF_DEBUG_COLLECT: False},
                        data={"indoor_temp_entity": "sensor.indoor"})
        await debugger.async_setup_debugger(hass, off, FakeCoordinator())
        off_timers, off_disk = len(timers), dict(storage._DISK)
        entry = FakeEntry(entry_id="tr", options={CONF_DEBUG_COLLECT: True}, data={
            "indoor_temp_entity": "sensor.indoor", "heat_pump_mode_entity": "select.mode"})
        coord = _coord()
        coord.async_add_listener = lambda listener: (lambda: None)
        coord.integration_version = "9.9.9"
        await debugger.async_setup_debugger(hass, entry, coord)
        collector = debugger.collector_for(coord)
        action, every = timers[-1]
        action(T0)  # before the first payload: no collection yet
        before = collector.trace_blocks()
        collector.record(coord, {"mode": "auto", "learners_frozen": True,
                                 "learner_freeze_reason": "defrost", "input_health": "stale"}, T0)
        for minute in range(3):
            if minute == 2:
                hass.states.set("sensor.indoor", types.SimpleNamespace(state="21.5"))
            action(T0 + timedelta(minutes=minute, seconds=30))
        await debugger.async_unload_debugger(coord)
        stored = json.loads(storage._DISK[f"{DOMAIN}_tr_debug"])
        coord2 = _coord()
        coord2.async_add_listener = lambda listener: (lambda: None)
        coord2.integration_version = "9.9.10"
        await debugger.async_setup_debugger(hass, entry, coord2)
        again = debugger.collector_for(coord2)
        action2, _every = timers[-1]
        action2(T0 + timedelta(minutes=9))
        return {"off_timers": off_timers, "off_disk": off_disk, "every": every,
                "before": before, "stored": stored, "again": again}
    finally:
        debugger.async_track_time_interval = saved
        for coord_ in list(debugger._COLLECTORS):
            debugger._COLLECTORS.pop(coord_, None)


_traced_run = asyncio.run(_traced())
_stored_trace = _traced_run["stored"].get("trace") or [{}]
R.check(
    "with the debug option off no minute timer is registered and nothing is stored "
    "(the trace's null control); with it on, one timer a minute",
    _traced_run["off_timers"] == 0 and _traced_run["off_disk"] == {}
    and _traced_run["every"] == debugger.TRACE_EVERY == timedelta(minutes=1),
    str(_traced_run["off_timers"]),
)
R.check(
    "the minute timer samples nothing before the collection starts, then each mapped "
    "input once a minute, and the unload's flush stores the open block",
    _traced_run["before"] == []
    and _stored_trace == [{"start": T0.isoformat(), "n": 3, "gap": "0,,",
                           "cols": {"heat_pump_mode_entity": "heat,,",
                                    "indoor_temp_entity": "21.04,,21.5"}}],
    str(_traced_run["stored"].get("trace")),
)
_life = [(row["event"], row.get("version")) for row in _traced_run["again"].lifecycle]
R.check(
    "lifecycle rows: the collection's start, the unload's close and the next load, "
    "each with the release that ran it",
    _life == [("start", "9.9.9"), ("close", "9.9.9"), ("load", "9.9.10")],
    str(_traced_run["again"].lifecycle),
)
R.check(
    "a reload keeps the stored trace block and opens the next one beside it",
    [b["n"] for b in _traced_run["again"].trace_blocks()] == [3, 1]
    and _traced_run["again"].trace_blocks()[1]["start"] == (T0 + timedelta(minutes=9)).isoformat(),
    str(_traced_run["again"].trace_blocks()),
)
_row_f = _traced_run["stored"]["rows"][0]
R.check(
    "a cycle row carries the learner freeze, its reason and the input verdict, inside "
    "the debug store's declared domain",
    (_row_f.get("learners_frozen"), _row_f.get("freeze_reason"), _row_f.get("input_health"))
    == (True, "defrost", "stale")
    and admitted("debug", {"rows": [_row_f], "trace": _stored_trace,
                           "lifecycle": _traced_run["stored"]["lifecycle"]}),
    str(_row_f),
)


async def _bad_blocks():
    storage._DISK.clear()
    storage._VERSIONS.clear()
    key = f"{DOMAIN}_dbg_debug"
    good = {"start": T0.isoformat(), "n": 1, "gap": "0", "cols": {"a": "1"}}
    storage._DISK[key] = json.dumps({"started_at": T0.isoformat(), "rows": [], "snapshots": [],
                                      "trace": [good, {**good, "n": "x"}, {**good, "n": 0},
                                                {**good, "start": "no"},
                                                {**good, "cols": {"a": 1}}, "x"]})
    storage._VERSIONS[key] = 1
    collector, _ = _collector()
    await collector.async_load()
    return collector.trace


R.check(
    "a stored trace block outside its domain is dropped alone; the rest loads",
    asyncio.run(_bad_blocks()) == [{"start": T0.isoformat(), "n": 1, "gap": "0", "cols": {"a": "1"}}],
)
for _n in range(debugger.LIFECYCLE_ROWS + 3):
    _traced_run["again"].mark("load", T0 + timedelta(minutes=_n))
R.check(
    "a reload storm keeps only the newest lifecycle rows, 500 of them",
    debugger.LIFECYCLE_ROWS == 500 and len(_traced_run["again"].lifecycle) == debugger.LIFECYCLE_ROWS
    and _traced_run["again"].lifecycle[-1]["t"] == (T0 + timedelta(minutes=debugger.LIFECYCLE_ROWS + 2)).isoformat(),
)


# The block's and the collector's edges, each at the input that separates its branch.
_late = debugger.trace_open(T0)
for _m, _cells_m in enumerate(({"a": "1"}, {"a": "1"}, {"a": "1"}, {"a": "2", "d": "7"})):
    debugger.trace_add(_late, T0 + timedelta(minutes=_m), _cells_m)
_bad_start = {"start": "never", "n": 2, "gap": "0,", "cols": {"a": "1,"}}
R.check(
    "a column new after three samples opens with one gap then two unchanged cells; a "
    "block with an unreadable start counts toward nothing, its minutes included; an "
    "empty trace holds 0 minutes",
    debugger.trace_encode(_late)["cols"]["d"] == "~,,,7"
    and debugger.trace_summary([_bad_start])["first_minute"] is None
    and debugger.trace_summary([_bad_start, debugger.trace_encode(_late)])["missing_minutes"] == 0
    and debugger.trace_summary([])["minutes"] == 0,
    str(debugger.trace_encode(_late)),
)


def _edges():
    collector, _spawned = _collector()
    collector.started_at = T0
    collector.sample(T0 + timedelta(hours=23, minutes=59), {"arbiter/origin": "plan"})
    collector.sample(T0 + timedelta(days=1), {"arbiter/origin": "plan"})
    rolled = [b["start"] for b in collector.trace_blocks()]
    stored = list(collector.trace)
    collector.sample(T0 + debugger.COLLECT_SPAN, {"arbiter/origin": "plan"})
    collector.sample(T0 + debugger.COLLECT_SPAN + timedelta(minutes=1), {"arbiter/origin": "plan"})
    after = sum(b["n"] for b in collector.trace_blocks())
    cols = collector.trace_blocks()[0]["cols"]
    collector.restart()
    return rolled, stored, after, cols, collector.trace_blocks(), collector.lifecycle


_rolled, _stored_b, _after, _cols_e, _restarted, _life_r = _edges()
R.check(
    "a collector with no mapped column still samples its extra cells; the next UTC day "
    "stores the closed block and opens another; at and past seven days nothing more is "
    "sampled; a restart clears the trace and the lifecycle rows",
    _rolled == [(T0 + timedelta(hours=23, minutes=59)).isoformat(), (T0 + timedelta(days=1)).isoformat()]
    and len(_stored_b) == 1 and _after == 2 and _cols_e == {"arbiter/origin": "plan"}
    and _restarted == [] and _life_r == [],
    f"{_rolled} {_stored_b} {_after} {_cols_e}",
)


# The drop order at the inline cap: a perturbation that adds columns walks it.
def _fit_bundle(days, snaps=7):
    trace = [{"start": (T0 + timedelta(days=d)).isoformat(), "n": 1, "gap": "0",
              "cols": {"k": "x" * 2000}} for d in range(days)]
    return {"schema": debugger.BUNDLE_SCHEMA, "manifest": {"replay": None, "dropped": []},
            "replay": None, "trace": trace, "cycle_rows": [],
            "payload_snapshots": [{"t": str(i), "data": "s" * 3000} for i in range(snaps)]}


def _doc_of(since, end=T0 + timedelta(days=7)):
    hours = int((end - since).total_seconds() // 3600)
    return {"window": {"start": since.isoformat(), "end": end.isoformat()}, "rows": "r" * (100 * hours)}


def _fit_at(cap, build=_doc_of, **kw):
    saved = debugger.INLINE_CAP_BYTES, debugger.DOWNLOAD_HEADROOM_BYTES
    debugger.INLINE_CAP_BYTES, debugger.DOWNLOAD_HEADROOM_BYTES = cap, 0
    try:
        return debugger.fit_download(_fit_bundle(**kw), build, T0 + timedelta(days=7), T0)
    finally:
        debugger.INLINE_CAP_BYTES, debugger.DOWNLOAD_HEADROOM_BYTES = saved


def _size(**kw):
    bundle = _fit_at(10 ** 9, **kw)
    return debugger.download_bytes(bundle)


_full = _size(days=7)
_cuts = {}
_huge = lambda since: {**_doc_of(since), "rows": "r" * 10 ** 6}  # noqa: E731
for _label, _cap, _build in (("all", _full, _doc_of), ("thin", _full - 1, _doc_of),
                             ("window", _full - 20000, _doc_of), ("trace", _full - 33000, _doc_of),
                             ("none", _full, _huge), ("over", 1000, _doc_of)):
    _fitted = _fit_at(_cap, build=_build, days=7)
    _cuts[_label] = (_fitted["manifest"]["dropped"], len(_fitted["payload_snapshots"]),
                     len(_fitted["trace"]), (_fitted["replay"] or {}).get("window", {}).get("start"))
R.check(
    "at the inline cap the download is cut in the note's order, each cut listed: "
    "snapshots thinned to the first and newest, then a shorter replay window, then the "
    "trace's oldest blocks, then the replay half; the cycle rows never",
    _cuts["all"] == ([], 7, 7, T0.isoformat())
    and _cuts["thin"][0] == ["payload_snapshots: kept the first and the newest of 7"]
    and _cuts["thin"][1:] == (2, 7, T0.isoformat())
    and _cuts["window"][0][0].startswith("payload_snapshots") and len(_cuts["window"][0]) == 2
    and _cuts["window"][0][1].startswith("replay: window cut to")
    and _cuts["window"][2] == 7 and _cuts["window"][3] != T0.isoformat()
    and _cuts["trace"][0][-1].startswith("trace: the oldest") and 0 < _cuts["trace"][2] < 7
    and _cuts["trace"][3] == (T0 + timedelta(days=6, hours=18)).isoformat()
    and _cuts["none"][0][-1] == "replay: over the inline cap at every window tried"
    and _cuts["none"][2:] == (7, None)
    and _cuts["over"][2] == 0,
    "\n".join(f"{k}: {v}" for k, v in _cuts.items()),
)
_one = _fit_at(_full - 15200 - 1, days=7)
for _gone_cap in range(_full - 16000, _full - 46000, -200):
    _one = _fit_at(_gone_cap, days=7)
    if any(d.startswith("trace") for d in _one["manifest"]["dropped"]):
        break
_three = _fit_at(_size(days=0, snaps=3, build=None) - 1, build=None, days=0, snaps=3)
_two = _fit_at(_size(days=1, snaps=2, build=None) - 1, build=None, days=1, snaps=2)
R.check(
    "thinning keeps the first and the newest snapshot, three snapshots are thinned and "
    "two never are, and the first trace cut drops one block",
    [x["t"] for x in _fit_at(_full - 1, days=7)["payload_snapshots"]] == ["0", "6"]
    and [x["t"] for x in _three["payload_snapshots"]] == ["0", "2"]
    and len(_two["payload_snapshots"]) == 2
    and not any(d.startswith("payload") for d in _two["manifest"]["dropped"])
    and _two["manifest"]["dropped"] == ["trace: the oldest 1 of 1 blocks"]
    and _one["manifest"]["dropped"][-1] == "trace: the oldest 1 of 7 blocks",
    f"{_three['manifest']} {_two['manifest']} {_one['manifest']['dropped']}",
)
_nobuild = _fit_at(_size(days=2, build=None) - 1, build=None, days=2)
R.check(
    "with no replay half the snapshots and then the trace are still cut to the cap",
    _nobuild["manifest"]["dropped"] == ["payload_snapshots: kept the first and the newest of 7"]
    and _nobuild["replay"] is None,
    str(_nobuild["manifest"]),
)


# Carry 2: the cap is cut and judged against what the rest of the file measures.
# The entry's other keys here weigh more than the headroom constant. The cap is
# one byte under the whole file. So the measured limit must reach the drop order
# (one trace day goes), or ``capped`` alone sees the overrun and summarises.
async def _heavy_download(fits=None, days=4):
    dt_util.freeze(T0)
    coord = FakeCoordinator()
    coord.integration_version = "0.0.0"
    entry = FakeEntry(entry_id="heavy", options={CONF_DEBUG_COLLECT: True})
    entry.runtime_data = coord
    hass = _disk_hass(tempfile.gettempdir())
    collector = debugger.DebugCollector(hass, "heavy", lambda c: c.close())
    collector.started_at = T0
    collector.rows = [_row()] * 5
    collector.trace = _fit_bundle(days)["trace"]
    snapshot = {"weighs": ["w" * 1000] * 300}
    saved = (debugger.INLINE_CAP_BYTES, debugger._fits, diagnostics_mod._coordinator_snapshot)
    diagnostics_mod._coordinator_snapshot = lambda _coord: snapshot
    try:
        bare = await diagnostics_mod.async_get_config_entry_diagnostics(hass, entry)
        rest = debugger.rest_bytes(_sections(bare))
        debugger._COLLECTORS[coord] = collector
        whole = debugger.download_bytes(await collector.async_bundle(coord, snapshot, entry))
        debugger.INLINE_CAP_BYTES = whole + rest + debugger.DOWNLOAD_HEADROOM_BYTES - 1
        if fits is not None:
            debugger._fits = fits
        payload = await diagnostics_mod.async_get_config_entry_diagnostics(hass, entry)
        return payload["debug"], _ha_download(payload), debugger.INLINE_CAP_BYTES, rest
    finally:
        debugger.INLINE_CAP_BYTES, debugger._fits, diagnostics_mod._coordinator_snapshot = saved
        debugger._COLLECTORS.pop(coord, None)
        dt_util.freeze(None)


_heavy, _heavy_file, _heavy_cap, _heavy_rest = asyncio.run(_heavy_download())
R.check(
    "with the entry's other sections heavier than the headroom, a download one byte over "
    "its cap drops the oldest trace day and stays inline, and the file fits the cap (carry 2)",
    _heavy_rest > debugger.DOWNLOAD_HEADROOM_BYTES and "inline" not in _heavy
    and _heavy["manifest"]["dropped"] == ["trace: the oldest 1 of 4 blocks"]
    and len(_heavy["trace"]) == 3 and len(_heavy["cycle_rows"]) == 5
    and _heavy_file <= _heavy_cap,
    f"rest={_heavy_rest} file={_heavy_file} cap={_heavy_cap} "
    f"dropped={_heavy.get('manifest', {}).get('dropped')} inline={_heavy.get('inline')}",
)
_real_fits = debugger._fits
_unmeasured, _un_file, _un_cap, _un_rest = asyncio.run(_heavy_download(
    fits=lambda bundle, _limit: _real_fits(bundle, debugger.INLINE_CAP_BYTES)))
R.check(
    "its null: with the drop order fitting to the constant cap and only the last judge "
    "measured, the same download drops no trace day and comes back as the summary",
    _unmeasured.get("inline") is False and "trace" not in _unmeasured
    and _unmeasured["manifest"]["dropped"] == []
    and _unmeasured["cap_bytes"] == _un_cap - _un_rest,
    str({k: v for k, v in _unmeasured.items() if k != "manifest"}),
)


def _boom_doc(*_a, **_k):
    raise RuntimeError("history broke reading sensor.price_home1")


_saved_doc = debugger.replay_document
debugger.replay_document = _boom_doc
try:
    _broke = asyncio.run(_replay_download(raw=True))
finally:
    debugger.replay_document = _saved_doc


async def _no_entry():
    hass, entry, coord, collector = _replay_install()
    try:
        return await collector.async_bundle(coord)
    finally:
        debugger._COLLECTORS.pop(coord, None)


_bare = asyncio.run(_no_entry())


def _boom_history(*_a, **_k):
    raise RuntimeError("query failed for sensor.price_home1")


_saved_history = debugger.setup_history.recorder_history.get_significant_states
debugger.setup_history.recorder_history.get_significant_states = _boom_history
try:
    _unqueried = asyncio.run(_replay_download(raw=True))
finally:
    debugger.setup_history.recorder_history.get_significant_states = _saved_history
R.check(
    "a recorder history query that fails leaves the manifest saying the recorder could not "
    "be read, by the error's class and not its text (which named an id)",
    _unqueried["replay"] is None
    and _unqueried["manifest"]["replay"] == "the recorder could not be read: RuntimeError",
    str(_unqueried["manifest"].get("replay")),
)
R.check(
    "a replay half that fails to build leaves the manifest saying the recorder could not "
    "be read, by the error's class and not its text (which named an id), and the bundle "
    "fitted without it; with no entry the bundle is not fitted and has no replay half",
    _broke["replay"] is None
    and _broke["manifest"]["replay"] == "the recorder could not be read: RuntimeError"
    and _bare["replay"] is None and _bare["manifest"]["replay"] is None
    and _bare["manifest"]["dropped"] == [],
    f"{_broke['manifest'].get('replay')} {_bare['manifest'].get('replay')}",
)


# The planted leak: private values reach the trace through the mapped inputs.
async def _trace_download(value_pass=True):
    hass, entry, coord, collector = _replay_install(plant_entry={
        "name": NAME, "heat_pump_mode_entity": "select.mode",
        "heat_pump_backup_heater_entity": "switch.backup",
        "heat_pump_defrost_entity": "binary_sensor.anna_defrost"})
    collector.columns = debugger.trace_columns({**entry.data, **entry.options})
    for minute, (mode, indoor) in enumerate((
            (NAME, EXACT[0]), ("person.anna", "21.0"), (TOKEN, "21.0"), ("heat", "21.0"))):
        hass.states.set("select.mode", types.SimpleNamespace(state=mode))
        hass.states.set("sensor.indoor", types.SimpleNamespace(state=indoor))
        hass.states.set("switch.backup", types.SimpleNamespace(state="on"))
        collector.sample(T0 + timedelta(minutes=minute), {})
    dt_util.freeze(T0 + timedelta(days=1))
    saved = _value_pass(value_pass)
    try:
        return await diagnostics_mod.async_get_config_entry_diagnostics(hass, entry)
    finally:
        _value_pass_restore(saved)
        debugger._COLLECTORS.pop(coord, None)
        dt_util.freeze(None)


def _trace_leaks(download):
    blob = json.dumps((download.get("debug") or {}).get("trace"))
    return [text for text in (*PRIVATE, "person.anna", "calendar.family", "sensor.indoor",
                              "select.mode") if text in blob]


_leaky = asyncio.run(_trace_download(value_pass=False))
_clean_tr = asyncio.run(_trace_download())
_decoded = debug_ingest.decode_trace(_clean_tr["debug"]["trace"])
# Mapped back to entities through the download's own config, as a D15 seat maps them.
_by_key = debugger.trace_columns(_clean_tr["config"])
_traced_states = {_by_key[key]: [[m.isoformat(), v, None, None]
                                 for m, v in zip(_decoded["minutes"], vals) if v is not None]
                  for key, vals in _decoded["cols"].items()}
R.check(
    "the planted leak's control: with the value pass broken, the entry's name planted as "
    "a selector's state reaches the download's trace (the probe is not vacuous)",
    NAME in _trace_leaks(_leaky),
    str(_trace_leaks(_leaky)),
)
R.check(
    "planted in the trace's inputs, the entry's name, a full-precision coordinate, a "
    "person id and a token appear nowhere in the download's trace, no entity id is a "
    "trace key, the name's cell decodes as a flagged gap, and the decoded trace passes "
    "export.violations",
    _trace_leaks(_clean_tr) == []
    and _decoded["redacted"] == {"heat_pump_mode_entity": 1}
    and _decoded["cols"]["heat_pump_mode_entity"] == [None, None, None, "heat"]
    and _decoded["cols"]["indoor_temp_entity"][0] == "59.33"
    and not _decoded["broken"]
    and export.violations({"states": _traced_states}) == []
    and _clean_tr["debug"]["schema"] == "hpo-debug/3"
    and _clean_tr["debug"]["manifest"]["trace"]["minutes"] == 4,
    f"leaks={_trace_leaks(_clean_tr)} decoded={_decoded['cols']} redacted={_decoded['redacted']} "
    f"broken={_decoded['broken']} violations={export.violations({'states': _traced_states})} "
    f"manifest={_clean_tr['debug']['manifest'].get('trace')}",
)
R.check(
    "the manifest names each section's version, and the debug download is version 3",
    _clean_tr["debug"]["manifest"]["sections"] == debugger.SECTION_VERSIONS
    and debugger.SECTION_VERSIONS["trace"] == 1 and debugger.SECTION_VERSIONS["cycle_rows"] == 3
    and debugger.SECTION_VERSIONS["replay"] == 2
    and debugger.SECTION_VERSIONS.get("issued_forecasts") == 1,
    str(_clean_tr["debug"]["manifest"].get("sections")),
)

# -- R12-EVAL-REGRET-INSTALLS: issued_forecasts codec, repair, drop order, hook --
from heatpump_optimizer import const as _ifc_const, issued_forecasts as _ifc  # noqa: E402
from heatpump_optimizer.coordinator import ForecastArrays as _IfcFA, HeatPumpOptimizerCoordinator as _IfcCoord  # noqa: E402
import numpy as _ifc_np  # noqa: E402

_PS = _ifc_const.PRICE_SOURCES


def _ifc_raises(fn):
    try:
        fn()
    except ValueError:
        return True
    except Exception:  # noqa: BLE001 -- any other error is not the refusal
        return False
    return False


_ifc_row = _ifc.encode_row(
    T0, 15, "tibber",
    {"prices": [1.23456, 2.0, float("nan"), 3.5, 4.0],
     "price_known": [1, 0, 1, 1, 0],
     "outdoor_temps": [-1.234, -1.234, 0.0, float("inf"), 2.5],
     "wind_speeds": [1.5, 1.5, 1.5, 2.0, 2.0],
     "precipitation": [0.0, 1.25, 1.25, 0.0, 0.0],
     "solar_radiation": [0.0, 100.54, 100.54, 0.0, 0.0],
     "humidity": [80.0, float("nan"), float("nan"), 75.5, 75.5],
     "grid_fee": [0.25, 0.25, 0.30, 0.30, 0.30],
     "snowfall": [0.0, 0.0, 0.5, 0.0, 0.0]},
    price_sources=_PS,
    weather_stale_h=0.0,
    weather_fabricated=True,
)
_ifc_dec = _ifc.decode_row(_ifc_row, price_sources=_PS)
_ifc_no_opt = _ifc.encode_row(
    T0, 15, "entity",
    {"prices": [1.0, 1.0], "price_known": [1, 1], "outdoor_temps": [0.0, 0.0],
     "wind_speeds": [1.0, 1.0], "precipitation": [0.0, 0.0],
     "solar_radiation": [0.0, 0.0], "humidity": [50.0, 50.0],
     "grid_fee": [], "snowfall": [0.0, 0.0]},
    price_sources=_PS, weather_stale_h=None, weather_fabricated=False,
)
R.check(
    "issued_forecasts encode/decode round-trips 4-dec prices, masks prior steps to ~, encodes non-finite as ~, and keeps optional keys exact",
    _ifc_row["cols"]["prices"] == "1.2346,~,,3.5000,~"
    and _ifc_row["cols"]["price_known"] == "1,0,1,,0"
    and _ifc_row["cols"]["outdoor_temps"] == "-1.23,,0.00,~,2.50"
    and _ifc_row["cols"]["humidity"] == "80.0,~,,75.5,"
    and _ifc_row["cols"]["grid_fee"] == "0.2500,,0.3000,,"
    and _ifc_row["cols"]["snowfall"] == "0.00,,0.50,0.00,"
    and _ifc_row["weather_stale_h"] == 0.0
    and _ifc_row["weather_fabricated"] is True
    and _ifc_dec["cols"]["prices"] == [1.2346, None, None, 3.5, None]
    and _ifc_dec["cols"]["price_known"] == [1, 0, 1, 1, 0]
    and _ifc_dec["cols"]["outdoor_temps"] == [-1.23, -1.23, 0.0, None, 2.5]
    and _ifc_dec["redacted"] == {}
    and "grid_fee" not in _ifc_no_opt["cols"] and "snowfall" not in _ifc_no_opt["cols"]
    and "weather_stale_h" not in _ifc_no_opt and "weather_fabricated" not in _ifc_no_opt,
    str(_ifc_row),
)

_ifc_naive = datetime(2026, 1, 12, 0, 0)
_ifc_naive_row = {**_ifc_row, "t": _ifc_naive.isoformat()}
_ifc_redacted_row = {**_ifc_row, "cols": {**_ifc_row["cols"], "outdoor_temps": f"1.00,{_ifc.REDACTED},,2.00,"}}
_ifc_redacted_dec = _ifc.decode_row(_ifc_redacted_row, price_sources=_PS)
_ifc_prior_num = {**_ifc_row, "cols": {**_ifc_row["cols"], "prices": "1.2346,9.9999,~,3.5000,~"}}
_ifc_bad_len = {**_ifc_row, "cols": {**_ifc_row["cols"], "wind_speeds": "1.0,2.0"}}
_ifc_bad_tok = {**_ifc_row, "cols": {**_ifc_row["cols"], "wind_speeds": "1.0,nan,1.0,1.0,1.0"}}
_ifc_one_step = {"prices": [1.0], "price_known": [1], "outdoor_temps": [0.0], "wind_speeds": [0.0],
                 "precipitation": [0.0], "solar_radiation": [0.0], "humidity": [50.0]}
R.check(
    "issued_forecasts rejects naive timestamps everywhere, treats REDACTED as counted gap in decode_row and drops it whole in repair_row, and rejects bad rows",
    _ifc_raises(lambda: _ifc.encode_row(_ifc_naive, 15, "tibber", _ifc_one_step, price_sources=_PS))
    and _ifc_raises(lambda: _ifc.encode_row(T0, 15, "tibber", {**_ifc_one_step, "outdoor_temps": [0.0, 1.0]}, price_sources=_PS))
    and _ifc_raises(lambda: _ifc.decode_row(_ifc_naive_row, price_sources=_PS))
    and _ifc.repair_row(_ifc_naive_row, price_sources=_PS) is None
    and _ifc.repair_row({**_ifc_row, "t": None}, price_sources=_PS) is None
    and _ifc.repair_row({**_ifc_row, "t": 123}, price_sources=_PS) is None
    and _ifc.repair_row({**_ifc_row, "t": "not-a-date"}, price_sources=_PS) is None
    and _ifc.repair_row(_ifc_row, price_sources=_PS) == _ifc_row
    and _ifc.repair_row(_ifc_redacted_row, price_sources=_PS) is None
    and _ifc_redacted_dec["cols"]["outdoor_temps"] == [1.0, None, None, 2.0, 2.0]
    and _ifc_redacted_dec["redacted"] == {"outdoor_temps": 1}
    and _ifc.repair_row(_ifc_prior_num, price_sources=_PS) is None
    and _ifc_raises(lambda: _ifc.decode_row(_ifc_prior_num, price_sources=_PS))
    and _ifc.repair_row(_ifc_bad_len, price_sources=_PS) is None
    and _ifc.repair_row(_ifc_bad_tok, price_sources=_PS) is None
    and _ifc.repair_row({**_ifc_row, "n": 0}, price_sources=_PS) is None
    and _ifc.repair_row({**_ifc_row, "step_minutes": 61}, price_sources=_PS) is None
    and _ifc.repair_row({**_ifc_row, "price_source": "other"}, price_sources=_PS) is None
    and _ifc.repair_row({**_ifc_row, "extra": 1}, price_sources=_PS) is None
    and _ifc.repair_row({**_ifc_row, "cols": {**_ifc_row["cols"], "bogus": "1,,,,"}}, price_sources=_PS) is None
    and _ifc.repair_row({**_ifc_row, "cols": {k: v for k, v in _ifc_row["cols"].items() if k != "humidity"}}, price_sources=_PS) is None,
    str(_ifc_redacted_dec),
)

_ifc_base3 = {"outdoor_temps": [0.0]*3, "wind_speeds": [0.0]*3, "precipitation": [0.0]*3, "solar_radiation": [0.0]*3, "humidity": [50.0]*3}
_ifc_flat = _ifc.encode_row(T0, 15, "tibber", {"prices": [1.5, 1.5, 9.9], "price_known": [1, 1, 0], **_ifc_base3}, price_sources=_PS)
_ifc_nonflat = _ifc.encode_row(T0, 15, "tibber", {"prices": [1.5, 2.25, 9.9], "price_known": [1, 1, 0], **_ifc_base3}, price_sources=_PS)
R.check(
    "issued_forecasts price_spread ignores prior steps, reads 0.0 on flat published prices, and moves above 0.0 when one published price changes",
    _ifc.price_spread([_ifc_flat], price_sources=_PS) == 0.0
    and _ifc.price_spread([_ifc_nonflat], price_sources=_PS) == 0.75
    and _ifc.price_spread([], price_sources=_PS) is None,
    str((_ifc.price_spread([_ifc_flat], price_sources=_PS), _ifc.price_spread([_ifc_nonflat], price_sources=_PS))),
)

# Ring reload, restart, closed/final guards, and collector_for miss null control
async def _ifc_ring_check():
    storage._DISK.clear()
    with tempfile.TemporaryDirectory() as tmp:
        hass = _disk_hass(tmp)
        c1 = debugger.DebugCollector(hass, "ifc", lambda coro: coro.close())
        c1.started_at = T0
        c1.record_forecast(_ifc_row)
        c1.record_forecast(_ifc_no_opt)
        c1._closed = True
        c1.record_forecast(_ifc_flat)  # blocked by closed guard
        c1._closed = False
        c1.final = True
        c1.record_forecast(_ifc_flat)  # blocked by final guard
        c1.final = False
        await c1.async_save()
        # inject one corrupt row alongside good ones to test per-row repair drop
        key = f"{DOMAIN}_ifc_debug"
        disk = json.loads(storage._DISK[key])
        disk["issued_forecasts"].append(_ifc_naive_row)
        storage._DISK[key] = json.dumps(disk)
        c2 = debugger.DebugCollector(hass, "ifc", lambda coro: coro.close())
        await c2.async_load()
        n2 = len(c2.issued_forecasts)
        bundle = await c2.async_bundle(_coord(integration_version="0.0.0"))
        c2.restart()
        # an attached coordinator is listened to until its entry unloads
        heard = _coord()
        before = _ifc.listener_for(heard)
        debugger.attach(heard, c2)
        during = (_ifc.listener_for(heard), debugger.collector_for(heard))
        await debugger.async_unload_debugger(heard)
        wired = (before is None and during == (c2.record_solve, c2)
                 and _ifc.listener_for(heard) is None and debugger.collector_for(heard) is None)
        return len(c1.issued_forecasts), n2, bundle, len(c2.issued_forecasts), wired

_ifc_n1, _ifc_n2, _ifc_b, _ifc_after_restart, _ifc_wired = asyncio.run(_ifc_ring_check())
R.check(
    "attach makes the collector the coordinator's issued-forecast listener, and unload removes both",
    _ifc_wired,
)
R.check(
    "DebugCollector guards record_forecast when closed/final, persists/repairs issued_forecasts across reload, exposes them in hpo-debug/3 bundle, and clears on restart",
    _ifc_n1 == 2 and _ifc_n2 == 2 and _ifc_after_restart == 0
    and _ifc_b["schema"] == "hpo-debug/3"
    and len(_ifc_b["issued_forecasts"]) == 2
    and _ifc_b["manifest"]["issued_forecasts"]["rows"] == 2
    and _ifc_b["manifest"]["issued_forecasts"]["min_steps"] == 2
    and _ifc_b["manifest"]["issued_forecasts"]["max_steps"] == 5
    and _ifc_b["manifest"]["issued_forecasts"]["price_spread"] == 2.5,
    str((_ifc_n1, _ifc_n2, _ifc_after_restart, _ifc_b["manifest"].get("issued_forecasts"))),
)


async def _ifc_setup_wires():
    storage._DISK.clear()
    entry = types.SimpleNamespace(
        entry_id="ifcset", options={CONF_DEBUG_COLLECT: True}, data={}, version=1, minor_version=1,
        async_on_unload=lambda undo: None,
        async_create_background_task=lambda hass, coro, name=None: coro.close(),
    )
    coord = _coord(async_add_listener=lambda heard: (lambda: None))
    await debugger.async_setup_debugger(FakeHass(), entry, coord)
    collector, listener = debugger.collector_for(coord), _ifc.listener_for(coord)
    await debugger.async_unload_debugger(coord)
    return collector is not None and listener == collector.record_solve

R.check(
    "the entry's own setup, with the option on, makes its collector the issued-forecast listener",
    asyncio.run(_ifc_setup_wires()),
)

# Synthetic 7-arg ForecastArrays (empty humidity/raw_precip/raw_solar/grid_fee/snowfall)
async def _ifc_7arg():
    col = debugger.DebugCollector(FakeHass(), "s7", lambda coro: coro.close())
    col.started_at = T0
    hz = _IfcFA(
        _ifc_np.array([1.0, 2.0]), _ifc_np.array([0.0, 1.0]), _ifc_np.array([2.0, 3.0]),
        _ifc_np.array([5.0, 5.0]), _ifc_np.array([200.0, 200.0]),
        _ifc_np.array([1, 0], dtype=bool), _ifc_np.array([0.0, 0.0]),
    )
    col.record_solve(T0, hz, price_source="tibber", step_minutes=15,
                     weather_stale_h=None, weather_fabricated=False)
    return list(col.issued_forecasts)

_ifc_s7 = asyncio.run(_ifc_7arg())
R.check(
    "record_solve on a 7-arg ForecastArrays encodes missing raw weather/humidity as ~ and never substitutes post-transform arrays",
    len(_ifc_s7) == 1
    and _ifc_s7[0]["cols"]["precipitation"] == "~,"
    and _ifc_s7[0]["cols"]["solar_radiation"] == "~,"
    and _ifc_s7[0]["cols"]["humidity"] == "~,"
    and "grid_fee" not in _ifc_s7[0]["cols"]
    and "snowfall" not in _ifc_s7[0]["cols"],
    str(_ifc_s7),
)

# Two-stage _trace_cuts drop order with issued_forecasts
_ifc_fc_rows = [
    _ifc.encode_row(T0 + timedelta(hours=i), 15, "tibber",
                    {"prices": [1.0 + i] * 2, "price_known": [1, 1], "outdoor_temps": [0.0] * 2,
                     "wind_speeds": [0.0] * 2, "precipitation": [0.0] * 2,
                     "solar_radiation": [0.0] * 2, "humidity": [50.0] * 2},
                    price_sources=_PS)
    for i in range(3)
]
def _ifc_fit_bundle(days=2, snaps=3, rows=None):
    b = _fit_bundle(days=days, snaps=snaps)
    b["issued_forecasts"] = list(_ifc_fc_rows if rows is None else rows)
    b["manifest"]["issued_forecasts"] = _ifc.horizon_summary(b["issued_forecasts"])
    return b

_ifc_atts = list(debugger._attempts(_ifc_fit_bundle(days=2, snaps=3), [_doc_of(T0), _doc_of(T0 + timedelta(hours=18))]))
_ifc_stage1_reset = [i for i, a in enumerate(_ifc_atts) if a["manifest"].get("replay") == debugger._OVER_CAP]
_ifc_fc_dropped = [i for i, a in enumerate(_ifc_atts) if any(d.startswith("issued_forecasts: ") for d in a["manifest"]["dropped"])]
_ifc_no_fc_atts = list(debugger._attempts(_fit_bundle(days=2, snaps=3), [_doc_of(T0)]))
_ifc_stage0_fc_idx = [i for i in _ifc_fc_dropped if i < _ifc_stage1_reset[0]]
_ifc_stage1_fc_idx = [i for i in _ifc_fc_dropped if i > _ifc_stage1_reset[0]]
R.check(
    "two-stage _trace_cuts drops all trace blocks before any issued_forecasts row in Stage 0 and Stage 1, resets both before Stage 1, keeps manifest summary pre-cut, and adds zero attempts when empty",
    bool(_ifc_stage1_reset)
    and len(_ifc_stage0_fc_idx) == 3
    and len(_ifc_stage1_fc_idx) == 3
    and _ifc_atts[_ifc_stage1_reset[0]]["trace"] and len(_ifc_atts[_ifc_stage1_reset[0]]["trace"]) == 2
    and len(_ifc_atts[_ifc_stage1_reset[0]]["issued_forecasts"]) == 3
    and all(
        _ifc_atts[i]["trace"] == []
        and _ifc_atts[i]["manifest"]["issued_forecasts"]["rows"] == 3
        and max(j for j, d in enumerate(_ifc_atts[i]["manifest"]["dropped"]) if d.startswith("trace: "))
        < min(j for j, d in enumerate(_ifc_atts[i]["manifest"]["dropped"]) if d.startswith("issued_forecasts: "))
        for i in _ifc_fc_dropped
    )
    and _ifc_atts[-1]["trace"] == [] and _ifc_atts[-1]["issued_forecasts"] == []
    and not any(any(d.startswith("issued_forecasts: ") for d in a["manifest"]["dropped"]) for a in _ifc_no_fc_atts),
    str((_ifc_stage1_reset, _ifc_stage0_fc_idx, _ifc_stage1_fc_idx)),
)

# _price_series 4-tuple return & 3-tuple monkeypatch compatibility
def _ifc_fee_check(mode, fixed=0.0):
    data = {
        _ifc_const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        _ifc_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        _ifc_const.CONF_GRID_FEE_MODE: mode,
        _ifc_const.CONF_GRID_FEE_FIXED: fixed,
    }
    if mode == "rules":
        data[_ifc_const.CONF_GRID_FEE_RULES] = "00-24 = 0.25"
    elif mode == "entity":
        data[_ifc_const.CONF_GRID_FEE_ENTITY] = "sensor.grid_fee"
    hass = FakeHass()
    if mode == "entity":
        hass.states.set("sensor.grid_fee", types.SimpleNamespace(state="0.40"))
    c = _IfcCoord(hass, FakeEntry(data=data))
    c._prices = [{"starts_at": (T0 + timedelta(hours=h)).isoformat(), "total": 1.0} for h in range(48)]
    c._weather_forecast = [{"datetime": (T0 + timedelta(hours=h)).isoformat(), "temperature": 0.0,
                            "wind_speed": 1.0, "precipitation": 2.0, "humidity": 70.0} for h in range(48)]
    fa = c._forecast_arrays(T0)
    col = debugger.DebugCollector(FakeHass(), "fee", lambda coro: coro.close())
    col.started_at = T0
    col.record_solve(T0, fa, price_source="tibber", step_minutes=15)
    return fa, col.issued_forecasts[0]

_ifc_fa_none, _ifc_r_none = _ifc_fee_check("none")
_ifc_fa_rules, _ifc_r_rules = _ifc_fee_check("rules")
_ifc_fa_entity, _ifc_r_entity = _ifc_fee_check("entity")
_ifc_c3 = _IfcCoord(FakeHass(), FakeEntry(data={_ifc_const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
                                                _ifc_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}))
_ifc_c3._price_series = lambda n, m, o: (_ifc_np.ones(n), _ifc_np.ones(n, dtype=bool), _ifc_np.zeros(n), _ifc_np.array([]))
_ifc_fa3 = _ifc_c3._forecast_arrays(T0)
R.check(
    "_forecast_arrays captures raw pre-transform weather and grid_fee on rules/entity, omits grid_fee on none, and accepts 3-tuple _price_series monkeypatches",
    len(_ifc_fa_none.grid_fee) == 0 and "grid_fee" not in _ifc_r_none["cols"]
    and len(_ifc_fa_rules.grid_fee) == len(_ifc_fa_rules.prices)
    and abs(float(_ifc_fa_rules.grid_fee[0]) - 0.25) < 1e-9
    and abs(float(_ifc_fa_rules.prices[0]) - 1.25) < 1e-9
    and "grid_fee" in _ifc_r_rules["cols"]
    and len(_ifc_fa_entity.grid_fee) == len(_ifc_fa_entity.prices)
    and abs(float(_ifc_fa_entity.grid_fee[0]) - 0.40) < 1e-9
    and abs(float(_ifc_fa_entity.prices[0]) - 1.40) < 1e-9
    and _ifc.decode_row(_ifc_r_entity, price_sources=_PS)["cols"]["grid_fee"][0] == 0.4
    and len(_ifc_fa3.grid_fee) == 0
    and len(_ifc_fa_none.raw_precipitation) == len(_ifc_fa_none.prices)
    and len(_ifc_fa_none.raw_solar_radiation) == len(_ifc_fa_none.prices),
    str((_ifc_fa_none.grid_fee.shape, _ifc_fa_rules.grid_fee[:2].tolist(), _ifc_fa_entity.grid_fee[:2].tolist())),
)

# Mutation pins: the capture wiring, driven through the real solve cycle. The
# worker-process hop is the one thing replaced: the optimizer runs in-process
# once and its result is reused, so the coordinator's own path is unmodified.
from heatpump_optimizer import coordinator as _ifc_cm  # noqa: E402
from heatpump_optimizer import open_meteo as _ifc_om  # noqa: E402

_ifc_solved: list = []
_ifc_taken: list = []  # (optimizer, inputs) as each cycle submitted them


async def _ifc_solve_stub(hass, optimizer, inputs):
    _ifc_taken.append((optimizer, inputs))
    if not _ifc_solved:
        _ifc_solved.append(_ifc_cm.optimize_in_process(optimizer, inputs))
    return _ifc_solved[0]


class _IfcMeteo:
    """An Open-Meteo client stand-in: fixed humidity and snowfall answers."""

    def __init__(self, rh=None, snow=None, available=True):
        self.rh, self.snow, self.available, self.calls = rh, snow, available, 0

    def irradiance_for(self, start, step):
        return None

    def humidity_for(self, start, step):
        self.calls += 1
        return self.rh

    def snowfall_for(self, start, step):
        self.calls += 1
        return self.snow


def _ifc_cycle(*, register=True, prices=True, weather=True, extra=None, meteo=None, price_base=1.0):
    """One real async_run_optimization; returns (status, rows, meta, horizon, raised)."""
    dt_util.freeze(T0 + timedelta(hours=12))
    real_solve = _ifc_cm._await_optimize
    _ifc_cm._await_optimize = _ifc_solve_stub
    c = None
    try:
        c = _IfcCoord(FakeHass(), FakeEntry(data={
            _ifc_const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            _ifc_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor", **(extra or {})}))
        c._prices = [{"starts_at": (T0 + timedelta(hours=h)).isoformat(), "total": price_base + 0.1 * (h % 4)}
                     for h in range(48)] if prices else []
        c._weather_forecast = [{"datetime": (T0 + timedelta(hours=h)).isoformat(), "temperature": -2.0,
                                "wind_speed": 3.0, "precipitation": 2.0, "humidity": 70.0,
                                "solar_irradiance": 100.0} for h in range(48)] if weather else []
        c._last_heavy_snow = T0 + timedelta(hours=12)
        c._weather_stale_since = T0 + timedelta(hours=10)
        c._open_meteo = meteo
        col = debugger.DebugCollector(FakeHass(), "cyc", lambda coro: coro.close())
        col.started_at = T0
        if register:
            debugger.attach(c, col)
        seen: list = []
        real_arrays = c._forecast_arrays
        c._forecast_arrays = lambda now=None: seen.append(real_arrays(now)) or seen[-1]
        status = asyncio.run(c.async_run_optimization())
        return status, list(col.issued_forecasts), c._forecast_meta(), seen[0], c._solve_failures
    finally:
        asyncio.run(debugger.async_unload_debugger(c))
        _ifc_cm._await_optimize = real_solve
        dt_util.freeze(None)


_ifc_st, _ifc_rows, _ifc_meta, _ifc_hz, _ifc_fail = _ifc_cycle(
    extra={_ifc_const.CONF_PRECIP_TYPE_ENABLED: True, _ifc_const.CONF_SNOW_ROOF_FACTOR_ENABLED: True}, meteo=_IfcMeteo(rh=55.0, snow=5.0))
_ifc_one = _ifc.decode_row(_ifc_rows[0], price_sources=_PS) if _ifc_rows else {"cols": {}}
_ifc_n = len(_ifc_hz.prices)
R.check(
    "one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather",
    _ifc_st is None and _ifc_fail == 0 and len(_ifc_rows) == 1
    and _ifc_one["price_source"] == "tibber" and _ifc_one["step_minutes"] == 15
    and _ifc_one["weather_stale_h"] == 2.0 and "weather_fabricated" not in _ifc_one
    and _ifc_one["n"] == _ifc_n == 96 and _ifc_one["t"] == (T0 + timedelta(hours=12)).isoformat()
    and _ifc_one["cols"]["precipitation"] == [2.0] * _ifc_n
    and _ifc_one["cols"]["solar_radiation"] == [round(float(x), 1) for x in _ifc_hz.raw_solar_radiation]
    and max(_ifc_one["cols"]["solar_radiation"]) > 0.0
    and float(_ifc_hz.precipitation[0]) < 2.0
    and float(_ifc_hz.solar_radiation[0]) < float(_ifc_hz.raw_solar_radiation[0])
    and _ifc_one["cols"]["humidity"] == [55.0] * _ifc_n
    and _ifc_one["cols"]["snowfall"] == [5.0] * _ifc_n,
    str((_ifc_st, len(_ifc_rows), {k: v for k, v in _ifc_one.items() if k != "cols"})),
)
_ifc_st, _ifc_rows, _ifc_meta, _ifc_hz, _ifc_fail = _ifc_cycle(register=False)
R.check(
    "with no collector registered the solve still commits, reads no weather meta and records nothing",
    _ifc_st is None and _ifc_fail == 0 and _ifc_meta is None and _ifc_rows == [],
    str((_ifc_st, _ifc_fail, _ifc_meta)),
)
_ifc_st, _ifc_rows, _ifc_meta, _ifc_hz, _ifc_fail = _ifc_cycle(prices=False)
R.check(
    "a solve refused for no prices records no issued forecast",
    _ifc_st == "no_prices" and _ifc_rows == [],
    str((_ifc_st, _ifc_rows)),
)
_ifc_st, _ifc_rows, _ifc_meta, _ifc_hz, _ifc_fail = _ifc_cycle(
    weather=False, extra={_ifc_const.CONF_PRICE_SOURCE: "entity"})
R.check(
    "a solve without a weather forecast on an entity-priced install records weather_fabricated and price_source entity",
    _ifc_st is None and len(_ifc_rows) == 1
    and _ifc_rows[0].get("weather_fabricated") is True and _ifc_rows[0]["price_source"] == "entity",
    str((_ifc_st, [{k: v for k, v in r.items() if k != "cols"} for r in _ifc_rows])),
)

# The issued row is exogenous: no plant setup may move it. The submitted model must
# show each shape, or equal rows prove nothing.
_ifc_store = {_ifc_const.CONF_MIXING_VALVE_MODE: "manual", _ifc_const.CONF_BUFFER_TANK_VOLUME: 750.0}
_ifc_dhw = {_ifc_const.CONF_DHW_ENABLED: True}
# name: (config, (dhw, two zones, combi tank, buffer store, second source))
_ifc_setups = {
    "no DHW": ({_ifc_const.CONF_DHW_ENABLED: False}, (False, False, False, False, False)),
    "one zone": ({**_ifc_dhw, _ifc_const.CONF_TWO_ZONE_MODE: "off"}, (True, False, False, False, False)),
    "several zones": ({**_ifc_dhw, _ifc_const.CONF_TWO_ZONE_MODE: "on"}, (True, True, False, False, False)),
    "combi tank": ({**_ifc_dhw, **_ifc_store, _ifc_const.CONF_COMBI_STORE: _ifc_const.COMBI_STORE_LAYERED},
                   (True, False, True, True, False)),
    "separate tanks": ({**_ifc_dhw, **_ifc_store}, (True, False, False, True, False)),
    "hybrid": ({**_ifc_store, _ifc_const.CONF_HYBRID_SOURCE_ENABLED: True,
                _ifc_const.CONF_HYBRID_SOURCE_COST: 0.5}, (False, False, False, True, True)),
}
_ifc_seen: dict = {}
for _ifc_name, (_ifc_extra, _ifc_want) in [*_ifc_setups.items(), ("price moved", _ifc_setups["no DHW"])]:
    _ifc_taken.clear()
    _ifc_st, _ifc_rows, _ifc_meta, _ifc_hz, _ifc_fail = _ifc_cycle(
        extra=_ifc_extra, price_base=2.0 if _ifc_name == "price moved" else 1.0)
    _ifc_opt, _ifc_in = _ifc_taken[0]
    _ifc_p = _ifc_opt.model.params
    _ifc_seen[_ifc_name] = (
        _ifc_st, _ifc_fail, _ifc_rows,
        (_ifc_p.dhw_enabled, _ifc_p.two_zone_enabled, _ifc_p.one_store, _ifc_p.buffer_is_store,
         _ifc_in.forecast.second_source is not None) == _ifc_want)
_ifc_base_rows = _ifc_seen["no DHW"][2]
R.check(
    "the issued row is the same on every plant setup, and a changed price gives a different row",
    all(st is None and fail == 0 and len(rows) == 1 and shaped for st, fail, rows, shaped in _ifc_seen.values())
    and all(_ifc_seen[name][2] == _ifc_base_rows for name in _ifc_setups)
    and _ifc_seen["price moved"][2] != _ifc_base_rows,
    str({name: (st, fail, len(rows), shaped, rows == _ifc_base_rows)
         for name, (st, fail, rows, shaped) in _ifc_seen.items()}),
)

# Horizon padding, the shared empty array, and a short forecast
_ifc_short, _ifc_empty_s, _ifc_exact, _ifc_long = [1.0, 2.0], [], [4.0, 5.0, 6.0, 7.0], [1.0] * 5
_ifc_cm._pad_horizon(4, _ifc_short, _ifc_empty_s, _ifc_exact, _ifc_long)
R.check(
    "_pad_horizon holds a short series at its last value, fills an empty one with 0.0 and leaves full ones alone",
    _ifc_short == [1.0, 2.0, 2.0, 2.0] and _ifc_empty_s == [0.0] * 4
    and _ifc_exact == [4.0, 5.0, 6.0, 7.0] and _ifc_long == [1.0] * 5,
    str((_ifc_short, _ifc_empty_s, _ifc_exact, _ifc_long)),
)
_ifc_blank = _IfcFA.empty()
R.check(
    "the empty horizon and the ForecastArrays array defaults are empty and read-only",
    _ifc_blank is not None and len(_ifc_blank) == 13 and all(len(a) == 0 for a in _ifc_blank)
    and not _ifc_cm._EMPTY_FLOAT.flags.writeable
    and all(not d.flags.writeable for d in _IfcFA._field_defaults.values()),
    str({k: v.flags.writeable for k, v in _IfcFA._field_defaults.items()}),
)
_ifc_c4 = _IfcCoord(FakeHass(), FakeEntry(data={_ifc_const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
                                                _ifc_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}))
_ifc_c4._prices = [{"starts_at": (T0 + timedelta(hours=h)).isoformat(), "total": 1.0} for h in range(48)]
_ifc_c4._weather_series = lambda n, m, o: ([1.0, 3.0], [4.0], [0.5], [], [60.0])
_ifc_fa4 = _ifc_c4._forecast_arrays(T0)
R.check(
    "_forecast_arrays pads a short weather forecast to the whole horizon",
    len(_ifc_fa4.outdoor_temps) == len(_ifc_fa4.prices) == 96
    and _ifc_fa4.outdoor_temps[-1] == 3.0 and _ifc_fa4.wind_speeds[-1] == 4.0
    and _ifc_fa4.precipitation[-1] == 0.5 and _ifc_fa4.humidity[-1] == 60.0
    and len(_ifc_fa4.solar_radiation) == 96 and _ifc_fa4.solar_radiation[-1] == 0.0,
    str((len(_ifc_fa4.prices), len(_ifc_fa4.outdoor_temps), len(_ifc_fa4.solar_radiation))),
)


def _ifc_overlay(client):
    hum, snow = [33.0, 33.0], [7.0, 7.0]
    _ifc_om.overlay_humidity_snow(client, hum, snow, T0, timedelta(minutes=15), 0)
    return hum, snow


_ifc_off = _IfcMeteo(rh=50.0, snow=1.0, available=False)
_ifc_nan_hum = _ifc_overlay(_IfcMeteo(rh=float("nan")))[0]
R.check(
    "overlay_humidity_snow leaves values with no usable client or no answer, clips humidity to 0..100, keeps NaN and floors snowfall at 0",
    _ifc_overlay(None) == ([33.0, 33.0], [7.0, 7.0])
    and _ifc_overlay(_ifc_off) == ([33.0, 33.0], [7.0, 7.0]) and _ifc_off.calls == 0
    and _ifc_overlay(_IfcMeteo()) == ([33.0, 33.0], [7.0, 7.0])
    and _ifc_overlay(_IfcMeteo(rh=150.0, snow=-1.0)) == ([100.0, 100.0], [0.0, 0.0])
    and _ifc_overlay(_IfcMeteo(rh=-5.0, snow=0.4)) == ([0.0, 0.0], [0.4, 0.4])
    and _ifc_overlay(_IfcMeteo(rh=42.5)) == ([42.5, 42.5], [7.0, 7.0])
    and all(x != x for x in _ifc_nan_hum),
    str((_ifc_overlay(_IfcMeteo(rh=150.0, snow=-1.0)), _ifc_nan_hum)),
)

# issued_forecasts domains, through the public functions


def _ifc_cols(n=1, **over):
    base = {"prices": [1.0] * n, "price_known": [1] * n, "outdoor_temps": [0.0] * n,
            "wind_speeds": [0.0] * n, "precipitation": [0.0] * n,
            "solar_radiation": [0.0] * n, "humidity": [50.0] * n}
    return {**base, **over}


def _ifc_enc(n=1, step=15, t=T0, cols=None, **kw):
    return _ifc.encode_row(t, step, "tibber", _ifc_cols(n) if cols is None else cols, price_sources=_PS, **kw)


_ifc_frac = [1.234567]
_ifc_dp = _ifc_enc(cols={**{k: _ifc_frac for k in _ifc.ALL_COLS}, "price_known": [1]})["cols"]
R.check(
    "every issued_forecasts column is written at its own decimal places",
    _ifc_dp == {"prices": "1.2346", "price_known": "1", "grid_fee": "1.2346", "outdoor_temps": "1.23",
                "wind_speeds": "1.23", "precipitation": "1.23", "solar_radiation": "1.2",
                "humidity": "1.2", "snowfall": "1.23"},
    str(_ifc_dp),
)
_ifc_huge = 10 ** 400
_ifc_odd = _ifc_enc(4, cols=_ifc_cols(4, wind_speeds=[True, None, "3", _ifc_huge]))["cols"]["wind_speeds"]
R.check(
    "a bool, a non-number and an overflowing int encode as gaps",
    _ifc_odd == "~,,,",
    _ifc_odd,
)
_ifc_snowless = [_ifc_enc(2, cols=_ifc_cols(2, snowfall=[v, 0.0]))["cols"] for v in (True, None, "1", _ifc_huge, -1.0)]
R.check(
    "a snowfall column with no positive number is left out, and one with a positive number is kept",
    all("snowfall" not in c for c in _ifc_snowless)
    and _ifc_enc(2, cols=_ifc_cols(2, snowfall=[0.0, 0.1]))["cols"].get("snowfall") == "0.00,0.10",
    str([c.get("snowfall") for c in _ifc_snowless]),
)
R.check(
    "encode_row refuses a non-datetime, a missing column, no steps, a short optional column, a bad step and a bad staleness with ValueError",
    all(_ifc_raises(f) for f in (
        lambda: _ifc_enc(t="2026-01-12T00:00:00+00:00"),
        lambda: _ifc_enc(cols={k: v for k, v in _ifc_cols().items() if k != "humidity"}),
        lambda: _ifc_enc(0),
        lambda: _ifc_enc(2, cols=_ifc_cols(2, grid_fee=[0.1])),
        lambda: _ifc_enc(step=0), lambda: _ifc_enc(step=61), lambda: _ifc_enc(step=True),
        lambda: _ifc_enc(weather_stale_h=-1.0), lambda: _ifc_enc(weather_stale_h=True),
        lambda: _ifc_enc(weather_stale_h=float("nan")), lambda: _ifc_enc(weather_stale_h="1"),
    ))
    and _ifc_enc(step=1)["step_minutes"] == 1 and _ifc_enc(step=60)["step_minutes"] == 60
    and _ifc_enc()["n"] == 1 and "weather_fabricated" not in _ifc_enc(),
    str(_ifc_enc()),
)
_ifc_single = _ifc_enc(weather_stale_h=1.5, weather_fabricated=True)
_ifc_sdec = _ifc.decode_row(_ifc_single, price_sources=_PS)
_ifc_s1 = _ifc_enc()
R.check(
    "a single-step row decodes, price_known comes back as ints and optional meta survives",
    _ifc_sdec["n"] == 1 and type(_ifc_sdec["cols"]["price_known"][0]) is int
    and _ifc_sdec["weather_stale_h"] == 1.5 and _ifc_sdec["weather_fabricated"] is True
    and _ifc.repair_row(_ifc_s1, price_sources=_PS) == _ifc_s1,
    str(_ifc_sdec),
)
_ifc_bad_rows = {
    "not a dict": None, "list row": [1],
    "n bool": {**_ifc_s1, "n": True}, "n float": {**_ifc_s1, "n": 1.0},
    "step 0": {**_ifc_s1, "step_minutes": 0}, "step bool": {**_ifc_s1, "step_minutes": True},
    "stale negative": {**_ifc_s1, "weather_stale_h": -1.0}, "stale bool": {**_ifc_s1, "weather_stale_h": True},
    "stale text": {**_ifc_s1, "weather_stale_h": "1"}, "fabricated int": {**_ifc_s1, "weather_fabricated": 1},
    "cols list": {**_ifc_s1, "cols": ["prices"]},
    "col not text": {**_ifc_s1, "cols": {**_ifc_s1["cols"], "wind_speeds": 1.0}},
    "price_known token": {**_ifc_s1, "cols": {**_ifc_s1["cols"], "price_known": "2"}},
    "infinite cell": {**_ifc_s1, "cols": {**_ifc_s1["cols"], "wind_speeds": "inf"}},
}
_ifc_bad_rows.update({f"year {y}": {**_ifc_s1, "t": f"{y}-06-01T00:00:00+00:00"} for y in ("0001", 1999, 2101, 9999)})
_ifc_admitted_bad = [name for name, row in _ifc_bad_rows.items()
                     if not (_ifc_raises(lambda r=row: _ifc.decode_row(r, price_sources=_PS))
                             and _ifc.repair_row(row, price_sources=_PS) is None)]
R.check(
    "every malformed row is refused by decode_row with ValueError and dropped by repair_row",
    _ifc_admitted_bad == []
    and all(_ifc.repair_row({**_ifc_s1, "t": f"{y}-06-01T00:00:00+00:00"}, price_sources=_PS) for y in (2000, 2100)),
    str(_ifc_admitted_bad),
)

_ifc_lead = {**_ifc_s1, "cols": {**_ifc_s1["cols"], "wind_speeds": ""}}
R.check(
    "a blank first cell repeats nothing and decodes as a gap",
    _ifc.decode_row(_ifc_lead, price_sources=_PS)["cols"]["wind_speeds"] == [None],
)


def _ifc_hzn(n=1, **over):
    one = _ifc_np.ones(n)
    return _IfcFA(one, one, one, one, one, _ifc_np.ones(n, dtype=bool), one)._replace(**over)


def _ifc_eh(hz, **kw):
    return _ifc.encode_horizon(T0, hz, price_source="tibber", step_minutes=15, price_sources=_PS, **kw)


_ifc_eh1 = _ifc_eh(_ifc_hzn())
R.check(
    "encode_horizon is None for no steps, encodes one step, defaults to no fabricated flag and drops an unusable staleness",
    _ifc_eh(_IfcFA.empty()) is None
    and _ifc_eh1 is not None and _ifc_eh1["n"] == 1 and "weather_fabricated" not in _ifc_eh1
    and _ifc_eh(_ifc_hzn(), weather_stale_h=-1.0) is not None
    and "weather_stale_h" not in _ifc_eh(_ifc_hzn(), weather_stale_h=-1.0),
    str(_ifc_eh1),
)
_ifc_meta_col = debugger.DebugCollector(FakeHass(), "dflt", lambda coro: coro.close())
_ifc_meta_col.started_at = T0
_ifc_meta_col.record_solve(T0, _ifc_hzn(), price_source="tibber", step_minutes=15)
R.check(
    "record_solve called without a fabricated flag records none",
    len(_ifc_meta_col.issued_forecasts) == 1
    and "weather_fabricated" not in _ifc_meta_col.issued_forecasts[0],
    str(_ifc_meta_col.issued_forecasts),
)


_ifc_meta_col.record_solve(T0.replace(year=1970), _ifc_hzn(), price_source="tibber", step_minutes=15)
R.check(
    "a horizon the reader refuses, as an unset clock's year, is not recorded and raises nothing into the solve",
    len(_ifc_meta_col.issued_forecasts) == 1,
    str(_ifc_meta_col.issued_forecasts),
)


R.check(
    "a whole-number staleness is stored as the float the reader reads back",
    type(_ifc_enc(weather_stale_h=2)["weather_stale_h"]) is float,
    str(_ifc_enc(weather_stale_h=2)),
)


def _ifc_admit(**over):
    return admitted("debug", {"issued_forecasts": [{**_ifc_s1, **over}]})


R.check(
    "the debug store admits an issued forecast of n 1 and step 1..60, and refuses n 0 and step 0 or 61",
    _ifc_admit(n=1) and _ifc_admit(step_minutes=1) and _ifc_admit(step_minutes=60)
    and not _ifc_admit(n=0) and not _ifc_admit(step_minutes=0) and not _ifc_admit(step_minutes=61),
)

# Manifest summary, price spread and the log line
_ifc_sum = _ifc.horizon_summary([
    {**_ifc_s1, "t": "2026-01-12T03:00:00+05:00"},
    {**_ifc_enc(3), "t": "2026-01-11T23:00:00+00:00"},
])
R.check(
    "the issued_forecasts summary orders stamps by instant and takes the step range and columns of its rows",
    _ifc_sum == {"rows": 2, "first_t": "2026-01-12T03:00:00+05:00", "last_t": "2026-01-11T23:00:00+00:00",
                 "min_steps": 1, "max_steps": 3, "columns": sorted(_ifc_s1["cols"])}
    and _ifc.horizon_summary([]) == {"rows": 0, "first_t": None, "last_t": None, "min_steps": None,
                             "max_steps": None, "columns": []},
    str(_ifc_sum),
)
_ifc_two = _ifc_enc(2, cols=_ifc_cols(2, prices=[1.0, 1.5]))
_ifc_prior = _ifc_enc(2, cols=_ifc_cols(2, price_known=[0, 0]))
R.check(
    "price_spread is None with no published price and compares the spread against eps inclusively",
    _ifc.price_spread([_ifc_prior], price_sources=_PS) is None
    and _ifc.price_spread([_ifc_two], price_sources=_PS, eps=0.5) == 0.0
    and _ifc.price_spread([_ifc_two], price_sources=_PS, eps=0.4) == 0.5,
)
_ifc_line = _ifc.format_horizon_log(8, 6, [1, 2.26], [0.0, 3.0], [0.0, 812.4])
R.check(
    "the horizon log line carries the step counts and each weather range",
    _ifc_line == "Forecast data: 8 steps (6 from published prices), wind range=1.0-2.3 m/s, "
                 "precip range=0.0-3.0 mm/h, solar range=0-812 W/m\u00b2",
    _ifc_line,
)

# #5021 item 3 / review finding 1: a shortened plan's cycle row carries
# work_budget, work_spent and work_dropped and must survive a store reload.
from types import SimpleNamespace as _SN_dc  # noqa: E402
from heatpump_optimizer import solve_gate as _sg_dc  # noqa: E402
class _WorkCoord:
    accuracy = _SN_dc(samples=[])
    solve_failures = 0
    price_rows = 96
    integration_version = "test"
_wc = _WorkCoord()
_sg_dc.solve_finished(
    _sg_dc.gate_for(_wc),
    _SN_dc(work_budget=18750.0, work_spent=14200.0, work_dropped={"starts": 3}, solve_time_ms=12000.0),
)
_wrow = debugger.cycle_row(_wc, {"mode": "auto", "solve_time_ms": 12000.0}, datetime(2026, 1, 15, 1, tzinfo=timezone.utc), 12000.0)
_wkept = debugger._kept(json.loads(json.dumps({"rows": [_wrow]})), "rows", frozenset({"t"}))
R.check(
    "a cycle row from a shortened plan keeps work_budget, work_spent and work_dropped across store reload",
    len(_wkept) == 1
    and _wkept[0].get("work_budget") == 18750.0
    and _wkept[0].get("work_spent") == 14200.0
    and _wkept[0].get("work_dropped") == {"starts": 3},
    f"kept={_wkept!r}",
)

# -- R13-REPLAY-HOME: what the replay half keeps, and what it names -----------
import logging  # noqa: E402
import random  # noqa: E402
from heatpump_optimizer import cop_law, dhw_schedule, diagnosis, grid_fee, presets, price_model  # noqa: E402

_grammar_said = {
    "dhw_windows": "weekdays 6-08:30, Sa,Su 08:00\u201309:30", "dhw_windows_mon": "06:00-07:00",
    "quiet_silent_windows": "22:00-06:00", "grid_fee_rules": "Nov-mar mån-fre 06:00-22:00 = 0,6\n= 0.1",
    "peak_tariff_months": "nov-mar, okt", "heat_pump_cop_map": "# Annas pump\n-7 2\n35 2,5 3.1\n45 2 2.6",
    "building_era": "1960_1980"}
_grammar_kept = {
    "dhw_windows": "Mo,Tu,We,Th,Fr 06:00-08:30, Sa,Su 08:00-09:30", "dhw_windows_mon": "06:00-07:00",
    "quiet_silent_windows": "22:00-06:00", "grid_fee_rules": "Nov-Mar Mon-Fri 06:00-22:00 = 0.6; = 0.1",
    "peak_tariff_months": "Nov-Mar, Oct", "heat_pump_cop_map": "-7.0 2.0\n35.0 2.5 3.1\n45.0 2.0 2.6",
    "building_era": "1960_1980"}
_unkept = {"quiet_off_windows": "ring Anna 0701234567", "ecl110_command_topic": "Annas hus/valve"}


async def _home_download():
    """A home with every setting written in a grammar, a pump mode its select alone
    explains, and a thermometer that kept one value from before the window on."""
    hass, entry, coord, collector = _replay_install(
        plant_entry={**_grammar_said, **_unkept, "heat_pump_mode_entity": "select.pump",
                     "dso_product": "exempelnat_villa_effekt_2026"})
    end = T0 + timedelta(days=1)
    ha_history.record(hass, "select.pump", [_state("Auto", T0 - _hour, reported=T0 + 3 * _hour),
                                            _state("Heat", T0 + 4 * _hour, reported=end)])
    hass.states.set("select.pump", _state("Heat", T0 + 4 * _hour, {"options": ["Auto", "Heat", "Annas 12"]}, end))
    ha_history.record(hass, "sensor.outdoor", [_state("-3.5", T0 - _hour, reported=end)])
    dt_util.freeze(end)
    try:
        return await diagnostics_mod.async_get_config_entry_diagnostics(hass, entry)
    finally:
        debugger._COLLECTORS.pop(coord, None)
        dt_util.freeze(None)


_home_file = asyncio.run(_home_download())
_home = _home_file["debug"]["replay"]
_home_data = _home["entry"]["data"]
R.check(
    "the replay half keeps each setting written in a grammar, written again from what it "
    "says, and passes the export's check mode",
    {key: _home_data.get(key) for key in _grammar_kept} == _grammar_kept and _check_download(_home) == [],
    f"{_home_data} {_check_download(_home)}",
)
R.check(
    "what the replay half does not carry whole is named in it, and no word of it survives: "
    "the token, a calendar, the location, free text and a grammar setting that does not read",
    {"tibber_token", "solar_location", *_unkept} <= set(_home["withheld"]["settings"])
    and not set(_grammar_kept) & set(_home["withheld"]["settings"])
    and _home["withheld"]["options"] == ["select.heat_pump_mode"] and _home["withheld"]["states"] == [] and "Anna" not in json.dumps(_home)
    and "0701234567" not in json.dumps(_home),
    str(_home["withheld"]),
)
R.check(
    "the replay half states a grid tariff by its kind and year and by no other word, and one "
    "without a year not at all",
    _home_data.get("dso_product") == "effekt_2026" and "exempelnat" not in json.dumps(_home)
    and [replay_doc.structured("dso_product", one) for one in ("none", "exempelnat_effekt", "effekt_2026", "anna_2026")]
    == ["none", None, "effekt_2026", None],
    str(_home_data.get("dso_product")),
)
R.check(
    "the configuration a download states, as it runs and as it was set up, has a grid tariff by "
    "its kind and year too, and no part of the file has another word of it",
    [_home_file[part].get("dso_product") for part in ("config", "config_setup")] == ["effekt_2026"] * 2
    and "exempelnat" not in json.dumps(_home_file) and "dso_product" not in diagnostics_mod.config_view({}, {})["config"],
    str([_home_file[part].get("dso_product") for part in ("config", "config_setup")]),
)
_pump, _outdoor = (_home["states"][f"{domain}.{role}"] for domain, role in (
    ("select", "heat_pump_mode"), ("sensor", "outdoor_temp")))
R.check(
    "a select's rows carry the options it offers now, which the recorder never stores, and "
    "a sensor that kept its value says when it was last reported",
    [row[2] and row[2].get("options") for row in _pump] == [["Auto", "Heat"], None]
    and [row[3] for row in _pump + _outdoor]
    == [(T0 + 3 * _hour).isoformat(), *[(T0 + timedelta(days=1)).isoformat()] * 2],
    f"{_pump} {_outdoor}",
)
R.check(
    "a row's own option list, a row with no attributes of its own and a domain that declares "
    "nothing are left as they are; a least value of nought is stated, an empty list is not",
    replay_doc.with_declared("select.a", [["t", "a", {"options": ["x"]}, None], ["t", "b", None, None],
                                          ["t", "c", {"options": []}, "r"]], {"options": ("y",)})
    == [["t", "a", {"options": ["x"]}, None], ["t", "b", None, None], ["t", "c", {"options": ["y"]}, "r"]]
    and replay_doc.with_declared("select.a", [["t", "a", {}, None]], None) == [["t", "a", {}, None]]
    and replay_doc.with_declared("sensor.a", [["t", "1", {}, None]], {"options": ["x"]}) == [["t", "1", {}, None]]
    and replay_doc.with_declared("number.a", [["t", "1", {"max": 9}, None]], {"min": 0, "max": 5, "step": None})
    == [["t", "1", {"max": 9, "min": 0}, None]],
)


_held = {"sensor.a": [["t", "1", None, None], ["t", "Anna, hem", None, None]],
         "sensor.b": [["t", "unknown", {"options": ["x", "y"]}, None]], "sensor.c": []}
_cut = {"sensor.a": [["t", "1", None, None], ["t", None, None, None]],
        "sensor.b": [["t", "unknown", {"options": ["x"]}, None]], "sensor.c": []}


def _lacks(raw, sealed, live=None):
    """``replay_doc.unread``'s sections that name something."""
    told = replay_doc.unread({"states": raw}, {"states": sealed, "inputs": sorted(sealed)}, live or {})
    assert sorted(told) == ["attributes", "options", "states", "unrecorded"], told
    return {name: held for name, held in told.items() if held}


_hour_rows = [{"start": T0.isoformat(), "value": 1.0}, {"start": "midnight", "value": 2.0}]
_shaped = {key: [["t", "1", {"raw_today": replay_doc.ATTRIBUTE_SHAPES["raw_today"](held)}, None]] for key, held in {
    "sensor.p": _hour_rows, "sensor.q": [1.0, 2.0], "sensor.r": [{**_hour_rows[0], "level": "LOW"}]}.items()}
R.check(
    "a state and an option list the rules cut are named by their entity, and an input with no "
    "recorded row; an untouched one is not",
    _lacks(_held, _cut) == {"states": ["sensor.a"], "options": ["sensor.b"], "unrecorded": ["sensor.c"]}
    and _lacks({"sensor.a": _held["sensor.a"]}, {"sensor.a": _held["sensor.a"]}) == {},
    str(_lacks(_held, _cut)),
)
R.check(
    "a price series that lost a row is named; a list of bare numbers, which no plan reads, and "
    "a row that lost its label alone are not",
    _lacks({"sensor.p": [["t", "1", {"raw_today": _hour_rows}, None]], "sensor.q": [["t", "1", {"raw_today": [1.0, 2.0]}, None]],
            "sensor.r": [["t", "1", {"raw_today": [{**_hour_rows[0], "level": "LOW"}]}, None]]}, _shaped)
    == {"attributes": {"sensor.p": ["raw_today"]}},
    str(_shaped),
)
R.check(
    "an attribute the replay reads that the entity states now and no row holds is named, by the "
    "one name a solar forecast has; an entity that is gone is asked for what its domain states",
    replay_doc.unstated("sensor.p", [["t", "1", {"currency": None}, None], ["t", "1", None, None]],
                        {"raw_today": [1], "currency": "SEK", "watts": {"a": 1}, "friendly_name": "x", "options": [], "min": 0})
    == ["currency", "forecast", "min", "raw_today"]
    and replay_doc.unstated("climate.p", [["t", "heat", {"min_temp": 5}, None]], None) == ["max_temp", "target_temp_step"]
    and replay_doc.unstated("climate.p", [["t", "heat", {"min_temp": 5}, None]], {"min_temp": 5}) == []
    and replay_doc.unstated("sensor.p", [["t", "1", {}, None]], None) == [],
)


# A set-point's range and step, which the recorder never stores. What a write lands on and the
# frequencies a pump takes must be the home's own in the replay (D15-s3-03, its other half).
_NUM = {"min": 35, "max": 60, "step": 0.5, "unit_of_measurement": "\u00b0C"}
_TARGET = {"min_temp": 18, "max_temp": 42.5, "target_temp_step": 0.5, "temperature": 21.0}
_DECLARING = {
    "number and climate": {"dhw_setpoint_entity": ("number.tank", "47.5", _NUM),
                           "space_setpoint_entity": ("climate.house", "heat", _TARGET)},
    "water heater and helper": {"dhw_setpoint_entity": ("water_heater.tank", "eco", _TARGET),
                                "space_setpoint_entity": ("input_number.flow", "30", {**_NUM, "min": 0, "step": 0.2})},
    "no step stated": {"dhw_setpoint_entity": ("number.tank", "47", {"min": 35, "max": 60}),
                       "space_setpoint_entity": ("climate.house", "heat", {"min_temp": 18, "max_temp": 42})},
}
for _slots in _DECLARING.values():
    _slots["compressor_freq_entity"] = ("number.hz", "45", {"min": 20, "max": 120, "step": 0.5, "unit_of_measurement": "Hz"})


def _grids(states, config):
    """What a write of 47.3 and of 21.26 lands on, and the pump's frequencies, as the product reads them."""
    from heatpump_optimizer import freq_control

    hass = FakeHass({eid: FakeState(state, attributes=attrs) for eid, (state, attrs) in states.items()})
    grids = [inputs_mod.setpoint_grid(hass, config[key]) for key in ("dhw_setpoint_entity", "space_setpoint_entity")]
    return [(grid, grid.on_step(47.3), grid.on_step(21.26)) for grid in grids], freq_control.resolve_reading(
        config["compressor_freq_entity"], None, hass.states.get, 25.0, 90.0, inputs_mod.InputReader(hass, config))[1:3]


async def _declaring_download(slots, gone=False):
    """The replay half of a home that maps ``slots``, and a meter the recorder leaves out;
    with ``gone`` the entities are no longer there when the file is made."""
    hass, entry, coord, collector = _replay_install(plant_entry={
        "heat_pump_power_entity": "sensor.meter", **{key: eid for key, (eid, _s, _a) in slots.items()}})
    for eid, state, attrs in slots.values():
        ha_history.record(hass, eid, [_state(state, T0 + _hour, attrs)])
        if not gone:
            hass.states.set(eid, _state(state, T0 + _hour, attrs, T0 + _hour))
    dt_util.freeze(T0 + timedelta(days=1))
    try:
        return (await diagnostics_mod.async_get_config_entry_diagnostics(hass, entry))["debug"]["replay"]
    finally:
        debugger._COLLECTORS.pop(coord, None)
        dt_util.freeze(None)


for _label, _slots in _DECLARING.items():
    _said_at_home = _grids({eid: (state, attrs) for eid, state, attrs in _slots.values()},
                           {key: eid for key, (eid, _s, _a) in _slots.items()})
    _half, _gone = (asyncio.run(_declaring_download(_slots, gone)) for gone in (False, True))
    _replayed, _unsaid = (_grids({eid: (rows[0][1], rows[0][2]) for eid, rows in half["states"].items() if rows},
                                 half["entry"]["data"]) for half in (_half, _gone))
    R.check(
        f"a set-point's own step and range and the pump's own frequencies are the home's in the replay ({_label}), "
        "and the download names no attribute of them; the meter with no recorded row is named",
        _replayed == _said_at_home and _check_download(_half) == [] and _half["withheld"]["attributes"] == {}
        and _half["withheld"]["unrecorded"] == ["sensor.heat_pump_power"],
        f"{_said_at_home} {_replayed} {_half['withheld']}",
    )
    R.check(
        f"null control ({_label}): once the entities are gone the same rows give another answer, and every "
        "range and step is named as not carried",
        _unsaid != _said_at_home and _gone["withheld"]["attributes"] == {
            f"{eid.split('.')[0]}.{key.removesuffix('_entity')}": sorted(replay_doc.DECLARED[eid.split(".")[0]])
            for key, (eid, _s, _a) in _slots.items()},
        f"{_unsaid} {_gone['withheld']}",
    )
_tibber_rows = [{"startsAt": T0.isoformat(), "total": 1.25, "level": "NORMAL"}] * 2
_marked = replay_doc.sanitise({"entry": {}, "states": {"sensor.p": [["t", "1", {"today": _tibber_rows, "assumed_state": True}, None]],
                                                       "sensor.q": [["t", "1", {"assumed_state": "hemma"}, None]]}}, CONF, [])["states"]
R.check(
    "price rows that spell their time startsAt are kept, under the spelling the product reads the same, "
    "and so is the mark of an entity that only repeats what it was told, as a yes or no",
    _marked == {"sensor.p": [["t", "1", {"today": [{"starts_at": T0.isoformat(), "total": 1.25}] * 2, "assumed_state": True}, None]],
                "sensor.q": [["t", "1", {}, None]]}
    and price_model.entity_rows(_marked["sensor.p"][0][2]) == price_model.entity_rows({"today": _tibber_rows}) != [],
    str(_marked),
)
_nowhere: list = []
R.check(
    "under a coordinate's key a number is cut, a text that is none is dropped, and a flag or a "
    "mapping is cleaned as anywhere else",
    replay_doc.clean_value({"latitude": "59.334591", "longitude": "hemma", "lat": True,
                            "lon": {"x": "a, b"}}, _nowhere)
    == {"latitude": 59.33, "longitude": None, "lat": True, "lon": {"x": None}} and _nowhere == ["hemma", "a, b"],
    str(_nowhere),
)
_layout = {"zone_groups": [{"label": "Annas rum, 2", "share": 0.5}], "two_zone_mode": "on"}
R.check(
    "a setting that lost one part, at any depth, is named; one carried whole is not",
    [replay_doc.withheld({"data": _layout}, {"entry": {"data": {**_layout, "zone_groups": kept}, "options": {}}}, CONF)
     for kept in ([{"label": None, "share": 0.5}], [], [{"label": "Annas rum, 2", "share": 0.5}])]
    == [["zone_groups"], ["zone_groups"], []],
)


async def _last_reports():
    """The last reports of a sensor written 9 and 11 days before the span, and in it."""
    hass = FakeHass()
    ha_recorder.install(hass)
    days = (-11, -9, 1)
    ha_history.record(hass, "sensor.x", [
        _state(str(day), T0 + timedelta(days=day), reported=T0 + timedelta(days=day, hours=1)) for day in days])
    return await debugger.setup_history.async_reported(hass, T0, T0 + timedelta(days=2), ["sensor.x", "sensor.none"])


R.check(
    "the last reports are read from ten days before the span, and an unrecorded entity has none",
    asyncio.run(_last_reports()) == {"sensor.none": [], "sensor.x": [
        (T0 + timedelta(days=day), T0 + timedelta(days=day, hours=1)) for day in (-9, 1)]},
)


def _product_months(text):
    if not grid_fee.valid_months_spec(text):
        raise ValueError
    return [grid_fee.parse_month_range(chunk) for chunk in text.replace(";", ",").split(",") if chunk.strip()]


#: Setting -> the product's own parser, and the pieces its random texts are built of.
_GRAMMARS = {
    "dhw_windows": (lambda t: (dhw_schedule.parse_windows(t), dhw_schedule.parse_weekly_windows(t)), (
        "06:00", "08:30", "6", "24:00", "24", "00:00", "7:5", "07:60", "-", "-", "\u2013", ",", ", ", ";", "\n", " ",
        "06:00-08:30", "22-6", "Mo ", "tu", "We", "Sa,Su ", "weekdays ", "weekend ", "daily ", "Mo-Fr ", "Su-Tu ",
        "mo ,tu ", "Anna")),
    "grid_fee_rules": (lambda t: [(r.rate, r.months, r.days, r.hours) for r in grid_fee.parse_rules(t)], (
        "Nov-Mar ", "okt ", "maj", "jan-feb ", "Mon-Fri ", "l\u00f6r ", "s\u00f6n-m\u00e5n ", "06:00-22:00 ", "6-22 ",
        "06-08,17-20 ", "= 0,6", "=0.6", "= -1", "= 1e3", "= nan", "=", ";", "\n", ", ", ",", " ", "Storgatan ", "12")),
    "peak_tariff_months": (_product_months, (
        "Nov-Mar", "okt", "maj", "jan - feb", "Jul", ", ", ";", ",", " ", "-", "Mon", "12")),
    "heat_pump_cop_map": (cop_law.parse_map, (
        "-7;2\n35 2,1 3.4\n45 2 2.6", "\u22127 2\n30\t2 3\n40 1.8 2.9", "\n50 1.5 2", "\n# Anna", "\n", " ", ";",
        "x", "nan", "55 1,4 1.9\n")),
}


def _read(parser, text):
    try:
        return parser(text)
    except ValueError:
        return "refused"


#: The edges each grammar turns on: its largest minute and hour, a day list, a range's two ends.
_EDGES = {
    "dhw_windows": (
        "07:59-08:00", "07:60-08:00", "23:59-24:00", "24:01-06:00", "25-6", "06:00-06:00", "00:00-00:00",
        "Mo-We-Fr 06-08", "Mo,Tu-We 06-08", "Mo-Tu,We 06-08", "m o 06-08", "xx 06-08", "xx, 06-08", "Mo-Fr",
        "Mo 06-08, Tu", "Mo, 06-08", "We,Mo,We 06-08", "Su-Mo 06-08", "all 06-08", "everyday 6-8", "weekends 6-8",
        "06-08-10", "06:00", "-8", "Mo\u2013Fr 06-08", "Mo,Tu,We,Th,Fr,Sa,Su 06-08"),
    "grid_fee_rules": (
        "06-22 = 1", "= 1", "06-22", "jan feb = 1", "mon tue = 1", "06-08 09-10 = 1", "nov- = 1", "-mar = 1",
        "06-08,17-20 = 0,5, = 1", "mon = 1 = 2", "jan mon 06-08 = 1;;\n= 2", "06:00-06:00 = 1"),
    "peak_tariff_months": ("nov-mar", "nov-mar-apr", "nov,,mar;", "dec", "xyz", "-"),
    "heat_pump_cop_map": ("-7 2\n35 2 3\n45 2 3", "# only a comment", ";\n35 2", "-7 2\n35 2 3\n45 2", "1e400 2\n35 2 3\n45 2 3"),
}
_rng, _agreed, _differ = random.Random(13), dict.fromkeys(_GRAMMARS, 0), []
logging.disable(logging.CRITICAL)
for _key, (_parser, _pieces) in _GRAMMARS.items():
    for _text in (*_EDGES[_key], *("".join(_rng.choice(_pieces) for _ in range(_rng.randint(1, 5)))
                                   for _ in range(4000))):
        _said, _meant = replay_doc.structured(_key, _text), _read(_parser, _text)
        if _said is None:
            # A text that says nothing reads as nothing in the product too.
            _ok = _meant in ("refused", [], ([], None), None)
        else:
            # Only a COP map's own rules (its size, its order) are left to the product.
            _ok = (_meant != "refused" or _key == "heat_pump_cop_map") and _read(_parser, _said) == _meant and replay_doc.structured(_key, _said) == _said
            _agreed[_key] += _meant != "refused"
        if not _ok:
            _differ.append((_key, _text, _said, _meant))
logging.disable(logging.NOTSET)
print("RESULT structured_texts=" + ",".join(f"{k}:{n}" for k, n in _agreed.items()) + " unit=count")
R.check(
    "each grammar setting, written again, means to the product's own parser what the text "
    "meant, and what the writer refuses the product refuses or reads as nothing, over "
    "random texts of each grammar",
    not _differ and min(_agreed.values()) >= 100, f"{_agreed} {_differ[:3]}",
)
R.check(
    "every setting written in a grammar is one of the integration's, and the building's "
    "ages are the product's own",
    set(replay_doc.STRUCTURED) <= CONF
    and [replay_doc.structured("building_era", era) for era in presets.ERAS] == list(presets.ERAS)
    and replay_doc.structured("building_era", "Storgatan_12") is None
    and replay_doc.structured("building_era", "pre_1234") is None,
    str(set(replay_doc.STRUCTURED) - CONF),
)

_fees = {}
for _one in grid_fee.catalog_choices()[1:]:
    _applied = {"dso_product": _one, **(grid_fee.apply_catalog(_one) or {})}
    _sent = replay_doc.seal(replay_doc.document(
        time_zone="UTC", window=(T0.isoformat(), T0.isoformat()), recorder_schema=None,
        entry={"entry_id": "h", "data": _applied, "options": {}}, inputs=(), published=(),
        price_series_entity=None, states={}, conf=CONF), CONF)["entry"]["data"]
    _fees[_one] = (_sent.pop("dso_product"), {k: v for k, v in _applied.items() if k != "dso_product" and _sent.get(k) != v},
                   grid_fee.GridFeeSchedule.from_config(_sent) == grid_fee.GridFeeSchedule.from_config(_applied))
R.check(
    "every tariff of the catalog is sent by kind and year, with the numbers it set: the replay "
    "prices the same grid fee and the same peaks",
    len(_fees) > 1 and set(map(repr, _fees.values())) == {repr(("effekt_2026", {}, True))}, str(_fees),
)

# Every registered kind of house (zones, tanks, valves, hot water, tariffs) on every special
# day: what its download's replay half says is the house that is running.
import install_replay  # noqa: E402

_changed, _named, _sealed_houses = [], set(), 0
for _house in install_replay.load_register()["described"]:
    for _day in install_replay.DAYS:
        _running, _ = install_replay.materialize(install_replay.settings(_house["config"], _day))
        _half = replay_doc.seal(replay_doc.document(
            time_zone="UTC", window=(T0.isoformat(), T0.isoformat()), recorder_schema=None,
            entry={"entry_id": "h", "data": _running, "options": {}}, inputs=(), published=(),
            price_series_entity=None, states={}, conf=CONF), CONF)
        _replayed, _sealed_houses = _half["entry"]["data"], _sealed_houses + 1
        _named |= set(replay_doc.withheld({"data": _running}, _half, CONF))
        if repr(ThermalParameters.from_config(_replayed)) != repr(ThermalParameters.from_config(_running)) or (
                grid_fee.GridFeeSchedule.from_config(_replayed) != grid_fee.GridFeeSchedule.from_config(_running)):
            _changed.append((_house["install"], _day))
print(f"RESULT houses_sealed={_sealed_houses} unit=count")
R.check(
    "the replay half of every registered house, on every special day, is the same house to "
    "the thermal model and the grid fee, with nothing withheld",
    _sealed_houses >= 84 and not _changed and not _named, f"{_changed[:4]} {_named}",
)

# -- the collection: a damaged store, a cycle's publishes, a cut-off finish ----
with tempfile.TemporaryDirectory() as tmp:
    Path(tmp, "k").write_text('{"version": 1, "data": {"a": NaN, "b": [1e999, 2.0]}}')
    _scrubbed = debugger._read_stores(Path(tmp), ["k"])
R.check(
    "a store holding NaN or an infinity reaches the bundle as null, so the file stays JSON",
    _scrubbed == {"k": (1, {"a": None, "b": [None, 2.0]})}, str(_scrubbed),
)
_read_at = [T0 + timedelta(minutes=30 * n) for n in range(3)]
_published = [debugger.cycle_row(_coord(), {"input_ages_at": at}, at + timedelta(minutes=extra), None)
              for at in _read_at for extra in (0, 1, 7)]
_thrice, _old = debugger.feed_health(_published), debugger.feed_health([
    {k: v for k, v in row.items() if k != "cycle"} for row in _published])
_cells = [{"t": at.isoformat(), "cycle": at.isoformat(), **cells} for at, cells in zip(_read_at, (
    {"dhw_temp": 48.0, "payload_solve_time_ms": 700.0}, {"dhw_temp": 48.0, "payload_solve_time_ms": 800.0},
    {"payload_solve_time_ms": 0}), strict=True) for _ in range(3)]
_sanity = debugger.sensor_sanity(_cells, {})
_sanity["dhw_temp"] = {**_sanity["dhw_temp"], "range": None}
_solved = asyncio.run(debugger._solver_smoke(types.SimpleNamespace(
    async_simulate=lambda *_args, **_kw: asyncio.sleep(0, {})), _cells))
R.check(
    "three cycles that each published three times are three cycles half an hour apart; rows "
    "of a release that names no cycle count as they did",
    _thrice["cycles"] == 3 and _sanity["dhw_temp"] == {"missing": 1, "range": None, "longest_flat": 2}
    and _solved["week_solve_ms"] == {"n": 2, "min": 700.0, "median": 750.0, "max": 800.0} and _thrice["row_gaps_h"]["min"] == _thrice["row_gaps_h"]["max"] == 0.5
    and _old["cycles"] == 9 and admitted("debug", {"rows": _published}),
    f"{_thrice} {_old} {_sanity['dhw_temp']} {_solved}",
)


#: A horizon the issued-forecast row refuses: the solve it stands for was made all the same.
_UNREADABLE = types.SimpleNamespace(prices=[])


async def _reloaded_at_the_end():
    """A collection finalized just before the unload, then the setup after it."""
    storage._DISK.clear()
    entry = FakeEntry(entry_id="cut", options={CONF_DEBUG_COLLECT: True})
    hass, coord, heard = _disk_hass(tempfile.gettempdir()), FakeCoordinator(), []
    coord.integration_version, coord.async_add_listener = "0", lambda listener: heard.append(listener) or (lambda: None)
    left = debugger.DebugCollector(hass, "cut", lambda coro: coro.close())
    left.started_at, left.rows = T0, [_row()]
    left.finalize(coord)
    await left.async_close()
    begun = []
    entry.async_create_background_task = lambda _hass, coro, name: begun.append(asyncio.ensure_future(coro))
    await debugger.async_setup_debugger(hass, entry, coord)
    # Setup publishes before its first solve, a reload the last solve's payload whole; the
    # solver's test would find no plan until this coordinator's own solve has ended.
    early = []
    for payload, running in ((None, False), ({"solve_time_ms": 900.0}, False), ({"solve_time_ms": 900.0}, True)):
        coord.data, coord.optimization_running = payload, running
        heard[-1]()
        early.append(len(begun))
    debugger.issued_forecasts.listener_for(coord)(T0, _UNREADABLE, price_source="entity", step_minutes=15)
    for running in (True, False, False):
        coord.optimization_running = running
        heard[-1]()
        early.append(len(begun))
    await asyncio.gather(*begun)
    finished = debugger.collector_for(coord)
    tested, begun[:] = finished.self_tests, []
    await debugger.async_unload_debugger(coord)
    await debugger.async_setup_debugger(hass, entry, coord)
    heard[-1]()
    return tested, len(begun), debugger.collector_for(coord).final, early


_tested, _again, _still_final, _early = asyncio.run(_reloaded_at_the_end())
R.check(
    "a collection whose self-tests an unload cut off runs them after the next setup, once, "
    "and not before a solve has given the coordinator a plan",
    bool(_tested) and "feeds" in _tested and _again == 0 and _still_final
    and _early == [0, 0, 0, 0, 1, 1],
    f"{_tested} {_again} {_early}",
)
_ran: list = []
_fixed = debugger.DebugCollector(FakeHass(), "fixed", lambda coro: (coro.close(), _ran.append("tests")))
_fixed.final = _fixed._owed = True
_still = types.SimpleNamespace(data={"input_ages_at": T0}, optimization_running=False)
for _again in (0, 30, 60):  # minutes: the payload of its setup once more, then two cycles
    _still.data = {"input_ages_at": T0 + timedelta(minutes=_again)}
    _fixed.observe(_still)
    _ran.append(_again)
R.check(
    "in a mode that never solves the cut-off self-tests run after the second cycle heard of, once",
    _ran == [0, "tests", 30, 60], str(_ran),
)
_diagnosed = {"state": None, "planned": {}, "dt_hours": 0.5, "realised": None, "actual": 20.0}
_attribute = diagnosis.attribute
diagnosis.attribute = lambda *_args: {"residual": 0.0}
try:
    _dated = [diagnosis.diagnose_record(record, ThermalParameters()) for record in (
        {**_diagnosed, "when": "now"}, _diagnosed)]
finally:
    diagnosis.attribute = _attribute
R.check(
    "an interval record without its time is skipped, and one with it is reported",
    _dated == [{"residual": 0.0, "interval_end": "now"}, None], str(_dated),
)

sys.exit(R.close("DEBUG COLLECT CHECKS"))
