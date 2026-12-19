"""Real-loop Home Assistant fake for the D1 M1 lifecycle harness (seat s1, slice m1a).

Library module, imported by ``lifecycle_m1a.py``. Subclasses
``tests/harness.py:FakeHass`` so that:

* ``async_add_executor_job`` runs on a real ``ThreadPoolExecutor`` from a real
  asyncio loop (FakeHass runs it inline);
* ``async_create_task`` / ``async_create_background_task`` schedule a real
  ``asyncio.Task`` (FakeHass closes the coroutine);
* ``homeassistant.helpers.event``'s ``async_call_later``,
  ``async_track_time_interval`` and ``async_track_state_change_event`` are
  replaced, BEFORE the integration is imported, with versions that run on the
  loop (``loop.call_later``), fire on ``set_state`` and record each
  registration with its production call site and its cancellation;
* ``hass.bus`` fires ``async_listen_once`` listeners (FakeBus only records);
* the config entry's update listener is recorded and removable;
* platform forwarding really runs each platform's ``async_setup_entry``.

Every registration is a ``Rec(kind, site, ...)``; ``site`` is the first frame
under ``custom_components/heatpump_optimizer`` on the stack at registration,
as ``file:line qualname``. After an unload the harness asks which records are
still live and whether any of them reaches the torn-down coordinator.
"""
from __future__ import annotations

import asyncio
import gc
import inspect
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from types import SimpleNamespace

PKG = os.sep + os.path.join("custom_components", "heatpump_optimizer") + os.sep


class Rec:
    __slots__ = ("kind", "site", "target", "obj", "live", "fired", "entry_tag", "made_at", "__weakref__")

    def __init__(self, kind, site, target, obj=None, entry_tag=None):
        self.kind, self.site, self.target, self.obj = kind, site, target, obj
        self.live, self.fired, self.entry_tag = True, 0, entry_tag
        self.made_at = time.monotonic()

    def is_live(self) -> bool:
        if self.kind in ("task", "bgtask"):
            return self.obj is not None and not self.obj.done()
        if self.kind == "executor":
            return self.obj is not None and not self.obj.done()
        return self.live

    def __repr__(self):
        return f"<{self.kind} {self.site} live={self.is_live()} fired={self.fired}>"


REGISTRY: list[Rec] = []
_PHASE = {"tag": None}
import contextvars  # noqa: E402
#: The entry generation (one per async_setup_entry run) whose code registered a record:
#: set in the setup's and the unload's task context, inherited by every task, timer
#: and listener that code creates (listeners fire in the context they registered in).
GEN: contextvars.ContextVar = contextvars.ContextVar("m1a_gen", default=None)


def set_phase(tag):
    _PHASE["tag"] = tag


def _site(skip: int = 2) -> tuple[str, int, str]:
    f = sys._getframe(skip)
    while f is not None:
        fn = f.f_code.co_filename
        if PKG in fn:
            rel = fn[fn.index("custom_components"):]
            q = f.f_code.co_qualname.replace(".<locals>", "")
            return rel, f.f_lineno, q
        f = f.f_back
    return "?", 0, "?"


def _record(kind, target, obj=None, skip=3) -> Rec:
    rec = Rec(kind, _site(skip), target, obj, GEN.get())
    REGISTRY.append(rec)
    return rec


def _is_cb(action) -> bool:
    return getattr(action, "_hass_callback", False) or inspect.iscoroutinefunction(action)


# --------------------------------------------------------------------------
# Real event helpers, installed into the stub module before the integration
# is imported (the integration does ``from homeassistant.helpers.event import
# ...``, binding the names at import).
# --------------------------------------------------------------------------

def _run_action(hass, action, *args):
    if inspect.iscoroutinefunction(action):
        hass.async_create_task(action(*args))
    else:
        result = action(*args)
        if asyncio.iscoroutine(result):
            hass.async_create_task(result)


def async_call_later(hass, delay, action):
    if not _is_cb(action):
        raise TypeError(f"{action!r} is neither @callback nor a coroutine function")
    if hasattr(delay, "total_seconds"):
        delay = delay.total_seconds()
    rec = _record("timer", action)
    timers = getattr(hass, "timers", None)
    if timers is None:
        timers = hass.timers = []
    entry = [delay, action]
    timers.append(entry)

    def _fire():
        rec.live = False
        rec.fired += 1
        if entry in timers:
            timers.remove(entry)
        from homeassistant.util import dt as dt_util
        _run_action(hass, action, dt_util.utcnow())

    rec.obj = hass.loop.call_later(max(0.0, float(delay)), _fire)

    def _cancel():
        rec.live = False
        rec.obj.cancel()
        if entry in timers:
            timers.remove(entry)

    return _cancel


def async_track_time_interval(hass, action, interval, *a, **k):
    if not _is_cb(action):
        raise TypeError(f"{action!r} is neither @callback nor a coroutine function")
    seconds = interval.total_seconds() if hasattr(interval, "total_seconds") else float(interval)
    rec = _record("interval", action)

    def _fire():
        if not rec.live:
            return
        rec.fired += 1
        from homeassistant.util import dt as dt_util
        _run_action(hass, action, dt_util.utcnow())
        rec.obj = hass.loop.call_later(seconds, _fire)

    rec.obj = hass.loop.call_later(seconds, _fire)

    def _cancel():
        rec.live = False
        rec.obj.cancel()

    return _cancel


def async_track_state_change_event(hass, entity_ids, action):
    if not _is_cb(action):
        raise TypeError(f"{action!r} is neither @callback nor a coroutine function")
    if isinstance(entity_ids, str):
        entity_ids = [entity_ids]
    rec = _record("state", action)
    listeners = getattr(hass, "state_listeners", None)
    if listeners is None:
        listeners = hass.state_listeners = []
    ctx = contextvars.copy_context()

    def fire(*a):
        ctx.run(_run_action, hass, action, *a)
    fire._hass_callback = True
    entry = (list(entity_ids), fire)
    listeners.append(entry)
    rec.obj = entry

    def _unsub():
        rec.live = False
        if entry in listeners:
            listeners.remove(entry)

    return _unsub


def install_store_suspension():
    """Upstream's Store reads and writes on the executor, so each suspends the caller
    at least once; the stub's never suspends, which lets an eager task finish a load
    before the line after its spawn runs. One loop yield per call restores the order."""
    from homeassistant.helpers import storage
    if getattr(storage.Store, "_m1a_yield", False):
        return
    load, save = storage.Store.async_load, storage.Store.async_save

    async def async_load(self):
        await asyncio.sleep(0)
        return await load(self)

    async def async_save(self, data):
        await asyncio.sleep(0)
        return await save(self, data)

    storage.Store.async_load, storage.Store.async_save = async_load, async_save
    storage.Store._m1a_yield = True


def install_event_helpers():
    install_store_suspension()
    import homeassistant.helpers.event as ev
    ev.async_call_later = async_call_later
    ev.async_track_time_interval = async_track_time_interval
    ev.async_track_state_change_event = async_track_state_change_event


# --------------------------------------------------------------------------
# hass, bus, entry
# --------------------------------------------------------------------------

def build_classes():
    """The subclasses, built after ``tests/`` is importable."""
    from harness import FakeBus, FakeConfig, FakeConfigEntries, FakeEntry, FakeHass, FakeState

    class RealBus(FakeBus):
        def __init__(self, hass):
            super().__init__()
            self._hass = hass
            self.fired: list[tuple[str, dict]] = []
            self.recs: dict[int, Rec] = {}

        def async_listen_once(self, event_type, listener):
            rec = _record("bus_once", listener)
            rec.target = (listener, contextvars.copy_context())
            remove = super().async_listen_once(event_type, listener)
            self.recs[id(listener)] = rec
            rec.obj = (event_type, listener)

            def _remove():
                rec.live = False
                remove()

            return _remove

        def async_listen(self, event_type, listener, *a, **k):
            rec = _record("bus", listener)
            entry = (event_type, listener)
            self.listeners.append(entry)
            rec.obj = entry

            def _remove():
                rec.live = False
                if entry in self.listeners:
                    self.listeners.remove(entry)

            return _remove

        def async_fire(self, event_type, event_data=None, *a, **k):
            self.fired.append((event_type, dict(event_data or {})))
            event = SimpleNamespace(event_type=event_type, data=dict(event_data or {}))
            for kind, fn in list(self.listeners):
                if kind != event_type:
                    continue
                rec = self.recs.get(id(fn))
                ctx = None
                if rec is not None and rec.kind == "bus_once":
                    self.listeners.remove((kind, fn))
                    rec.live = False
                    rec.fired += 1
                    ctx = rec.target[1] if isinstance(rec.target, tuple) else None
                if ctx is not None:
                    ctx.run(_run_action, self._hass, fn, event)
                else:
                    _run_action(self._hass, fn, event)

    class RealConfig(FakeConfig):
        time_zone = "UTC"
        config_dir = "/nonexistent-config"

        def path(self, *parts):
            return os.path.join(self.config_dir, *parts)

    class RealConfigEntries(FakeConfigEntries):
        def __init__(self, hass, integration):
            super().__init__()
            self._hass = hass
            self._integration = integration
            self.platform_entities: dict[str, list] = {}

        async def async_forward_entry_setups(self, entry, platforms):
            import importlib
            ents = self.platform_entities.setdefault(entry.entry_id, [])
            for p in platforms:
                name = getattr(p, "value", str(p))
                mod = importlib.import_module(f"heatpump_optimizer.{name}")

                def add(entities, update_before_add=False):
                    for e in entities:
                        e.hass = self._hass
                        e.platform = SimpleNamespace(platform_name="heatpump_optimizer", domain=name)
                        ents.append(e)

                await mod.async_setup_entry(self._hass, entry, add)
            for e in list(ents):
                hook = getattr(e, "async_added_to_hass", None)
                if hook is not None:
                    await hook()

        async def async_unload_platforms(self, entry, platforms):
            for e in self.platform_entities.pop(entry.entry_id, []):
                hook = getattr(e, "async_will_remove_from_hass", None)
                if hook is not None:
                    await hook()
                for fn in e.__dict__.pop("on_remove", []):
                    fn()
            return True

        async def async_reload(self, entry_id):
            """``ConfigEntries.async_reload``: unload, then set up, one at a time."""
            from harness import ha_setup_entry, ha_unload_entry
            self.reloaded.append(entry_id)
            entry = self.async_get_entry(entry_id)
            ok = await ha_unload_entry(self._integration, self._hass, entry)
            if not ok:
                return False
            return await ha_setup_entry(self._integration, self._hass, entry)

        def async_update_entry(self, entry, options=None, **kwargs):
            changed = options is not None and dict(options) != dict(entry.options)
            super().async_update_entry(entry, options=options, **kwargs)
            if changed:
                for rec, listener in list(getattr(entry, "update_listeners", [])):
                    if rec.live:
                        self._hass.async_create_task(listener(self._hass, entry))

    class RealLoopHass(FakeHass):
        def __init__(self, loop, pool, integration, states=None):
            super().__init__(states)
            self.loop = loop
            self.pool = pool
            self.bus = RealBus(self)
            self.config = RealConfig()
            self.config_entries = RealConfigEntries(self, integration)
            self.is_running = True
            self.state = "RUNNING"
            self.executor_recs: list[Rec] = []
            self.thread_errors: list[str] = []

        def async_create_task(self, coro, name=None, eager_start=True):
            task = asyncio.Task(coro, loop=self.loop, name=name, eager_start=eager_start)
            rec = _record("task", getattr(coro, "__qualname__", str(coro)), task)
            return task

        def async_create_background_task(self, coro, name, eager_start=True):
            task = asyncio.Task(coro, loop=self.loop, name=name, eager_start=eager_start)
            _record("bgtask", f"{name}:{getattr(coro, '__qualname__', '')}", task)
            return task

        def async_run_hass_job(self, job, background=False):
            coro = job.target()
            if not asyncio.iscoroutine(coro):
                return None
            if background:
                return self.async_create_background_task(coro, "job")
            return self.async_create_task(coro)

        async def async_add_executor_job(self, func, *args):
            fut = self.loop.run_in_executor(self.pool, func, *args)
            rec = _record("executor", func, fut)
            rec.target = (func, args)
            self.executor_recs.append(rec)
            return await fut

        async def async_add_import_executor_job(self, func, *args):
            self.import_jobs.append(func)
            fut = self.loop.run_in_executor(self.pool, func, *args)
            _record("executor", func, fut)
            return await fut

        def set_state(self, entity_id, state):
            old = self.states.get(entity_id)
            self.states.set(entity_id, state)
            event = SimpleNamespace(data={"entity_id": entity_id, "old_state": old, "new_state": state})
            for ids, action in list(getattr(self, "state_listeners", [])):
                if entity_id in ids:
                    _run_action(self, action, event)

    class RealEntry(FakeEntry):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self.update_listeners: list = []

        def add_update_listener(self, listener):
            rec = _record("update_listener", listener, skip=3)
            pair = (rec, listener)
            self.update_listeners.append(pair)

            def _remove():
                rec.live = False
                if pair in self.update_listeners:
                    self.update_listeners.remove(pair)

            return _remove

    return RealLoopHass, RealEntry, FakeState


# --------------------------------------------------------------------------
# Reachability: does a live record reach the coordinator?
# --------------------------------------------------------------------------

def _module_dict_ids():
    return {id(m.__dict__) for m in list(sys.modules.values()) if m is not None and hasattr(m, "__dict__")}


STOP_IDS: set[int] = set()


def stop(*objs):
    """Objects the reachability walk never enters (the loop, hass, the entry, harness state)."""
    for o in objs:
        STOP_IDS.add(id(o))


def reaches(root, target, limit=300000, stop_ids=None) -> list | None:
    """A referent path from ``root`` to ``target`` (gc.get_referents BFS), or None.

    Never enters a module, a class, a module's globals dict, or an object in
    ``STOP_IDS``: everything reaches everything through those.
    """
    import types
    tid = id(target)
    blocked = _module_dict_ids() | STOP_IDS | set(stop_ids or ())
    blocked.discard(id(root))
    seen = {id(root)}
    frontier = [root]
    parents = {id(root): None}
    objs = {id(root): root}
    n = 0
    skip = (types.ModuleType, type)
    while frontier and n < limit:
        nxt = []
        for obj in frontier:
            for ref in gc.get_referents(obj):
                rid = id(ref)
                if rid in seen:
                    continue
                if rid == tid:
                    path = [ref, obj]
                    cur = id(obj)
                    while parents.get(cur) is not None:
                        cur = parents[cur]
                        path.append(objs[cur])
                    return list(reversed(path))
                seen.add(rid)
                if isinstance(ref, skip) or rid in blocked:
                    continue
                parents[rid] = id(obj)
                objs[rid] = ref
                nxt.append(ref)
                n += 1
        frontier = nxt
    return None


def holder_paths(target, roots, limit=400000) -> list[str]:
    """For each named root reaching ``target``, the path, described."""
    out = []
    for name, root in roots:
        path = reaches(root, target, limit)
        if path is not None:
            out.append(name + ": " + " -> ".join(describe(p) for p in path))
    return out


def referrer_chain(target, ignore_ids, depth=6) -> list[str]:
    """Fallback: the immediate referrers of ``target``, described."""
    gc.collect()
    return [describe(r) for r in gc.get_referrers(target) if id(r) not in ignore_ids][:12]


def describe(obj) -> str:
    t = type(obj).__name__
    if isinstance(obj, dict):
        keys = list(obj.keys())[:5]
        return f"dict(keys={keys!r})"[:160]
    if inspect.isframe(obj):
        return f"frame({obj.f_code.co_filename.split('/')[-1]}:{obj.f_lineno} {obj.f_code.co_qualname})"
    if inspect.iscoroutine(obj):
        return f"coroutine({obj.__qualname__})"
    if inspect.isfunction(obj):
        return f"function({obj.__qualname__} @{obj.__code__.co_filename.split('/')[-1]}:{obj.__code__.co_firstlineno})"
    if inspect.ismethod(obj):
        return f"method({obj.__func__.__qualname__})"
    if t == "cell":
        return "cell"
    if isinstance(obj, (list, tuple, set)):
        return f"{t}(len={len(obj)})"
    if hasattr(obj, "__class__") and hasattr(type(obj), "__module__"):
        return f"{type(obj).__module__}.{t}"
    return t
