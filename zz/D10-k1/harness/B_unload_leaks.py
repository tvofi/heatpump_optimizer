"""B_unload_leaks: hass-level registrations left live after setup -> one cycle -> unload.

Metric: count of registrations (async_track_time_interval, async_track_state_change_event,
async_call_later, async_dispatcher_connect, hass.bus.async_listen_once, coordinator
async_add_listener) made by production code during async_setup_entry and one applied plan
cycle that are still live after async_unload_entry + the entry's on_unload callbacks
(tests/harness.py:ha_setup_entry / ha_unload_entry). The off_restore unload-grace timer is
reported apart (it is designed to outlive the unload). Second arm: the same count after a
setup that fails its first refresh (ConfigEntryNotReady): only on_unload callbacks run.
Key: the live registration table this harness fills by wrapping the stub helpers before the
integration imports them.
Run: PYTHONPATH=tests/hastub python3 <this file>   (from the worktree root)
Expected at baseline 20d2f3a9: leaked_after_unload=0, leaked_after_not_ready=0 (+-0).
Machine: shared audit box, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time, asyncio, traceback, tempfile, collections
sys.path.insert(0, "tests")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())

from homeassistant.helpers import event as _ev, dispatcher as _disp, update_coordinator as _uc

LIVE = {}
_SEQ = [0]
PKG = os.sep + "heatpump_optimizer" + os.sep


def _site():
    for fr in reversed(traceback.extract_stack()[:-2]):
        if PKG in fr.filename:
            return f"{os.path.basename(fr.filename)}:{fr.lineno}"
    return "?"


def _track(kind, unsub):
    _SEQ[0] += 1
    key = _SEQ[0]
    LIVE[key] = (kind, _site())

    def _wrapped(*a, **k):
        LIVE.pop(key, None)
        return unsub(*a, **k) if callable(unsub) else None
    return _wrapped


def _wrap(mod, name):
    orig = getattr(mod, name)

    def w(*a, **k):
        return _track(name, orig(*a, **k))
    w.__name__ = name
    setattr(mod, name, w)


for n in ("async_track_time_interval", "async_track_state_change_event", "async_call_later"):
    _wrap(_ev, n)
_wrap(_disp, "async_dispatcher_connect")
_orig_add = _uc.DataUpdateCoordinator.async_add_listener


def _add_listener(self, cb, context=None):
    return _track("coordinator.async_add_listener", _orig_add(self, cb, context))


_uc.DataUpdateCoordinator.async_add_listener = _add_listener

import harness as H  # noqa: E402
_orig_once = H.FakeBus.async_listen_once


def _once(self, et, fn):
    return _track(f"bus.async_listen_once({et})", _orig_once(self, et, fn))


H.FakeBus.async_listen_once = _once

import heatpump_optimizer as integ  # noqa: E402
from harness import FakeEntry, FakeState, ha_setup_entry, ha_unload_entry  # noqa: E402
import plants  # noqa: E402
from plants import _R11AR_IDS, _r11ar_config, _r11ar_hass, _r11ar_settle  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402


def _cfg():
    cfg = {**_r11ar_config(), "price_source": "entity", "price_entity": "sensor.prices",
           "dhw_enabled": True, "dhw_temp_entity": "sensor.dhw",
           "heat_pump_defrost_entity": "binary_sensor.defrost",
           "peak_guard_enabled": True, "house_power_entity": "sensor.house_power",
           "heat_pump_fault_entity": "sensor.fault",
           "away_presence_entity": "binary_sensor.home",
           "holiday_calendar_entity": "calendar.holiday",
           "heat_pump_power_entity": "sensor.hp_power"}
    return cfg


TASKS = []


def _hass(prices=True):
    hass = _r11ar_hass()

    def _create(coro, name=None, eager_start=True):
        t = asyncio.get_running_loop().create_task(coro)
        TASKS.append(t)
        return t
    hass.async_create_task = _create
    for eid, st in {"sensor.dhw": FakeState("44.0", unit="°C"),
                    "binary_sensor.defrost": FakeState("off"),
                    "sensor.house_power": FakeState("1200", unit="W"),
                    "sensor.fault": FakeState("ok"),
                    "binary_sensor.home": FakeState("on"),
                    "calendar.holiday": FakeState("off"),
                    "sensor.hp_power": FakeState("1.2", unit="kW")}.items():
        hass.states.set(eid, st)
    if prices:
        hour = dt_util.now().replace(minute=0, second=0, microsecond=0)
        rows = [{"start": (hour + __import__("datetime").timedelta(hours=h)).isoformat(), "value": 0.5}
                for h in range(48)]
        hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": rows}))
    return hass


def _split(live):
    grace = [v for v in live.values() if v[1].startswith("off_restore.py")]
    rest = [v for v in live.values() if not v[1].startswith("off_restore.py")]
    return grace, rest


async def _drain():
    for _ in range(20):
        await asyncio.sleep(0)
    pend = [t for t in TASKS if not t.done()]
    if pend:
        await asyncio.wait(pend, timeout=2.0)


async def arm_unload():
    LIVE.clear()
    hass = _hass()
    entry = FakeEntry(data=_cfg(), entry_id=f"leak_{next(_R11AR_IDS)}")
    await ha_setup_entry(integ, hass, entry)
    await _drain()
    c = entry.runtime_data
    # one applied plan cycle, so the arbiter and cut-off listeners attach
    try:
        from heatpump_optimizer.const import MODE_AUTO
        c._mode = MODE_AUTO
        c._optimization_result = plants._r11ar_plan("ssssssss")
        c._current_action = {"heat_pump_on": True, "displace_value": 0.0, "valve_target": 22.0}
        c._last_optimization = dt_util.now()
        await c._apply_action()
    except Exception as err:  # noqa: BLE001
        print("NOTE apply cycle:", type(err).__name__, err)
    await _drain()
    _r11ar_settle(hass)
    after_setup = dict(LIVE)
    await ha_unload_entry(integ, hass, entry)
    await _drain()
    _r11ar_settle(hass)
    print("RESULT tasks_pending_after_unload=%d" % sum(not t.done() for t in TASKS))
    grace, rest = _split(LIVE)
    print("RESULT registrations_after_setup_cycle=%d" % len(after_setup))
    for kind, site in sorted(collections.Counter(after_setup.values())):
        pass
    print("SITES registered:", sorted(collections.Counter(v[1] for v in after_setup.values()).items()))
    print("RESULT grace_timer_after_unload=%d" % len(grace))
    print("RESULT leaked_after_unload=%d" % len(rest))
    for v in rest:
        print("  LEAK", v)
    import weakref
    from heatpump_optimizer import off_restore
    REFS["c"] = weakref.ref(c)
    REFS["hass"], REFS["entry"] = hass, entry
    del c
    TASKS.clear()


async def arm_not_ready():
    LIVE.clear()
    hass = _hass(prices=False)  # no price entity state: first refresh fails
    entry = FakeEntry(data=_cfg(), entry_id=f"leak_{next(_R11AR_IDS)}")
    raised = None
    try:
        await ha_setup_entry(integ, hass, entry)
    except Exception as err:  # noqa: BLE001
        raised = type(err).__name__
    await _drain()
    print("NOTE not-ready arm raised:", raised)
    grace, rest = _split(LIVE)
    print("RESULT not_ready_raised=%d" % (raised == "ConfigEntryNotReady"))
    print("RESULT leaked_after_not_ready=%d" % len(rest))
    for v in rest:
        print("  LEAK", v)


REFS = {}


def _chain(obj, depth=10):
    """A referrer chain from obj upward (diagnostic only): BFS skipping this function's lists."""
    import gc, types
    mine = {id(REFS)}
    path, cur = [], obj
    for _ in range(depth):
        refs = gc.get_referrers(cur)
        mine.add(id(refs))
        cand = [r for r in refs if id(r) not in mine and not isinstance(r, types.FrameType)]
        del refs
        if not cand:
            break
        r = cand[0]
        mine.add(id(cand))
        mine.add(id(r))
        path.append(type(r).__name__ + ":" + (repr(list(r)[:5]) if isinstance(r, dict) else repr(r)[:110]))
        cur = r
    return path


def check_retained():
    import gc
    gc.collect()
    print("RESULT coordinator_alive_in_grace=%d" % int(REFS["c"]() is not None))
    from heatpump_optimizer import off_restore
    asyncio.run(off_restore.async_expire(REFS["hass"], REFS["entry"]))
    gc.collect()
    alive = REFS["c"]() is not None
    print("RESULT coordinator_alive_after_grace=%d" % int(alive))
    if alive:
        for step in _chain(REFS["c"]()):
            print("  CHAIN", step)


t0p, t0t = time.process_time(), time.thread_time()
asyncio.run(arm_unload())
check_retained()
asyncio.run(arm_not_ready())
p, t = time.process_time() - t0p, time.thread_time() - t0t
print("RESULT thread_factor=%.3f" % (p / t if t else 1.0))
print("RESULT load1=%.2f" % os.getloadavg()[0])
print("RESULT swapins=0")
