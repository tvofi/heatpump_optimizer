#!/usr/bin/env python3
"""V2 (verifier RV-D14) for D14-s3-02 -- independent of the finder's reap_lock.py.

Metric: of N worker jobs whose awaiting refresh task is torn down by the REAL
HeatPumpOptimizerCoordinator.async_shutdown (one coordinator per "entry", each with
its own in-flight _refresh_task = _await_process(job)), the number that still run to
completion in the process worker afterwards (count, contention-immune; each job writes
a marker file in a private temp root as its last act); plus the wall of a fresh 0 s
job submitted right after the last shutdown (provisional).
Command: PYTHONPATH=tests/hastub python3 $HOME/rv-D14/seat/v2_s3_02_unload_orphans.py [--reap]
Expected at c6e70c0b: orphans_completed=3 of 3, next_job_wall_s ~ 3*JOB_S - elapsed;
--reap (async_shutdown also runs coordinator._shutdown_process_pool on the executor,
the stop path's reap) -> orphans_completed=0, next_job_wall_s ~ spawn.  --null: no job
in flight -> next_job_wall_s ~ spawn.  Tolerance: count exact; wall +-0.5 s.
SHA: c6e70c0b9ca71d907797db0bc0810bc0f5a48e22 (main), 92d38ecb (baseline).
Machine: cloud probe container, linux.  Real asyncio loop + ThreadPoolExecutor (not
FakeHass's inline executor), real process_worker child.
Key: the count keys on the job's own completion inside the worker, which only a reap
or a drop-before-run can prevent.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, concurrent.futures, sys, tempfile, time
from pathlib import Path
from unittest import mock

ROOT = Path.cwd()
for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components"):
    sys.path.insert(0, str(_p))
from harness import FakeHass, FakeEntry, FakeState  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer import coordinator as cm  # noqa: E402

N = 3
JOB_S = 4.0
REAP = "--reap" in sys.argv
NULL = "--null" in sys.argv
tmp = Path(tempfile.mkdtemp(prefix="rv-d14-s302-"))
c0, t0 = time.process_time(), time.thread_time()


def job_code(i):
    return (f"import time, pathlib; time.sleep({JOB_S}); "
            f"pathlib.Path({str(tmp / f'done.{i}')!r}).touch()")


def make_coord(loop, pool):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))

    async def run_exec(fn, *args):
        return await loop.run_in_executor(pool, fn, *args)
    hass.async_add_executor_job = run_exec
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
           const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}
    return hass, cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))


async def main():
    loop = asyncio.get_running_loop()
    pool = concurrent.futures.ThreadPoolExecutor(8)
    hass0, _ = make_coord(loop, pool)
    await cm._await_process(hass0, exec, "pass")  # spawn + warm
    orig = cm.HeatPumpOptimizerCoordinator.async_shutdown

    async def shutdown_with_reap(self):
        await orig(self)
        await self.hass.async_add_executor_job(cm._shutdown_process_pool)

    patch = (mock.patch.object(cm.HeatPumpOptimizerCoordinator, "async_shutdown",
                               shutdown_with_reap) if REAP else mock.patch.object(
        cm, "_RV_NOOP", None, create=True))
    cancelled = 0
    with patch:
        for i in range(N if not NULL else 0):
            hass, coord = make_coord(loop, pool)
            coord._refresh_task = asyncio.ensure_future(
                cm._await_process(hass, exec, job_code(i)))
            task = coord._refresh_task
            await asyncio.sleep(0.2)
            await coord.async_shutdown()  # the entry's unload
            await asyncio.sleep(0)
            cancelled += int(task.cancelled())
        began = time.monotonic()
        await cm._await_process(hass0, exec, "pass")  # the reloaded entry's first job
        wall = time.monotonic() - began
    # let any orphan finish so the count is final
    deadline = time.monotonic() + N * JOB_S + 3
    while time.monotonic() < deadline and not cm._PROCESS_LOCK.acquire(blocking=False):
        await asyncio.sleep(0.2)
    else:
        if cm._PROCESS_LOCK.locked():
            cm._PROCESS_LOCK.release()
    await asyncio.sleep(0.5)
    pool.shutdown(wait=True)
    cm._shutdown_process_pool()
    return cancelled, wall


cancelled, wall = asyncio.run(main())
done = len(list(tmp.glob("done.*")))
print(f"RESULT refreshes_cancelled={cancelled} count")
print(f"RESULT orphans_completed={done} count (of {0 if NULL else N})")
print(f"RESULT next_job_wall_s={wall:.2f} s (provisional)")
pc, tc = time.process_time() - c0, time.thread_time() - t0
print(f"RESULT thread_factor={(pc / tc) if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    sw = sum(int(l.split()[1]) for l in open("/proc/vmstat") if l.startswith("pswpin"))
except OSError:
    sw = -1
print(f"RESULT swapins={sw}")
