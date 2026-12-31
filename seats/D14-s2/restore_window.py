#!/usr/bin/env python3
"""D14.M3/M4 N-restore-race: does a user write made while a coordinator restore is still reading survive?
Metric: writes (a manual plan, an operation mode) issued with the store read held open that are lost once
the read lands, over a coordinator with stored values that differ from the write.
Run: PYTHONPATH=tests:tests/hastub python3 dev/audit/rounds/round13/D14/s2/restore_window.py
Hooks: coordinator.HeatPumpOptimizerCoordinator._async_load_manual_plan / _async_load_accuracy and
store.QuarantiningStore.async_wait_for_read. Null control: no stored document, 0 lost.
Perturbation: async_wait_for_read returns at once: lost rises to 2.
Baseline 9b111749abb5; counts, contention-immune.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, unittest.mock as um
from datetime import timedelta
sys.path[:0] = ["tests"]
from harness import FakeEntry, FakeHass, _LC_DATA
from homeassistant.helpers import storage
from homeassistant.util import dt as dt_util
from heatpump_optimizer import coordinator as C, store as S
from heatpump_optimizer.manual_plan import ManualOverride
K = C.HeatPumpOptimizerCoordinator
class LoopHass(FakeHass):  # FakeHass closes its tasks; Home Assistant runs them, eagerly
    def async_create_task(self, coro, name=None, eager_start=True):
        return asyncio.eager_task_factory(asyncio.get_running_loop(), coro)
def plan(h):
    now = dt_util.now().replace(minute=0, second=0, microsecond=0) + timedelta(hours=h)
    e = (now + timedelta(hours=1)).isoformat()
    return ManualOverride.from_dict({"space_slots": [{"start": now.isoformat(), "end": e}], "dhw_slots": None, "expires_at": (now + timedelta(hours=9)).isoformat(),
                                     "expires": (now + timedelta(hours=9)).isoformat(), "created_at": dt_util.now().isoformat(), "name": f"p{h}"})
async def drive(stored, barrier):
    gate = asyncio.Event(); real = storage.Store.async_load
    old, mine = plan(3), plan(1)
    async def held(self):
        await gate.wait()
        if not stored: return None
        k = self._key
        if "manual" in k: return old.to_dict()
        if "accuracy" in k: return {"mode": "economy"}
        return None
    async def quiet(self): return None
    ps = [um.patch.object(storage.Store, "async_load", held), um.patch.object(K, "async_request_refresh", quiet)]
    if not barrier: ps.append(um.patch.object(S.QuarantiningStore, "async_wait_for_read", quiet))
    for p in ps: p.start()
    try:
        c = K(LoopHass({}), FakeEntry(data=dict(_LC_DATA)))
        async def mode():
            r = c.async_set_mode("comfort"); return await r if asyncio.iscoroutine(r) else r
        for _ in range(5): await asyncio.sleep(0)
        ws = [asyncio.ensure_future(c.async_apply_manual_plan(mine)), asyncio.ensure_future(mode())]
        for _ in range(20): await asyncio.sleep(0)
        gate.set(); res = await asyncio.gather(*ws, return_exceptions=True)
        for _ in range(200): await asyncio.sleep(0)
        print("  writers", [type(r).__name__ if not isinstance(r, Exception) else repr(r)[:160] for r in res], "mode", c._mode, "override is mine", c._manual_override is mine)
        return (c._manual_override is not mine) + (c._mode != "comfort")
    finally:
        for p in ps: p.stop()
for n, a in (("lost", (True, True)), ("null_lost", (False, True)), ("perturbed_lost", (True, False))):
    print(f"RESULT {n}={asyncio.run(drive(*a))} writes of 2")
