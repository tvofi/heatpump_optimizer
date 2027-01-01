"""D1.M2 concurrent load/save race probes on a real asyncio loop.

Metric: (1) count of store savers that overwrite persisted healthy data with
pre-load defaults when invoked while their startup load is in flight; (2) count
of overlapping double-load cases where async_wait_for_read unblocks before the
first read finishes because _Reads.latest was overwritten.
Command: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D1/s2-twin/h_m2_races.py
Expected (baseline): prints RESULT clobbered_savers=<n> count and
RESULT double_load_early_unblock=1 flag; --perturb wait_before_payload moves
dhw_profile/dhw_draws/room_source to safe; --perturb track_all_reads moves
double_load_early_unblock to 0.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-core container, Python 3.14, single-threaded BLAS.
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import argparse
import asyncio
import json
import sys
import tempfile
import time
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from unittest.mock import patch

_TMP = tempfile.mkdtemp(prefix="hpo_d1_m2r_")
os.environ.setdefault("HPO_PLANDATA", os.path.join(_TMP, "plandata"))
os.makedirs(os.environ["HPO_PLANDATA"], exist_ok=True)

_ROOT = Path(__file__).resolve().parents[6]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_ROOT / "tests"))
sys.path.insert(0, str(_ROOT / "custom_components"))

import harness  # noqa: E402
from homeassistant.helpers import storage as ha_storage  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from heatpump_optimizer import (  # noqa: E402
    arbiter_record,
    boost,
    const as c,
    notifier,
    room_record,
    store as hpo_store,
    tank_memory,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.inputs import InputReading  # noqa: E402

START = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)


@contextmanager
def _freeze(when: datetime):
    dt_util.freeze(when)
    try:
        yield
    finally:
        dt_util.freeze(None)


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        pass
    return 0


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


def _reset() -> None:
    ha_storage._reset_store_disk()
    ha_storage.SAVE_COUNTS.clear()
    hpo_store._NEWER_ON_DISK.clear()
    hpo_store._UNREAD.clear()
    hpo_store._READS.clear()


def _make_coord(entry_id: str) -> tuple[harness.FakeHass, harness.FakeEntry, HeatPumpOptimizerCoordinator]:
    now = dt_util.now()
    states = {
        "sensor.indoor": harness.FakeState("21.0", last_updated=now, unit="°C"),
        "sensor.outdoor": harness.FakeState("2.0", last_updated=now, unit="°C"),
        "sensor.dhw": harness.FakeState("50.0", last_updated=now, unit="°C"),
        "sensor.power": harness.FakeState("1.5", last_updated=now, unit="kW"),
        "sensor.prices": harness.FakeState("1.0", last_updated=now),
        "weather.home": harness.FakeState("cloudy", last_updated=now, attributes={"temperature": 2.0}),
    }
    data = {
        "price_source": "entity",
        "price_entity": "sensor.prices",
        "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor",
        "dhw_temp_entity": "sensor.dhw",
        "heat_pump_power_entity": "sensor.power",
        "dhw_enabled": True,
        "room_source_a_kind": "masonry",
        "room_source_a_surface_entity": "sensor.outdoor",
        "frost_hold": False,
    }
    hass = harness.FakeHass(states)
    entry = harness.FakeEntry(entry_id=entry_id, data=data, options={})
    hass.config_entries.entries.append(entry)
    return hass, entry, HeatPumpOptimizerCoordinator(hass, entry)


async def _probe_midload_savers(perturb: str) -> tuple[list[str], list[str]]:
    clobbered: list[str] = []
    safe: list[str] = []
    sentinel_stamp = (START - timedelta(hours=2)).isoformat()
    with _freeze(START):
        cases: list[tuple[str, int, dict[str, Any], Any]] = [
            ("thermal_learning", 1, {"buffer_cooling_rate": 0.777, "buffer_cooling_samples": 42}, lambda d: d.get("buffer_cooling_samples") == 42),
            ("price_model", 1, {"model": {"shapes": [[1.0] * 24] * 2, "quarter_factors": [[1.0] * 4] * 2, "days": [7, 7], "quarter_days": [7, 7], "residual_var": [[0.0] * 24] * 2}, "days_seen": ["2026-01-14"], "quarter_days_seen": ["2026-01-14"]}, lambda d: d.get("days_seen") == ["2026-01-14"]),
            ("ledger", c.LEDGER_STORE_VERSION, {"ledger": {"months": {}}, "starts": {"lifetime": 999, "months": {}, "running": False}}, lambda d: d.get("starts", {}).get("lifetime") == 999),
            ("accuracy", c.ACCURACY_STORE_VERSION, {"mode": "off"}, lambda d: d.get("mode") == "off"),
            ("energy", c.ENERGY_STORE_VERSION, {"space_energy_kwh": 555.0, "total_energy_kwh": 555.0, "last_tick": sentinel_stamp}, lambda d: d.get("space_energy_kwh") == 555.0),
            ("dhw_profile", 1, {"hourly_profile": [1.5 if i < 12 else 0.5 for i in range(24)], "cooling_rate": 0.444, "cooling_samples": 33, "tank_entity": "sensor.dhw"}, lambda d: d.get("cooling_samples") == 33),
            ("dhw_draws", 1, {"reservoirs": {"morning": [3.3, 4.4]}, "open_label": "morning", "open_date": "2026-01-14", "open_kwh": 9.9, "tank_entity": "sensor.dhw"}, lambda d: d.get("open_kwh") == 9.9),
            ("manual_plan", c.MANUAL_PLAN_STORE_VERSION, {"space_slots": [{"start": START.isoformat(), "end": (START + timedelta(hours=2)).isoformat()}], "expires_at": (START + timedelta(hours=6)).isoformat()}, lambda d: bool(d.get("space_slots"))),
            ("snapshots", c.SNAPSHOT_STORE_VERSION, {"snapshots": [], "bias_days": 9, "last_day": "2026-01-14", "streak_started": "2026-01-14", "drift_inputs_healthy": True, "alarmed": False}, lambda d: d.get("bias_days") == 9),
            ("boost", boost.BOOST_STORE_VERSION, {"dhw": {"until": (START + timedelta(hours=1)).isoformat(), "hours": 2.0}, "ignore_extheat_block": True}, lambda d: d.get("ignore_extheat_block") is True),
            ("pump_duty", arbiter_record._STORE_VERSION, {"written": {"mode": ["DHW", sentinel_stamp]}, "dropped": {"space_setpoint": 37.0}, "night_before": {}, "log": []}, lambda d: d.get("written", {}).get("mode", [None])[0] == "DHW"),
            ("dhw_legionella", 1, {"last_cycle": sentinel_stamp, "confirmed": True, "overdue_periods": 5}, lambda d: d.get("overdue_periods") == 5),
            ("notifier", notifier.NOTIFIER_STORE_VERSION, {"sent": {"manual:sentinel": (START + timedelta(hours=5)).isoformat()}}, lambda d: "manual:sentinel" in (d.get("sent") or {})),
            ("room_history", 1, {"times": f"{int(START.timestamp()) // 60 - 10},{int(START.timestamp()) // 60 - 9}", "rooms": {}, "house": {"outdoor": "200,200", "return": "", "power": "", "space": ""}}, lambda d: bool(d.get("times"))),
            ("room_source", 1, {"a": {"stored_kwh": 44.0, "core_lead_kwh": 1.0, "at": sentinel_stamp, "surface_coeff": 0.08, "decay_hours": 4.0, "coeff_samples": 1, "tau_samples": 1}}, lambda d: (d.get("a") or {}).get("stored_kwh", 0.0) > 0.0),
            ("tank_memory", 1, {"dhw": {"level_c": 57.5, "at": sentinel_stamp, "entity_id": "sensor.dhw"}}, lambda d: d.get("dhw", {}).get("level_c") == 57.5),
        ]
        for name, ver, payload, check in cases:
            _reset()
            key = f"{c.DOMAIN}_r1_{name}"
            ha_storage._DISK[key] = json.dumps(payload)
            ha_storage._VERSIONS[key] = ver
            hass, entry, coord = _make_coord("r1")
            gate_in = asyncio.Event()
            gate_go = asyncio.Event()
            orig_load = ha_storage.Store.async_load

            async def delayed_load(self_s: Any) -> Any:
                if self_s._key == key:
                    gate_in.set()
                    await gate_go.wait()
                return await orig_load(self_s)

            with patch.object(ha_storage.Store, "async_load", delayed_load):
                if name == "thermal_learning":
                    lcoro, scoro = coord._learned.async_load(), coord._learned.async_save()
                elif name == "price_model":
                    lcoro, scoro = coord._async_load_price_model(), coord._async_save_price_model()
                elif name == "ledger":
                    lcoro, scoro = coord._async_load_ledger(), coord._async_save_ledger()
                elif name == "accuracy":
                    lcoro, scoro = coord._async_load_accuracy(), coord._async_save_accuracy()
                elif name == "energy":
                    lcoro, scoro = coord._async_load_energy_totals(), coord._async_save_energy_totals()
                elif name == "dhw_profile":
                    lcoro = coord._dhw_learner.async_load_profile()
                    if perturb == "wait_before_payload":
                        async def _sc():
                            await coord._dhw_learner.profile_store.async_wait_for_read()
                            await coord._dhw_learner.async_save_profile()
                        scoro = _sc()
                    else:
                        scoro = coord._dhw_learner.async_save_profile()
                elif name == "dhw_draws":
                    lcoro = coord._dhw_learner.async_load_draws()
                    if perturb == "wait_before_payload":
                        async def _sc():
                            await coord._dhw_learner.draws_store.async_wait_for_read()
                            await coord._dhw_learner.async_save_draws()
                        scoro = _sc()
                    else:
                        scoro = coord._dhw_learner.async_save_draws()
                elif name == "manual_plan":
                    lcoro, scoro = coord._async_load_manual_plan(), coord._async_save_manual_plan()
                elif name == "snapshots":
                    lcoro, scoro = coord._async_load_snapshots(), coord._async_save_snapshots()
                elif name == "boost":
                    lcoro, scoro = boost.restore(coord), boost.persist(coord)
                elif name == "pump_duty":
                    st = arbiter_record.state_for(coord)
                    lcoro = arbiter_record.load_record(st, lambda: arbiter_record.store_of(hass, "r1"), hass)
                    scoro = arbiter_record.persist_record(st, arbiter_record.store_of(hass, "r1"), entry)
                elif name == "dhw_legionella":
                    coord._legionella.counted_from = START
                    lcoro, scoro = coord._legionella.async_load(), coord._legionella.async_save()
                elif name == "notifier":
                    nf = notifier.Notifier(hass, "r1", lambda coro: coro.close())
                    lcoro, scoro = nf.async_load(), nf._async_save()
                elif name == "room_history":
                    rec = room_record._new_record(hass, entry)
                    lcoro, scoro = room_record._load(rec, START), room_record._persist(rec)
                elif name == "room_source":
                    lcoro = boost.restore_room_source(coord, entry.data)
                    if perturb == "wait_before_payload":
                        async def _sc():
                            await boost.room_source_store(coord).async_wait_for_read()
                            await boost.persist_room_source(coord, entry.data, throttle=False)
                        scoro = _sc()
                    else:
                        scoro = boost.persist_room_source(coord, entry.data, throttle=False)
                elif name == "tank_memory":
                    tm = tank_memory.TankMemory(hass, "r1")
                    lcoro = tm.async_restore()
                    scoro = tm.async_note(START, ((InputReading("dhw", "sensor.dhw", value=40.0), "sensor.dhw"),))
                else:
                    continue

                tl = asyncio.create_task(lcoro)
                await asyncio.wait_for(gate_in.wait(), timeout=1.0)
                ts = asyncio.create_task(scoro)
                await asyncio.sleep(0.01)
                gate_go.set()
                await asyncio.wait_for(asyncio.gather(tl, ts), timeout=5.0)

            disk = json.loads(ha_storage._DISK[key])
            (safe if check(disk) else clobbered).append(name)
    return clobbered, safe


async def _probe_double_load_race(perturb: str) -> bool:
    """Two overlapping async_load() calls on the same key: load2 finishes before load1."""
    _reset()
    key = f"{c.DOMAIN}_dl1_test_key"
    ha_storage._DISK[key] = json.dumps({"v": 42})
    ha_storage._VERSIONS[key] = 1
    hass = harness.FakeHass({})
    s1 = hpo_store.QuarantiningStore(hass, 1, key)
    s2 = hpo_store.QuarantiningStore(hass, 1, key)
    s3 = hpo_store.QuarantiningStore(hass, 1, key)

    in1, go1 = asyncio.Event(), asyncio.Event()
    in2, go2 = asyncio.Event(), asyncio.Event()
    calls = [0]
    orig_load = ha_storage.Store.async_load

    async def staggered(self_s: Any) -> Any:
        calls[0] += 1
        n = calls[0]
        if n == 1:
            in1.set()
            await go1.wait()
        elif n == 2:
            in2.set()
            await go2.wait()
        return await orig_load(self_s)

    if perturb == "track_all_reads":
        # Perturbation: wait on every active read future, not just `latest`.
        active: dict[str, set[asyncio.Future[None]]] = {}
        from contextlib import asynccontextmanager

        @contextmanager
        def _in_flight_all(self_s: Any):
            fut = asyncio.get_running_loop().create_future()
            active.setdefault(self_s._store_key, set()).add(fut)
            task = asyncio.current_task()
            self_s._reads.tasks = self_s._reads.tasks | {task}
            try:
                yield
            finally:
                self_s._reads.tasks = self_s._reads.tasks - {task}
                active[self_s._store_key].discard(fut)
                fut.set_result(None)

        async def _wait_all(self_s: Any) -> None:
            while futs := list(active.get(self_s._store_key, ())):
                await asyncio.gather(*(asyncio.shield(f) for f in futs))

        cm = patch.object(hpo_store.QuarantiningStore, "_in_flight", _in_flight_all)
        wm = patch.object(hpo_store.QuarantiningStore, "async_wait_for_read", _wait_all)
    else:
        from contextlib import nullcontext
        cm, wm = nullcontext(), nullcontext()

    with cm, wm, patch.object(ha_storage.Store, "async_load", staggered):
        t1 = asyncio.create_task(s1.async_load())
        await in1.wait()
        t2 = asyncio.create_task(s2.async_load())
        await in2.wait()
        # Let load 2 finish while load 1 is still blocked
        go2.set()
        await t2
        waiter = asyncio.create_task(s3.async_wait_for_read())
        await asyncio.sleep(0.01)
        early_unblock = waiter.done() and not t1.done()
        go1.set()
        await asyncio.gather(t1, waiter)
    return early_unblock


async def _main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", choices=["none", "wait_before_payload", "track_all_reads"], default="none")
    args = parser.parse_args()

    t0_wall = time.perf_counter()
    t0_proc = time.process_time()
    t0_thread = time.thread_time()
    sw0 = _swapins()

    clobbered, safe = await _probe_midload_savers(args.perturb)
    early_unblock = await _probe_double_load_race(args.perturb)

    wall = time.perf_counter() - t0_wall
    tf = (time.process_time() - t0_proc) / max(time.thread_time() - t0_thread, 1e-9)

    print(f"# clobbered={clobbered}")
    print(f"# safe={safe}")
    print(f"RESULT clobbered_savers={len(clobbered)} count")
    print(f"RESULT safe_savers={len(safe)} count")
    print(f"RESULT double_load_early_unblock={int(early_unblock)} flag")
    print(f"RESULT wall_s={wall:.3f} s")
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(_main()))
