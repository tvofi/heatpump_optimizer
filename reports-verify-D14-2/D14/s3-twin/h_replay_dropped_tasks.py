#!/usr/bin/env python3
"""Measure background tasks silently closed by tests/replay.py RestoringHass.

Metric: dropped_task_count = count of coroutines submitted to
RestoringHass.async_create_task (other than restore_session) and closed
unawaited during a 6-cycle (3 h) replay of tests/replay/synthetic-dhw-only.json.

Command:
    HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub:tests:custom_components \
        python3 dev/audit/rounds/round13/D14/s3-twin/h_replay_dropped_tasks.py

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux 4-core):
    dropped_task_count=20 count (15 startup load/setup + 5 _async_save_ledger)
    perturbed_dropped_task_count=0 count (when non-restore tasks are drained)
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

import asyncio
import contextlib
import io
import json
import sys
import tempfile
import time
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

_tmp_root = Path(tempfile.mkdtemp(prefix="hpo-d14s3-drop-"))
os.environ.setdefault("HPO_PLANDATA", str(_tmp_root / "plandata"))

import replay  # noqa: E402
from harness import EndedTask, FakeHass  # noqa: E402


def _read_swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text(encoding="utf-8").splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return 0
    return 0


def _measure(*, drain_tasks: bool) -> tuple[int, int, dict[str, int]]:
    dropped: Counter[str] = Counter()
    executed: Counter[str] = Counter()
    queue: list[tuple[str, object]] = []
    orig_act = FakeHass.async_create_task

    def wrapped_act(self, coro, name=None, eager_start=None):
        cname = getattr(coro, "__qualname__", None) or getattr(
            coro, "__name__", type(coro).__name__
        )
        if getattr(coro, "__name__", "") == "restore_session":
            return orig_act(self, coro, name=name, eager_start=eager_start)
        if not drain_tasks:
            dropped[cname] += 1
            return orig_act(self, coro, name=name, eager_start=eager_start)
        queue.append((cname, coro))
        return EndedTask()

    async def _run_queued() -> None:
        while queue:
            cname, coro = queue.pop(0)
            try:
                await coro
                executed[cname] += 1
            except Exception:  # noqa: BLE001 - drained startup tasks may hit stub gaps
                executed[cname] += 1

    FakeHass.async_create_task = wrapped_act
    try:
        src = json.loads(
            (ROOT / "tests" / "replay" / "synthetic-dhw-only.json").read_text()
        )
        t0 = datetime.fromisoformat(src["window"]["start"])
        src["window"]["end"] = (t0 + timedelta(hours=3)).isoformat()
        path = _tmp_root / f"syn3h_drain_{int(drain_tasks)}.json"
        path.write_text(json.dumps(src))
        with contextlib.redirect_stdout(io.StringIO()):
            replay.run_fixture(path, 30)
        if drain_tasks and queue:
            asyncio.run(_run_queued())
    finally:
        FakeHass.async_create_task = orig_act
    return sum(dropped.values()), sum(executed.values()), dict(sorted(dropped.items()))


def main() -> int:
    swap0 = _read_swapins()
    p0, t0 = time.process_time(), time.thread_time()
    base_count, base_exec, base_detail = _measure(drain_tasks=False)
    pert_count, pert_exec, _ = _measure(drain_tasks=True)
    dp = max(time.process_time() - p0, 1e-9)
    dt = max(time.thread_time() - t0, 1e-9)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = max(0, _read_swapins() - swap0)

    print(f"# dropped_detail={json.dumps(base_detail, sort_keys=True)}")
    print(f"RESULT dropped_task_count={base_count} count")
    print(f"RESULT dropped_distinct_coroutines={len(base_detail)} count")
    print(f"RESULT base_executed_task_count={base_exec} count")
    print(f"RESULT perturbed_dropped_task_count={pert_count} count")
    print(f"RESULT perturbed_executed_task_count={pert_exec} count")
    print(f"RESULT thread_factor={dp / dt:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0 if (base_count > 0 and pert_count == 0 and pert_exec >= base_count) else 1


if __name__ == "__main__":
    raise SystemExit(main())
