"""Real-loop rig for audit round 13, D1-s1 (steps M1 and M4). Not a harness: the h*.py beside it import it.

FakeHass on a real asyncio loop: executor jobs run in a ThreadPoolExecutor, tasks are scheduled (eager, as
upstream), timers are real, every registration of `enumerate.py d1-lifecycle` is recorded with its census line
and struck when its remover runs or its task ends.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast, asyncio, functools, gc, inspect, logging, sys, time, warnings, weakref
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(os.environ.get("HPO_TREE") or Path.cwd())  # HPO_TREE: another export of the same baseline
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tests/hastub"), str(ROOT / "custom_components")]
import homeassistant.helpers.event as ev

PKG = "custom_components/heatpump_optimizer"
CALLS = {"async_call_later", "async_on_unload", "async_create_task", "async_create_background_task",
         "async_add_executor_job", "async_listen", "async_listen_once", "add_update_listener"}


def _census():
    """{(file, call): [(first line, last line)]}, the enumerator's own rule over the same package."""
    out = {}
    for p in sorted((ROOT / PKG).glob("*.py")):
        if p.name.startswith("._"):
            continue
        for n in ast.walk(ast.parse(p.read_text())):
            if isinstance(n, ast.Call):
                k = getattr(n.func, "attr", None) or getattr(n.func, "id", "")
                if k.startswith("async_track_") or k in CALLS:
                    out.setdefault((p.name, k), []).append((n.lineno, n.end_lineno))
    return out


CENSUS = _census()
ALL = sorted(f"{k} {f}:{a}" for (f, k), spans in CENSUS.items() for a, _ in spans)


class Reg:
    def __init__(self):
        self.seen, self.live = Counter(), {}
        self._n = 0

    def site(self, call):
        f = sys._getframe(2)
        while f:
            name = os.path.basename(f.f_code.co_filename)
            if "heatpump_optimizer" in f.f_code.co_filename and "rounds" not in f.f_code.co_filename:
                hit = [a for a, b in CENSUS.get((name, call), ()) if a <= f.f_lineno <= b]
                if hit:
                    return f"{call} {name}:{max(hit)}"
            f = f.f_back
        return None

    def add(self, call, what):
        s = self.site(call)
        if s is None:
            return None
        self.seen[s] += 1
        self._n += 1
        self.live[self._n] = (s, what)
        return self._n

    def drop(self, key):
        self.live.pop(key, None)

    def wrap(self, call, what, remove):
        key = self.add(call, what)
        def _remove():
            self.drop(key)
            return remove()
        return _remove


REG = Reg()
_orig_state, _orig_later = ev.async_track_state_change_event, ev.async_call_later


def _track_state(hass, ids, action, **k):
    return REG.wrap("async_track_state_change_event", action, _orig_state(hass, ids, action))


def _track_interval(hass, action, interval, *a, **k):
    entry = (action, interval)
    hass.intervals.append(entry)
    return REG.wrap("async_track_time_interval", action, lambda: entry in hass.intervals and hass.intervals.remove(entry))


def _later(hass, delay, action):
    delay_s = delay.total_seconds() if isinstance(delay, timedelta) else float(delay)
    def _fire():
        REG.drop(key)
        target = getattr(action, "target", action)
        out = target(datetime.now(timezone.utc))
        if inspect.iscoroutine(out):
            hass.async_create_task(out)
    key = REG.add("async_call_later", action)
    h = asyncio.get_running_loop().call_later(delay_s * hass.timer_scale, _fire)
    return lambda: (REG.drop(key), h.cancel())[0]


ev.async_track_state_change_event, ev.async_track_time_interval, ev.async_call_later = _track_state, _track_interval, _later

import harness as H  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from homeassistant.helpers import storage  # noqa: E402
import heatpump_optimizer as integration  # noqa: E402
from heatpump_optimizer import coordinator as C  # noqa: E402

FakeState = H.FakeState

# Home Assistant 2026.12.4 helpers/storage.py: a key with no file answers from the manager's cache without
# suspending (`async_fetch` -> (False, None)); a file is read, and a save written, on the executor.
_load0, _save0 = storage.Store.async_load, storage.Store.async_save


async def _load(self):
    if self._key in storage._DISK:
        await asyncio.sleep(0.002)
    return await _load0(self)


async def _save(self, data):
    await asyncio.sleep(0.002)
    await _save0(self, data)


storage.Store.async_load, storage.Store.async_save = _load, _save


class Hass(H.FakeHass):
    timer_scale = 1.0

    def __init__(self, states=None):
        super().__init__(states)
        self.loop = asyncio.get_running_loop()
        self.pool = ThreadPoolExecutor(8)
        self.tasks, self.intervals, self.state_listeners, self.jobs, self.escaped = set(), [], [], [], []
        self.loop.set_exception_handler(lambda _l, c: self.escaped.append(repr(c.get("exception") or c.get("message"))))
        listen = self.bus.async_listen_once
        self.bus.async_listen_once = lambda t, fn: REG.wrap("async_listen_once", fn, listen(t, fn))
        self.config_entries.async_reload = self._reload

    def _task(self, call, coro, name, eager):
        t = asyncio.Task(coro, loop=self.loop, name=name, eager_start=eager)
        key = REG.add(call, coro)
        if t.done():
            REG.drop(key)
            if not t.cancelled() and t.exception():
                self.escaped.append(f"{name}: {t.exception()!r}")
            return t
        self.tasks.add(t)
        def _done(t):
            self.tasks.discard(t); REG.drop(key)
            if not t.cancelled() and t.exception():
                self.escaped.append(f"{name or coro.__qualname__}: {t.exception()!r}")
        t.add_done_callback(_done)
        return t

    def async_create_task(self, coro, name=None, eager_start=True):
        return self._task("async_create_task", coro, name, eager_start)

    def async_create_background_task(self, coro, name, eager_start=True):
        return self._task("async_create_background_task", coro, name, eager_start)

    def async_run_hass_job(self, job, *a, background=False):
        out = job.target(*a)
        return self._task("-", out, "hassjob", True) if inspect.iscoroutine(out) else None

    def async_add_executor_job(self, func, *args):
        key = REG.add("async_add_executor_job", func)
        job = self.pool.submit(func, *args)  # the thread's own future: a cancelled await leaves it running
        self.jobs.append((getattr(func, "__name__", str(func)), args, job))
        fut = asyncio.wrap_future(job, loop=self.loop)
        fut.add_done_callback(lambda _f: REG.drop(key))
        return fut

    async def _reload(self, entry_id):
        entry = self.config_entries.async_get_entry(entry_id)
        await H.ha_unload_entry(integration, self, entry)
        await H.ha_setup_entry(integration, self, entry)
        return True

    def fire(self, eid, new):
        """A state event, dispatched to every live listener on `eid`."""
        old = self.states.get(eid)
        self.states.set(eid, new)
        e = SimpleNamespace(event_type="state_changed", data={"entity_id": eid, "old_state": old, "new_state": new}, time_fired=dt_util.utcnow())
        for ids, action in list(self.state_listeners):
            if eid in ids:
                out = action(e)
                if inspect.iscoroutine(out):
                    self.async_create_task(out)


class Entry(H.FakeEntry):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.update_listeners = []

    def add_update_listener(self, listener):
        self.update_listeners.append(listener)
        return REG.wrap("add_update_listener", listener, lambda: self.update_listeners.remove(listener))

    def async_on_unload(self, func):
        key = REG.add("async_on_unload", func)
        def _run():
            REG.drop(key)
            return func()
        super().async_on_unload(_run)


def _track_cycle(self, *a, _real=C.LegionellaGuard.async_track_cycle):
    REG.drop(REG.add("async_track_cycle", None))
    return _real(self, *a)


C.LegionellaGuard.async_track_cycle = _track_cycle


def prices():
    t = dt_util.now().replace(hour=0, minute=0, second=0, microsecond=0)
    return [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "starts_at": (t + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]


def feed(cls=C.HeatPumpOptimizerCoordinator):
    """The three network fetches, answered locally after a real suspension (they are D1.M6's, not these steps')."""
    async def p(self):
        await asyncio.sleep(0); self._prices = prices()
    async def w(self):
        await asyncio.sleep(0)
        t = dt_util.now().replace(minute=0, second=0, microsecond=0)
        self._weather_forecast = [{"datetime": (t + timedelta(hours=h)).isoformat(), "temperature": 4.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
    async def s(self):
        await asyncio.sleep(0)
    cls._fetch_tibber_prices, cls._fetch_weather_forecast, cls._fetch_solar_forecast = p, w, s


BASE = {"tibber_token": "x", "weather_entity": "weather.home", "target_temperature": 21.0, "min_temperature": 17.0,
        "max_temperature": 23.0, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "heat_pump_switch_entity": "switch.pump", "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.dhw"}
VALUES = {"sensor.indoor": "21.0", "sensor.outdoor": "4.0", "switch.pump": "on", "sensor.dhw": "50.0"}


def states(extra=None):
    now = dt_util.utcnow()
    return {k: FakeState(v, last_updated=now) for k, v in {**VALUES, **(extra or {})}.items()}


async def settle(hass, timeout=60.0, idle=0.05):
    """Until no task but the caller's runs, twice in a row."""
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        live = [t for t in hass.tasks if not t.done()]
        if not live:
            await asyncio.sleep(idle)
            if not [t for t in hass.tasks if not t.done()]:
                return True
        else:
            await asyncio.wait(live, timeout=0.5)
    return False


async def until(pred, timeout=60.0):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if pred():
            return True
        await asyncio.sleep(0.005)
    return False


def leaks(hass, ref):
    """What still references a torn-down coordinator: live registrations, tasks, executor futures, the object."""
    hass.jobs[:] = [j for j in hass.jobs if not j[2].done()]  # an ended future's exception keeps its frames: the rig's reference, not Home Assistant's
    gc.collect()
    return {"registrations": sorted(s for s, _ in REG.live.values()),
            "listeners": len(hass.state_listeners) + len(hass.intervals) + len(hass.bus.listeners),
            "tasks": sorted(t.get_coro().__qualname__ for t in asyncio.all_tasks() if t is not asyncio.current_task()),
            "executor": sorted(n for n, _a, f in hass.jobs if not f.done()),
            "coordinator_alive": ref() is not None,
            "referrers": [] if ref() is None else sorted({type(r).__name__ for r in gc.get_referrers(ref())})}


def tail(t0, c0, th0):
    cpu, th = time.process_time() - c0, time.thread_time() - th0
    print(f"RESULT thread_factor={cpu / max(th, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    sw = next((l.split()[1] for l in open('/proc/vmstat') if l.startswith('pswpin')), "0") if os.path.exists('/proc/vmstat') else "0"
    print(f"RESULT swapins={sw}")
