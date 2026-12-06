"""RV-D1 V2 harness for D1-s1-02 (round 11 schema re-intake), written by the verifier.

Metric (one line): over one setup+unload of the real integration through
tests/harness.py, (a) on_unload callbacks whose returned awaitable is never awaited
by the helper, (b) HeatPumpOptimizerCoordinator.async_shutdown body entries in that
unload, (c) whether callbacks ran in LIFO order; and after one setup that raises
ConfigEntryNotReady from the first refresh, (d) on_unload callbacks never run.
Count key: wrapper counters on the callables actually registered on the entry
(production's own bodies run); awaitables detected with inspect.isawaitable on the
value each callback returns.
Run:   PYTHONPATH=tests/hastub python3 <path>/v2_on_unload.py --arm stock|faithful|stock_awaiting
       from a tree root (main c6e70c0b9ca71d907797db0bc0810bc0f5a48e22 or baseline 92d38ecb).
Expect: stock: unawaited=1, shutdown_entries=1, lifo=0, notready_unrun>=1;
        faithful: unawaited=0, shutdown_entries=2, lifo=1, notready_unrun=0; exact.
Perturbation: --arm stock_awaiting (helper with the one-line repair `await` on a
        returned awaitable, in memory): unawaited 1->0, shutdown_entries 1->2.
SHA: c6e70c0b9ca71d907797db0bc0810bc0f5a48e22; machine: cloud container linux x86_64, venv-ci python3.
"""
from __future__ import annotations
import os, sys
for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
import argparse, asyncio, inspect, tempfile, time, warnings
_TMP = tempfile.mkdtemp(prefix="rvd1-")
os.environ["HPO_PLANDATA"] = os.path.join(_TMP, "plandata")
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
import harness  # noqa: E402  (inserts custom_components)
from harness import FakeHass, FakeEntry, ha_setup_entry  # noqa: E402
from homeassistant.exceptions import ConfigEntryNotReady  # noqa: E402
from homeassistant.config_entries import ConfigEntryState  # noqa: E402
import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C  # noqa: E402
from plants import _LC_DATA  # noqa: E402


def seed_prices(hass, base=0.5, hours=48):
    from datetime import timedelta
    from homeassistant.util import dt as dt_util
    from harness import FakeState
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState(str(base), attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(base + 0.1 * (h % 4), 3)}
        for h in range(hours)]}))


DATA = {**_LC_DATA, "price_source": "entity", "price_entity": "sensor.prices"}
SHUT = {"n": 0}
MUTATE = False
_orig_shutdown = C.async_shutdown


async def _counted_shutdown(self, *a, **k):
    SHUT["n"] += 1
    return await _orig_shutdown(self, *a, **k)


async def stock_unload(entry, hass, log):
    return await harness.ha_unload_entry(integ, hass, entry)


async def stock_awaiting_unload(entry, hass, log):
    # tests/harness.py:ha_unload_entry with exactly one line changed (await a returned awaitable)
    ok = await integ.async_unload_entry(hass, entry)
    if ok:
        for callback in list(getattr(entry, "_on_unload", ())):
            if inspect.isawaitable(r := callback()): await r
        entry._on_unload.clear()
        if hasattr(entry, "runtime_data"):
            delattr(entry, "runtime_data")
        entry.state = ConfigEntryState.NOT_LOADED
    return ok


async def process_on_unload(entry):
    # My reading of HA core ConfigEntry._async_process_on_unload: pop last-first, await jobs.
    jobs = []
    while entry._on_unload:
        r = entry._on_unload.pop()()
        if inspect.isawaitable(r):
            jobs.append(asyncio.ensure_future(r))
    if jobs:
        await asyncio.gather(*jobs, return_exceptions=True)


async def faithful_unload(entry, hass, log):
    ok = await integ.async_unload_entry(hass, entry)
    if ok:
        await process_on_unload(entry)
        if hasattr(entry, "runtime_data"):
            delattr(entry, "runtime_data")
        entry.state = ConfigEntryState.NOT_LOADED
    return ok


def wrap_callbacks(entry, log):
    wrapped = []
    for i, cb in enumerate(entry._on_unload):
        def w(cb=cb, i=i):
            r = cb()
            rec = {"i": i, "awaitable": inspect.isawaitable(r), "awaited": False}
            log.append(rec)
            if rec["awaitable"]:
                async def tracker(r=r, rec=rec):
                    rec["awaited"] = True
                    return await r
                # hand back an awaitable that marks itself when awaited; close the inner one if dropped
                t = tracker()
                rec["_t"] = t; rec["_inner"] = r
                return t
            return r
        wrapped.append(w)
    entry._on_unload[:] = wrapped


MUT = {"errors": 0}


def install_mutation():
    # Models the one-line production mutation at coordinator.py's last line of
    # HeatPumpOptimizerCoordinator.async_shutdown:
    #   `self._background_tasks.clear()`  ->  `self._background_tasks = None`
    # (first shutdown completes unchanged; a second shutdown raises TypeError).
    global _orig_shutdown
    inner = _orig_shutdown
    async def mutated(self, *a, **k):
        try:
            await inner(self, *a, **k)
        except TypeError:
            MUT["errors"] += 1
            raise
        self._background_tasks = None
    _orig_shutdown = mutated


async def main(arm):
    if MUTATE:
        install_mutation()
    C.async_shutdown = _counted_shutdown
    unload = {"stock": stock_unload, "faithful": faithful_unload,
              "stock_awaiting": stock_awaiting_unload}[arm]
    hass = FakeHass(); seed_prices(hass)
    entry = FakeEntry(data=dict(DATA))
    assert await ha_setup_entry(integ, hass, entry)
    n_cb = len(entry._on_unload)
    log = []
    wrap_callbacks(entry, log)
    SHUT["n"] = 0
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        await unload(entry, hass, log)
        for rec in log:  # silence dropped ones deterministically
            if rec["awaitable"] and not rec["awaited"]:
                rec["_t"].close(); rec["_inner"].close()
    order = [r["i"] for r in log]
    lifo = int(order == sorted(order, reverse=True))
    unawaited = sum(1 for r in log if r["awaitable"] and not r["awaited"])
    shutdown_entries = SHUT["n"]
    # NotReady half: first refresh raises, count callbacks the helper leaves unrun
    hass2 = FakeHass(); seed_prices(hass2)
    entry2 = FakeEntry(data=dict(DATA), entry_id="nr")
    orig_fr = C.async_config_entry_first_refresh
    async def boom(self, *a, **k):
        raise ConfigEntryNotReady("rv-d1 forced")
    C.async_config_entry_first_refresh = boom
    try:
        if arm == "faithful":
            try:
                await ha_setup_entry(integ, hass2, entry2)
            except ConfigEntryNotReady:
                await process_on_unload(entry2)
        else:
            try:
                await ha_setup_entry(integ, hass2, entry2)
            except ConfigEntryNotReady:
                pass
    finally:
        C.async_config_entry_first_refresh = orig_fr
    notready_unrun = len(entry2._on_unload)
    return n_cb, unawaited, shutdown_entries, lifo, notready_unrun


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--arm", default="stock")
    ap.add_argument("--mutate", action="store_true")
    ns = ap.parse_args(); arm = ns.arm; MUTATE = ns.mutate
    t0p, t0t = time.process_time(), time.thread_time()
    n_cb, unawaited, sh, lifo, nr = asyncio.run(main(arm))
    tf = (time.process_time() - t0p) / max(time.thread_time() - t0t, 1e-9)
    print(f"RESULT arm={arm}")
    print(f"RESULT on_unload_callbacks={n_cb} count")
    print(f"RESULT unawaited_returned_awaitables={unawaited} count")
    print(f"RESULT shutdown_entries_per_unload={sh} count")
    print(f"RESULT lifo_order={lifo} flag")
    print(f"RESULT notready_unrun_callbacks={nr} count")
    if MUTATE:
        print(f"RESULT mutant_shutdown_errors={MUT['errors']} count")
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = sum(int(l.split()[1]) for l in open("/proc/vmstat") if l.startswith("pswpin"))
    except Exception:
        sw = 0
    print(f"RESULT swapins={sw} count")
