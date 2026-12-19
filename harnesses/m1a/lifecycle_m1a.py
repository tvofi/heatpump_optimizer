"""D1 M1 (method step 1) real-loop lifecycle harness, seat s1 slice m1a.

Metric (one line): per `enumerate.py d1-lifecycle` item (lines 1-20 of the
census, `items.txt` beside this file), after each teardown of a coordinator
(reload mid-solve, unload mid-solve, worker-fallback unload mid-solve, stop),
the number of registrations made at that site that are still live (task not
done, timer not fired/cancelled, listener not removed, executor future not
done) AND whose referent graph reaches the torn-down coordinator; plus,
globally, whether each torn-down coordinator is garbage-collected once its
entry is set up again, how many exceptions escaped (loop exception handler,
a recorded task ending in an exception, ERROR log records), and whether the
next instance's first cycle completes.

Count key: `live_refs[site]` is keyed on the production call site of the
registration (first stack frame under custom_components/heatpump_optimizer),
and the "reaches" test is gc.get_referents BFS from the live object to the
torn-down coordinator instance; `coord_alive[phase]` is a weakref.

Command (from the tree root):
    PYTHONPATH=tests/hastub python3 <abs path>/lifecycle_m1a.py
Env: M1A_PERTURB=<name> applies one in-memory perturbation (see PERTURB below).
Expected at baseline (20d2f3a9e5), tolerance 0 on counts: items_reached=20 of 20,
item_live_after_unload=0, item_registered_after_unload=0, item_live_refs_after_teardown=0,
by_contract_live_after_unload=1 (off_restore grace), coordinators_not_collected=3 of 3
(pump_arbiter SupplyWiring), first_cycles_completed=5 of 5, error_logs=0, loop_exceptions=0,
task_exceptions=0. M1A_PERTURB=drop_wiring -> coordinators_not_collected=0 of 3;
keep_update_listener -> item_live_after_unload=4; no_release_registrations ->
item_live_after_unload=3 (running_signal timer) + other_live_after_unload=4.
Measured on a shared 4-core Linux box, Python 3.14.
"""
from __future__ import annotations

import os
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

ROOT = os.getcwd()
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(ROOT, "tests"), os.path.join(ROOT, "tests", "hastub"),
                os.path.join(ROOT, "custom_components")]

import asyncio  # noqa: E402
import gc  # noqa: E402
import logging  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
import weakref  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
from datetime import timedelta  # noqa: E402
from types import SimpleNamespace  # noqa: E402

import realloop  # noqa: E402

realloop.install_event_helpers()

import heatpump_optimizer as integration  # noqa: E402
from harness import ha_setup_entry, ha_stop, ha_unload_entry  # noqa: E402
from homeassistant.const import EVENT_HOMEASSISTANT_STOP  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

RealLoopHass, RealEntry, FakeState = realloop.build_classes()

# ---------------------------------------------------------------- generations
import contextvars  # noqa: E402
import harness as _H  # noqa: E402

GENS: dict[int, dict] = {}
_GEN_OF_COORD: dict[int, int] = {}
_orig_setup_entry = integration.async_setup_entry
_orig_unload_entry = integration.async_unload_entry
_orig_ha_unload = _H.ha_unload_entry


async def _gen_setup_entry(hass, entry):
    g = len(GENS) + 1
    GENS[g] = {"started": time.monotonic(), "coord": None, "unload_end": None}
    ctx = contextvars.copy_context()
    ctx.run(realloop.GEN.set, g)
    ok = await asyncio.get_running_loop().create_task(_orig_setup_entry(hass, entry), context=ctx)
    coord = getattr(entry, "runtime_data", None)
    if coord is not None:
        GENS[g]["coord"] = weakref.ref(coord)
        _GEN_OF_COORD[id(coord)] = g
    return ok


async def _gen_unload_entry(hass, entry):
    g = _GEN_OF_COORD.get(id(getattr(entry, "runtime_data", None)))
    ctx = contextvars.copy_context()
    ctx.run(realloop.GEN.set, g)
    return await asyncio.get_running_loop().create_task(_orig_unload_entry(hass, entry), context=ctx)


async def _gen_ha_unload(integ, hass, entry):
    g = _GEN_OF_COORD.get(id(getattr(entry, "runtime_data", None)))
    ctx = contextvars.copy_context()
    ctx.run(realloop.GEN.set, g)
    ok = await asyncio.get_running_loop().create_task(_orig_ha_unload(integ, hass, entry), context=ctx)
    if g is not None:
        GENS[g]["unload_end"] = time.monotonic()
    return ok


integration.async_setup_entry = _gen_setup_entry
integration.async_unload_entry = _gen_unload_entry
_H.ha_unload_entry = ha_unload_entry = _gen_ha_unload
#: Live after its generation's unload by contract: the deferred pump-row hand-back
#: (off_restore.async_unload, UNLOAD_GRACE_S, cancelled by the next setup).
BY_CONTRACT = ("off_restore.py:433",)
PERTURB = os.environ.get("M1A_PERTURB", "")
VERBOSE = os.environ.get("M1A_VERBOSE", "") == "1"


# ---------------------------------------------------------------- logging
class _Collect(logging.Handler):
    def __init__(self):
        super().__init__(logging.DEBUG)
        self.records: list[logging.LogRecord] = []

    def emit(self, record):
        # Kept as text: a LogRecord's exc_info pins every frame of its traceback,
        # which would keep a torn-down coordinator alive (a harness artefact).
        exc = "".join(traceback.format_exception(*record.exc_info))[-800:] if record.exc_info else ""
        self.records.append(SimpleNamespace(levelno=record.levelno, name=record.name,
                                            msg=record.getMessage(), exc=exc))


LOGS = _Collect()
logging.getLogger().addHandler(LOGS)
logging.getLogger().setLevel(logging.DEBUG)
for noisy in ("asyncio",):
    logging.getLogger(noisy).setLevel(logging.WARNING)

LOOP_ERRORS: list[dict] = []
EVENTS: list[str] = []


def note(msg):
    EVENTS.append(msg)
    if VERBOSE:
        print("..", msg, flush=True)


# ---------------------------------------------------------------- items
def load_items():
    path = os.path.join(HERE, "items.txt")
    out = []
    for line in open(path).read().splitlines():
        if not line.strip():
            continue
        kind, loc, func = line.split()
        f, ln = loc.rsplit(":", 1)
        out.append((line, kind, f, int(ln), func))
    return out


ITEMS = load_items()


def item_of(rec):
    f, ln, q = rec.site
    for line, kind, file, line_no, func in ITEMS:
        if f == file and line_no <= ln <= line_no + 6 and (q == func or q.startswith(func + ".")):
            return line
    return None


# ---------------------------------------------------------------- config
ENTRY_ID = "m1a_entry"
POWER = "sensor.hp_power"
PRESENCE = "person.someone"
FAULT = "binary_sensor.hp_fault"
INDOOR = "sensor.indoor"
OUTDOOR = "sensor.outdoor"


def entry_data():
    return {
        "price_source": "entity",
        "price_entity": "sensor.prices",
        "weather_entity": "weather.home",
        "indoor_temp_entity": INDOOR,
        "outdoor_temp_entity": OUTDOOR,
        "heat_pump_power_entity": POWER,
        "away_enabled": True,
        "away_presence_entity": PRESENCE,
        "heat_pump_fault_entity": FAULT,
        "scenario_savings_enabled": True,
    }


def entry_options():
    return {"debug_collect_enabled": True}


def seed_states(hass, indoor_ok=False):
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(0.5 + 0.1 * (h % 4), 3)}
        for h in range(-24, 48)]}))
    hass.states.set(INDOOR, FakeState("21.0" if indoor_ok else "unavailable", unit="°C"))
    hass.states.set(OUTDOOR, FakeState("-2.0", unit="°C"))
    hass.states.set(POWER, FakeState("0.0", unit="kW"))
    hass.states.set(PRESENCE, FakeState("home"))
    hass.states.set(FAULT, FakeState("off"))


def seed_off_restore_record():
    """A persisted off-restore record with the pump row armed (as a previous run leaves it)."""
    import json
    from homeassistant.helpers import storage
    from heatpump_optimizer import off_restore
    key = f"heatpump_optimizer_{ENTRY_ID}_off_restore"
    storage._DISK[key] = json.dumps({"armed": {"pump_arbiter_row": None}})
    storage._VERSIONS[key] = off_restore.OFF_RESTORE_STORE_VERSION


def seed_ledger():
    """A stored ledger with a closed month the analytical backfill cannot settle (recorder path)."""
    import json
    from homeassistant.helpers import storage
    now = dt_util.utcnow()
    prev = (now.replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
    key = f"heatpump_optimizer_{ENTRY_ID}_ledger"
    storage._DISK[key] = json.dumps({"ledger": {"months": {prev: {"lines": {
        "savings_baseline": {"kwh": 10.0, "sek": 5.0}, "savings_actual": {"kwh": 8.0, "sek": 4.0}},
        "meta": {}}}}})
    storage._VERSIONS[key] = 2


class RealRecorder:
    schema_version = 47

    def __init__(self, hass):
        self.hass = hass

    async def async_add_executor_job(self, target, *args):
        fut = self.hass.loop.run_in_executor(self.hass.pool, target, *args)
        realloop._record("executor", target, fut)
        return await fut


def install_recorder(hass):
    from homeassistant.components import recorder
    hass.data[recorder.DATA_INSTANCE] = RealRecorder(hass)
    hass.config.components.add("recorder")


# ---------------------------------------------------------------- helpers
def solve_jobs(hass, live_only=True):
    out = []
    for rec in hass.executor_recs:
        func, args = rec.target if isinstance(rec.target, tuple) else (rec.target, ())
        name = getattr(func, "__name__", "")
        inner = getattr(args[0], "__name__", "") if args else ""
        if (name == "_run_in_process" and inner == "optimize_in_process") or name == "optimize_in_process":
            if not live_only or rec.is_live():
                out.append(rec)
    return out


async def wait_for(pred, timeout=60.0, step=0.02):  # step=0: every loop iteration
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout:
        if pred():
            return True
        await asyncio.sleep(step)
    return False


async def settle(hass, timeout=60.0, kinds=("task", "bgtask", "executor")):
    """Until no recorded task/executor job of this hass is live (or timeout)."""
    def quiet():
        return not [r for r in realloop.REGISTRY if r.kind in kinds and r.is_live()]
    return await wait_for(quiet, timeout, 0.05)


def task_exceptions():
    out = []
    for rec in realloop.REGISTRY:
        if rec.kind in ("task", "bgtask") and rec.obj is not None and rec.obj.done() and not rec.obj.cancelled():
            exc = rec.obj.exception()
            if exc is not None:
                out.append((rec.site, repr(exc)))
    return out


def prune_dead():
    """Drop the registry's strong references from records that are no longer live."""
    for rec in realloop.REGISTRY:
        if not rec.is_live():
            rec.target = None
            if rec.kind not in ("task", "bgtask", "executor"):
                rec.obj = None
            elif rec.obj is not None and rec.obj.done():
                rec.obj = None


def holder_report(coord, hasses, entries):
    """Which root keeps ``coord`` alive: integration module globals, hass, the entry, the loop."""
    loop = asyncio.get_running_loop()
    roots = [(f"module {n}", m.__dict__) for n, m in sorted(sys.modules.items())
             if n.startswith("heatpump_optimizer") and m is not None]
    for i, h in enumerate(hasses):
        roots += [(f"hass{i}.data", h.data), (f"hass{i}", h)]
    roots += [(f"entry{i}", e) for i, e in enumerate(entries)]
    roots += [
              ("asyncio.all_tasks", list(asyncio.all_tasks())),
              ("loop._scheduled", list(getattr(loop, "_scheduled", []))),
              ("loop._ready", list(getattr(loop, "_ready", []))),
              ("registry live", [r for r in realloop.REGISTRY if r.is_live()])]
    saved = set(realloop.STOP_IDS)
    realloop.STOP_IDS.clear()
    realloop.stop(LOGS, realloop.REGISTRY, loop)
    try:
        return realloop.holder_paths(coord, roots)
    finally:
        realloop.STOP_IDS.clear()
        realloop.STOP_IDS.update(saved)


def live_refs_to(coord, phase):
    """Each live registration reaching ``coord``: (item line or site, kind, path)."""
    found = []
    for rec in realloop.REGISTRY:
        if not rec.is_live():
            continue
        roots = [rec.obj, rec.target]
        for root in roots:
            if root is None:
                continue
            path = realloop.reaches(root, coord, limit=300000)
            if path is not None:
                found.append((item_of(rec) or "%s:%s %s" % rec.site, rec.kind, rec.entry_tag,
                              " -> ".join(realloop.describe(p) for p in path[:8])))
                break
    return found


def generation_report():
    """Per unloaded generation: its records still live, and those it made after its unload."""
    leftover, after = [], []
    for g, info in GENS.items():
        end = info["unload_end"]
        if end is None:
            continue
        for rec in realloop.REGISTRY:
            if rec.entry_tag != g:
                continue
            where = item_of(rec) or "%s:%s %s" % rec.site
            if rec.is_live():
                leftover.append((g, where, rec.kind))
            if rec.made_at > end:
                after.append((g, where, rec.kind))
    return leftover, after


def first_cycle_completed(coord):
    data = coord.data or {}
    return bool(coord.last_update_success and data.get("optimization_status") not in (None, "not_run")
                and data.get("last_optimization"))


RESULTS: dict[str, object] = {}
PHASE_CHECKS: list[tuple[str, str, object]] = []


def check(phase, name, value):
    PHASE_CHECKS.append((phase, name, value))
    note(f"[{phase}] {name} = {value}")


# ---------------------------------------------------------------- perturbations
def apply_perturbation():
    """One in-memory production edit per name; each must move a RESULT."""
    if not PERTURB:
        return
    from heatpump_optimizer import coordinator as co
    if PERTURB == "no_cancel_refresh":
        # async_shutdown no longer cancels an in-flight refresh (#237 edit).
        orig = co.HeatPumpOptimizerCoordinator.async_shutdown

        async def shutdown(self):
            self._refresh_task = None
            await orig(self)
        co.HeatPumpOptimizerCoordinator.async_shutdown = shutdown
    elif PERTURB == "drop_wiring":
        # pump_arbiter.release_supply also drops the step tick's wiring (the candidate fix).
        from heatpump_optimizer import pump_arbiter as pa
        orig_rs = pa.release_supply

        def release_supply(held):
            orig_rs(held)
            held.wiring = None
        pa.release_supply = release_supply
    elif PERTURB == "no_release_registrations":
        co.HeatPumpOptimizerCoordinator._release_registrations = lambda self: setattr(self, "_entry_released", True)
    elif PERTURB == "keep_update_listener":
        # Equivalent of async_setup_entry not handing the listener's remover to async_on_unload.
        orig_add = RealEntry.add_update_listener

        def add_update_listener(self, listener):
            orig_add(self, listener)
            return lambda: None
        RealEntry.add_update_listener = add_update_listener
    elif PERTURB == "no_cancel_bg":
        # The entry no longer cancels its background tasks at unload.
        def bg(self, hass, target, name, eager_start=True):
            self.background_tasks.append(name)
            return hass.async_create_background_task(target, name, eager_start)
        RealEntry.async_create_background_task = bg
    else:
        raise SystemExit(f"unknown perturbation {PERTURB}")


# ---------------------------------------------------------------- phases
async def drive_events(hass, entry, phase):
    """Reach the event-driven registration sites on a loaded entry."""
    coord = entry.runtime_data
    # Input returning (coordinator.py:3700 InputReturnWatch).
    hass.set_state(INDOOR, FakeState("21.0", unit="°C"))
    # Presence change (away.py:261).
    hass.set_state(PRESENCE, FakeState("not_home"))
    # Compressor start: a pending edge, its debounce timer (running_signal.py:193).
    hass.set_state(POWER, FakeState("2.5", unit="kW"))
    # Fault on, then off inside the save window (fault_log.py:281).
    hass.set_state(FAULT, FakeState("on"))
    await asyncio.sleep(0.05)
    hass.set_state(FAULT, FakeState("off"))
    await asyncio.sleep(0.05)
    hass.set_state(FAULT, FakeState("on"))
    # A button press whose refresh runs off the action (entity.py:419).
    ents = hass.config_entries.platform_entities.get(entry.entry_id, [])
    for ent in ents:
        if type(ent).__name__ == "ResetComfortWeightButton":
            await ent.async_press()
            note(f"[{phase}] pressed {type(ent).__name__}")
    # A diagnostics download (debugger.py:906/969/993).
    from heatpump_optimizer import diagnostics
    hass.async_create_task(diagnostics.async_get_config_entry_diagnostics(hass, entry), name="m1a_diag")
    await asyncio.sleep(0.01)
    # A request landing on a running solve (coordinator.py:6044 trailing refresh).
    hass.async_create_task(coord.async_refresh(), name="m1a_refresh")
    await wait_for(lambda: solve_jobs(hass), 30)
    await coord.async_request_refresh()
    del coord


async def teardown_check(hass, old_ref, phase, expect_grace_ref=False):
    """After a teardown: settle, then the live registrations still reaching the old coordinator."""
    await settle(hass, timeout=45)
    prune_dead()
    gc.collect()
    coord = old_ref()
    refs = live_refs_to(coord, phase) if coord is not None else []
    del coord
    check(phase, "live_refs_to_old_coordinator", refs)
    return refs


async def run():
    loop = asyncio.get_running_loop()
    loop.set_exception_handler(lambda l, c: LOOP_ERRORS.append(c))
    pool = ThreadPoolExecutor(4)
    apply_perturbation()
    seed_off_restore_record()
    seed_ledger()

    from heatpump_optimizer import off_restore
    hass = RealLoopHass(loop, pool, integration)
    install_recorder(hass)
    seed_states(hass)
    entry = RealEntry(data=entry_data(), options=entry_options(), entry_id=ENTRY_ID)
    realloop.stop(hass, entry, loop, LOGS, realloop.REGISTRY, pool)
    refs_by_phase: dict[str, list] = {}
    coords: dict[str, weakref.ref] = {}

    # P1: setup -> first refresh
    realloop.set_phase("P1")
    ok = await ha_setup_entry(integration, hass, entry)
    check("P1", "setup_ok", ok)
    await wait_for(lambda: first_cycle_completed(entry.runtime_data), 60)
    check("P1", "first_cycle_completed", first_cycle_completed(entry.runtime_data))
    coords["P1"] = weakref.ref(entry.runtime_data)
    await settle(hass, 60)
    await drive_events(hass, entry, "P1")
    await settle(hass, 60)
    # A request landing on a running refresh before its solve: one trailing refresh (coordinator.py:6044).
    from heatpump_optimizer import solve_gate
    coord = entry.runtime_data
    gate = solve_gate.gate_for(coord)
    hass.async_create_task(coord.async_refresh(), name="m1a_refresh_trailing")
    hit = await wait_for(lambda: coord._refresh_task is not None and not gate.solving, 10, step=0)
    if hit:
        await coord.async_request_refresh()
    check("P1", "trailing_request_landed", hit and gate.trailing)
    del coord, gate
    await settle(hass, 60)
    # finalize the debug collection: self-tests read stores on the executor
    for ent in hass.config_entries.platform_entities.get(entry.entry_id, []):
        if type(ent).__name__ == "DebugFinalizeButton":
            await ent.async_press()
    ent = None

    # P2: reload mid-solve, through the options update listener
    realloop.set_phase("P2")
    await wait_for(lambda: solve_jobs(hass), 30)
    if not solve_jobs(hass):
        hass.async_create_task(entry.runtime_data.async_refresh(), name="m1a_refresh2")
        await wait_for(lambda: solve_jobs(hass), 30)
    check("P2", "solve_in_flight_at_reload", len(solve_jobs(hass)))
    hass.config_entries.async_update_entry(entry, options={**entry.options, "optimization_interval": 30})
    await wait_for(lambda: entry.state.name == "LOADED" and getattr(entry, "runtime_data", None) is not None
                   and entry.runtime_data is not coords["P1"](), 60)
    check("P2", "reloaded", hass.config_entries.reloaded[-1:] == [ENTRY_ID])
    coords["P2"] = weakref.ref(entry.runtime_data)
    refs_by_phase["P2"] = await teardown_check(hass, coords["P1"], "P2")
    check("P2", "new_first_cycle_completed", await wait_for(lambda: first_cycle_completed(entry.runtime_data), 60))

    # P3: unload mid-solve (grace shortened so the deferred hand-back fires here)
    realloop.set_phase("P3")
    await settle(hass, 30)
    hass.async_create_task(entry.runtime_data.async_refresh(), name="m1a_refresh3")
    await wait_for(lambda: solve_jobs(hass), 30)
    check("P3", "solve_in_flight_at_unload", len(solve_jobs(hass)))
    grace_saved = off_restore.UNLOAD_GRACE_S
    off_restore.UNLOAD_GRACE_S = 1.0
    try:
        ok = await ha_unload_entry(integration, hass, entry)
    finally:
        off_restore.UNLOAD_GRACE_S = grace_saved
    check("P3", "unload_ok", ok)
    refs_by_phase["P3_in_grace"] = [r for r in live_refs_to(coords["P2"](), "P3")] if coords["P2"]() else []
    check("P3", "refs_in_grace", refs_by_phase["P3_in_grace"])
    await asyncio.sleep(1.5)
    refs_by_phase["P3"] = await teardown_check(hass, coords["P2"], "P3")

    # P4: setup again
    realloop.set_phase("P4")
    seed_off_restore_record()
    ok = await ha_setup_entry(integration, hass, entry)
    check("P4", "setup_ok", ok)
    check("P4", "first_cycle_completed", await wait_for(lambda: first_cycle_completed(entry.runtime_data), 60))
    coords["P4"] = weakref.ref(entry.runtime_data)
    await settle(hass, 60)
    prune_dead()
    gc.collect()
    for ph in ("P1", "P2"):
        alive = coords[ph]() is not None
        check("P4", f"coordinator_{ph}_collected", not alive)
        if alive:
            check("P4", f"coordinator_{ph}_referrers", holder_report(coords[ph](), [hass], [entry]))

    # P5: the worker cannot start: the executor fallbacks (2223, 2405); unload mid-fallback-solve
    realloop.set_phase("P5")
    from heatpump_optimizer import coordinator as co
    saved_ensure = co._ensure_worker

    def no_worker():
        raise OSError("m1a: no worker")
    co._ensure_worker = no_worker
    try:
        await drive_events(hass, entry, "P5")
        await wait_for(lambda: solve_jobs(hass), 30)
        check("P5", "fallback_solve_in_flight_at_unload", len(solve_jobs(hass)))
        ok = await ha_unload_entry(integration, hass, entry)
        check("P5", "unload_ok", ok)
        # the in-process solve is not cancellable: what does it hold meanwhile?
        refs_by_phase["P5_inflight"] = live_refs_to(coords["P4"](), "P5") if coords["P4"]() else []
        check("P5", "refs_while_fallback_thread_runs", refs_by_phase["P5_inflight"])
        refs_by_phase["P5"] = await teardown_check(hass, coords["P4"], "P5")
    finally:
        co._ensure_worker = saved_ensure

    # P6: stored override carried across restore (a stop and a fresh hass), then resolved
    realloop.set_phase("P6")
    ok = await ha_setup_entry(integration, hass, entry)
    check("P6", "setup_ok", ok)
    check("P6", "first_cycle_completed", await wait_for(lambda: first_cycle_completed(entry.runtime_data), 60))
    coords["P6a"] = weakref.ref(entry.runtime_data)
    await settle(hass, 60)
    ret = dt_util.now() + timedelta(minutes=30)
    await entry.runtime_data.async_set_away(True, return_time=ret, refresh=False)
    check("P6", "override_set", entry.runtime_data.away_state.override_active)
    await settle(hass, 30)
    # Home Assistant stops: EVENT_HOMEASSISTANT_STOP, then each entry's async_shutdown (no unload).
    hass.bus.async_fire(EVENT_HOMEASSISTANT_STOP, {})
    ha_stop(hass)
    await settle(hass, 30)
    check("P6", "worker_stop_executor_ran", any(
        r.kind == "executor" and item_of(r) and "2001" in item_of(r) for r in realloop.REGISTRY))
    # the old process is gone: cancel whatever is left on its loop, drop the hass
    left = [r for r in realloop.REGISTRY if r.entry_tag in ("P1", "P2", "P3", "P4", "P5", "P6") and r.is_live()]
    check("P6", "live_at_stop", [(item_of(r) or r.site, r.kind) for r in left])
    for r in left:
        if r.kind in ("task", "bgtask"):
            r.obj.cancel()
        elif r.kind in ("timer", "interval") and r.obj is not None:
            r.obj.cancel()
            r.live = False
        else:
            r.live = False
    await asyncio.sleep(0.1)
    realloop.set_phase("P7")
    hass2 = RealLoopHass(loop, pool, integration)
    install_recorder(hass2)
    seed_states(hass2, indoor_ok=True)
    entry2 = RealEntry(data=entry_data(), options=dict(entry.options), entry_id=ENTRY_ID)
    realloop.stop(hass2, entry2)
    ok = await ha_setup_entry(integration, hass2, entry2)
    check("P7", "setup_ok", ok)
    check("P7", "first_cycle_completed", await wait_for(lambda: first_cycle_completed(entry2.runtime_data), 60))
    await settle(hass2, 30)
    check("P7", "override_restored", entry2.runtime_data.away_state.override_active)
    dt_util.freeze(ret + timedelta(minutes=1))
    try:
        await entry2.runtime_data.async_refresh()
        await settle(hass2, 30)
        check("P7", "override_resolved", not entry2.runtime_data.away_state.override_active)
        from homeassistant.helpers import storage
        import json
        raw = storage._DISK.get(f"heatpump_optimizer_{ENTRY_ID}_away")
        check("P7", "override_store_after_resolve", json.loads(raw) if raw else None)
    finally:
        dt_util.freeze(None)
    c7 = weakref.ref(entry2.runtime_data)
    ok = await ha_unload_entry(integration, hass2, entry2)
    check("P7", "unload_ok", ok)
    refs_by_phase["P7"] = await teardown_check(hass2, c7, "P7")
    prune_dead()
    gc.collect()
    check("P7", "coordinator_P7_in_grace_collected", c7() is None)
    if c7() is not None:
        check("P7", "coordinator_P7_referrers", holder_report(c7(), [hass, hass2], [entry, entry2]))
    for ph in ("P4",):
        check("P7", f"coordinator_{ph}_collected", coords[ph]() is None)
        if coords[ph]() is not None:
            check("P7", f"coordinator_{ph}_referrers", holder_report(coords[ph](), [hass, hass2], [entry, entry2]))
    await settle(hass2, 30)
    refs_by_phase["_gen"] = generation_report()
    pool.shutdown(wait=False, cancel_futures=True)
    return refs_by_phase


def main():
    t0 = time.monotonic()
    try:
        refs_by_phase = asyncio.run(run())
        crashed = None
    except BaseException as err:  # noqa: BLE001
        crashed = "".join(traceback.format_exception(err))
        refs_by_phase = {}
    wall = time.monotonic() - t0
    # ------------------------------------------------------------ report
    print("=== phase checks ===")
    for phase, name, value in PHASE_CHECKS:
        print(f"[{phase}] {name}: {value}")
    if crashed:
        print("CRASH\n" + crashed)
    errors = [r for r in LOGS.records if r.levelno >= logging.ERROR]
    warn = [r for r in LOGS.records if r.levelno == logging.WARNING]
    texcs = task_exceptions()
    print("=== ERROR logs ===")
    for r in errors[:40]:
        print(f"{r.name}: {r.msg[:300]}")
        if r.exc:
            print("   ", r.exc[-600:])
    print("=== WARNING logs (distinct) ===")
    for m in sorted({f"{r.name}: {r.msg[:200]}" for r in warn})[:60]:
        print(m)
    exc_any = [r for r in LOGS.records if r.exc]
    print("=== records carrying a traceback, any level (distinct) ===")
    for m in sorted({f"{logging.getLevelName(r.levelno)} {r.name}: {r.msg[:160]} | {r.exc.strip().splitlines()[-1][:160]}" for r in exc_any})[:40]:
        print(m)
    print("=== loop exception handler ===")
    for c in LOOP_ERRORS[:20]:
        print({k: (repr(v)[:300]) for k, v in c.items()})
    print("=== task exceptions ===")
    for s, e in texcs[:20]:
        print(s, e)
    # per item
    reached = {line: 0 for line, *_ in ITEMS}
    for rec in realloop.REGISTRY:
        it = item_of(rec)
        if it:
            reached[it] += 1
    leftover, after = refs_by_phase.pop("_gen", ([], []))
    left_n = {line: 0 for line, *_ in ITEMS}
    after_n = {line: 0 for line, *_ in ITEMS}
    contract_n = 0
    other_left, other_after = [], []
    for g, where, kind in leftover:
        if any(c in where for c in BY_CONTRACT):
            contract_n += 1
        elif where in left_n:
            left_n[where] += 1
        else:
            other_left.append((g, where, kind))
    for g, where, kind in after:
        if where in after_n:
            after_n[where] += 1
        else:
            other_after.append((g, where, kind))
    bad = {line: 0 for line, *_ in ITEMS}
    for ph, refs in refs_by_phase.items():
        if ph.endswith("_in_grace") or ph.endswith("_inflight"):
            continue
        for it, kind, tag, path in refs:
            if it in bad:
                bad[it] += 1
    print("=== per item ===")
    for line, *_ in ITEMS:
        print(f"ITEM\t{line}\treached={reached[line]}\tlive_refs_after_teardown={bad[line]}"
              f"\tlive_after_unload={left_n[line]}\tregistered_after_unload={after_n[line]}")
    other = [(ph, r) for ph, refs in refs_by_phase.items() for r in refs if r[0] not in bad]
    print("=== live refs at sites outside the item list ===")
    for ph, r in other:
        print(ph, r)
    print("=== generation leftovers outside the item list ===")
    for x in other_left:
        print("live", x)
    for x in other_after:
        print("after", x)
    print(f"RESULT gens_unloaded={sum(1 for i in GENS.values() if i['unload_end'])}")
    print(f"RESULT item_live_after_unload={sum(left_n.values())}")
    print(f"RESULT item_registered_after_unload={sum(after_n.values())}")
    print(f"RESULT other_live_after_unload={len(other_left)}")
    print(f"RESULT other_registered_after_unload={len(other_after)}")
    print(f"RESULT by_contract_live_after_unload={contract_n}")
    collected = [v for p, n, v in PHASE_CHECKS if n.startswith("coordinator_") and n.endswith("_collected")
                 and "in_grace" not in n]
    completed = [v for p, n, v in PHASE_CHECKS if "first_cycle_completed" in n]
    print(f"RESULT items_reached={sum(1 for v in reached.values() if v)} of {len(ITEMS)}")
    print(f"RESULT item_live_refs_after_teardown={sum(bad.values())}")
    print(f"RESULT other_live_refs_after_teardown={len(other)}")
    print(f"RESULT coordinators_not_collected={sum(1 for v in collected if not v)} of {len(collected)}")
    print(f"RESULT first_cycles_completed={sum(1 for v in completed if v)} of {len(completed)}")
    print(f"RESULT error_logs={len(errors)}")
    print(f"RESULT loop_exceptions={len(LOOP_ERRORS)}")
    print(f"RESULT traceback_logs_any_level={len(exc_any)}")
    print(f"RESULT task_exceptions={len(texcs)}")
    print(f"RESULT crashed={1 if crashed else 0}")
    print(f"RESULT perturbation={PERTURB or 'none'}")
    try:
        print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    except OSError:
        pass
    print(f"RESULT wall_s={wall:.1f} (provisional)")
    print("RESULT thread_factor=n/a (no timing RESULT is a finding metric)")
    print("RESULT swapins=n/a")


if __name__ == "__main__":
    main()
