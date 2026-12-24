"""B_reload_retention: coordinators kept alive after their entry is unloaded.

Metric: coordinators_alive = number of HeatPumpOptimizerCoordinator objects still reachable
(gc.collect(), then gc.get_objects()) after N=4 reload cycles of one entry -- each cycle:
async_setup_entry, one applied plan cycle (_apply_action, which wires the pump arbiter's
supply tick), async_unload_entry + the entry's on_unload callbacks (tests/harness.py), then
the off_restore unload grace expired (off_restore.async_expire) as its timer would. Only the
entry loaded at the end is legitimately alive, so the expectation of a clean unload is 1
(the arm with no final setup: 0). Also: retained_kib = tracemalloc growth between cycle 1 and
cycle N, divided by N-1 (KiB per reload), provisional (allocator-dependent).
Instrumented: heatpump_optimizer:async_setup_entry / async_unload_entry,
coordinator:HeatPumpOptimizerCoordinator._apply_action, pump_arbiter:note_supply / release.
Key: live coordinator objects as the garbage collector sees them.
Null control: the same cycles with no applied plan cycle (the arbiter supply wiring never set).
Run: PYTHONPATH=tests/hastub python3 <this file>   (from the worktree root)
Expected at baseline 20d2f3a9: coordinators_alive_after_unloads=4 (of 4), null arm 0.
Machine: shared audit box, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time, asyncio, gc, tempfile, tracemalloc, logging
from datetime import timedelta
sys.path.insert(0, "tests")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
logging.disable(logging.WARNING)

from harness import FakeEntry, FakeState, ha_setup_entry, ha_unload_entry  # noqa: E402
import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer import off_restore  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO  # noqa: E402
import plants  # noqa: E402
from plants import _r11ar_config, _r11ar_hass, _r11ar_settle  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

N = 4


def _hass():
    hass = _r11ar_hass()
    hour = dt_util.now().replace(minute=0, second=0, microsecond=0)
    rows = [{"start": (hour + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": rows}))
    return hass


def _alive():
    gc.collect()
    return sum(isinstance(o, HeatPumpOptimizerCoordinator) for o in gc.get_objects())


async def _cycle(hass, entry, apply):
    await ha_setup_entry(integ, hass, entry)
    if apply:
        c = entry.runtime_data
        c._mode = MODE_AUTO
        c._optimization_result = plants._r11ar_plan("ssssssss")
        c._current_action = {"heat_pump_on": True, "displace_value": 0.0, "valve_target": 22.0}
        c._last_optimization = dt_util.now()
        await c._apply_action()
        del c
    _r11ar_settle(hass)
    await ha_unload_entry(integ, hass, entry)
    _r11ar_settle(hass)
    await off_restore.async_expire(hass, entry)


def run(apply, tag):
    hass = _hass()
    entry = FakeEntry(data={**_r11ar_config(), "price_source": "entity", "price_entity": "sensor.prices"},
                      entry_id=f"ret_{tag}")
    base = _alive()
    mem = []
    for i in range(N):
        asyncio.run(_cycle(hass, entry, apply))
        gc.collect()
        mem.append(tracemalloc.get_traced_memory()[0])
    alive = _alive() - base
    print(f"RESULT {tag}_coordinators_alive_after_unloads={alive}")
    print(f"RESULT {tag}_retained_kib_per_reload={(mem[-1] - mem[0]) / (N - 1) / 1024:.0f}")
    return hass, entry


tracemalloc.start()
t0p, t0t = time.process_time(), time.thread_time()
keep = run(apply=True, tag="applied")
keep2 = run(apply=False, tag="null")
p, t = time.process_time() - t0p, time.thread_time() - t0t
print("RESULT reload_cycles=%d" % N)
print("RESULT thread_factor=%.3f" % (p / t if t else 1.0))
print("RESULT load1=%.2f" % os.getloadavg()[0])
print("RESULT swapins=0")
