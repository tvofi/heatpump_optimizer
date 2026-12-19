"""D1 M1 slice m1a: coordinators retained across N in-process reloads.

Metric (one line): after N options-save reloads of one entry (each through the
update listener, ConfigEntries.async_reload = unload then setup, run on a real
asyncio loop with a real executor), the number of HeatPumpOptimizerCoordinator
instances still alive after gc.collect(), the length of
arbiter_record.STATES (WeakKeyDictionary keyed by coordinator), and the
tracemalloc bytes still allocated relative to the state after the first setup.

Count key: live coordinator instances found by gc.get_objects() type match;
an honest fix leaves 1 (the loaded one) whatever N is.

Command (from the tree root):
    PYTHONPATH=tests/hastub python3 <abs path>/reload_leak_m1a.py [N]
Env M1A_LEAK_PERTURB=drop_wiring: pump_arbiter.release_supply also sets
held.wiring = None (the one-line candidate fix) -> live coordinators 1.
Null control: N=0 -> 1 live coordinator in both arms.
Expected at baseline 20d2f3a9e5 (N=6): live_coordinators=7 (exactly N+1, tolerance 0),
arbiter_states_len=7; drop_wiring arm: 1 and 1; N=0: 1 and 1. Bytes (tracemalloc,
contention-immune but config-dependent): ~0.51-0.53 MB/reload baseline vs ~0.13-0.15 MB/reload
fixed arm on this config. Measured on a shared 4-core Linux box, Python 3.14.
"""
from __future__ import annotations

import os
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import asyncio  # noqa: E402
import gc  # noqa: E402
import time  # noqa: E402
import tracemalloc  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402

import lifecycle_m1a as L  # noqa: E402  (installs the real-loop helpers, imports the integration)

N = int(sys.argv[1]) if len(sys.argv) > 1 else 6
PERTURB = os.environ.get("M1A_LEAK_PERTURB", "")


def live_coordinators():
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    gc.collect()
    return sum(1 for o in gc.get_objects() if type(o) is HeatPumpOptimizerCoordinator)


async def run():
    from heatpump_optimizer import arbiter_record, pump_arbiter
    if PERTURB == "drop_wiring":
        orig = pump_arbiter.release_supply

        def release_supply(held):
            orig(held)
            held.wiring = None
        pump_arbiter.release_supply = release_supply
    loop = asyncio.get_running_loop()
    pool = ThreadPoolExecutor(4)
    L.seed_off_restore_record = lambda: None  # no deferred row: no grace timer holds a runtime
    hass = L.RealLoopHass(loop, pool, L.integration)
    L.install_recorder(hass)
    L.seed_states(hass, indoor_ok=True)
    entry = L.RealEntry(data=L.entry_data(), options=L.entry_options(), entry_id=L.ENTRY_ID)
    await L.ha_setup_entry(L.integration, hass, entry)
    await L.wait_for(lambda: L.first_cycle_completed(entry.runtime_data), 60)
    await L.settle(hass, 60)
    L.prune_dead()
    tracemalloc.start()
    gc.collect()
    base = tracemalloc.get_traced_memory()[0]
    completed = 0
    for i in range(N):
        old = entry.runtime_data
        hass.config_entries.async_update_entry(entry, options={**entry.options, "optimization_interval": 30 + (i % 2) * 15})
        await L.wait_for(lambda: getattr(entry, "runtime_data", None) is not None and entry.runtime_data is not old
                         and entry.state.name == "LOADED", 60)
        del old
        completed += await L.wait_for(lambda: L.first_cycle_completed(entry.runtime_data), 60)
        await L.settle(hass, 60)
        L.prune_dead()
    gc.collect()
    grown = tracemalloc.get_traced_memory()[0] - base
    tracemalloc.stop()
    alive = live_coordinators()
    print(f"RESULT reloads={N}")
    print(f"RESULT reload_first_cycles_completed={completed} of {N}")
    print(f"RESULT live_coordinators={alive}")
    print(f"RESULT arbiter_states_len={len(arbiter_record.STATES)}")
    print(f"RESULT retained_bytes_after_reloads={grown}")
    print(f"RESULT retained_bytes_per_reload={grown // N if N else 0}")
    print(f"RESULT perturbation={PERTURB or 'none'}")
    await L.ha_unload_entry(L.integration, hass, entry)
    pool.shutdown(wait=False, cancel_futures=True)


if __name__ == "__main__":
    t0 = time.monotonic()
    asyncio.run(run())
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT wall_s={time.monotonic() - t0:.1f} (provisional)")
    print("RESULT thread_factor=n/a (bytes and counts only)")
