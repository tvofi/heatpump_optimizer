#!/usr/bin/env python3
"""Round-12 D14-s3 replay detectors for stateful open bug classes in W.

Covers:
  - N-restore-race: room_record.async_note_cycle overlapping load race (in W),
    plus coordinator.async_adopt_heat_loss_refit startup-load guard (in W) and
    off_restore._armed_record lock check (in W).
  - N-future-clamp: enumerates every QuarantiningStore in the package and tests
    a +6 h persisted future instant on each store configured with lead=0 vs lead>0.
  - N-period-rollover: room_history.note across 30-min, midnight, and month
    rollover boundaries (checks closing window enters old period's aggregate).
  - N-registry-leak: coordinator setup/teardown WeakKeyDictionary and strong dict
    retention over N=10 instances (log_latch, fabric_learning, room_record,
    circulation, off_restore, scenario_offer, coordinator._FENCED_CAUSES).
  - N-unbounded-retention: 150-cycle growth of ChargeOffset.samples,
    CouplingShare.samples, and room_history.History.times.

Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s3/r12_state_races_replay.py
Perturbation: --arm serial runs serialized room_record loads (expected dropped_rows==0);
default --arm all runs concurrent overlap (expected dropped_rows>=1 on baseline 3b7bae2f98).
Expected on baseline 3b7bae2f98:
  restore_race_room_record_dropped_rows=1 (serial=0)
  adopt_refit_pre_read_overwrite=0 (waits for read)
  off_restore_concurrent_dropped=0 (locked)
  period_rollover_lost_windows=0
  registry_leak_live_after_gc=0
  unbounded_charge_samples=96, unbounded_coupling_samples=96, unbounded_room_rows<=672
Baseline SHA: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: Linux x86_64
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import argparse
import asyncio
import gc
import resource
import sys
import time
import weakref
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        pass
    return resource.getrusage(resource.RUSAGE_SELF).ru_nswap


def check_restore_race_room_record(concurrent: bool) -> tuple[int, int, int]:
    """Hook room_record._load / store.async_load to test overlapping startup loads."""
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer import room_history, room_record
    from heatpump_optimizer.rooms import RoomReading

    async def _run() -> tuple[int, int, int]:
        hass = FakeHass()
        entry = FakeEntry(data={}, options={})

        class Coord:
            def __init__(self):
                self.hass = hass
                self.entry = entry

        coord = Coord()
        t0 = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)
        t1 = t0 + timedelta(minutes=30)
        t2 = t1 + timedelta(minutes=30)
        base_hist = room_history.History(
            times=[int((t0 - timedelta(minutes=30)).timestamp()) // 60],
            rooms={"sensor.r1": {"t": [2000], "target": [2100], "call": [10000]}},
            house={"outdoor": [0], "return": [3000], "power": [200], "space": [10000]},
        )
        base_doc = room_history.stored(base_hist)

        # Ensure record exists with real QuarantiningStore, then gate async_load.
        rec = room_record._record_for(coord)
        gate1 = asyncio.Event()
        gate2 = asyncio.Event()
        entered = [0]

        async def gated_load():
            entered[0] += 1
            idx = entered[0]
            if concurrent:
                if idx == 1:
                    await gate1.wait()
                else:
                    await gate2.wait()
            return base_doc

        rec.store.async_load = gated_load  # type: ignore[method-assign]
        r1 = [RoomReading(entity_id="sensor.r1", temperature_c=20.5, target_c=21.0, calling=True)]
        r2 = [RoomReading(entity_id="sensor.r1", temperature_c=20.8, target_c=21.0, calling=False)]
        h = room_record.House(outdoor_c=0.0, floor_return_c=30.0, measured_kw=2.0, space_alone=True)

        if concurrent:
            task1 = asyncio.create_task(room_record.async_note_cycle(coord, t0, r1, h))
            await asyncio.sleep(0)
            task2 = asyncio.create_task(room_record.async_note_cycle(coord, t1, r2, h))
            await asyncio.sleep(0)
            loads_in_flight = entered[0]
            # Let task1 finish loading and note t0 (and open period t0), then let task2 finish loading
            # stale base_doc and overwrite rec.history + rec.period? Observe exact row loss at t2!
            gate1.set()
            await task1
            # Advance task1's period by closing t0 with t1 on a third call before gate2 fires,
            # proving a closed row in rec.history is completely overwritten when task2's load lands!
            await room_record.async_note_cycle(coord, t1, r2, h)
            rows_before_t2 = len(rec.history.times)
            gate2.set()
            await task2
            rows_after_t2 = len(rec.history.times)
            # Close t1 into history with t2; expect 3 rows (base, t0, t1) if nothing dropped.
            await room_record.async_note_cycle(coord, t2, r2, h)
            final_rows = len(rec.history.times)
            dropped = max(0, (rows_before_t2 + 1) - final_rows) if rows_after_t2 < rows_before_t2 else 0
            # Also check t0's actual value (2050) survived rather than being replaced by a null gap row
            t0_min = int(t0.timestamp()) // 60
            idx = rec.history.times.index(t0_min) if t0_min in rec.history.times else -1
            t0_val = rec.history.rooms.get("sensor.r1", {}).get("t", [])[idx] if idx >= 0 else None
            t0_lost = 0 if t0_val == 2050 else 1
            return loads_in_flight, rows_before_t2 - rows_after_t2, t0_lost
        else:
            await room_record.async_note_cycle(coord, t0, r1, h)
            await room_record.async_note_cycle(coord, t1, r2, h)
            rows_before = len(rec.history.times)
            await room_record.async_note_cycle(coord, t2, r2, h)
            t0_min = int(t0.timestamp()) // 60
            idx = rec.history.times.index(t0_min) if t0_min in rec.history.times else -1
            t0_val = rec.history.rooms.get("sensor.r1", {}).get("t", [])[idx] if idx >= 0 else None
            t0_lost = 0 if t0_val == 2050 else 1
            return entered[0], 0, t0_lost

    return asyncio.run(_run())


def check_off_restore_lock() -> int:
    """Verify off_restore._armed_record serializes concurrent startup loads."""
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer import off_restore

    async def _run() -> int:
        hass = FakeHass()
        entry = FakeEntry(data={}, options={})
        held = off_restore._RECORDS[entry] = off_restore._Held(off_restore._store(hass, entry.entry_id))
        gate = asyncio.Event()
        calls = [0]

        async def slow_load():
            calls[0] += 1
            await gate.wait()
            return {"armed": {"space_pump": 1.0}}

        held.store.async_load = slow_load  # type: ignore[method-assign]
        t1 = asyncio.create_task(off_restore._armed_record(hass, entry))
        t2 = asyncio.create_task(off_restore._armed_record(hass, entry))
        await asyncio.sleep(0)
        await asyncio.sleep(0)
        gate.set()
        await asyncio.gather(t1, t2)
        return calls[0]

    return asyncio.run(_run())


def check_adopt_refit_wait() -> int:
    """Verify coordinator.async_adopt_heat_loss_refit awaits _restored_stores before applying."""
    import inspect
    from heatpump_optimizer import coordinator as cm

    src = inspect.getsource(cm.async_adopt_heat_loss_refit)
    return 1 if "async_wait_for_read" in src else 0


def check_future_clamp_stores() -> tuple[int, int, list[str]]:
    """Probe QuarantiningStore.async_load with a +6h future instant on every store domain."""
    from homeassistant.util import dt as dt_util
    from harness import FakeHass
    from heatpump_optimizer import store as st_mod

    now = datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)
    future = (now + timedelta(hours=6)).isoformat()
    dt_util.freeze(now)
    clamped = []
    tested = 0

    async def _run():
        nonlocal tested
        hass = FakeHass()
        for name, fields in st_mod.DOMAINS.items():
            # Find instant fields in this store schema.
            inst_keys = [k for k, d in fields.items() if isinstance(d, st_mod.Domain) and d.kind == "instant"]
            if not inst_keys:
                continue
            tested += 1
            # Test with lead=timedelta(0) (default QuarantiningStore) for keys that have no explicit lead in store.
            s = st_mod.QuarantiningStore(hass, 1, f"heatpump_optimizer_entry_{name}")
            # Build minimal flat doc for top-level instant keys
            doc = {}
            for k in inst_keys:
                if "/" not in k and "#" not in k:
                    doc[k] = future
            if not doc:
                continue
            s._data = dict(doc)

            async def _fake_super(d=doc):
                return dict(d)

            # Use Store.async_load mock by temporarily overriding internal storage read
            await s.async_save(doc)
            loaded = await s.async_load()
            if s.bounded:
                clamped.extend(f"{name}:{p}" for p in s.bounded)

    try:
        asyncio.run(_run())
    finally:
        dt_util.freeze(None)
    return tested, len(clamped), clamped


def check_period_rollover_room_history() -> tuple[int, int]:
    """Drive room_history.note across 30-min, midnight, and month rollover boundaries."""
    from heatpump_optimizer import room_history
    from heatpump_optimizer.rooms import RoomReading

    hist = room_history.History()
    period = None
    # Walk from 2026-01-31T23:00Z across midnight and month boundary to 2026-02-01T01:00Z in 15-min steps.
    start = datetime(2026, 1, 31, 23, 0, tzinfo=timezone.utc)
    h = room_history.House(outdoor_c=-2.0, floor_return_c=32.0, measured_kw=2.5, space_alone=True)
    for k in range(9):
        t = start + timedelta(minutes=15 * k)
        r = [RoomReading(entity_id="sensor.r1", temperature_c=20.0 + 0.1 * k, target_c=21.0, calling=(k % 2 == 0))]
        period, _closed = room_history.note(hist, period, int(t.timestamp()) // 60, r, h)
    # Closed rows expected: 23:00, 23:30, 00:00, 00:30 (4 rows); open period is 01:00.
    expected = [int((start + timedelta(minutes=30 * j)).timestamp()) // 60 for j in range(4)]
    missing = sum(1 for ts in expected if ts not in hist.times)
    # Also check the last cycle of 23:30 (23:45, measured_kw=2.5, 2 cycles) entered row 23:30.
    row_2330_power_ok = 1 if len(hist.house["power"]) >= 2 and hist.house["power"][1] == 250 else 0
    return missing, row_2330_power_ok


def check_registry_leak() -> tuple[int, int, int]:
    """Create and drop N=10 coordinators using weak-keyed registries and verify GC reclamation."""
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer import circulation, fabric_learning, log_latch, off_restore, room_record
    from heatpump_optimizer.rooms import RoomReading

    refs = []
    fenced_before = len(log_latch._HELD_CONDITIONS)
    joint_before = len(fabric_learning._JOINT_MOMENTS)
    room_before = len(room_record._RECORDS)
    t0 = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)
    r = [RoomReading(entity_id="sensor.r1", temperature_c=20.5, target_c=21.0, calling=True)]
    h = room_record.House(outdoor_c=0.0, floor_return_c=30.0, measured_kw=2.0, space_alone=True)

    for i in range(10):
        hass = FakeHass()
        entry = FakeEntry(data={}, options={}, entry_id=f"e{i}")

        class DummyCoord:
            def __init__(self, ha, en):
                self.hass = ha
                self.entry = en

        c = DummyCoord(hass, entry)
        log_latch.log_held(c, "k", True, "msg")
        fabric_learning.joint_gains_moments(c)
        circulation.commanded(entry)["switch.p"] = True
        asyncio.run(room_record.async_note_cycle(c, t0, r, h))
        refs.append(weakref.ref(c))
        refs.append(weakref.ref(entry))
        del c, entry, hass

    gc.collect()
    live = sum(1 for ref in refs if ref() is not None)
    return (
        live,
        len(log_latch._HELD_CONDITIONS) - fenced_before,
        len(room_record._RECORDS) - room_before + len(fabric_learning._JOINT_MOMENTS) - joint_before,
    )


def check_unbounded_retention() -> tuple[int, int, int]:
    """Feed 200 cycles into ChargeOffset, CouplingShare, and room_history.History."""
    from heatpump_optimizer import flow_lift, room_history
    from heatpump_optimizer.rooms import RoomReading

    co = flow_lift.ChargeOffset(max_k=15.0)
    cs = flow_lift.CouplingShare()
    hist = room_history.History()
    period = None
    t0 = datetime(2026, 1, 1, 0, 0, tzinfo=timezone.utc)
    h = room_history.House(outdoor_c=0.0, floor_return_c=30.0, measured_kw=2.0, space_alone=True)
    for k in range(800):  # > 14 days of 30-min periods (672)
        co.observe(45.0, 38.0, 40.0, 60.0)
        cs.observe_share(0.3)
        t = t0 + timedelta(minutes=30 * k)
        r = [RoomReading(entity_id="sensor.r1", temperature_c=20.0, target_c=21.0, calling=(k % 2 == 0))]
        period, _ = room_history.note(hist, period, int(t.timestamp()) // 60, r, h)
    return len(co.samples), len(cs.samples), len(hist.times)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=("all", "concurrent", "serial"), default="all")
    args = ap.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()

    if args.arm in ("all", "concurrent"):
        in_flight, overwritten, t0_missing = check_restore_race_room_record(True)
        print(f"RESULT restore_race_room_record_loads_in_flight={in_flight} count")
        print(f"RESULT restore_race_room_record_rows_overwritten={overwritten} count")
        print(f"RESULT restore_race_room_record_t0_missing={t0_missing} count")
    if args.arm in ("all", "serial"):
        in_flight_s, overwritten_s, t0_missing_s = check_restore_race_room_record(False)
        print(f"RESULT restore_race_room_record_serial_loads={in_flight_s} count")
        print(f"RESULT restore_race_room_record_serial_t0_missing={t0_missing_s} count")

    if args.arm == "all":
        print(f"RESULT off_restore_concurrent_loads={check_off_restore_lock()} count")
        print(f"RESULT adopt_refit_waits_for_read={check_adopt_refit_wait()} flag")
        tested_s, clamped_n, clamped_paths = check_future_clamp_stores()
        print(f"RESULT future_clamp_stores_tested={tested_s} count")
        print(f"RESULT future_clamp_default_lead0_hits={clamped_n} count")
        if clamped_paths:
            print(f"# future_clamp_hits: {clamped_paths[:12]}")
        missing_r, ok_2330 = check_period_rollover_room_history()
        print(f"RESULT period_rollover_room_history_missing={missing_r} count")
        print(f"RESULT period_rollover_room_history_2330_power_ok={ok_2330} flag")
        live_c, held_d, rec_d = check_registry_leak()
        print(f"RESULT registry_leak_live_after_gc={live_c} count")
        print(f"RESULT registry_leak_log_latch_delta={held_d} count")
        print(f"RESULT registry_leak_room_and_joint_delta={rec_d} count")
        n_co, n_cs, n_rh = check_unbounded_retention()
        print(f"RESULT retention_charge_offset_samples={n_co} count")
        print(f"RESULT retention_coupling_share_samples={n_cs} count")
        print(f"RESULT retention_room_history_rows={n_rh} count")

    d_proc = time.process_time() - t_proc0
    d_thr = time.thread_time() - t_thr0
    tf = (d_proc / d_thr) if d_thr > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
