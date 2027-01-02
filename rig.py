"""The reviewer's rig: one house, minute by minute, every command recorded with its minute.

Run from the tree under test, PYTHONPATH=tests:tests/hastub:<folder of this file>.
Unlike the builder's driver: a state change stamps last_changed and fires the listeners, tasks the entry starts run,
the next cycle is due one interval after the last one ENDED (Home Assistant's rule), calls and solves take minutes.
"""
import asyncio
import json
import logging
import pkgutil
import sys
from datetime import timedelta

from harness import FakeEntry, FakeState
import plants as P
from homeassistant.util import dt
import heatpump_optimizer
from heatpump_optimizer import coordinator as C, off_restore as OR, fault_hold as FH
from heatpump_optimizer.store import QuarantiningStore

if "-v" not in sys.argv:
    logging.disable(logging.CRITICAL)
T0 = P._R11AR_T0
TICKS = []
PLAN = "dd" + "-" * 10 + ("ssss" + "----") * 10


def _interval(_h, action, every, **_k):
    row = [action, every, None]
    TICKS.append(row)
    return lambda: TICKS.remove(row) if row in TICKS else None


for _m in pkgutil.iter_modules(heatpump_optimizer.__path__):
    _mod = sys.modules.get(f"heatpump_optimizer.{_m.name}")
    if _mod is not None and hasattr(_mod, "async_track_time_interval"):
        _mod.async_track_time_interval = _interval
C.async_get_clientsession = lambda _h: None


class Ev:
    def __init__(self, old, new, e):
        self.data = {"old_state": old, "new_state": new, "entity_id": e}


class Ctx:
    def __init__(self, user=None):
        self.user_id, self.id = user, object()


async def spin(n=60):
    for _ in range(n):
        await asyncio.sleep(0)


async def run(*, kind="switch.hp", cfg=None, duties=PLAN, hours=8, hang=None, at=61, until=None, arm="hang",
              solve_min=0, fail_solves=(), actions=None, slow=None, duty="off", states=None, skew=None,
              interval=30, tune=None, after=None):
    """``hang``: the call that never returns from minute ``at`` (or returns at ``until``). ``slow``: {entity: minutes}."""
    TICKS.clear()
    hass = P._r11ar_hass()
    config = P._r11ar_config(duty=duty)
    config["weather_entity"] = "weather.home"
    config["heat_pump_switch_entity"] = kind
    if kind and kind != "switch.hp":
        hass.states.set(kind, FakeState("heat" if kind.startswith("climate") else "on"))
    config.update(cfg or {})
    for k, v in (states or {}).items():
        hass.states.set(k, FakeState(v))
    log, tasks, clock = [], set(), {"m": 0, "skew": 0}

    def minute():
        return clock["m"]

    def go(coro):
        t = asyncio.ensure_future(coro)
        tasks.add(t)
        return t

    hass.async_create_task = lambda coro, name=None, eager_start=True: go(coro)

    def put(e, value, user=None):
        st = hass.states.get(e)
        if st is None or st.state == value:
            return
        new = FakeState(value, attributes=st.attributes, last_updated=dt.utcnow())
        new.context = Ctx(user)
        hass.states.set(e, new)
        for ents, act in list(getattr(hass, "state_listeners", [])):
            if e in ents:
                r = act(Ev(st, new, e))
                if asyncio.iscoroutine(r):
                    go(r)

    entry = FakeEntry(data=config, entry_id=f"rv_{next(P._R11AR_IDS)}")
    c = P._r11ar_coord(hass, entry)
    await OR.async_setup(hass, entry, c.effective_config)
    never = asyncio.Event()

    async def wait_to(m):
        while minute() < m:
            await asyncio.sleep(0)

    async def trouble(name):
        if hang is None or hang != name or minute() < at or (until is not None and minute() >= until):
            return
        if arm == "fail":
            raise RuntimeError("injected")
        if until is None:
            await never.wait()
        else:
            await wait_to(until)

    inner = hass.services.async_call

    async def call(domain, service, data=None, **kw):
        ent = P._r11ar_key(data)
        if domain in ("weather", "mqtt"):
            await trouble(domain)
        if ent in ("select.pump_mode", "number.water_set", "number.dhw_set"):
            await trouble("mode")
        await trouble(ent)
        if slow and ent in slow:
            await wait_to(minute() + slow[ent])
        out = await inner(domain, service, data, **kw)
        if domain == "weather":
            return out
        rest = {k: x for k, x in (data or {}).items() if k not in ("entity_id", "topic")}
        log.append([minute(), f"{domain}.{service}", ent, json.dumps(rest, sort_keys=True, default=str)])
        if isinstance(ent, str) and hass.states.get(ent) is not None:
            if service == "select_option":
                put(ent, str(data["option"]))
            elif service in ("set_value", "set_temperature"):
                x = data.get("value", data.get("temperature"))
                put(ent, str(int(x) if float(x).is_integer() else x))
            elif service == "turn_on":
                put(ent, "heat" if ent.startswith("climate") else "on")
            elif service == "turn_off":
                put(ent, "off")
        hass.services.calls.clear()
        return out

    hass.services.async_call = call

    async def prices(*_a, **_k):
        await trouble("price")
        at_ = [T0 + timedelta(minutes=15 * i) for i in range(-96, 192)]
        return "ok", [{"startsAt": t.isoformat(), "total": 1.0, "level": "NORMAL", "starts_at": t} for t in at_]

    async def nothing():
        return None

    solves = {"n": 0}

    async def solve():
        solves["n"] += 1
        mine = solves["n"]
        await trouble("solve")
        d = solve_min(mine) if callable(solve_min) else solve_min
        if d:
            await wait_to(minute() + d)
        if mine in fail_solves:
            C._raise_update_failed("process_worker_timeout", "timed out", None, minutes="30")
        c._last_optimization = dt.now()
        c._cut_action()

    C.pull_prices = prices
    c._update_current_state = c._fetch_solar_forecast = c._async_learn_price_shape = nothing
    c.async_run_optimization = solve
    real_save = QuarantiningStore.async_save

    async def save(self, data):
        await trouble("save")
        if self is c._accuracy_store:
            await trouble("save_accuracy")
        return await real_save(self, data)

    QuarantiningStore.async_save = save
    try:
        c._mode, c._optimization_result = P._R11AR_AUTO, P._r11ar_plan(duties)
        if tune:
            r = tune(c, hass)
            if asyncio.iscoroutine(r):
                await r
        cycle, due, timers, cyc, trace = None, 1, [], [], []
        for m in range(1, 62 + int(hours * 60)):
            clock["m"] = m
            if skew and m == skew[0]:
                clock["skew"] = skew[1]
            dt.freeze(T0 + timedelta(minutes=m + clock["skew"]))
            for act in (actions or {}).get(m, ()):
                r = act(c, hass, put)
                if asyncio.iscoroutine(r):
                    go(r)
            for row in list(TICKS):
                if row[2] is None:
                    row[2] = m
                elif timedelta(minutes=m - row[2]) >= row[1]:
                    row[2] = m
                    go(row[0](dt.now()))
            for e in list(getattr(hass, "timers", [])):
                d = next((d for x, d in timers if x is e), None)
                if d is None:
                    timers.append((e, m + e[0] / 60))
                elif m >= d:
                    hass.timers.remove(e)
                    r = e[1](dt.now())
                    if asyncio.iscoroutine(r):
                        go(r)
            if cycle is not None and cycle.done() and due is None:
                due = cyc[-1][1] + interval
            if due is not None and m >= due:
                cycle = go(c.async_refresh())
                cyc.append([m, None])
                due = None
            await spin()
            if cycle is not None and cycle.done() and cyc[-1][1] is None:
                cyc[-1][1] = m
            s = hass.states.get(kind).state if kind else None
            if kind and (not trace or trace[-1][1] != s):
                trace.append([m, s])
        out = dict(switch=trace, log=list(log),  # before the teardown's writes
                    cyc=cyc, running=not cycle.done(), stuck=sum(not t.done() for t in tasks),
                   err=repr(c.last_exception)[:160], armed=OR.diagnostics(entry)["armed"], held=FH.held(entry),
                   final={e: hass.states.get(e).state for e in P._R11AR_BASE})
        if after:
            out["after"] = await after(c, hass, entry, go, put)
        return out
    finally:
        QuarantiningStore.async_save = real_save
        dt.freeze(None)
        for t in tasks:
            t.cancel()
        never.set()
        clock["m"] = 10**6
        if tasks:
            await asyncio.wait(tasks, timeout=3)
