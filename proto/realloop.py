"""D1 M1 real-loop lifecycle harness (slice m1b: enumerate.py d1-lifecycle lines 21-40).

Run:  cd <repo root> && PYTHONPATH=tests/hastub python3 <this file> [--quiet]
      (items read from items.txt beside this file, or $RL_ITEMS)
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, shared 4-core Linux box, CPython 3.14.7. ~25 s wall.

Real loop: a FakeHass subclass whose async_add_executor_job runs on a ThreadPoolExecutor
(jobs named _run_in_process / optimize_in_process can be parked to hold a solve "mid-solve"),
async_create_task / async_create_background_task schedule real eager tasks, and whose event
helpers (async_track_time_interval, async_call_later, async_track_state_change_event,
bus.async_listen_once/async_listen/async_fire, entry.add_update_listener) arm real loop timers
and record registration site and cancellation. Store loads/saves suspend, as a real Store's do.

Sequence: setup(is_running False) -> STARTED -> first full cycle -> fault/room/pump events ->
stored override (space boost + away) -> reload with a solve parked in the executor ->
first cycle of the new instance (override restored) -> unload with a solve parked ->
setup (before HA started) -> unload -> STARTED -> a setup failing after its listeners are armed
(HA 2026.12 runs only the on_unload callbacks) -> setup again -> clock +7 h, the override resolves
-> unload -> phase 6: early cut-off firing as the entry is disabled -> phase 7: HA stop.

Metrics (counts, exact):
  item[S] registered/live/refs: per registration site S (file:line of the first
    custom_components frame on the registering stack -- the key), registrations made there,
    those still live after the last unload (listener not removed, timer not cancelled, task or
    executor future not done, on_unload callback not run), and live ones whose callable or
    coroutine still reaches a torn-down coordinator (bounded gc.get_referents walk).
    Expected at baseline: live=0 refs=0 for all 20 items; registered>=1 for all 20.
  coord_alive_instN: 1 if instance N's coordinator survives gc.collect() after its unload.
    Baseline: 1 for N=1,2,3,5,6 (pump_arbiter.note_supply's SupplyWiring kept in the
    arbiter's WeakKeyDictionary value -- another slice's site, a lead), 0 for N=4.
    RL_ISOLATE_SUPPLY=1 (harness clears held.wiring at release_supply): 0 for N=1..4,
    N=5 then held only by off_restore's unload-grace record.
  first_cycle_ok_instN: the instance's first full cycle landed (optimization_status set,
    no refresh in flight). Baseline 1 for N=1,2,3,5,6,7.
  escaped / error_logs: exceptions out of tasks or the loop handler / ERROR log records. Baseline 0/0.
  race_switch_left_off (the finding's number): phase 6 -- after the disable's unload, the
    pump power switch reads off (1) or on (0). Key: the switch entity's state as the
    service handlers leave it. Baseline 1. Null RL_RACE_KIND=null (room below threshold): 0.
    RL_SAVE_DELAY=0 (a store save that does not wait for its write): 0.
  race_handback_undone_entities: entities whose last write after the unload's restore of
    them was an optimizer write. Baseline 1 (switch.hp).
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import concurrent.futures
import gc
import inspect
import logging
import sys
import tempfile
import threading
import time
import traceback
import types
import weakref
from datetime import timedelta
from types import SimpleNamespace

ROOT = os.getcwd()
sys.path[:0] = [os.path.join(ROOT, "tests"), os.path.join(ROOT, "custom_components")]
os.environ.setdefault("TMPDIR", tempfile.gettempdir())

QUIET = "--quiet" in sys.argv
PKG = os.sep + os.path.join("custom_components", "heatpump_optimizer") + os.sep


def log(*a):
    if not QUIET:
        print(*a, flush=True)


# ---------------------------------------------------------------- site attribution
def _site(skip_harness=True):
    f = sys._getframe(1)
    while f is not None:
        fn = f.f_code.co_filename
        if PKG in fn:
            rel = fn[fn.index("custom_components"):]
            return f"{rel}:{f.f_lineno}"
        f = f.f_back
    return "?"


# ---------------------------------------------------------------- registry of live registrations
class Reg:
    def __init__(self, kind, site, fn, extra=None):
        self.kind, self.site, self.fn, self.extra = kind, site, fn, extra
        self.live = True
        self.handle = None
        self.owner = CURRENT_INSTANCE[0]
        self.fn_name = getattr(fn, "__qualname__", repr(fn))
        self.fired = 0

    def kill(self):
        """Cancelled or spent: the harness drops its own reference to the callable."""
        self.live = False
        self.fn = None


REGS: list[Reg] = []
TASKS: list[dict] = []   # {site, task (None once done), inst, name, state}
FUTS: list[dict] = []    # {site, fut (None once done), inst, name}
ESCAPED: list[str] = []
CURRENT_INSTANCE = [0]


def _note_escape(what):
    ESCAPED.append(what)
    log("  ESCAPE:", what.splitlines()[0] if what else what)


def _call_action(hass, fn, *args):
    try:
        res = fn(*args)
    except Exception:
        _note_escape("callback raised: " + traceback.format_exc(limit=6))
        return
    if inspect.iscoroutine(res):
        hass.async_create_task(res)


import homeassistant.helpers.event as _ev  # noqa: E402
from homeassistant.core import callback as _callback  # noqa: E402,F401


def _refuse_plain(action):
    if not (getattr(action, "_hass_callback", False) or inspect.iscoroutinefunction(action)):
        raise TypeError(f"{action!r} is neither @callback nor a coroutine function")


def _track_time_interval(hass, action, interval, *a, **k):
    _refuse_plain(action)
    reg = Reg("interval", _site(), action, interval)
    REGS.append(reg)
    loop = asyncio.get_running_loop()
    secs = interval.total_seconds() if hasattr(interval, "total_seconds") else float(interval)
    secs = secs * TIME_SCALE[0]

    def _fire():
        if not reg.live:
            return
        reg.handle = loop.call_later(secs, _fire)
        reg.fired += 1
        from homeassistant.util import dt as dt_util
        _call_action(hass, reg.fn, dt_util.now())

    reg.handle = loop.call_later(secs, _fire)
    reg.fire_now = _fire
    del action

    def _cancel():
        if reg.handle is not None:
            reg.handle.cancel()
        reg.kill()
    return _cancel


def _call_later(hass, delay, action):
    _refuse_plain(action)
    reg = Reg("timer", _site(), action, delay)
    REGS.append(reg)
    loop = asyncio.get_running_loop()
    secs = delay.total_seconds() if hasattr(delay, "total_seconds") else float(delay)

    def _fire():
        if not reg.live:
            return
        fn = reg.fn
        reg.fired += 1
        reg.handle.cancel()
        reg.kill()
        from homeassistant.util import dt as dt_util
        _call_action(hass, fn, dt_util.now())

    reg.handle = loop.call_later(secs * TIME_SCALE[0], _fire)
    reg.fire_now = _fire
    del action

    def _cancel():
        reg.handle.cancel()
        reg.kill()
    return _cancel


def _track_state(hass, entity_ids, action, *a, **k):
    _refuse_plain(action)
    if isinstance(entity_ids, str):
        entity_ids = [entity_ids]
    reg = Reg("state", _site(), action, list(entity_ids))
    REGS.append(reg)
    del action

    def _unsub():
        reg.kill()
    return _unsub


TIME_SCALE = [1.0]   # real seconds per HA second for timers (intervals are minutes; kept long)
_ev.async_track_time_interval = _track_time_interval
_ev.async_call_later = _call_later
_ev.async_track_state_change_event = _track_state

from harness import FakeBus, FakeEntry, FakeHass, FakeState  # noqa: E402
from harness import ha_setup_entry, ha_unload_entry  # noqa: E402


class RealBus(FakeBus):
    def __init__(self, hass):
        super().__init__()
        self._hass = hass
        self.fired = []

    def async_listen_once(self, event_type, listener):
        reg = Reg("bus_once", _site(), listener, event_type)
        REGS.append(reg)
        del listener

        def _remove():
            reg.kill()
        return _remove

    def async_listen(self, event_type, listener, *a, **k):
        reg = Reg("bus", _site(), listener, event_type)
        REGS.append(reg)
        del listener

        def _remove():
            reg.kill()
        return _remove

    def async_fire(self, event_type, data=None, *a, **k):
        self.fired.append((event_type, data))
        ev = SimpleNamespace(event_type=event_type, data=dict(data or {}))
        for reg in [r for r in REGS if r.live and r.kind in ("bus_once", "bus") and r.extra == event_type]:
            fn = reg.fn
            reg.fired += 1
            if reg.kind == "bus_once":
                reg.kill()
            _call_action(self._hass, fn, ev)

    def listeners_for(self, event_type):
        return [r.fn for r in REGS if r.live and r.kind in ("bus_once", "bus") and r.extra == event_type]


class GateExecutor:
    """Executor jobs whose function is named in ``hold`` block until released."""

    def __init__(self):
        self.pool = concurrent.futures.ThreadPoolExecutor(max_workers=4, thread_name_prefix="hpo-exec")
        self.hold: set[str] = set()
        self.release = threading.Event()
        self.entered = threading.Event()
        self.release.set()

    def wrap(self, func):
        name = getattr(func, "__name__", repr(func))

        def run(*args):
            if name in self.hold:
                self.entered.set()
                self.release.wait(120)
            return func(*args)
        return run, name


class RealLoopHass(FakeHass):
    def __init__(self, states=None):
        super().__init__(states)
        self.bus = RealBus(self)
        self.loop = asyncio.get_running_loop()
        self.executor = GateExecutor()
        self.is_running = True
        self.state_listeners = []
        self.timers = []

    def _track(self, coro, name, eager_start, background):
        site = _site()
        rec = {"site": site, "task": None, "inst": CURRENT_INSTANCE[0], "name": name or "", "state": "pending",
               "bg": background}
        TASKS.append(rec)

        def _done(t, rec=rec):
            rec["task"] = None   # HA drops its strong reference at completion; so does the harness
            if t.cancelled():
                rec["state"] = "cancelled"
                return
            exc = t.exception()
            if exc is not None:
                rec["state"] = "raised"
                _note_escape(f"task from {rec['site']} ({rec['name']}) raised {type(exc).__name__}: {exc}\n"
                             + "".join(traceback.format_exception(exc, limit=8)))
            else:
                rec["state"] = "done"
        task = asyncio.Task(coro, loop=self.loop, name=name, eager_start=eager_start)
        if not task.done():
            rec["task"] = task
        task.add_done_callback(_done)
        return task

    def async_create_task(self, coro, name=None, eager_start=True):
        return self._track(coro, name, eager_start, False)

    def async_create_background_task(self, target, name, eager_start=True):
        return self._track(target, name, eager_start, True)

    async def async_add_executor_job(self, func, *args):
        site = _site()
        run, name = self.executor.wrap(func)
        fut = self.loop.run_in_executor(self.executor.pool, run, *args)
        rec = {"site": site, "fut": fut, "inst": CURRENT_INSTANCE[0], "name": name}
        FUTS.append(rec)
        fut.add_done_callback(lambda _f, rec=rec: rec.__setitem__("fut", None))
        return await fut

    async def async_add_import_executor_job(self, func, *args):
        self.import_jobs.append(func)
        return await self.async_add_executor_job(func, *args)

    def fire_state(self, entity_id, new_state):
        old = self.states.get(entity_id)
        self.states.set(entity_id, new_state)
        ev = SimpleNamespace(data={"entity_id": entity_id, "old_state": old, "new_state": new_state})
        for reg in [r for r in REGS if r.live and r.kind == "state" and entity_id in r.extra]:
            reg.fired += 1
            _call_action(self, reg.fn, ev)


class RealEntry(FakeEntry):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.on_unload_sites = []      # (site, ran flag holder)

    def add_update_listener(self, listener):
        reg = Reg("update_listener", _site(), listener)
        REGS.append(reg)
        del listener

        def _remove():
            reg.kill()
        return _remove

    def async_on_unload(self, func):
        site = _site()
        rec = {"site": site, "ran": False, "inst": CURRENT_INSTANCE[0], "fn_name": getattr(func, "__qualname__", repr(func))}
        self.on_unload_sites.append(rec)

        def _wrapped():
            rec["ran"] = True
            return func()
        _wrapped.__qualname__ = rec["fn_name"]
        self._on_unload.append(_wrapped)


# ---------------------------------------------------------------- reachability
_SKIP_TYPES = (types.ModuleType, type, types.FunctionType.__class__)


def reaches(obj, target, depth=7, budget=40000, stop=()):
    """Whether ``target`` is among obj's transitive gc referents (bounded)."""
    seen = {id(o) for o in stop}
    frontier = [obj]
    n = 0
    for _ in range(depth):
        nxt = []
        for o in frontier:
            for r in gc.get_referents(o):
                if r is target:
                    return True
                if id(r) in seen or isinstance(r, (types.ModuleType, type, str, bytes, int, float)):
                    continue
                seen.add(id(r))
                n += 1
                if n > budget:
                    return False
                nxt.append(r)
        frontier = nxt
    return False


def referrer_chain(target, max_depth=8, ignore=()):
    """A short path of referrers from a root-ish object to ``target``, for the report."""
    ignore_ids = {id(x) for x in ignore}
    ignore_ids.add(id(sys._getframe()))
    paths = [[target]]
    seen = {id(target)}
    for _ in range(max_depth):
        new = []
        for p in paths:
            for r in gc.get_referrers(p[-1]):
                if id(r) in seen or id(r) in ignore_ids or isinstance(r, types.FrameType):
                    continue
                if r is paths or r is p or r is new:
                    continue
                seen.add(id(r))
                q = p + [r]
                if isinstance(r, types.ModuleType) or (isinstance(r, dict) and r.get("__name__", "").startswith("heatpump_optimizer")):
                    return q
                new.append(q)
        paths = new[:200]
        if not paths:
            break
    return paths[0] if paths else []


def describe(o):
    if isinstance(o, dict):
        ks = list(o.keys())[:6]
        return f"dict(keys={ks!r})"
    if isinstance(o, types.ModuleType):
        return f"module {o.__name__}"
    if isinstance(o, types.FunctionType):
        return f"function {o.__qualname__} ({o.__code__.co_filename.split('custom_components/')[-1]}:{o.__code__.co_firstlineno})"
    if isinstance(o, types.CellType):
        return "cell"
    if isinstance(o, types.MethodType):
        return f"bound {o.__qualname__}"
    return type(o).__name__


# ---------------------------------------------------------------- logging capture
class _Cap(logging.Handler):
    def __init__(self):
        super().__init__(logging.WARNING)
        self.records = []

    def emit(self, record):
        try:
            msg = record.getMessage()
        except Exception:  # noqa: BLE001
            msg = str(record.msg)
        tb = None
        if record.exc_info:
            tb = "".join(traceback.format_exception(*record.exc_info, limit=6))
            record.exc_info = None   # never keep frames alive
        self.records.append((record.levelname, record.name, msg, tb, CURRENT_INSTANCE[0]))


CAP = _Cap()
logging.getLogger().addHandler(CAP)
logging.getLogger().setLevel(logging.WARNING)


# ---------------------------------------------------------------- scenario
from plants import _LC_DATA  # noqa: E402

DATA = dict(_LC_DATA)
DATA.update({
    "pump_duty_mode": os.environ.get("RL_DUTY", "control"),
    "heat_pump_fault_entity": "binary_sensor.hp_fault",
    "indoor_temp_entity": "sensor.indoor",
    "heat_pump_switch_entity": "switch.hp",
    "scenario_savings_enabled": True,
    "heat_pump_mode_entity": "select.hp_mode",
    "dhw_setpoint_entity": "number.dhw_sp",
    "space_setpoint_entity": "number.space_sp",
})
OPTIONS = {"debug_collect_enabled": True}


def seed_states(hass):
    from homeassistant.util import dt as dt_util
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(0.5 + 0.1 * (h % 4), 3)}
        for h in range(-2, 48)]}))
    t = dt_util.utcnow()
    hass.states.set("sensor.indoor", FakeState(os.environ.get("RL_INDOOR", "18.0"), last_updated=t, unit="°C"))
    hass.states.set("switch.hp", FakeState("on", last_updated=t - timedelta(hours=2)))
    hass.states.set("select.hp_mode", FakeState("heat", last_updated=t, attributes={"options": ["heat", "dhw", "heat_dhw", "off"]}))
    hass.states.set("number.dhw_sp", FakeState("50", last_updated=t, attributes={"min": 30, "max": 60, "step": 1}))
    hass.states.set("number.space_sp", FakeState("35", last_updated=t, attributes={"min": 20, "max": 55, "step": 0.5}))
    hass.states.set("binary_sensor.hp_fault", FakeState("off", last_updated=t))
    hass.states.set("weather.home", FakeState("cloudy", last_updated=t, attributes={"temperature": -10.0}))


async def drain(n=30, dt=0.02):
    for _ in range(n):
        await asyncio.sleep(dt)


async def wait_until(pred, timeout=60.0, step=0.05):
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout:
        if pred():
            return True
        await asyncio.sleep(step)
    return pred()


import heatpump_optimizer as integration  # noqa: E402

# Real Home Assistant's Store reads and writes off the loop: a load or a save
# always suspends. The in-memory stub never does, which under eager tasks
# changes which spawned load finishes before the constructor's next line.
import homeassistant.helpers.storage as _storage  # noqa: E402
_orig_load, _orig_save = _storage.Store.async_load, _storage.Store.async_save


async def _susp_load(self, *a, **k):
    await asyncio.sleep(0)
    return await _orig_load(self, *a, **k)


WRITES: list[dict] = []   # store saves attributed to the coordinator on the stack


def _coord_on_stack():
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _HC
    f = sys._getframe(2)
    while f is not None:
        for name in ("self", "coord", "coordinator", "owner"):
            v = f.f_locals.get(name)
            if isinstance(v, _HC):
                return v
        f = f.f_back
    return None


def _task_coord():
    """The coordinator a running task was spawned by (``_spawn`` tags it)."""
    t = asyncio.current_task()
    return SPAWN_OWNER.get(id(t)) if t is not None else None


async def _susp_save(self, *a, **k):
    c = _coord_on_stack()
    idx = None
    if c is not None:
        idx = next((i.idx for i in INSTANCES if i.ref is not None and i.ref() is c), None)
    else:
        idx = _task_coord()
    WRITES.append({"key": getattr(self, "key", "?"), "inst": idx, "released": bool(getattr(c, "_entry_released", False)) if c is not None else None,
                   "phase": CURRENT_INSTANCE[0], "t": time.monotonic()})
    await asyncio.sleep(SAVE_DELAY[0])
    return await _orig_save(self, *a, **k)


SAVE_DELAY = [0.0]   # the executor write's latency a real Store save waits out (phase 6 only)
SPAWN_OWNER: dict[int, int] = {}
SPAWNS: list[dict] = []
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _HCs
_orig_spawn = _HCs._spawn


def _rec_spawn(self, coro):
    idx = next((i.idx for i in INSTANCES if i.ref is not None and i.ref() is self), None)
    rec = {"inst": idx, "released": bool(getattr(self, "_entry_released", False)),
           "name": getattr(coro, "__qualname__", "?"), "phase": CURRENT_INSTANCE[0]}
    SPAWNS.append(rec)
    task = _orig_spawn(self, coro)
    if task is not None and idx is not None:
        SPAWN_OWNER[id(task)] = idx
    return task


_HCs._spawn = _rec_spawn
PENDING = [None]
_orig_init = _HCs.__init__


def _rec_init(self, *a, **k):
    inst = PENDING[0]
    if inst is not None and inst.ref is None:
        inst.ref = weakref.ref(self)
    _orig_init(self, *a, **k)


_HCs.__init__ = _rec_init

if os.environ.get("RL_STORE_SYNC") != "1":
    _storage.Store.async_load = _susp_load
    _storage.Store.async_save = _susp_save

if os.environ.get("RL_ISOLATE_SUPPLY") == "1":
    # Harness-side isolation only: clear the arbiter's kept SupplyWiring at its
    # release, so leaks behind that one (another slice's site) become visible.
    from heatpump_optimizer import pump_arbiter as _pa
    _orig_rs = _pa.release_supply

    def _rs(held):
        _orig_rs(held)
        held.wiring = None
    _pa.release_supply = _rs


if os.environ.get("RL_DEBUG_UPD") == "1":
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _HC
    _orig_upd = _HC._async_update_data
    _orig_run = _HC.async_run_optimization

    async def _upd(self):
        light = self._skip_solve_once
        log(f"    _async_update_data start light={light} mode={self._mode}")
        try:
            r = await _orig_upd(self)
            log(f"    _async_update_data end status={r.get('optimization_status') if isinstance(r, dict) else r}")
            return r
        except BaseException as e:
            log(f"    _async_update_data raised {type(e).__name__}: {e}")
            raise
    _HC._async_update_data = _upd

    async def _run(self, *a, **k):
        log("    async_run_optimization start")
        r = await _orig_run(self, *a, **k)
        log(f"    async_run_optimization -> {r!r}")
        return r
    _HC.async_run_optimization = _run


def boost_mod_held(c):
    from heatpump_optimizer import boost
    return boost.held_for(c)


def fire_timers(site_suffix):
    n = 0
    for r in list(REGS):
        if r.live and r.kind in ("timer",) and r.site.endswith(site_suffix):
            r.fire_now()
            n += 1
    return n


class Instance:
    def __init__(self, idx):
        self.idx = idx
        self.ref = None
        self.first_cycle_ok = False
        self.unload_ok = None
        self.alive_after = None
        self.chain = ""
        self.unloaded_at = None


INSTANCES: list[Instance] = []


async def setup_instance(hass, entry, idx):
    CURRENT_INSTANCE[0] = idx
    inst = Instance(idx)
    INSTANCES.append(inst)
    PENDING[0] = inst
    ok = await ha_setup_entry(integration, hass, entry)
    PENDING[0] = None
    coord = entry.runtime_data
    log(f"[inst{idx}] setup ok={ok} data={'set' if coord.data is not None else None}")
    return inst


def solve_tasks(idx):
    return [r for r in TASKS if r["inst"] == idx and r["name"].startswith("heatpump_optimizer_first_solve")]


def all_done(recs):
    return all(r["task"] is None for r in recs)


def solved(inst):
    """The instance's first full cycle has landed: no refresh in flight, a plan status."""
    c = coordinator_of(inst)
    if c is None or c.data is None:
        return False
    return c._refresh_task is None and c.data.get("optimization_status") not in (None, "not_run")


def status_of(inst):
    c = coordinator_of(inst)
    return None if c is None or c.data is None else c.data.get("optimization_status")


async def unload_instance(hass, entry, inst):
    CURRENT_INSTANCE[0] = -inst.idx  # registrations during unload are attributed apart
    try:
        inst.unload_ok = await ha_unload_entry(integration, hass, entry)
    except Exception:
        _note_escape("unload raised: " + traceback.format_exc(limit=8))
        inst.unload_ok = False
    inst.unloaded_at = time.monotonic()
    log(f"[inst{inst.idx}] unload ok={inst.unload_ok} state={entry.state}")


def coordinator_of(inst):
    return inst.ref() if inst.ref else None


async def full_refresh(coord, label):
    """Run one full cycle (not the light one) and report success."""
    await coord.async_refresh()
    ok = bool(coord.last_update_success and coord.data is not None)
    log(f"  {label}: last_update_success={coord.last_update_success} exc={coord.last_exception!r}")
    return ok


async def main():
    hass = RealLoopHass()
    hass.is_running = False     # first start: the started-event arm of scenario_offer
    seed_states(hass)
    entry = RealEntry(data=DATA, options=OPTIONS)
    gate = hass.executor

    # ---- 1. setup -> first refresh (the deferred first solve completes)
    i1 = await setup_instance(hass, entry, 1)
    hass.is_running = True
    hass.bus.async_fire("homeassistant_started")
    ok = await wait_until(lambda: all_done(solve_tasks(1)) and solved(i1), 300)
    c1 = coordinator_of(i1)
    i1.first_cycle_ok = bool(ok and c1.last_update_success and c1.data is not None)
    log(f"[inst1] first solve done={ok} success={c1.last_update_success} exc={c1.last_exception!r} "
        f"result={getattr(c1, '_optimization_result', 'NA') is not None} futs={[r['name'] for r in FUTS]} "
        f"solve_tasks={[(r['name'], r['state']) for r in solve_tasks(1)]}")
    log("  data:", {k: c1.data.get(k) for k in list(c1.data)[:0]} , sorted(k for k in c1.data if 'status' in k or 'solve' in k or 'plan' in k)[:40])
    log("  status:", {k: c1.data.get(k) for k in c1.data if 'status' in k or k.endswith('_reason')})
    from heatpump_optimizer import solve_gate as _sg
    log("  mode:", c1._mode, "gate reason:", _sg.gate_for(c1).reason, "refresh_requests:", c1.refresh_requests)
    # A fault-flag change and a room reading: the listeners those sites armed fire for real.
    from homeassistant.util import dt as dt_util
    hass.fire_state("binary_sensor.hp_fault", FakeState("on", last_updated=dt_util.utcnow()))
    hass.fire_state("binary_sensor.hp_fault", FakeState("off", last_updated=dt_util.utcnow()))
    hass.fire_state("sensor.indoor", FakeState("24.5", last_updated=dt_util.utcnow(), unit="°C"))
    await drain()
    from heatpump_optimizer import early_cutoff as ec_mod
    from heatpump_optimizer import pump_arbiter as pa_mod
    log(f"[inst1] early cut-off held={ec_mod.state_for(c1).last_held} count={ec_mod.state_for(c1).count}")
    _inp = c1.arbiter_inputs()
    _now = dt_util.now()
    log(f"  cutoff exempt={ec_mod._exempt(_inp, boost_mod_held(c1), _now)} threshold={ec_mod.threshold(_inp, _now):.2f} "
        f"action_on={(_inp.action or {}).get('heat_pump_on')} duty={pa_mod.step_duty(_inp.plan, _now) if _inp.plan else None} "
        f"guard={ec_mod._cycle_guard(_inp, ec_mod.state_for(c1), _now)}")
    # A pump-side entity the arbiter watches changes: its listener schedules a pass.
    hass.fire_state("number.space_sp", FakeState("36", last_updated=dt_util.utcnow(),
                                                  attributes={"min": 20, "max": 55, "step": 0.5}))
    await drain()
    for r in REGS:
        if r.kind == "state":
            log(f"  state reg {r.site} live={r.live} ents={r.extra} fired={r.fired}")
    # The fault record's deferred save: a change inside SAVE_MIN_S arms the timer; fire it.
    hass.fire_state("binary_sensor.hp_fault", FakeState("on", last_updated=dt_util.utcnow()))
    await drain(5)
    RES["fault_timer_fired"] = fire_timers("fault_log.py:281")
    await drain()
    # Arm it once more and leave it armed across the reload below.
    hass.fire_state("binary_sensor.hp_fault", FakeState("off", last_updated=dt_util.utcnow()))
    await drain(5)

    # ---- stored override: a space boost and an away override, persisted on inst1
    from heatpump_optimizer import boost as boost_mod
    await boost_mod.set_channel(c1, "space", True, duration=timedelta(hours=2))
    ret = dt_util.now() + timedelta(hours=3)
    await c1.async_set_away(True, ret)
    await drain()
    boost_before = boost_mod.held_for(c1).active("space", dt_util.now())
    log(f"[inst1] boost held={boost_before} away={c1.away_state.override_active}")
    del c1

    # ---- 2. reload mid-solve: a full refresh parked in the executor, then unload + setup
    gate.hold = {"_run_in_process", "optimize_in_process"}
    gate.release.clear(); gate.entered.clear()
    c1 = coordinator_of(i1)
    refresh1 = hass.async_create_task(c1.async_refresh(), name="rl_refresh_inst1")
    del c1
    entered = await wait_until(gate.entered.is_set, 120)
    log(f"[inst1] parked mid-solve={entered}")
    await unload_instance(hass, entry, i1)
    i2 = await setup_instance(hass, entry, 2)
    gate.release.set()
    await wait_until(lambda: refresh1.done(), 120)
    del refresh1
    ok = await wait_until(lambda: all_done(solve_tasks(2)) and solved(i2), 300)
    log(f"[inst2] first full cycle status={status_of(i2)}")
    c2 = coordinator_of(i2)
    i2.first_cycle_ok = bool(ok and c2.last_update_success and c2.data is not None)
    held2 = boost_mod.held_for(c2)
    RES["override_restored_boost"] = int(held2.active("space", dt_util.now()))
    RES["override_restored_away"] = int(bool(c2.away_state.override_active))
    log(f"[inst2] first solve ok={i2.first_cycle_ok} away restored={c2.away_state.override_active}")
    del c2, held2
    await drain()

    # ---- 3. unload mid-solve
    gate.hold = {"_run_in_process", "optimize_in_process"}
    gate.release.clear(); gate.entered.clear()
    c2 = coordinator_of(i2)
    refresh2 = hass.async_create_task(c2.async_refresh(), name="rl_refresh_inst2")
    del c2
    entered = await wait_until(gate.entered.is_set, 120)
    log(f"[inst2] parked mid-solve={entered}")
    await unload_instance(hass, entry, i2)
    gate.release.set()
    await wait_until(lambda: refresh2.done(), 120)
    del refresh2
    await drain()

    # ---- 4. setup again; first cycle; then the override resolves
    gate.hold = set()
    hass.is_running = False   # a setup before Home Assistant has started, unloaded before it does
    i3 = await setup_instance(hass, entry, 3)
    hass.is_running = True
    ok = await wait_until(lambda: all_done(solve_tasks(3)) and solved(i3), 300)
    log(f"[inst3] first full cycle status={status_of(i3)}")
    c3 = coordinator_of(i3)
    i3.first_cycle_ok = bool(ok and c3.last_update_success and c3.data is not None)
    RES["override_after_setup3_away"] = int(bool(c3.away_state.override_active))
    RES["override_after_setup3_boost"] = int(boost_mod.held_for(c3).active("space", dt_util.now()))
    del c3
    await drain()
    await unload_instance(hass, entry, i3)
    await drain(20)
    before = sum(1 for r in TASKS if r["site"].endswith("scenario_offer.py:329"))
    hass.bus.async_fire("homeassistant_started")
    await drain(5)
    RES["started_after_unload_offer_tasks"] = sum(1 for r in TASKS if r["site"].endswith("scenario_offer.py:329")) - before

    # ---- 5. a setup that fails after the listeners are armed (HA 2026.12 runs
    # only the on_unload callbacks, never async_unload_entry), then setup again.
    from homeassistant.config_entries import ConfigEntryState
    from harness import _process_on_unload
    CURRENT_INSTANCE[0] = 4
    i4 = Instance(4)
    INSTANCES.append(i4)
    PENDING[0] = i4
    orig_fwd = hass.config_entries.async_forward_entry_setups
    captured = {}

    async def _boom(entry_, platforms):
        captured["c"] = weakref.ref(entry_.runtime_data)
        raise RuntimeError("platform import failed (harness)")
    hass.config_entries.async_forward_entry_setups = _boom
    entry.state = ConfigEntryState.SETUP_IN_PROGRESS
    try:
        await integration.async_setup_entry(hass, entry)
    except RuntimeError:
        await _process_on_unload(entry)
        entry.state = ConfigEntryState.SETUP_ERROR
        if hasattr(entry, "runtime_data"):
            delattr(entry, "runtime_data")
    hass.config_entries.async_forward_entry_setups = orig_fwd
    PENDING[0] = None
    i4.unloaded_at = time.monotonic()
    log(f"[inst4] failed setup state={entry.state}")
    await drain(20)
    i5 = await setup_instance(hass, entry, 5)
    ok = await wait_until(lambda: all_done(solve_tasks(5)) and solved(i5), 300)
    log(f"[inst5] first full cycle status={status_of(i5)}")
    c5 = coordinator_of(i5)
    i5.first_cycle_ok = bool(ok and c5.last_update_success and c5.data is not None)
    RES["override_after_failed_setup_away"] = int(bool(c5.away_state.override_active))
    # The override resolves: the clock passes its end (last, so no store is
    # written under a future clock before a later load reads it back).
    from homeassistant.util import dt as dtu
    dtu.freeze(dtu.utcnow() + timedelta(hours=7))
    seed_states(hass)
    await full_refresh(c5, "inst5 after the override's end")
    RES["override_resolved_away"] = int(not c5.away_state.override_active)
    RES["override_resolved_boost"] = int(not boost_mod.held_for(c5).active("space", dtu.now()))
    del c5
    await unload_instance(hass, entry, i5)
    await drain(50)
    dtu.freeze(None)
    seed_states(hass)
    await drain(5)

    # ---- 6. the early cut-off's switch-off task (early_cutoff.py:345) racing an
    # unload. A real switch answers its service call after a while, and a real
    # Store save suspends for the executor write; the unload is the entry
    # manager's (a disable: final=True), not a direct call out of order.
    if os.environ.get("RL_SKIP_RACE") != "1":
        await race_phase(hass, entry)

    # ---- 7. Home Assistant stops with an entry loaded: the stop listeners
    # (coordinator.py:2004, fault_log.py:317) run; no unload follows (ha_stop).
    if os.environ.get("RL_SKIP_STOP") == "1":
        return hass, entry
    i7 = await setup_instance(hass, entry, 7)
    ok = await wait_until(lambda: all_done(solve_tasks(7)) and solved(i7), 300)
    i7.first_cycle_ok = bool(ok)
    from heatpump_optimizer import fault_log
    hass.bus.async_fire("homeassistant_stop")
    await drain(40)
    from harness import ha_stop
    ha_stop(hass)
    rec = fault_log._RECORDS.get(entry)
    RES["stop_fault_record_closed"] = int(bool(rec is not None and rec.closed))
    RES["stop_listeners_live"] = sum(1 for r in REGS if r.live and r.kind == "bus_once" and r.extra == "homeassistant_stop")
    i7.alive_after = None
    return hass, entry


SWITCH_LOG: list[tuple[float, str, str]] = []


def install_switch_services(hass, delay):
    async def _handler(call):
        ent = call.data["entity_id"]
        ent = ent[0] if isinstance(ent, list) else ent
        SWITCH_LOG.append((time.monotonic(), call.service, ent))
        await asyncio.sleep(delay)
        new = "on" if call.service == "turn_on" else "off"
        old = hass.states.get(ent)
        if old is not None and old.state == new:
            return None   # an unchanged state keeps its stamps, as Home Assistant's does
        from homeassistant.util import dt as dt_util
        hass.states.set(ent, FakeState(new, last_updated=dt_util.utcnow()))
        return None
    for svc in ("turn_on", "turn_off"):
        hass.services.async_register("switch", svc, _handler)

    async def _setter(call):
        ent = call.data.get("entity_id")
        ent = ent[0] if isinstance(ent, list) else ent
        await asyncio.sleep(delay)
        val = call.data.get("value", call.data.get("option"))
        old = hass.states.get(ent)
        if old is not None and val is not None and str(old.state) != str(val):
            from homeassistant.util import dt as dt_util
            hass.states.set(ent, FakeState(str(val), last_updated=dt_util.utcnow(), attributes=dict(old.attributes)))
    hass.services.async_register("number", "set_value", _setter)
    hass.services.async_register("select", "select_option", _setter)
    if not getattr(hass.services, "_rl_wrapped", False):
        orig_call = hass.services.async_call

        async def _logged(domain, service, data=None, *a, **k):
            ent = (data or {}).get("entity_id")
            ent = ent[0] if isinstance(ent, list) else ent
            restore = False
            f = sys._getframe(1)
            while f is not None:
                if f.f_code.co_filename.endswith("off_restore.py"):
                    restore = True
                    break
                f = f.f_back
            CALLS.append({"t": time.monotonic(), "domain": domain, "service": service, "entity": ent,
                          "restore": restore, "unloading": UNLOADING[0], "value": (data or {}).get("value", (data or {}).get("option"))})
            return await orig_call(domain, service, data, *a, **k)
        hass.services.async_call = _logged
        hass.services._rl_wrapped = True


CALLS: list[dict] = []
UNLOADING = [False]


async def race_phase(hass, entry):
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import off_restore, pump_arbiter
    delay = float(os.environ.get("RL_SWITCH_DELAY", "0.05"))
    install_switch_services(hass, delay)
    # The default install: no debug collection. Platform unload yields to the
    # loop while entities are removed, as Home Assistant's does.
    entry.options = {}
    orig_unload_platforms = hass.config_entries.async_unload_platforms

    async def _unload_platforms(entry_, platforms):
        for _ in range(3):
            await asyncio.sleep(0)
        return await orig_unload_platforms(entry_, platforms)
    hass.config_entries.async_unload_platforms = _unload_platforms
    # A fresh install's record: no supply restore armed yet (the first cut arms it).
    off_restore._RECORDS.pop(entry, None)
    import homeassistant.helpers.storage as st
    st._DISK.pop(f"heatpump_optimizer_{entry.entry_id}_off_restore", None)
    i6 = await setup_instance(hass, entry, 6)
    ok = await wait_until(lambda: all_done(solve_tasks(6)) and solved(i6), 300)
    log(f"[inst6] first full cycle status={status_of(i6)}")
    c6 = coordinator_of(i6)
    i6.first_cycle_ok = bool(ok and c6.last_update_success and c6.data is not None)
    await drain(10)
    held = off_restore._RECORDS.get(entry)
    RES["race_supply_armed_before"] = int(bool(held and pump_arbiter.SUPPLY in held.armed))
    log(f"[inst6] switch={hass.states.get('switch.hp').state} armed_before={RES['race_supply_armed_before']}")
    del c6
    SWITCH_LOG.clear()
    CALLS.clear()
    SAVE_DELAY[0] = float(os.environ.get("RL_SAVE_DELAY", "0.01"))
    # The room passes the cut-off threshold (or, the null arm, stays below it; or a
    # pump entity the arbiter watches changes); the entry is disabled in the same moment.
    kind = os.environ.get("RL_RACE_KIND", "cutoff")
    if kind == "cutoff":
        hass.fire_state("sensor.indoor", FakeState("24.5", last_updated=dt_util.utcnow(), unit="°C"))
    elif kind == "null":
        hass.fire_state("sensor.indoor", FakeState("19.0", last_updated=dt_util.utcnow(), unit="°C"))
    elif kind == "arbiter":
        old = hass.states.get("number.dhw_sp")
        hass.fire_state("number.dhw_sp", FakeState("44", last_updated=dt_util.utcnow(), attributes=dict(old.attributes)))
    entry.disabled_by = None if os.environ.get("RL_RACE_FINAL") == "0" else "user"
    UNLOADING[0] = True
    await unload_instance(hass, entry, i6)
    await drain(40)
    SAVE_DELAY[0] = 0.0
    entry.disabled_by = None
    entry.options = dict(OPTIONS)
    hass.config_entries.async_unload_platforms = orig_unload_platforms
    held = off_restore._RECORDS.get(entry)
    RES["race_switch_calls"] = len(SWITCH_LOG)
    log("  switch calls after the room event:", [(round(t - SWITCH_LOG[0][0], 3), sv) for t, sv, _e in SWITCH_LOG] if SWITCH_LOG else [])
    RES["race_switch_left_off"] = int(hass.states.get("switch.hp").state == "off")
    RES["race_supply_armed_after"] = int(bool(held and pump_arbiter.SUPPLY in held.armed))
    RES["race_cut_issued"] = int(any(sv == "turn_off" for _t, sv, _e in SWITCH_LOG))
    UNLOADING[0] = False
    # Per written entity: the restore wrote it in this unload, and an optimizer
    # write landed on it after that restore (the hand-back undone).
    undone = 0
    for ent in sorted({c["entity"] for c in CALLS}):
        seq = [c for c in CALLS if c["entity"] == ent]
        log("  calls", ent, [(round(c["t"] - CALLS[0]["t"], 3), c["service"], c["value"], "R" if c["restore"] else "W") for c in seq])
        ridx = [i for i, c in enumerate(seq) if c["restore"]]
        if ridx and any(not c["restore"] for c in seq[ridx[-1] + 1:]):
            undone += 1
    RES["race_handback_undone_entities"] = undone


RES: dict = {}


def analyse(hass, entry):
    gc.collect()
    for inst in INSTANCES:
        if inst.idx == 7:
            continue
        c = coordinator_of(inst)
        inst.alive_after = c is not None
        if c is not None:
            ch = referrer_chain(c, ignore=(INSTANCES, inst))
            inst.chain = " <- ".join(describe(o) for o in ch[1:])
        del c
    # per-site live/referencing counts after the final unload
    coords = [coordinator_of(i) for i in INSTANCES if i.idx != 7]
    coords = [c for c in coords if c is not None]
    per_site: dict[str, dict] = {}

    def bump(site, key, n=1):
        d = per_site.setdefault(site, {"registered": 0, "live": 0, "refs_old": 0})
        d[key] += n

    stop = (hass, hass.states, hass.data)
    # Instance 7 is still loaded when Home Assistant stops (no unload follows a
    # stop), so its registrations are not counted against the unload.
    for r in REGS:
        if abs(r.owner) == 7:
            continue
        bump(r.site, "registered")
        if r.live:
            bump(r.site, "live")
        if coords and any(reaches(r.fn, c, stop=stop) for c in coords):
            bump(r.site, "refs_old")
    for r in TASKS:
        if abs(r["inst"]) == 7:
            continue
        bump(r["site"], "registered")
        t = r["task"]
        if t is not None and not t.done():
            bump(r["site"], "live")
            if coords and any(reaches(t.get_coro(), c, stop=stop) for c in coords):
                bump(r["site"], "refs_old")
    for r in FUTS:
        if abs(r["inst"]) == 7:
            continue
        bump(r["site"], "registered")
        if r["fut"] is not None and not r["fut"].done():
            bump(r["site"], "live")
    for rec in entry.on_unload_sites:
        if abs(rec["inst"]) == 7:
            continue
        bump(rec["site"], "registered")
        if not rec["ran"]:
            bump(rec["site"], "live")
    del coords
    return per_site


if __name__ == "__main__":
    loop = asyncio.new_event_loop()

    def _handler(lp, ctx):
        exc = ctx.get("exception")
        _note_escape("loop handler: " + ctx.get("message", "") + (f" {type(exc).__name__}: {exc}" if exc else ""))
    loop.set_exception_handler(_handler)
    asyncio.set_event_loop(loop)
    hass, entry = loop.run_until_complete(main())
    per_site = analyse(hass, entry)
    items = []
    items_file = os.environ.get("RL_ITEMS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "items.txt"))
    if items_file and os.path.exists(items_file):
        items = [ln.rstrip("\n") for ln in open(items_file) if ln.strip()]
    for inst in INSTANCES:
        if inst.idx == 7:
            print(f"RESULT first_cycle_ok_inst7={int(inst.first_cycle_ok)}")
            continue
        print(f"RESULT coord_alive_inst{inst.idx}={int(bool(inst.alive_after))}")
        print(f"RESULT first_cycle_ok_inst{inst.idx}={int(inst.first_cycle_ok)}")
        if inst.alive_after:
            print(f"  chain inst{inst.idx}: {inst.chain}")
    for k, v in RES.items():
        print(f"RESULT {k}={v}")
    late = [w for w in WRITES if w["inst"] is not None and INSTANCES[w["inst"] - 1].unloaded_at is not None
            and w["t"] > INSTANCES[w["inst"] - 1].unloaded_at]
    print(f"RESULT store_writes_total={len(WRITES)}")
    print(f"RESULT store_writes_after_own_unload={len(late)}")
    for w in late[:20]:
        print("  late write:", w)
    unattributed = [w for w in WRITES if w["inst"] is None]
    print(f"RESULT store_writes_unattributed={len(unattributed)}")
    post = [r for r in SPAWNS if r["released"]]
    print(f"RESULT spawns_total={len(SPAWNS)}")
    print(f"RESULT spawns_after_release={len(post)}")
    for r in post[:20]:
        print("  post-release spawn:", r)
    print(f"RESULT escaped={len(ESCAPED)}")
    for e in ESCAPED:
        print("  escaped:", e.splitlines()[0][:300])
    errs = [r for r in CAP.records if r[0] in ("ERROR", "CRITICAL")]
    print(f"RESULT error_logs={len(errs)}")
    for r in errs[:20]:
        print("  error log:", r[4], r[1], r[2][:240], ("TB:" + r[3].splitlines()[-1]) if r[3] else "")
    warns = [r for r in CAP.records if r[0] == "WARNING"]
    print(f"RESULT warning_logs={len(warns)}")
    for r in warns[:30]:
        print("  warning:", r[4], r[1], r[2][:200])
    for site in sorted(per_site):
        d = per_site[site]
        print(f"SITE {site} registered={d['registered']} live_after_unload={d['live']} refs_torn_coordinator={d['refs_old']}")
    for it in items:
        parts = it.split()
        site = parts[1]
        d = per_site.get(site, {"registered": 0, "live": 0, "refs_old": 0})
        print(f"RESULT item[{site}]registered={d['registered']} live={d['live']} refs={d['refs_old']}")
    loop.run_until_complete(asyncio.sleep(0))
    hass.executor.pool.shutdown(wait=False, cancel_futures=True)
    os._exit(0)
