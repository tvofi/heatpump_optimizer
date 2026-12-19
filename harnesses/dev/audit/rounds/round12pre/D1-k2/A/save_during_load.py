"""D1 step 2 perturbation: a save lands while the learners' startup load is in flight.

Metric (per store X): clobbered = 1 when, after setup and the drain, the state the coordinator
holds for X (written out by X's own saver, finite_boundary._a6_savers) differs from the control's,
where the control is the same boot with no injected save. Arm: the stub Store's read is made slow
(an awaited 50 ms, modelling the executor read of a real disk) and tasks start eagerly (Home
Assistant's ``async_create_task`` default), and X's saver is fired the moment the coordinator is
constructed, i.e. while every spawned load is suspended mid-read. Key: the saver's document of the
live state, never the seed. ``unreached`` = the saver raised before the record existed. For
boost and away the direct saver bypasses the session-restore gate every production writer awaits
(boost.session_restored, L3); ``clobbered_via_production_writer`` fires the gated writer instead.

Command (repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/A/save_during_load.py
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: RESULT clobbered_total=0 where
QuarantiningStore.async_save's wait-for-read holds.
Instrumented: store:QuarantiningStore.async_save / async_wait_for_read, the coordinator's spawned loaders.
"""
from __future__ import annotations

import os
import sys

for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import argparse  # noqa: E402
import asyncio  # noqa: E402
import json  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402

import store_fuzz as f  # noqa: E402
from homeassistant.helpers import storage as S  # noqa: E402
from heatpump_optimizer import coordinator as cm, store as st  # noqa: E402
from harness import FakeEntry, ha_setup_entry, ha_stop  # noqa: E402

SLOW = {"on": False}
_orig_stub_load = S.Store.async_load


async def _slow_load(self):
    if SLOW["on"]:
        await asyncio.sleep(0.05)
    return await _orig_stub_load(self)


S.Store.async_load = _slow_load


class EagerLoopHass(f.LoopHass):
    def async_create_task(self, coro, name=None, eager_start=True):
        loop = asyncio.get_running_loop()
        task = asyncio.Task(coro, loop=loop, name=name, eager_start=eager_start)
        self._tasks.append(task)
        return task


INJECT = {"store": None, "errors": [], "gated": False}
SAVERS = f.fb._a6_savers()
#: The production writers of the two session stores, each awaiting boost.session_restored (L3) and
#: changing nothing here: extheat-block-ignored to its default, and away kept as it is.
GATED = {
    "boost": lambda c: __import__("heatpump_optimizer.boost", fromlist=["x"]).set_extheat_block_ignored(c, False),
    "away": lambda c: c.async_set_away(refresh=False),
}
_orig_init = cm.HeatPumpOptimizerCoordinator.__init__


def _init(self, *a, **kw):
    _orig_init(self, *a, **kw)
    name = INJECT["store"]
    if name:
        async def fire():
            try:
                await (GATED if INJECT["gated"] else SAVERS)[name](self)
            except Exception as err:  # noqa: BLE001
                INJECT["errors"].append(f"{type(err).__name__}: {err}")
        self.hass.async_create_task(fire(), name="injected_save")


cm.HeatPumpOptimizerCoordinator.__init__ = _init


async def _boot(store, inject):
    hass = EagerLoopHass()
    for eid, state in f.STATES.items():
        hass.states.set(eid, state)
    entry = FakeEntry(data=f.CFG, options=f.OPTIONS)
    f.PHASE["name"] = "b1:setup"
    INJECT["store"] = store if inject else None
    await ha_setup_entry(f.integ, hass, entry)
    INJECT["store"] = None
    await f._drain(hass)
    coord = entry.runtime_data
    # Not popped first: a saver that skips an unchanged payload (async_save_if_changed) leaves the
    # document its store last accepted, which is the same live state.
    try:
        await SAVERS[store](coord)
        doc = S._DISK.get(_key(store))
    except Exception as err:  # noqa: BLE001
        doc = f"<saver raised {type(err).__name__}: {err}>"
    ha_stop(hass)
    await f._drain(hass, 5.0)
    return doc


def _key(store):
    return f.fb._disk_store_key(store)


def run(seed_texts, store, inject):
    S._DISK.clear()
    S._VERSIONS.clear()
    st._NEWER_ON_DISK.clear()
    S._DISK.update(seed_texts)
    INJECT["errors"] = []
    SLOW["on"] = True
    f.POOL["pool"] = ThreadPoolExecutor(2)
    f.SOLVE["real"] = True
    try:
        return asyncio.run(_boot(store, inject)), list(INJECT["errors"])
    finally:
        SLOW["on"] = False
        f.POOL["pool"].shutdown(wait=False)


def _diff(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b), key=str):
            out += _diff(a.get(k), b.get(k), f"{path}/{k}")
        return out
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += _diff(x, y, f"{path}/{i}")
        return out
    return [] if a == b else [path or "/"]


#: Not coordinator-held: their savers in _a6_savers drive finite_boundary's own instances, not setup's.
NOT_COORD = {"notifier", "debug", "off_restore", "fault_log", "scenario_offer"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stores", default="")
    a = ap.parse_args()
    seed = {k: json.dumps(v) for k, v in f.seed_disk().items()}
    names = sorted(f.fb._disk_store_name(k) for k in seed)
    wanted = [s for s in (a.stores.split(",") if a.stores else names) if s]
    clob = unreached = 0
    for name in wanted:
        if name in NOT_COORD:
            print(f"RESULT {name}.not_coordinator_held=1 count")
            continue
        ctrl, _ = run(seed, name, False)
        arm, errs = run(seed, name, True)
        if errs or not isinstance(ctrl, str) or not isinstance(arm, str) or ctrl.startswith("<"):
            unreached += 1
            print(f"RESULT {name}.unreached=1 count  # inject={errs[:1]} ctrl={str(ctrl)[:80]}")
            continue
        d = _diff(json.loads(ctrl), json.loads(arm))
        clob += bool(d)
        print(f"RESULT {name}.clobbered={int(bool(d))} count  # fields={d[:6]}")
        if name in GATED:  # the same save through the production writer, behind the restore gate
            INJECT["gated"] = True
            try:
                garm, gerrs = run(seed, name, True)
            finally:
                INJECT["gated"] = False
            gd = _diff(json.loads(ctrl), json.loads(garm)) if isinstance(garm, str) and not gerrs else ["<unreached>"]
            print(f"RESULT {name}.clobbered_via_production_writer={int(bool(gd))} count  # fields={gd[:6]} {gerrs[:1]}")
    print(f"RESULT clobbered_total={clob} count")
    print(f"RESULT unreached_total={unreached} count")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
