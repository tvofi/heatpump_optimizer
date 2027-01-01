#!/usr/bin/env python3
"""Measure retained bytes and payload bytes for power_guard, pump_schedule, open_meteo, notifier (C1-C4).

Metric: deep sys.getsizeof / tracemalloc growth over N events/cycles and JSON payload bytes
contributed by each feature when configured.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2-twin/h_features_c1_c4.py --events 1500
Expected: bounded retained bytes (slope ~0 B/event after warm-up) and bounded payload bytes; exact counts, provisional timing.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, 4 vCPU, 15 GiB RAM (shared cloud container).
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
import gc
import json
import sys
import time
import tracemalloc
from collections.abc import Mapping
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

for _p in ("tests/hastub", "tests", "custom_components"):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return 0.0


def _deep_size(obj: Any, seen: set[int] | None = None) -> int:
    if seen is None:
        seen = set()
    oid = id(obj)
    if oid in seen:
        return 0
    seen.add(oid)
    try:
        size = sys.getsizeof(obj)
    except TypeError:
        size = 0
    if isinstance(obj, (str, bytes, bytearray, memoryview, int, float, complex, bool, type(None))):
        return size
    if isinstance(obj, Mapping):
        for k, v in list(obj.items()):
            size += _deep_size(k, seen) + _deep_size(v, seen)
    elif isinstance(obj, (list, tuple, set, frozenset)):
        for item in list(obj):
            size += _deep_size(item, seen)
    elif hasattr(obj, "__dict__"):
        size += _deep_size(vars(obj), seen)
    return size


def _json_compact_bytes(obj: Any) -> int:
    return len(json.dumps(obj, separators=(",", ":"), default=str).encode())


def _measure_power_guard(n: int) -> tuple[int, int, int]:
    from heatpump_optimizer.power_guard import GuardState, project_window_mean

    t0 = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
    guard = GuardState(lever=True)
    sizes = []
    for i in range(n):
        now = t0 + timedelta(seconds=15 * i)
        win = now.strftime("%Y-%m-%d-%H")
        proj = project_window_mean(5.0, (i % 60), 10.0 if (i // 3) % 2 == 0 else 2.0, 60.0)
        guard.update(now, win, proj, 7.0, 0.5, floor_hold=False)
        if i in (n // 5, n - 1):
            sizes.append(_deep_size(guard))
    payload = {"peak_guard_suppressing": guard.suppressing, "peak_guard_evidence": guard.evidence}
    return sizes[0], sizes[1], _json_compact_bytes(payload)


def _measure_pump_schedule(n: int) -> tuple[int, int, int]:
    from heatpump_optimizer.dhw_schedule import Window
    from heatpump_optimizer.pump_schedule import (
        TankHouse,
        TankStop,
        space_pump_should_run,
        tank_stop,
        vvc_should_run,
    )

    t0 = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
    wins = [(6.0, 8.5), (17.0, 22.0)]
    was = TankStop()
    sizes = []
    last_out: dict[str, Any] = {}
    for i in range(n):
        now = t0 + timedelta(minutes=10 * i)
        v_on, v_why = vvc_should_run(now, wins, 30.0)
        s_on, s_why = space_pump_should_run(
            plan_heat_now=(i % 4 == 0),
            plan_heat_next=((i + 1) % 4 == 0),
            curve_driven=False,
            rails=[(21.5 if i % 6 < 3 else 19.0, 18.0)],
            outdoor_temp=5.0,
        )
        house = TankHouse(
            allowed=True,
            rails=[(21.5 if i % 6 < 3 else 19.5, 18.0)],
            top_c=21.0,
            target_c=20.0,
            outdoor_c=5.0,
            fired_c=-float("inf"),
            ceiling_c=55.0,
        )
        was = tank_stop(house, was, now)
        last_out = {"vvc": v_on, "vvc_why": v_why, "space": s_on, "space_why": s_why, "holds": was.holds}
        if i in (n // 5, n - 1):
            sizes.append(_deep_size(was))
    return sizes[0], sizes[1], _json_compact_bytes(last_out)


def _measure_open_meteo(n: int) -> tuple[int, int, int]:
    from harness import FakeHass
    from heatpump_optimizer.open_meteo import OpenMeteoSolar, _parse_block

    hass = FakeHass()
    client = OpenMeteoSolar(hass, 59.33, 18.07)
    t0 = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
    sizes = []
    refreshes = max(2, n // 5)
    for i in range(refreshes):
        now = t0 + timedelta(minutes=30 * i)
        fc_block = {
            "time": [(now + timedelta(minutes=15 * j)).isoformat() for j in range(288)],
            "shortwave_radiation": [float((j + i) % 300) for j in range(288)],
        }
        obs_block = {
            "time": [(now - timedelta(minutes=10 * j)).isoformat() for j in range(24, 0, -1)],
            "shortwave_radiation": [float((j + i) % 100) for j in range(24)],
        }
        hum_block = {
            "time": [(now + timedelta(hours=j)).isoformat() for j in range(72)],
            "relative_humidity_2m": [80.0] * 72,
        }
        snow_block = {
            "time": [(now + timedelta(hours=j)).isoformat() for j in range(72)],
            "snowfall": [0.1] * 72,
        }
        client._forecast = _parse_block(fc_block, "shortwave_radiation")
        client._observed = _parse_block(obs_block, "shortwave_radiation")
        client._humidity = _parse_block(hum_block, "relative_humidity_2m", 100.0)
        client._snowfall = _parse_block(snow_block, "snowfall", 50.0)
        client._last_success = now
        if i in (refreshes // 5, refreshes - 1):
            sizes.append(_deep_size(client))
    return sizes[0], sizes[1], _json_compact_bytes(client.diagnostics())


def _measure_notifier(n: int, perturb_distinct_keys: bool = False) -> tuple[int, int, int, int]:
    from harness import FakeHass
    from heatpump_optimizer.notifier import FloorReturnWatch, Notifier

    hass = FakeHass()
    fired: list[tuple[str, dict[str, Any]]] = []
    hass.bus.async_fire = lambda event, data=None: fired.append((event, data or {}))
    spawned = []

    def _spawn(coro: Any) -> object:
        coro.close()
        spawned.append(1)
        return None

    notifier = Notifier(hass, "entry_test", _spawn)
    frw = FloorReturnWatch(hass, "entry_test")
    t0 = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
    sizes = []
    for i in range(n):
        now = t0 + timedelta(minutes=10 * i)
        if perturb_distinct_keys:
            # All distinct entities simultaneously present in input_problems (perturbation control)
            probs = [
                {"input": f"sensor.s_{j}", "entity_id": f"sensor.s_{j}", "problem": "stale", "age_minutes": 90, "max_age_minutes": 60}
                for j in range(i % 40 + 1)
            ]
        else:
            # Rotating stale sensor that clears on next cycle
            probs = (
                [
                    {"input": f"sensor.s_{i % 30}", "entity_id": f"sensor.s_{i % 30}", "problem": "stale", "age_minutes": 90, "max_age_minutes": 60},
                    {"input": "floor_return_temp_entity", "entity_id": "sensor.floor_ret", "problem": "stale", "age_minutes": 90, "max_age_minutes": 60},
                ]
                if i % 2 == 0
                else []
            )
        payload: dict[str, Any] = {
            "currency": "SEK",
            "min_temperature": 18.0,
            "horizon": {"t": [now.isoformat()], "room": [17.0 if i % 2 == 0 else 21.0], "space_reason": ["idle"]},
            "input_problems": probs,
            "plan_stale": i % 3 == 0,
            "plan_age_minutes": 180 if i % 3 == 0 else 10,
            "manual_plan": (
                {"expires_at": (now + timedelta(hours=2)).isoformat(), "released_space": [{"step": 0, "reason": "floor"}], "released_dhw": []}
                if i % 4 == 0
                else {"expires_at": None, "released_space": [], "released_dhw": []}
            ),
            "insight": {"monthly_report": {"month": f"2026-{(i % 12) + 1:02d}", "total_sek": 100.0}},
            "savings_months": [{"month": f"2026-{(i % 12) + 1:02d}", "savings_sek": 25.0, "savings_pct": 20.0}],
        }
        notifier.handle(payload)
        frw.handle(payload, now=now)
        if i in (n // 5, n - 1):
            sizes.append(_deep_size(notifier._sent) + _deep_size(frw._since))
    return sizes[0], sizes[1], len(notifier._sent), _json_compact_bytes(notifier._sent)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", type=int, default=1500)
    args = ap.parse_args()

    p0, t0, sw0 = time.process_time(), time.thread_time(), _swapins()
    tracemalloc.start()
    pg_early, pg_late, pg_pay = _measure_power_guard(args.events)
    ps_early, ps_late, ps_pay = _measure_pump_schedule(args.events)
    om_early, om_late, om_pay = _measure_open_meteo(args.events)
    nt_early, nt_late, nt_keys, nt_pay = _measure_notifier(args.events, False)
    ntp_early, ntp_late, ntp_keys, ntp_pay = _measure_notifier(args.events, True)
    gc.collect()
    tm_cur, tm_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    p_cpu, t_cpu = time.process_time() - p0, time.thread_time() - t0
    tf = p_cpu / t_cpu if t_cpu > 0 else 0.0

    print(f"RESULT events={args.events} count")
    print(f"RESULT power_guard_early={pg_early} B")
    print(f"RESULT power_guard_late={pg_late} B")
    print(f"RESULT power_guard_delta={pg_late - pg_early} B")
    print(f"RESULT power_guard_payload={pg_pay} B")
    print(f"RESULT pump_schedule_early={ps_early} B")
    print(f"RESULT pump_schedule_late={ps_late} B")
    print(f"RESULT pump_schedule_delta={ps_late - ps_early} B")
    print(f"RESULT pump_schedule_payload={ps_pay} B")
    print(f"RESULT open_meteo_early={om_early} B")
    print(f"RESULT open_meteo_late={om_late} B")
    print(f"RESULT open_meteo_delta={om_late - om_early} B")
    print(f"RESULT open_meteo_diagnostics_payload={om_pay} B")
    print(f"RESULT notifier_early={nt_early} B")
    print(f"RESULT notifier_late={nt_late} B")
    print(f"RESULT notifier_delta={nt_late - nt_early} B")
    print(f"RESULT notifier_sent_keys={nt_keys} count")
    print(f"RESULT notifier_sent_payload={nt_pay} B")
    print(f"RESULT notifier_perturb_distinct_keys={ntp_keys} count")
    print(f"RESULT notifier_perturb_distinct_late={ntp_late} B")
    print(f"RESULT notifier_perturb_distinct_payload={ntp_pay} B")
    print(f"RESULT tracemalloc_current={tm_cur} B")
    print(f"RESULT tracemalloc_peak={tm_peak} B")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
