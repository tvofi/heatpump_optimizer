"""D16.M3/M4, every cell: each printed write and hold site, in each of the 14 brief states, on the real coordinator.

Metric: per cell, `late` = entity-minutes of steps k..k+1, from two minutes after the site's fault ends, in which a
        reachable entity (supply, mode, tank, space, valve, circulation, displace topic and number) differs from the
        plan's row (rig.wanted; the lifecycle rows of the brief), less the same minutes of the state's fault-free run;
        `kwh` = |energy the simulated pump drew - the fault-free run's| over the same minutes; `starts` likewise.
        An `idle` control arm per state runs with no fault. A site not entered in a state is printed `closed`.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/cells.py [--fault NAME] [--state NAME] [--p1 | --owe-displace]
Expected: cells=1022 exact, silent=0 (every site entered in some state); late as REPORT.md; --p1 moves control_wrong up.
Hooks: every `log_held` and `hass.services.async_call` the enumerator prints, attributed by caller line; driven through
       coordinator._apply_action/_async_step_tail, pump_arbiter.apply/supply_tick, async_run_optimization, off_restore.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux cloud container. Counts on a frozen clock.
"""
import ast, json, subprocess, sys, traceback
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rig import *  # noqa: E402,F403
from homeassistant.helpers import storage  # noqa: E402
import heatpump_optimizer as pkg  # noqa: E402
import importlib, pkgutil  # noqa: E402
from harness import FakeServices  # noqa: E402

PK = Path(pkg.__file__).parent
MODS = {}
for _m in pkgutil.iter_modules([str(PK)]):
    try:
        MODS[_m.name] = importlib.import_module(f"heatpump_optimizer.{_m.name}")
    except ImportError as err:
        print("import", _m.name, err)
CO, OR, HC = MODS["coordinator"], MODS["off_restore"], MODS["heat_curve"]
from heatpump_optimizer import worker_pipe, store as STO, price_model as PM  # noqa: E402

SITES = [l.split(" domain=")[0] for l in subprocess.run(
    [sys.executable, "-I", "tools/audit/enumerate.py", "d16-writes"], capture_output=True, text=True).stdout.splitlines()]
SPAN = {}  # (file, line) -> site, over the call's whole extent
for _s in SITES:
    f, n = _s.split()[1].rsplit(":", 1)
    if f not in SPAN:
        SPAN[f] = {}
        SPAN[f"#{f}"] = [x for x in ast.walk(ast.parse(Path(f).read_text())) if isinstance(x, ast.Call)]
    hits = [c for c in SPAN[f"#{f}"] if c.lineno == int(n)]
    end = max((c.end_lineno for c in hits), default=int(n))
    for i in range(int(n), end + 1):
        SPAN[f].setdefault(i, _s)
HIT = []  # (minute, site, active-or-payload)
NOW = [-1]


def site(frame, call=False):
    f = frame.f_code.co_filename
    f = f[f.index("custom_components/"):] if "custom_components/" in f else f
    if call and f.endswith("/disinfection.py") and frame.f_code.co_name == "_write":  # the reference at coordinator.py:2488
        return next(s for s in SITES if "_disinfection_switch" in s)
    return SPAN.get(f, {}).get(frame.f_lineno)


_real_held = MODS["log_latch"].log_held


def held_spy(owner, key, active, *a, **k):
    s = site(sys._getframe(1))
    if s:
        HIT.append((NOW[0], s, bool(active)))
    return _real_held(owner, key, active, *a, **k)


for _mod in MODS.values():
    if getattr(_mod, "log_held", None) is _real_held:
        _mod.log_held = held_spy
_real_call = FakeServices.async_call


def call_spy(self, domain, service, data=None, *a, **k):
    s = site(sys._getframe(1), True)
    if s:
        HIT.append((NOW[0], s, f"{service} {({**(data or {})}).get('entity_id') or (data or {}).get('topic')}"))
    return _real_call(self, domain, service, data, *a, **k)


FakeServices.async_call = call_spy

OFFSET, DIS, VVC = "number.offset", "switch.disinfect", "switch.vvc"
BASE = {**ALL, "mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0, "space_setpoint_power_feedback": True,
        "ecl110_displace_set_topic": "ecl/set", "ecl110_command_topic": "ecl/cmd", "ecl110_displace_min": -5.0,
        "ecl110_displace_max": 5.0, "heat_curve_displace_entity": OFFSET, "heat_curve_target_kind": "offset",
        "vvc_pump_entity": VVC, "dhw_disinfection_switch_entity": DIS, "dhw_disinfection_mode": "control"}
STATES = ["idle", "min-cold-tank", "partial", "full", "dhw-only", "both", "boost-partial", "disinfection", "baseline",
          "restart", "upgrade", "unavailable", "observe", "off"]


class Pump:
    """effect.py's plant: an integrating speed loop, a start hysteresis, a tank."""
    def __init__(self):
        self.ret, self.tank, self.kw, self.duty, self.prog, self.starts, self.trace = 28.0, 40.0, 0.0, None, 0.0, 0, []

    def sense(self, rig):
        for e, v, u in (("sensor.ret", self.ret, "°C"), ("sensor.sup", self.ret + 4, "°C"), ("sensor.power", self.kw or .05, "kW"),
                        ("sensor.tank", self.tank, "°C")):
            if e not in rig.freeze:
                rig.hass.states.set(e, FakeState(f"{v:.2f}", unit=u, last_updated=rig.now))

    def step(self, rig):
        g = lambda e: rig.real.get(e) or rig.hass.states.get(e).state  # noqa: E731
        on, mode, target, tset = g(SUP) == "on", g(MODE), float(g(SPACE)), float(g(DHW))
        house, water, used = mode in ("Heating", "Heating + DHW"), mode in ("DHW", "Heating + DHW"), 0.0
        for _ in range(6):
            dt, ran = 1 / 6, self.kw > 0  # a duty change on a running compressor is no start
            if not on or self.duty == "dhw" and (not water or self.tank >= tset) \
                    or self.duty == "space" and (not house or self.ret + 4 >= target + 1):
                self.duty, self.kw = None, 0.0
            if on and self.duty is None:
                if water and self.tank <= tset - 5:
                    self.duty, self.kw, self.starts = "dhw", 2.0, self.starts + (not ran)
                elif house and self.ret + 4 <= target - 1:
                    self.duty, self.kw, self.prog, self.starts = "space", 1.9, 3.0, self.starts + (not ran)
            if self.duty == "space":
                self.prog -= dt
                if self.prog <= 0:
                    self.kw = min(max(self.kw + 0.05 * (target - self.ret - 4) * dt, F), P)
            self.ret += (22 + 4 * (self.kw if self.duty == "space" else 0) - self.ret) * dt / 60
            self.tank += 8 * dt / 60 if self.duty == "dhw" else -0.2 * dt / 60
            used += self.kw * dt / 60
        self.trace.append((used, self.starts, self.duty))


class R(Rig):
    """The rig with the extra entities, an awaited hook per minute and the pump behind it."""
    hook, freeze = None, ()

    def __init__(self, *a, pump=None, **k):
        self.real, self.bad_topics, self.topics = {}, set(), {}
        super().__init__(*a, **k)
        if k.get("hass") is None:
            self.hass.states.get(MODE).state = "Heating + DHW"  # an install at rest allows both circuits
        self.pump = pump or Pump()
        old = self.now - timedelta(hours=2)
        for e, s, at, u in ((OFFSET, "0", {"min": -5, "max": 5, "step": 1}, "°C"), (DIS, "off", {}, None), (VVC, "off", {}, None)):
            if self.hass.states.get(e) is None:
                self.hass.states.set(e, FakeState(s, last_updated=old, attributes=at, **({"unit": u} if u else {})))

        async def publish(call):
            if call.data["topic"] in self.bad_topics:
                raise RuntimeError("broker away")
            self.topics[call.data["topic"]] = call.data["payload"]
        self.hass.services.async_register("mqtt", "publish", publish)

        async def answer(call):
            return {"data": {}}
        self.hass.services.async_register("ai_task", "generate_data", answer)

    async def minute(self, m):
        m += getattr(self, "shift", 0)
        NOW[0] = m
        self.now = T0 + m * MIN
        dt_util.freeze(self.now)
        self.pump.sense(self)
        if getattr(self, "shift", 0) == m and m:  # a set-up entry's first refresh
            await self.cycle()
        if self.hook:
            await self.hook(m)
        real_t0, self.t0 = self.t0, T0
        try:
            await super().minute(m)
        finally:
            self.t0 = real_t0
        self.pump.step(self)

    def away(self, e, out):
        if out:
            self.real[e] = self.hass.states.get(e).state
            self.put(e, "unavailable")
        elif e in self.real:
            self.put(e, self.real.pop(e))


# ---- faults: name -> (extra config, begin, end); begin/end are awaited with the rig, at the window's first minute and after it
def refuse(*ents):
    async def begin(r): r.refuse = lambda e: e in ents
    async def end(r): r.refuse = lambda e: False
    return {}, begin, end


def gone(e):
    async def begin(r): r.away(e, True)
    async def end(r): r.away(e, False)
    return {}, begin, end


def attrs(e, during, extra=None, after=None):
    async def begin(r):
        r.keep = r.hass.states.get(e)
        r.hass.states.set(e, FakeState(during.get("state", r.keep.state), last_updated=r.now, unit=during.get("unit", "°C"),
                                       attributes={**r.keep.attributes, **during.get("attributes", {})}))
    async def end(r):
        now = r.hass.states.get(e)
        r.hass.states.set(e, FakeState(now.state, last_updated=r.now, unit="°C", attributes=r.keep.attributes))
    return extra or {}, begin, end


async def nothing(r): pass


def called(*steps, extra=None):
    """steps: one awaited call in the window and one after it, each a production entry point."""
    return extra or {}, steps[0], steps[1]


def timeout(*a, **k):
    raise worker_pipe.ProcessWorkerTimeout("process worker took no whole job within 1 s")


async def off_loop(r, bad):
    async def proc(hass, fn, *args):
        if bad:
            timeout()
        return fn(*args)
    real, CO._await_process = CO._await_process, proc
    try:
        await CO.async_call_held(r.coord, "replay_failed:hybrid_source", "failed: %s", lambda: CO._await_off_loop(r.hass, max, 1, 2))
    finally:
        CO._await_process = real


async def solve(r, bad):
    c, booked = r.coord, r.coord._optimization_result

    async def proc(hass, fn, *args):
        if bad:
            timeout()
        return booked
    c._prices = [{"starts_at": (T0 + timedelta(hours=h)).isoformat(), "total": 1.0 + .1 * (h % 5)}
                 for h in range(-24, 48)]
    real, CO._await_process = CO._await_process, proc
    try:
        r.why = await c.async_run_optimization()
    finally:
        CO._await_process = real
    now_ = c._optimization_result
    assert now_.power_schedule == booked.power_schedule and now_.dhw_power_schedule == booked.dhw_power_schedule, "the plan in force changed"


async def horizon(r, kind, bad):
    c, day = r.coord, T0.replace(hour=0)
    rows = [{"starts_at": (T0 + timedelta(hours=h)).isoformat(), "total": 1.0} for h in range(-24, 48)]
    keep = c._prices, c._weather_forecast
    c._prices = [] if bad and kind == "no" else [x for x in rows if x["starts_at"] > (T0 + timedelta(days=1)).isoformat()] if bad and kind == "late" else rows
    c._weather_forecast = [] if bad and kind == "weather" else [{"datetime": (T0 + timedelta(hours=h)).isoformat(), "temperature": 2.0} for h in range(48)]
    try:
        r.arr = c._forecast_arrays(r.now)
    finally:
        c._prices, c._weather_forecast = keep


async def pv(r, bad):
    r.hass.states.set("sensor.pv", FakeState("unknown" if bad else "1.0", last_updated=r.now, attributes={} if bad else {
        "watts": {(T0 + 15 * MIN * i).isoformat(): 500 for i in range(-48, 192)}}))
    MODS["pv_forecast"].read_forecast(r.entry, lambda: CO._live_reader(r.coord), ["sensor.pv"], T0.replace(hour=0), 96, 48)


async def solar(r, loc, home):
    c, r.hass.config.latitude, r.hass.config.longitude = r.coord, home, home
    cfg = getattr(c, "_ctx", c)._config
    object.__setattr__(cfg, "solar_forecast_source", "open_meteo")
    object.__setattr__(cfg, "solar_location", loc)
    c._solar_forecast_source = lambda: "open_meteo"
    real = CO.OpenMeteoSolar.async_refresh
    async def no_net(self, now): return None
    CO.OpenMeteoSolar.async_refresh = no_net
    try:
        await c._fetch_solar_forecast()
    finally:
        CO.OpenMeteoSolar.async_refresh = real


async def tibber(r, bad):
    row = lambda h, t: {"startsAt": (T0 + timedelta(hours=h)).isoformat(), "total": t, "level": "NORMAL"}  # noqa: E731
    body = {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {
        "today": [row(h, 1e6 if bad and h == 3 else 1.0) for h in range(24)], "tomorrow": []}}}]}}}
    async def post(session, token, query): return 200, body
    real, PM._tibber_post = PM._tibber_post, post
    try:
        r.pulled = await PM.pull_prices(None, {"price_source": "tibber", "tibber_token": "x"}, None, "SEK", owner=r.entry)
    finally:
        PM._tibber_post = real


async def stamp_ahead(r, bad):
    r.freeze = ("sensor.tank",) if bad else ()
    r.hass.states.set("sensor.tank", FakeState("40.0", unit="°C", last_updated=r.now + (timedelta(hours=3) if bad else timedelta(0))))
    await r.coord._update_current_state()


async def store_save(r, bad):
    held = await OR._armed_record(r.hass, r.entry)
    real = storage.Store.async_save
    async def broken(self, data): raise OSError("disk full")
    if bad:
        r.unsave = real
        storage.Store.async_save = broken
    else:
        storage.Store.async_save = r.unsave
    await OR._save(held)


async def store_read(r, kind):
    st = r.st = getattr(r, "st", None) or STO.QuarantiningStore(r.hass, 1, "heatpump_optimizer_x_off_restore")
    real = storage.Store.async_load
    async def broken(self): raise OSError("read failed")
    async def newer(self): return await self._async_migrate_func(2, 1, {})
    async def fine(self): return {}
    storage.Store.async_load = {"bad": broken, "newer": newer, "ok": fine}[kind]
    try:
        await st.async_load()
    except (OSError, NotImplementedError):
        pass
    finally:
        storage.Store.async_load = real
    await st.async_save({"a": 1})


async def unusable(r, bad):
    OR._armed_of(r.entry, {"armed": {"pump_arbiter_supply": "nonsense" if bad else None}})


async def restore_fail(r, bad):
    """A mode change to Off with the entities refusing, then the cycle's retry; the optimizer is then set back."""
    c = r.coord
    r.refuse = (lambda e: True) if bad else (lambda e: False)
    r.bad_topics = {"ecl/set", "ecl/cmd"} if bad else set()
    if bad:
        await c.async_set_mode("off")
    else:
        await OR.async_cycle(r.hass, r.entry, CO._ctx_of(c)._config if not hasattr(c, "_config") else c._config, off=True, stale=False)
        r.left = dict((await OR._armed_record(r.hass, r.entry)).armed)
        r.restored = {e: r.hass.states.get(e).state for e in (SUP, MODE, DHW, SPACE, VALVE, FREQ, OFFSET)}
        p = c._optimization_result
        await c.async_set_mode("auto")
        r.set_plan(p or r.booked)
        await r.cycle()


async def release_raises(r, bad):
    if bad:
        r.rel = dict(OR._RELEASES)
        async def boom(*a): raise RuntimeError("release failed")
        for k in OR._RELEASES:
            OR._RELEASES[k] = boom
    else:
        OR._RELEASES.update(r.rel)
    await restore_fail(r, bad)
    if bad:
        r.refuse = lambda e: False


async def before_stop(r, kind):
    """Home Assistant stops inside the state; the after half is the next start's record."""
    held = await OR._armed_record(r.hass, r.entry)
    if kind == "end":
        held.closing, held.let_go_by = False, None
        r.refuse = lambda e: False
        await r.cycle()
        return
    real, OR._BEFORE_STOP = OR._BEFORE_STOP, {k: None for k in OR._BEFORE_STOP}
    async def boom(*a): raise RuntimeError("hook failed")
    async def slow(*a): raise TimeoutError
    for k in OR._BEFORE_STOP:
        OR._BEFORE_STOP[k] = boom if kind == "raise" else slow
    try:
        await OR.async_let_go(r.hass, r.entry, CO._ctx_of(r.coord)._config, "stop")
    finally:
        OR._BEFORE_STOP = real


async def disinfect(r, kind):
    g = r.coord._legionella
    sw = g.disinfect
    sees = lambda: sw.observe(CO._live_reader(r.coord))  # noqa: E731
    sees()
    if kind == "raise":
        r.refuse = lambda e: e == DIS
        await g._drive_switch(True)
    elif kind == "deaf":
        r.hass.services.async_register("homeassistant", "turn_on", nothing_call)
        await g._drive_switch(True)
    elif kind == "on":
        await g._drive_switch(True)
    elif kind == "hand":  # switched off by hand: the record is dropped, no write
        await g._drive_switch(True)
        r.put(DIS, "off")
        sees()
        await sw.release(r.now)
    elif kind == "lost":
        await g._drive_switch(True)
        r.away(DIS, True)
        sees()
        sw._readings[DIS] = (None, "missing_entity")
        await sw.release(r.now)
        await sw.release(r.now + 31 * MIN)
        r.away(DIS, False)
    elif kind == "end":
        r.refuse = lambda e: False
        r._services()
        sw.end_boost()
        await g._drive_switch(True)
        r.dis_on = r.hass.states.get(DIS).state
        sees()
        await g._drive_switch(False)
        r.dis_off = r.hass.states.get(DIS).state
        r.hass.states.get(DIS).state = "off"
        sees()
        await g._drive_switch(False)


async def nothing_call(call): pass


async def ai(r):
    ok = MODS["assistant_flow"].ai_task_available
    MODS["assistant_flow"].ai_task_available = lambda hass: True
    try:
        await MODS["assistant_flow"].async_answer_from_ai_task(r.hass, "ai_task.x", "text", ["dhw_setpoint"])
    finally:
        MODS["assistant_flow"].ai_task_available = ok


async def cooling(r, bad):
    r.put(MODE, "Cool")
    r.refuse = (lambda e: e == MODE) if bad else (lambda e: False)
    if bad:
        await r.cycle()


async def cooling_end(r):
    r.refuse = lambda e: False


async def cap(r):
    h = HC.state_for(r.entry)
    r.caps = list(h.writes)
    h.writes.extend([time.monotonic()] * 500)


async def uncap(r):
    h = HC.state_for(r.entry)
    h.writes.clear(), h.writes.extend(r.caps)


async def deaf_curve(r):
    """The curve entity reverts to 0 after every write; the arm's clock is moved past its grace."""
    r.hook2 = True
    h = HC.state_for(r.entry)
    h.written_at -= 200
    r.put(OFFSET, 0 if h.written != 0 else 3)
    h.misses = 2
    await r.cycle()


async def curve_end(r):
    r.put(OFFSET, HC.state_for(r.entry).written or 0)


async def missed_persistent(r):
    st = await OR.async_consumer_state(r.hass, r.entry, HC.CONSUMER)
    if st.get("written") is not None:
        r.put(OFFSET, st["previous"])
        st["misses"] = 1


PERS = {"heat_curve_target_kind": "persistent", "heat_curve_persistent_min_dwell_minutes": 0, "heat_curve_persistent_writes_per_day": 24}


def arm_unread(e):
    async def begin(r):
        held = await OR._armed_record(r.hass, r.entry)
        r.dropped = dict(held.armed)
        held.armed.clear()
        r.keep = r.hass.states.get(e)
        r.hass.states.set(e, FakeState("unknown", last_updated=r.now, unit="°C", attributes=r.keep.attributes))
    async def end(r):
        now = r.hass.states.get(e)
        if now.state == "unknown":
            r.hass.states.set(e, FakeState(r.keep.state, last_updated=r.now, unit="°C", attributes=r.keep.attributes))
    return {}, begin, end


L = lambda f, *a: (lambda r: f(r, *a))  # noqa: E731
FAULTS = {
    "none": ({}, nothing, nothing),
    "supply_raises": refuse(SUP), "mode_raises": refuse(MODE), "setpoints_raise": refuse(SPACE, DHW), "valve_raises": refuse(VALVE),
    "freq_raises": refuse(FREQ), "circ_raises": refuse(CIRC, VVC), "curve_raises": refuse(OFFSET),
    "supply_gone": gone(SUP), "mode_gone": gone(MODE), "dhw_gone": gone(DHW), "space_gone": gone(SPACE), "valve_gone": gone(VALVE),
    "freq_gone": gone(FREQ), "circ_gone": gone(CIRC), "curve_gone": gone(OFFSET),
    "mqtt_raises": called(lambda r: _topics(r, {"ecl/set", "ecl/cmd"}), lambda r: _topics(r, set())),
    "curve_unit": attrs(OFFSET, {"unit": "bar"}), "curve_narrow": attrs(OFFSET, {"attributes": {"min": 0, "max": 0}}),
    "curve_deaf": ({}, deaf_curve, curve_end), "curve_cap": ({}, cap, uncap),
    "pers_unit": attrs(OFFSET, {"unit": "bar"}, PERS), "pers_narrow": attrs(OFFSET, {"attributes": {"min": -2, "max": -2}}, PERS),
    "pers_raises": (PERS, refuse(OFFSET)[1], refuse(OFFSET)[2]), "pers_same": (PERS, nothing, nothing), "pers_missed": (PERS, missed_persistent, nothing),
    "valve_flow_one_zone": ({"mixing_valve_write_target_kind": "flow"}, nothing, nothing),
    "space_misdeclared": ("indoor", attrs(SPACE, {"attributes": {"min": 25, "max": 60}})[1], attrs(SPACE, {})[2]),
    "limit_dropped": attrs(SPACE, {"attributes": {"min": 32}}, {"space_setpoint_high_limit_c": 30.0}),
    "off_loop": called(L(off_loop, True), L(off_loop, False)), "solve": called(L(solve, True), L(solve, False)),
    "no_prices": called(L(horizon, "no", True), L(horizon, "no", False)), "late_prices": called(L(horizon, "late", True), L(horizon, "late", False)),
    "no_weather": called(L(horizon, "weather", True), L(horizon, "weather", False)),
    "pv": called(L(pv, True), L(pv, False), extra={"pv_forecast_entities": ["sensor.pv"]}),
    "solar_location": called(L(solar, {"latitude": "abc", "longitude": "x"}, 60.0), L(solar, {"latitude": 60, "longitude": 18}, 60.0)),
    "solar_home": called(L(solar, None, None), L(solar, None, 60.0)),
    "tibber": called(L(tibber, True), L(tibber, False)), "future_stamp": called(L(stamp_ahead, True), L(stamp_ahead, False)),
    "store_save": called(L(store_save, True), L(store_save, False)), "store_unread": called(L(store_read, "bad"), L(store_read, "ok")),
    "store_version": called(L(store_read, "newer"), L(store_read, "ok")), "unusable": called(L(unusable, True), L(unusable, False)),
    "restore_fails": called(L(restore_fail, True), L(restore_fail, False)), "release_raises": called(L(release_raises, True), L(release_raises, False)),
    "stop_hook_raises": called(L(before_stop, "raise"), L(before_stop, "end")), "stop_hook_slow": called(L(before_stop, "slow"), L(before_stop, "end")),
    "baseline_unread": arm_unread(VALVE), "disinfect_raises": called(L(disinfect, "raise"), L(disinfect, "end")),
    "disinfect_deaf": called(L(disinfect, "deaf"), L(disinfect, "end")), "disinfect_by_hand": called(L(disinfect, "hand"), L(disinfect, "end")), "disinfect_lost": called(L(disinfect, "lost"), L(disinfect, "end")),
    "cooling": ({"no_cooling_circuit": True}, L(cooling, False), cooling_end),
    "cooling_raises": ({"no_cooling_circuit": True}, L(cooling, True), cooling_end), "cooling_mid": ({"no_cooling_circuit": True}, L(cooling, False), cooling_end), "ai_task": called(ai, nothing),
}


async def _topics(r, bad): r.bad_topics = bad


AT = {"restore_fails": 16, "release_raises": 16, "stop_hook_raises": 16, "stop_hook_slow": 16, "space_misdeclared": 14, "cooling_mid": 17, "pers_missed": 17}
WIN, OUT = (14, 19), 21  # the fault's minutes; the row is owed again from OUT


def scenario(state, fault, p1=False):
    HIT.clear(); storage._DISK.clear(); storage._VERSIONS.clear()
    extra, begin, end = FAULTS[fault]
    unit = "indoor" if extra == "indoor" else "flow"
    extra = {} if extra == "indoor" else extra
    seq = {"idle": ["partial", "idle", "partial", "idle"], "baseline": ["partial"], "disinfection": ["dhw-only", "partial", "full", "idle"]}.get(state) or \
        ["idle", state if state in KW else "partial", "full", "idle"]
    duty = state if state in ("observe", "off") else "control"
    kw = dict(unit=unit, tank=40, inlet=28, duty=duty, extra={**BASE, **extra}, phase=22 if fault in ("pers_same", "pers_missed") else 5, on="on" if seq[0] != "idle" else "off")
    err = []

    async def hook(m, r):
        try:
            if m == max(WIN[0], AT.get(fault, 0)):
                await begin(r)
            if state == "unavailable" and m in (WIN[0], WIN[1]) and fault != "space_gone":
                r.away(SPACE, m == WIN[0])
            if m == WIN[1]:
                await end(r)
            if state == "boost-partial" and m in (15, 30):
                boost.held_for(r.coord).set("space", m == 15, r.now, duration=timedelta(hours=1))
                await r.coord.async_apply_held()
            if state == "disinfection" and m == 0:  # the plan's own disinfection command on step k opens and holds the cycle
                g, act = r.coord._legionella, r.coord._legionella._action
                r.coord._thermal_params.dhw_legionella_enabled = True
                g._action = lambda: {**act(), **({"dhw_reason": MODS["legionella"].REASON_LEGIONELLA} if NOW[0] < 30 else {})}
        except Exception:  # noqa: BLE001 - a rig fault is a red cell, never a pass
            err.append(traceback.format_exc(limit=-4))
    if state in ("restart", "upgrade"):
        first = R(seq, **kw)
        seed_freq(first).run(13)
        if state == "upgrade":
            doc = json.loads((HERE / "upgrade_store.json").read_text())
            storage._DISK.clear(); storage._VERSIONS.clear()
            for k, v in doc["disk"].items():
                storage._DISK[k.replace(doc["entry"], first.entry.entry_id)] = v.replace(doc["entry"], first.entry.entry_id)
            storage._VERSIONS.update({k.replace(doc["entry"], first.entry.entry_id): v for k, v in doc["versions"].items()})
        r = R(seq, unit=unit, now=T0 + 13 * MIN, entry=first.entry, hass=first.hass, phase=kw["phase"], pump=first.pump)
        r.topics, r.shift, span = first.topics, 13, 32
        r.set_plan(first.coord._optimization_result)
        r.t0 = T0
        log0 = first.log
    else:
        r, span, log0 = R(seq, **kw), 45, []
    r.hook = lambda m: hook(m, r)
    r.booked = r.coord._optimization_result
    seed_freq(r)
    looks = []
    real_step = r.pump.step

    def step(rig):
        real_step(rig)
        off = rig.hass.states.get(OFFSET).state
        looks.append((NOW[0], {**{e: rig.hass.states.get(e).state for e in (SUP, MODE, DHW, SPACE, VALVE, CIRC, FREQ)},
                               "topic": rig.topics.get("ecl/set"), "offset": off}))
    r.pump.step = step
    try:
        r.run(span)
    except Exception:  # noqa: BLE001
        err.append(traceback.format_exc(limit=-4))
    finally:
        if hasattr(r, "unsave"):
            storage.Store.async_save = r.unsave
        if hasattr(r, "rel"):
            OR._RELEASES.update(r.rel)
    wrong, prev, plan_ = [], "on", r.booked
    for m, s in looks:
        k = m // 15
        if m >= 15 and m < 45:
            if state == "baseline":
                w = {MODE: "Heating + DHW", DHW: 50.0}
            else:
                w = wanted(seq[k], k, m % 15, plan_.optimal_setpoints, plan_.valve_target_schedule[k], unit, "fork")
                w["topic"] = w["offset"] = plan_.displace_schedule[k]
                if fault.startswith("pers"):
                    w.pop("offset")
                w.pop(FREQ, None)  # D16-s2-01 owns it
                if duty != "control":
                    w = {x: w[x] for x in (SUP,)}
                if state == "boost-partial" and k == 1:
                    w.pop("topic"), w.pop("offset", None)  # a boost commands the displace band's top, not the plan's
                    w[SPACE] = 63.0 if unit == "flow" else r.coord._opt_config.max_temp
                if state == "disinfection" and k == 1:
                    w[MODE], w[DHW] = "Heating + DHW", float(r.coord._thermal_params.dhw_cycle_temp or 0)
            fresh = s[SUP] == "on" and prev != "on"
            for e, v in w.items():
                if e in (MODE, DHW, SPACE) and (s[SUP] != "on" or fresh) and state != "baseline":
                    continue
                if not (float(s[e]) == float(v) if e == "topic" and s[e] is not None else s[e] == v or s[e] not in (None, "unknown") and v != "Heating + DHW" and holds(v, s[e])):
                    wrong.append((m, e, str(v), str(s[e])))
        prev = s[SUP]
    hits = defaultdict(list)
    for m, si, a in HIT:
        if WIN[0] <= m < 30:
            hits[si].append((m, a))
    kwh = [round(sum(u for u, _, _ in r.pump.trace[a:b]), 3) for a, b in ((15, 30), (30, 45))]
    return {"state": state, "fault": fault, "wrong": wrong, "hits": {k: v[:6] for k, v in hits.items()}, "kwh": kwh,
            "starts": r.pump.starts, "err": err, "why": getattr(r, "why", None),
            "sent": [(int((t - T0) / MIN), e, v) for t, e, v, _ in r.sent if t >= T0 + 14 * MIN],
            "left": getattr(r, "left", None), "dis": [getattr(r, "dis_on", None), getattr(r, "dis_off", None)]}


def owe_displace():
    """The perturbation of D16-s2-02's displace seam: a publish that did not go out answers owed, so the next tick sends it."""
    real = Coord.async_publish_current_action

    async def owed(self, *a, **k):
        await real(self, *a, **k)
        return bool(self._current_action) and not self._ecl110_last_payload and not CO._space_let_go(self)
    Coord.async_publish_current_action = owed


if "--owe-displace" in sys.argv:
    owe_displace()


def work(a):
    if a[2]:
        arb.plan_step_index = (lambda real: lambda result, now: real(result, now - 15 * MIN))(REAL_INDEX)
    return scenario(a[0], a[1])


REAL_INDEX = arb.plan_step_index


def store_of_previous():
    """The previous tag's own process writes the store the upgrade state reads."""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        git = subprocess.run(["git", "archive", "v11.3.5", "custom_components", "tests"], capture_output=True, check=True)
        subprocess.run(["tar", "-x", "-C", tmp], input=git.stdout, check=True)
        out = subprocess.run([sys.executable, str(HERE / "states.py"), "--write-store", "flow"], capture_output=True, text=True, check=True,
                             env={**os.environ, "D16_PKG": f"{tmp}/custom_components", "D16_TESTS": f"{tmp}/tests", "PYTHONPATH": f"{tmp}/tests/hastub"})
    (HERE / "upgrade_store.json").write_text(next(l for l in out.stdout.splitlines() if l.startswith("STORE"))[5:])


if __name__ == "__main__":
    c0, t0 = time.process_time(), time.thread_time()
    pick = lambda n, d: [sys.argv[sys.argv.index(n) + 1]] if n in sys.argv else d  # noqa: E731
    if not (HERE / "upgrade_store.json").exists():
        store_of_previous()
    p1 = "--p1" in sys.argv
    jobs = [(s, f, p1) for s in pick("--state", STATES) for f in (["none"] if p1 else ["none"] + [x for x in pick("--fault", list(FAULTS)) if x != "none"])]
    with ProcessPoolExecutor(3) as ex:
        out = list(ex.map(work, jobs, chunksize=4))
    (HERE / ("cells_p1.json" if p1 else "cells_part.json" if "--fault" in sys.argv or "--state" in sys.argv or "--owe-displace" in sys.argv else "cells.json")).write_text(json.dumps(out))
    ctl = {o["state"]: o for o in out if o["fault"] == "none"}
    seen, tot = defaultdict(set), 0
    for o in out:
        base = {tuple(w[:2]) for w in ctl[o["state"]]["wrong"]}
        o["late"] = [w for w in o["wrong"] if w[0] >= OUT and tuple(w[:2]) not in base]
        o["dk"] = round(max(abs(a - b) for a, b in zip(o["kwh"], ctl[o["state"]]["kwh"])), 3)
        for s in o["hits"]:
            seen[s].add(o["state"])
        if o["late"] or o["err"] or o["fault"] == "none":
            print(f"RUN state={o['state']} fault={o['fault']} late={len(o['late'])} wrong={len(o['wrong'])} dkwh={o['dk']} starts={o['starts']} "
                  f"{o['late'][:2] or o['wrong'][:2]} {o['err'][:1]}")
    for f in FAULTS:
        mine = [o for o in out if o["fault"] == f]
        if any(o["late"] for o in mine):
            print(f"RESULT late_{f}={sum(len(o['late']) for o in mine)} min over {sum(bool(o['late']) for o in mine)} states")
    for s in SITES:
        print("SITE", s.replace("custom_components/heatpump_optimizer/", ""), len(seen[s]), "closed in:", ",".join(x for x in STATES if x not in seen[s]) or "-")
    print(f"RESULT runs={len(out)} count\nRESULT cells={len(SITES) * len(STATES)} count\nRESULT entered={sum(len(v) for v in seen.values())} count")
    print(f"RESULT silent={sum(not seen[s] for s in SITES)} count\nRESULT control_wrong={sum(len(c['wrong']) for c in ctl.values())} min")
    print(f"RESULT rig_errors={sum(bool(o['err']) for o in out)} count")
    tail_results(c0, t0)
