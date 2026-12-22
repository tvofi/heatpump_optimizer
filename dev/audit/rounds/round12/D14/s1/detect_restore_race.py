#!/usr/bin/env python3
"""D14-s1 detector for N-restore-race (C9, C21, C31, C43, C51, C61).

Metric: count of store async_load() restore paths where a live write injected
inside the load await is overwritten by the stale snapshot returned from disk.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_restore_race.py
Expected: races_detected>=1 on baseline (scenario_offer.load_offer_state); increases under --perturb.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: linux-x86_64
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common

_common.pin_threads()

import argparse
import asyncio
import ast
from unittest import mock

from custom_components.heatpump_optimizer import (
    const,
    duty_switch,
    room_record,
    scenario_offer,
    store,
)
from custom_components.heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from tests.harness import FakeEntry, FakeHass


def _scan_async_loads(pkg: Path) -> list[str]:
    """Enumerate every async_load() / load_mapping() call site in the package."""
    hits: list[str] = []
    for py in sorted(pkg.glob("*.py")):
        tree = ast.parse(py.read_text(encoding="utf-8"), str(py))
        for n in ast.walk(tree):
            if isinstance(n, ast.Await) and isinstance(n.value, ast.Call):
                fn = ast.unparse(n.value.func)
                if fn.endswith("async_load") or fn.endswith("load_mapping"):
                    hits.append(f"{py.as_posix()}:{n.lineno} await {fn}()")
    return hits


async def _probe_scenario_offer_race(*, perturb: bool) -> bool:
    """Inject async_save_offer_state(install_declined=True) inside load_offer_state's await."""
    hass = FakeHass()

    async def _interleaving_load_mapping(_st, _name):
        # Yield to a concurrent live writer before returning the stale snapshot read earlier.
        await asyncio.sleep(0)
        await scenario_offer.async_save_offer_state(
            hass,
            {"install_declined": True, "connect_offered": True, "connect_declined": True},
        )
        return {"install_declined": False, "connect_offered": False, "connect_declined": False}

    class _FakeStore:
        async def async_save(self, data):
            return None

    with mock.patch.object(scenario_offer, "offer_store", return_value=_FakeStore()):
        with mock.patch.object(scenario_offer, "load_mapping", side_effect=_interleaving_load_mapping):
            await scenario_offer.load_offer_state(hass)
    cached = hass.data.get(scenario_offer._CACHE_KEY, {})
    return not cached.get("install_declined", False)


async def _probe_quarantining_store_load_vs_save(*, perturb: bool) -> bool:
    """Check whether QuarantiningStore.async_save waits for an in-flight async_load."""
    hass = FakeHass()
    st = store.QuarantiningStore(hass, 1, "d14_race_probe")
    entered_load = asyncio.Event()
    release_load = asyncio.Event()
    events: list[str] = []

    async def _slow_super_load(self):
        entered_load.set()
        await release_load.wait()
        return {"value": "stale"}

    async def _rec_super_save(self, data):
        events.append(f"save:{data.get('value')}")

    async def _noop_wait(self):
        return None

    orig_wait = store.QuarantiningStore.async_wait_for_read
    wait_ctx = (
        mock.patch.object(store.QuarantiningStore, "async_wait_for_read", _noop_wait)
        if perturb
        else mock.patch.object(store.QuarantiningStore, "async_wait_for_read", orig_wait)
    )
    with wait_ctx:
        with mock.patch.object(store.Store, "async_load", _slow_super_load), \
             mock.patch.object(store.Store, "async_save", _rec_super_save):
            t_load = asyncio.create_task(st.async_load())
            await asyncio.wait_for(entered_load.wait(), timeout=2.0)
            t_save = asyncio.create_task(st.async_save({"value": "live"}))
            await asyncio.sleep(0.02)
            saved_before_load_done = len(events) > 0
            release_load.set()
            await asyncio.gather(t_load, t_save)
    return saved_before_load_done


async def _probe_room_record_race() -> bool:
    """Check room_record.async_load vs concurrent record_for / observe write during await."""
    hass = FakeHass()
    hass.states.set("sensor.indoor", "21.0")
    hass.states.set("sensor.outdoor", "0.0")
    entry = FakeEntry(data={
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
    }, entry_id="d14_room_race")
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    rec = room_record._RECORDS.get(coord)
    if rec is None and hasattr(room_record, "async_load"):
        entered = asyncio.Event()
        release = asyncio.Event()

        async def _slow_load(self):
            entered.set()
            await release.wait()
            return {"times": "", "rooms": {}, "house": {}}

        with mock.patch.object(store.QuarantiningStore, "async_load", _slow_load):
            t = asyncio.create_task(room_record.async_load(coord))
            await asyncio.wait_for(entered.wait(), timeout=2.0)
            rec = room_record._RECORDS.get(coord)
            # Mark live observation during await.
            live_marker = {"room_a": "live"}
            if rec is not None and hasattr(rec, "history"):
                rec.history.marker = live_marker
            release.set()
            await t
            after = getattr(getattr(room_record._RECORDS.get(coord), "history", None), "marker", None)
            return after is not live_marker if (rec is not None and hasattr(rec, "history")) else False
    return False


async def _probe_clean() -> bool:
    """Clean control: a load that checks a generation counter never overwrites a live write."""
    gen = 0
    state = {"v": "init"}
    started = asyncio.Event()

    async def _load():
        snap_gen = gen
        started.set()
        await asyncio.sleep(0.01)
        if gen == snap_gen:
            state["v"] = "stale"

    async def _write():
        nonlocal gen
        await started.wait()
        gen += 1
        state["v"] = "live"

    t = asyncio.create_task(_load())
    await _write()
    await t
    return state["v"] != "live"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Disable QuarantiningStore.async_wait_for_read in memory")
    ap.add_argument("--clean", action="store_true", help="Run generation-guarded synthetic control")
    args = ap.parse_args()

    meter = _common.Meter()
    if args.clean:
        raced = asyncio.run(_probe_clean())
        m = meter.finish()
        _common.emit_results([
            ("async_load_sites", 1, "count"),
            ("probes_run", 1, "count"),
            ("races_detected", int(raced), "count"),
        ], m)
        return 0

    sites = _scan_async_loads(Path("custom_components/heatpump_optimizer"))
    for s in sites:
        print(f"LOAD_SITE {s}")

    r_offer = asyncio.run(_probe_scenario_offer_race(perturb=args.perturb))
    r_store = asyncio.run(_probe_quarantining_store_load_vs_save(perturb=args.perturb))
    r_room = asyncio.run(_probe_room_record_race())
    print(f"PROBE scenario_offer.load_offer_state race={r_offer}")
    print(f"PROBE store.QuarantiningStore.async_save_vs_load race={r_store}")
    print(f"PROBE room_record.async_load race={r_room}")

    # Also note duty_switch presence for completeness.
    print(f"DETAIL duty_switch_has_async_load={hasattr(duty_switch, 'async_load')}")

    races = int(r_offer) + int(r_store) + int(r_room)
    m = meter.finish()
    _common.emit_results([
        ("async_load_sites", len(sites), "count"),
        ("probes_run", 3, "count"),
        ("races_detected", races, "count"),
        ("race_scenario_offer", int(r_offer), "count"),
        ("race_quarantining_store", int(r_store), "count"),
        ("race_room_record", int(r_room), "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
