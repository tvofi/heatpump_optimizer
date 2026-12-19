"""Real-loop lifecycle scaffolding for D1 M1 (seat s1, slice m1c). Imported by the harnesses
beside it; not a harness itself.

* ``RealHass(FakeHass)``: ``async_add_executor_job`` runs on a ``ThreadPoolExecutor`` from a real
  asyncio loop, ``async_create_task``/``async_create_background_task``/``async_run_hass_job``
  schedule real tasks (eager, as upstream), ``hass.loop`` is the running loop.
* ``homeassistant.helpers.event``'s trackers are replaced BEFORE the integration is imported:
  every registration is recorded in ``REG`` with its production call site (file:line of the
  caller), the action, and whether it was cancelled. ``async_call_later`` schedules a real
  ``loop.call_later``; ``async_track_time_interval`` is recorded and fired on demand
  (``fire_intervals``), its cadence (60 s and up) being longer than a harness run.
* ``RealConfigEntries``: ``async_reload`` really unloads and sets up (the entry manager's order,
  one at a time per entry, under a per-entry lock as upstream's ``setup_lock``).
* ``reaches(obj, target)``: bounded gc-referent search from a live object to the torn-down
  coordinator, not crossing hass, the entry, modules, classes or the live coordinator.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import gc
import inspect
import logging
import sys
import threading
import types
import weakref
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))

import homeassistant.helpers.event as _ev  # noqa: E402

PKG = os.path.join("custom_components", "heatpump_optimizer")


class Reg:
    __slots__ = ("kind", "entity_ids", "action", "site", "cancelled", "interval", "handle", "__weakref__")

    def __init__(self, kind, entity_ids, action, site, interval=None):
        self.kind, self.entity_ids, self.action, self.site = kind, entity_ids, action, site
        self.cancelled = False
        self.interval = interval
        self.handle = None

    def __repr__(self):
        return f"<{self.kind} {self.site} {'X' if self.cancelled else 'LIVE'}>"


REG: list[Reg] = []
#: Instrument control: registrations whose site contains this text get an unsubscribe that does
#: nothing, so a harness can show it sees a leak at that very site (sensitivity, per item).
KNOCKOUT = os.environ.get("RL_KNOCKOUT")


def _ko(r, fn):
    if KNOCKOUT and KNOCKOUT in r.site:
        return lambda: None
    return fn


def _site(depth=2):
    """The nearest caller frame inside the integration package, as ``file:line``."""
    f = sys._getframe(depth)
    while f is not None:
        fn = f.f_code.co_filename
        if PKG in fn:
            return f"{fn[fn.index(PKG):]}:{f.f_lineno}"
        f = f.f_back
    return "?"


def _check_cb(action):
    if not (getattr(action, "_hass_callback", False) or inspect.iscoroutinefunction(action)):
        raise TypeError(f"{action!r} is neither @callback nor a coroutine function")


def _run_action(hass, action, *args):
    """Upstream's HassJob dispatch: coroutine functions become tasks, callbacks run inline."""
    if inspect.iscoroutinefunction(action):
        return hass.async_create_task(action(*args))
    res = action(*args)
    if inspect.iscoroutine(res):
        return hass.async_create_task(res)
    return res


def async_track_state_change_event(hass, entity_ids, action):
    _check_cb(action)
    if isinstance(entity_ids, str):
        entity_ids = [entity_ids]
    r = Reg("state", list(entity_ids), action, _site())
    REG.append(r)

    def _unsub():
        r.cancelled = True
        r.action = None  # upstream drops the listener; a cancelled record must not hold it

    return _ko(r, _unsub)


def async_track_time_interval(hass, action, interval, *a, **k):
    r = Reg("interval", None, action, _site(), interval)
    REG.append(r)

    def _unsub():
        r.cancelled = True
        r.action = None

    return _ko(r, _unsub)


def async_call_later(hass, delay, action):
    _check_cb(action)
    r = Reg("timer", None, action, _site(), delay)
    REG.append(r)
    loop = asyncio.get_running_loop()
    secs = delay.total_seconds() if hasattr(delay, "total_seconds") else float(delay)

    def _fire():
        if r.cancelled:
            return
        r.cancelled = True
        r.action = None
        from homeassistant.util import dt as dt_util
        _run_action(hass, action, dt_util.utcnow())

    r.handle = loop.call_later(max(0.0, secs), _fire)

    def _cancel():
        r.cancelled = True
        r.action = None
        if r.handle is not None:
            r.handle.cancel()

    return _cancel


# Real Store writes and reads hop to the executor (``Store._async_write_data``); the stub's are
# synchronous, which no real unload's flush is. Model the hop so an unload step yields as it does.
import time as _time  # noqa: E402

from homeassistant.helpers import storage as _storage  # noqa: E402

_orig_save, _orig_load = _storage.Store.async_save, _storage.Store.async_load
IO_DELAY_S = float(os.environ.get("RL_IO_DELAY_S", "0.005"))


async def _hop():
    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, _time.sleep, IO_DELAY_S)


async def _save(self, data):
    await _orig_save(self, data)
    await _hop()


async def _load(self):
    await _hop()
    return await _orig_load(self)


_storage.Store.async_save = _save
_storage.Store.async_load = _load

_ev.async_track_state_change_event = async_track_state_change_event
_ev.async_track_time_interval = async_track_time_interval
_ev.async_call_later = async_call_later

from harness import (  # noqa: E402
    FakeConfigEntries, FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry,
)


class RealConfigEntries(FakeConfigEntries):
    def __init__(self, hass):
        super().__init__()
        self._hass = hass
        self.integration = None
        self.locks: dict[str, asyncio.Lock] = {}

    def lock(self, entry_id):
        return self.locks.setdefault(entry_id, asyncio.Lock())

    async def async_reload(self, entry_id):
        self.reloaded.append(entry_id)
        entry = self.async_get_entry(entry_id)
        async with self.lock(entry_id):
            await ha_unload_entry(self.integration, self._hass, entry)
            return await ha_setup_entry(self.integration, self._hass, entry)


class RealHass(FakeHass):
    def __init__(self, states=None, workers=4):
        super().__init__(states)
        self.loop = asyncio.get_running_loop()
        self.loop_thread_id = threading.get_ident()
        self.executor = ThreadPoolExecutor(workers, thread_name_prefix="hpo-exec")
        self.config_entries = RealConfigEntries(self)
        self.tasks: set[asyncio.Task] = set()
        self.futures: set[asyncio.Future] = set()
        self.task_errors: list[tuple[str, BaseException]] = []
        self.is_running = True
        self.state_listeners = []

    # --- tasks ---------------------------------------------------------
    def _track(self, task):
        self.tasks.add(task)

        def _done(t):
            self.tasks.discard(t)
            if t.cancelled():
                return
            exc = t.exception()
            if exc is not None:
                self.task_errors.append((t.get_name(), exc))

        task.add_done_callback(_done)
        return task

    def async_create_task(self, coro, name=None, eager_start=True):
        return self._track(asyncio.Task(coro, loop=self.loop, name=name, eager_start=eager_start))

    def async_create_background_task(self, target, name=None, eager_start=True):
        return self._track(asyncio.Task(target, loop=self.loop, name=name, eager_start=eager_start))

    def async_run_hass_job(self, job, *args, background=False, eager_start=True):
        res = job.target(*args)
        if inspect.iscoroutine(res):
            return self.async_create_task(res, eager_start=eager_start)
        return None

    # --- executor ------------------------------------------------------
    async def async_add_executor_job(self, func, *args):
        fut = self.loop.run_in_executor(self.executor, func, *args)
        self.futures.add(fut)
        fut.add_done_callback(self.futures.discard)
        return await fut

    async def async_add_import_executor_job(self, func, *args):
        self.import_jobs.append(func)
        return await self.async_add_executor_job(func, *args)

    # --- state machine -------------------------------------------------
    def set_state(self, entity_id, state):
        """Write a state and dispatch it to every live state listener on it."""
        old = self.states.get(entity_id)
        self.states.set(entity_id, state)
        ev = SimpleNamespace(data={"entity_id": entity_id, "old_state": old, "new_state": state})
        for r in list(REG):
            if r.kind == "state" and not r.cancelled and entity_id in r.entity_ids:
                _run_action(self, r.action, ev)

    def fire_intervals(self):
        from homeassistant.util import dt as dt_util
        now = dt_util.utcnow()
        for r in list(REG):
            if r.kind == "interval" and not r.cancelled:
                _run_action(self, r.action, now)


# --- reachability ---------------------------------------------------------

_STOP_TYPES = (types.ModuleType, type, types.FunctionType.__class__)


def _module_dict_ids():
    ids = set()
    for m in list(sys.modules.values()):
        d = getattr(m, "__dict__", None)
        if d is not None:
            ids.add(id(d))
    for lg in list(logging.Logger.manager.loggerDict.values()) + [logging.getLogger()]:
        ids.add(id(lg))
    return ids


def reaches(root, target, stop_ids, max_nodes=200000):
    """Whether ``target`` is reachable from ``root`` by gc referents, never entering ``stop_ids``;
    the path (type names) when it is."""
    tid = id(target)
    seen = set(stop_ids) | _module_dict_ids()
    frontier = [(root, (type(root).__name__,))]
    seen.add(id(root))
    n = 0
    while frontier and n < max_nodes:
        nxt = []
        for obj, path in frontier:
            for ref in gc.get_referents(obj):
                rid = id(ref)
                if rid == tid:
                    return path + (type(ref).__name__,)
                if rid in seen or isinstance(ref, (types.ModuleType, type, str, bytes, int, float)):
                    continue
                seen.add(rid)
                n += 1
                nxt.append((ref, path + (type(ref).__name__,)))
        frontier = nxt
    return None


def referrer_chain(target, stop_ids, depth=8):
    """One referrer chain from ``target`` upward (for the report), skipping frames and our lists."""
    chain = []
    obj = target
    seen = set(stop_ids) | _module_dict_ids()
    for _ in range(depth):
        refs = [r for r in gc.get_referrers(obj)
                if id(r) not in seen and not isinstance(r, types.FrameType) and r is not chain]
        if not refs:
            break
        r = refs[0]
        seen.add(id(r))
        desc = type(r).__name__
        if isinstance(r, dict):
            keys = [k for k, v in r.items() if v is obj][:2]
            desc += f"{keys}"
        elif isinstance(r, types.CellType):
            desc = "cell"
        elif isinstance(r, types.FunctionType):
            desc = f"function {r.__qualname__} ({r.__code__.co_filename.split('/')[-1]}:{r.__code__.co_firstlineno})"
        chain.append(desc)
        obj = r
    return chain


class LogCatch(logging.Handler):
    def __init__(self):
        super().__init__(logging.DEBUG)
        self.records = []

    def emit(self, record):
        # Only strings: a kept LogRecord's args would hold the coordinator alive.
        try:
            msg = record.getMessage()
        except Exception:  # noqa: BLE001
            msg = str(record.msg)
        self.records.append(SimpleNamespace(levelno=record.levelno, levelname=record.levelname,
                                            name=record.name, msg=str(record.msg), message=msg,
                                            exc=bool(record.exc_info)))


def _describe(holder, child):
    if isinstance(holder, dict):
        keys = [k for k, v in holder.items() if v is child][:1]
        if keys:
            return f"dict[{keys[0]!r:.60}]"
        if any(k is child for k in holder):
            return "dict(key)"
        return "dict"
    if isinstance(holder, types.CellType):
        return "cell"
    if isinstance(holder, types.FunctionType):
        return f"fn {holder.__qualname__}@{holder.__code__.co_filename.split('/')[-1]}:{holder.__code__.co_firstlineno}"
    if isinstance(holder, types.MethodType):
        return f"method {holder.__func__.__qualname__}"
    if isinstance(holder, (list, tuple, set)):
        return type(holder).__name__
    return type(holder).__name__


def retention_paths(target, roots, max_depth=14, max_paths=3):
    """Reverse BFS over gc.get_referrers from ``target`` to a module global or a named root.
    ``roots`` maps id -> label (hass, REG, loop ...). Returns up to ``max_paths`` paths, root first."""
    mods = {}
    for name, m in list(sys.modules.items()):
        d = getattr(m, "__dict__", None)
        if d is not None:
            mods[id(d)] = name
    internal = set()
    frontier = [(target, [])]
    internal.add(id(frontier))
    seen = {id(target)}
    found = []
    for _ in range(max_depth):
        nxt = []
        internal.add(id(nxt))
        for obj, path in frontier:
            refs = gc.get_referrers(obj)
            internal.add(id(refs))
            for r in refs:
                rid = id(r)
                if rid in seen or rid in internal or isinstance(r, types.FrameType):
                    continue
                if isinstance(r, list) and r and isinstance(r[0], tuple) and len(r[0]) == 2 and isinstance(r[0][1], list):
                    continue  # one of our own BFS lists
                seen.add(rid)
                step = _describe(r, obj)
                if rid in mods:
                    found.append(f"{mods[rid]}.{step.removeprefix('dict')} -> " + " -> ".join(reversed(path)))
                elif rid in roots:
                    found.append(f"{roots[rid]}.{step} -> " + " -> ".join(reversed(path)))
                else:
                    nxt.append((r, path + [step]))
                if len(found) >= max_paths:
                    return found
        del frontier
        frontier = nxt
    return found


def tail_results():
    """The contract's tail: thread_factor (process/thread CPU; deliberate executor and worker
    threads run, so it is structural here and every metric above is a count), load1, swapins."""
    import time as _t
    pt, tt = _t.process_time(), _t.thread_time()
    sw = "n/a"
    try:
        for line in open("/proc/vmstat"):
            if line.startswith("pswpin "):
                sw = line.split()[1]
    except OSError:
        pass
    print(f"RESULT thread_factor={pt / tt if tt else float('nan'):.2f} (structural: deliberate executor threads; counts only)")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={sw}")
