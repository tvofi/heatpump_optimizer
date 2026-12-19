#!/usr/bin/env python3
"""Probe for the N-dropped-refresh window in HeatPumpOptimizerCoordinator._async_update_data's finally.

Command (from a tree root): PYTHONPATH=tests/hastub python3 harnesses/N-dropped-refresh/probe.py --repo .
Drives the real coordinator through its real debouncer (async_request_refresh -> Debouncer.async_call
-> async_refresh -> _async_update_data). The input read is made to fail (so no prices are needed;
the finally runs as on every cycle). The disinfection follower the finally awaits AFTER clearing
_refresh_task is replaced by a hook that issues one coordinator.async_request_refresh(), i.e. a
request landing during that await. Metric: RESULT updates=<number of _async_update_data entries>;
2 = the request was honoured (re-run), 1 = it was dropped. Also prints whether any record of it
exists (gate.rerun / gate.trailing / debouncer execute-at-end).
Perturbation: --control issues the same request from inside _async_read_inputs (before the finally,
while _refresh_task is set): expected updates=2 (the guard honours it).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, asyncio, logging, sys

ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="."); ap.add_argument("--control", action="store_true")
a = ap.parse_args()
repo = os.path.abspath(a.repo)
sys.path[:0] = [os.path.join(repo, "tests"), os.path.join(repo, "custom_components"), os.path.join(repo, "tests/hastub")]
os.chdir(repo)
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import const, solve_gate
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

hass = FakeHass()
hass.states.set("sensor.indoor", FakeState("21.4")); hass.states.set("sensor.outdoor", FakeState("-3.0"))
coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}))
coord._skip_solve_once = False
entries = {"n": 0}
record = {}
orig_update = coord._async_update_data


async def counted():
    entries["n"] += 1
    return await orig_update()
coord._async_update_data = counted
# the trailing refresh is spawned with entry.async_create_background_task; run it inline-later
spawned = []
coord.entry.async_create_background_task = lambda hass_, coro, name=None, eager_start=True: spawned.append(coro)


async def request_once(where):
    if entries["n"] == 1 and not record:
        record["refresh_task_set"] = coord._refresh_task is not None
        await coord.async_request_refresh()
        g = solve_gate.gate_for(coord)
        record.update(where=where, rerun=g.rerun, trailing=g.trailing,
                      end_of_timer=coord._debounced_refresh._execute_at_end_of_timer)


async def fail_read():
    if a.control:
        await request_once("during _async_read_inputs")
    raise RuntimeError("probe: no inputs")
coord._async_read_inputs = fail_read
orig_follow = coord._legionella.follower.async_follow_missed


async def hook(*args, **kw):
    if not a.control:
        await request_once("during the finally's follower await")
coord._legionella.follower.async_follow_missed = hook


async def main():
    await coord.async_request_refresh()
    while spawned:
        await spawned.pop(0)
    # a debouncer cooldown run, had one been recorded
    if coord._debounced_refresh._execute_at_end_of_timer:
        coord._debounced_refresh._execute_at_end_of_timer = False
        await coord.async_refresh()
asyncio.run(main())
print("request", record)
print(f"RESULT updates={entries['n']}")
