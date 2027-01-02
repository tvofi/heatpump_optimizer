"""A crash while the plan holds the pump off, then a real setup in a new process, minute by minute.

Run: PYTHONPATH=tests:tests/hastub python crash.py [group ...]. T0 is 06:00. The plan heats to 06:30, is off to 09:00 and
then alternates by the hour. Life 1 runs to minute 40 and dies with no stop and no unload. Life 2 starts at minute 45 on the
same stores and the same device states, through async_setup_entry. Minutes in the output count from 06:00.
"""
import asyncio
import hashlib
import json
import logging
import pkgutil
import sys
import traceback
from datetime import timedelta
from types import SimpleNamespace

from harness import FakeEntry, FakeState, ha_setup_entry, ha_unload_entry
import plants as P
from homeassistant.util import dt
from homeassistant.exceptions import ConfigEntryNotReady
import heatpump_optimizer as integration
from heatpump_optimizer import coordinator as C, off_restore as OR, fault_hold as FH, boost as B
from heatpump_optimizer.const import MODE_OFF
from heatpump_optimizer.store import QuarantiningStore

if "-v" not in sys.argv:
    logging.disable(logging.CRITICAL)
T0, TICKS, MONO = P._R11AR_T0, [], {"m": 0}
PLAN = "dd" + "-" * 10 + ("ssss" + "----") * 10
OR.time = SimpleNamespace(monotonic=lambda: MONO["m"] * 60.0)


def _interval(_h, action, every, **_k):
    row = [action, every, None]
    TICKS.append(row)
    return lambda: TICKS.remove(row) if row in TICKS else None


for _m in pkgutil.iter_modules(integration.__path__):
    _mod = sys.modules.get(f"heatpump_optimizer.{_m.name}")
    if _mod is not None and hasattr(_mod, "async_track_time_interval"):
        _mod.async_track_time_interval = _interval
C.async_get_clientsession = lambda _h: None
BARE = {"heat_curve_displace_entity": None, "ecl110_displace_set_topic": "", "ecl110_command_topic": "",
        "compressor_freq_entity": None, "mixing_valve_write_entity": None, "mixing_valve_mode": "none",
        "heat_pump_mode_entity": None, "dhw_setpoint_entity": None, "space_setpoint_entity": None,
        "dhw_disinfection_switch_entity": None, "vvc_pump_entity": None, "pump_duty_mode": "off"}
FAULT = {"heat_pump_fault_entity": "binary_sensor.fault"}


class Ctx:
    def __init__(self, user=None):
        self.user_id, self.id = user, object()


async def spin(n=60):
    for _ in range(n):
        await asyncio.sleep(0)


async def run(*, second="ok", until=None, kind="switch.hp", cfg=None, duty="off", hours=8, duties=PLAN, crash=40, start=45,
              between=None, actions=None, skew=None, clean=False, reload_at=None, life1=True, options=None):
    """``second``: what life 2 meets until minute ``until``: ok, solve_fails, price_out, weather_hangs, solve_hangs."""
    TICKS.clear()
    hass = P._r11ar_hass()
    config = {**P._r11ar_config(duty=duty), "weather_entity": "weather.home", "heat_pump_switch_entity": kind, **(cfg or {})}
    if kind and kind != "switch.hp":
        hass.states.set(kind, FakeState("heat" if kind.startswith("climate") else "on"))
    hass.states.set("binary_sensor.fault", FakeState("off"))
    for k, v in (options or {}).items():
        hass.states.set(k, FakeState(v))
    log, tasks, now, life, trace = [], set(), {"m": 0, "skew": 0}, {"n": 1}, []
    never = asyncio.Event()

    def go(coro, *_a, **_k):
        t = asyncio.ensure_future(coro)
        tasks.add(t)
        return t

    hass.async_create_task = hass.async_create_background_task = go

    def put(e, value, user=None):
        st = hass.states.get(e)
        if st is None or st.state == value:
            return
        new = FakeState(value, attributes=st.attributes, last_updated=dt.utcnow())
        new.context = Ctx(user)
        hass.states.set(e, new)
        for ents, act in list(getattr(hass, "state_listeners", [])):
            if e in ents:
                r = act(SimpleNamespace(data={"old_state": st, "new_state": new, "entity_id": e}))
                if asyncio.iscoroutine(r):
                    go(r)

    def bad(name):
        return life["n"] == 2 and second == name and (until is None or now["m"] < until)

    inner = hass.services.async_call

    async def call(domain, service, data=None, **kw):
        ent = P._r11ar_key(data)
        if domain == "weather" and bad("weather_hangs"):
            await never.wait()
        out = await inner(domain, service, data, **kw)
        if domain == "weather":
            return out
        rest = {k: x for k, x in (data or {}).items() if k not in ("entity_id", "topic")}
        log.append([now["m"], f"{domain}.{service}", ent, json.dumps(rest, sort_keys=True, default=str)])
        if isinstance(ent, str) and hass.states.get(ent) is not None and hass.states.get(ent).state != "unavailable":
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
        if bad("price_out"):
            raise C.UpdateFailed("no price")
        at_ = [T0 + timedelta(minutes=15 * i) for i in range(-96, 192)]
        return "ok", [{"startsAt": t.isoformat(), "total": 1.0, "level": "NORMAL", "starts_at": t} for t in at_]

    async def nothing(self, *_a):
        return None

    async def solve(self):
        if bad("solve_hangs"):
            await never.wait()
        if bad("solve_fails"):
            C._raise_update_failed("process_worker_timeout", "timed out", None, minutes="30")
        self._optimization_result = P._r11ar_plan(duties)
        self._last_optimization = dt.now()
        self._cut_action()

    K, keep = C.HeatPumpOptimizerCoordinator, {}
    for name, fn in (("_update_current_state", nothing), ("_fetch_solar_forecast", nothing), ("_async_learn_price_shape", nothing),
                     ("async_run_optimization", solve)):
        keep[name] = getattr(K, name)
        setattr(K, name, fn)
    real_init, real_pull = K.__init__, C.pull_prices
    C.pull_prices = prices

    def init(self, *a, **k):
        real_init(self, *a, **k)
        P.learners_of(self).freq_map.recommend = lambda *_a, **_k: 45.0
        self._freq_last_write = None

    K.__init__ = init
    eid, st = f"cr_{next(P._R11AR_IDS)}", {"entry": None, "c": None, "cycle": None, "due": None, "cyc": [], "retry": None, "tries": 0}

    async def setup():
        entry = st["entry"]
        st["tries"] += 1
        try:
            await ha_setup_entry(integration, hass, entry)
        except ConfigEntryNotReady:
            st["retry"] = now["m"] + 2
            return
        st["c"], st["first"] = entry.runtime_data, now["m"]

    def begin():
        st.update(entry=FakeEntry(data=dict(config), entry_id=eid), c=None, cycle=None, due=None, cyc=[], retry=None)
        hass.config_entries.entries.clear()
        st["setup"] = go(setup())

    def die():
        for t in list(tasks):
            t.cancel()
        TICKS.clear()
        for n in ("state_listeners", "timers"):
            getattr(hass, n, []).clear()
        hass.shutdown_jobs.clear()
        st["c"] = None

    try:
        if life1:
            begin()
        timers = []
        for m in range(1, start + int(hours * 60)):
            now["m"] = m
            MONO["m"] = m
            if skew and m == skew[0]:
                now["skew"] = skew[1]
            dt.freeze(T0 + timedelta(minutes=m + now["skew"]))
            if m == crash and life1:
                if clean:
                    await asyncio.gather(*(j.target(*a) for j, a in list(hass.shutdown_jobs)), return_exceptions=True)
                die()
                await spin()
            if m == start:
                life["n"] = 2
                hass.states._states.update({e: FakeState(s.state, attributes=s.attributes, last_updated=dt.utcnow())
                                            for e, s in list(hass.states._states.items())})
                for act in between or ():
                    act(st, hass, put)
                begin()
            for act in (actions or {}).get(m, ()):
                r = act(st, hass, put)
                if asyncio.iscoroutine(r):
                    go(r)
            if reload_at == m:
                await ha_unload_entry(integration, hass, st["entry"])
                st.update(c=None, cycle=None)
                st["setup"] = go(setup())
            if st["retry"] is not None and m >= st["retry"]:
                st["retry"] = None
                st["setup"] = go(setup())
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
            await spin()
            c = st["c"]
            if c is not None and c._refresh_task is None and m - st["first"] >= 30 and (m - st["first"]) % 30 == 0:
                go(c.async_refresh())
                await spin()
            s = hass.states.get(kind).state if kind else None
            if kind and (not trace or trace[-1][1] != s):
                trace.append([m, s])
        e = st["entry"]
        return dict(switch=trace, log=log, tries=st["tries"], loaded=st["c"] is not None, armed=OR.diagnostics(e)["armed"],
                    held=FH.held(e), stuck=sum(not t.done() for t in tasks), ticks=len(TICKS),
                    final={x: hass.states.get(x).state for x in P._R11AR_BASE})
    finally:
        for name, fn in keep.items():
            setattr(K, name, fn)
        K.__init__, C.pull_prices = real_init, real_pull
        dt.freeze(None)
        for t in tasks:
            t.cancel()
        never.set()
        if tasks:
            await asyncio.wait(tasks, timeout=3)


def show(name, **k):
    try:
        r = asyncio.run(run(**k))
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        print(name, "ERR", repr(e)[:300])
        return None
    h = hashlib.sha1(json.dumps(r["log"]).encode()).hexdigest()[:10]
    f = r["final"]
    print(f"{name:52s} sw={r['switch'][1:8]} n={len(r['log'])} h={h} tries={r['tries']} loaded={r['loaded']} stuck={r['stuck']} "
          f"armed={r['armed']} held={r['held']} mode={f['select.pump_mode']} freq={f['number.freq']} valve={f['number.valve']}",
          flush=True)
    return r


def st(e, v, user=None):
    return lambda _s, _h, put: put(e, v, user)


BAD = ("solve_fails", "price_out", "weather_hangs", "solve_hangs")
GROUPS = {
    "fault": lambda: [show(f"{b}, {d}", second=b, duty=d, cfg=x) for b in BAD
                      for d, x in (("off", BARE), ("off", None), ("control", None))],
    "null": lambda: (
        *[show(f"no crash, {d}", duty=d, crash=10**6, start=45, life1=True, second="ok") for d in ()],
        *[show(f"plan at once, {d}", duty=d) for d in ("off", "control")],
        *[show(f"{b} to 75, {d}", second=b, until=75, duty=d) for b in ("solve_fails", "price_out") for d in ("off", "control")],
        show("clean stop, plan at once", clean=True), show("clean stop, plan at once, control", clean=True, duty="control"),
        show("clean stop, solves fail", clean=True, second="solve_fails"),
        show("first installation, solves fail, switch off", life1=False, second="solve_fails", options={"switch.hp": "off"}),
        show("reload at 200", reload_at=200), show("reload at 200, control", reload_at=200, duty="control"),
        show("pump on at the crash", crash=20, start=25, duties="d" * 48),
    ),
    "stay": lambda: [show(f"{n} | {b}", second=b, **k) for b in ("solve_fails", "solve_hangs", "price_out") for n, k in (
        ("a person's off before the crash", dict(duties="s" * 48, actions={35: [st("switch.hp", "off", "u1")]})),
        ("an automation's off before the crash", dict(duties="s" * 48, actions={35: [st("switch.hp", "off")]})),
        ("a person's off and on after the start", dict(actions={60: [st("switch.hp", "on", "u1")], 70: [st("switch.hp", "off", "u1")]})),
        ("an automation's on and off after the start", dict(actions={60: [st("switch.hp", "on")], 70: [st("switch.hp", "off")]})),
        ("fault alarm on from the start", dict(cfg=FAULT, between=[st("binary_sensor.fault", "on")])),
        ("fault alarm 50 to 200", dict(cfg=FAULT, actions={50: [st("binary_sensor.fault", "on")], 200: [st("binary_sensor.fault", "off")]})),
        ("fault alarm on from 125", dict(cfg=FAULT, actions={125: [st("binary_sensor.fault", "on")]})),
        ("switch unavailable to 180", dict(between=[st("switch.hp", "unavailable")], actions={180: [st("switch.hp", "off")]})),
        ("pump set to cooling at 70", dict(actions={70: [st("select.pump_mode", "Cooling", "u1")]})),
        ("pump set to cooling at 70, control", dict(duty="control", actions={70: [st("select.pump_mode", "Cooling", "u1")]})),
        ("clock on 3 h at 50", dict(skew=(50, 180))),
        ("clock back 3 h at 50", dict(skew=(50, -180))),
        ("Off at 100", dict(actions={100: [lambda s, _h, _p: s["c"].async_set_mode(MODE_OFF) if s["c"] else None]})),
        ("climate", dict(kind="climate.hp")), ("input boolean", dict(kind="input_boolean.hp")), ("no switch", dict(kind=None)),
    )],
    "takes": lambda: [show(f"{b} to 200, {d}", second=b, until=200, duty=d) for b in ("solve_fails", "price_out") for d in ("off", "control")],
}
if __name__ == "__main__":
    for g in [a for a in sys.argv[1:] if a in GROUPS] or GROUPS:
        print("##", g)
        GROUPS[g]()
