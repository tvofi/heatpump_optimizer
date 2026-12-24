"""D6-s11 list G: whether each Norwegian repair-notice sentence is what production does.

Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_g.py [probe ...]
Expected: PROBE lines; HOLDS for true sentences, FAILS for false ones; 0 errored.
Baseline: 3b7bae2f. Machine: 4-CPU Linux container.
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from probe_lib import probe, main
import asyncio, inspect, json, logging
from dataclasses import replace
from datetime import timedelta
from types import SimpleNamespace as NS
logging.disable(logging.CRITICAL)

from harness import FakeHass, FakeState, FakeEntry
from homeassistant.util import dt as dt_util
from heatpump_optimizer import (boost, coordinator as co, config_flow, currency, fault_hold, issues, legionella as lg,
    mixing_valve, notifier, price_model as pm, pump_arbiter as pa, pump_signals as ps, repairs, scenario_offer,
    setpoint_check as sc, slab_seed, store as st, supply_hold as sh, disinfection as dis, inputs as inp_mod, comfort_band,
    const as c, snapshots, accuracy, quiet_windows as qw, frost_hold)
from heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel, ThermalState

PKG = os.path.dirname(co.__file__)
NB = json.load(open(os.path.join(PKG, "translations/nb.json")))
run = asyncio.run
C = co.HeatPumpOptimizerCoordinator


def iss(hass):
    return {i[1]: i[2] for i in getattr(hass, "issues", [])}


def hass_with(**states):
    return FakeHass({k.replace("__", "."): v for k, v in states.items()})


def S(state, **attrs):
    return FakeState(state, attributes=attrs)


def src(obj):
    return inspect.getsource(obj)


# ---------------------------------------------------------------- price outage
def price_coord(hass):
    return NS(hass=hass, _tibber_outage_cycles=0, _tibber_reauth_started=False)


class Post:
    def __init__(self, status, payload):
        self.r = (status, payload)

    async def __call__(self, *a):
        return self.r


def failures():
    """Every failure class, produced by pull_prices itself."""
    import aiohttp
    old = pm._tibber_post
    out = {}
    try:
        cfg = {"tibber_token": "t"}
        out["_no_token"] = run(pm.pull_prices(None, {}))[1]
        for key, status, payload in (
                ("_http_status", 500, None),
                ("_no_prices", 200, None),
                ("_no_homes", 200, {"data": {"viewer": {"homes": []}}}),
                ("", 200, {"errors": "boom"})):
            pm._tibber_post = Post(status, payload)
            out[key] = run(pm.pull_prices(None, cfg))[1]
    finally:
        pm._tibber_post = old
    out["_network"] = pm.fetch_error(aiohttp.ClientError(), "x")
    ent = {"price_source": "entity", "price_entity": "sensor.p"}
    out["_entity_empty"] = run(pm.pull_prices(None, ent, None))[1]
    out["_entity_no_series"] = run(pm.pull_prices(None, ent, S("1.0")))[1]
    return out


def outage(failure, covering):
    h = FakeHass()
    ok = issues.note_price_outage(h, failure, 1, False, covering,
                                  (f"price_feed_stale{failure.price_suffix}", failure.price_placeholders()))
    return ok, iss(h).get("price_feed_stale")


@probe
def price_classes():
    got = {}
    for suf, f in failures().items():
        _, i = outage(f, [1.0])
        got[suf] = (i["translation_key"], i["translation_placeholders"])
    ok = all(k == f"price_feed_stale{s}" for s, (k, _) in got.items())
    ok = ok and got[""][1]["error"].startswith("Tibber API errors") and got["_http_status"][1] == {"status": "500"}
    return ok, got


@probe
def price_bridged():
    h = FakeHass()
    co_ = price_coord(h)
    co_._known_prices_for = lambda t: [1.0]
    C._tibber_fetch_failed(co_, pm.PriceFailure("x", pm.NO_PRICES))
    return "price_feed_stale" in iss(h), "covering prices: no raise, repair up: %s" % list(iss(h))


@probe
def price_runs_out():
    h = FakeHass()
    co_ = price_coord(h)
    try:
        C._tibber_fetch_failed(NS(**vars(co_), _known_prices_for=lambda t: []), pm.PriceFailure("x", pm.NO_PRICES))
    except Exception as e:
        return type(e).__name__ == "UpdateFailed", type(e).__name__
    return False, "no raise"


@probe
def price_notice_clears_after_reload():
    h = FakeHass()
    a = price_coord(h)
    a._known_prices_for = lambda t: [1.0]
    C._tibber_fetch_failed(a, pm.PriceFailure("x", pm.NO_PRICES))
    C._tibber_fetch_recovered(a)
    same = "price_feed_stale" not in iss(h)
    C._tibber_fetch_failed(a, pm.PriceFailure("x", pm.NO_PRICES))
    b = price_coord(h)  # entry reload (options save / reauth): a new coordinator, latch 0
    C._tibber_fetch_recovered(b)
    return "price_feed_stale" not in iss(h), f"same instance clears={same}; after reload a successful fetch leaves {list(iss(h))}"


# ---------------------------------------------------------------- COP / accuracy
@probe
def cop_figures():
    h = FakeHass()
    now = dt_util.now()
    me = NS(hass=h, currency="NOK", _prices=[{"total": 2.0}], _measured_cop=NS(cop=2.4),
            _ledger=NS(month_summary=lambda k: {"spot": {"kwh": 10.0 * now.day}}))
    C._raise_cop_issue(me, 3.0)
    p = iss(h)["cop_degradation"]["translation_placeholders"]
    return p == {"shortfall_percent": "20", "cost_month": "120", "currency": "NOK"}, p


@probe
def cop_clears_on_recovery():
    s = src(C)
    i = s.find('async_delete_issue(self.hass, DOMAIN, "cop_degradation")')
    ok = "if self._cop_health_cusum.tripped:\n                    self._raise_cop_issue" in s and i > 0
    return ok, "source: delete when the CUSUM changes to untripped; baseline frozen while tripped"


@probe
def accuracy_days():
    r = snapshots.SnapshotRing()
    now = dt_util.now()
    got = [r.observe_bias(now + timedelta(days=d), 5.0, True) for d in range(snapshots.BIAS_TRIP_DAYS)]
    return got[-1] and not any(got[:-1]) and r.auto_rollback_justified, f"alarm on counted day {snapshots.BIAS_TRIP_DAYS}, one-sided"


@probe
def rollback_best():
    r = snapshots.SnapshotRing(snapshots=[{"healthy": True, "taken_at": "2026-01-01T00:00:00+00:00", "accuracy": {"temperature_bias": 0.0}, "learners": {}},
                                          {"healthy": False, "taken_at": "2026-01-08T00:00:00+00:00", "accuracy": {"temperature_bias": 0.0}, "learners": {}}])
    best = r.best_restore()
    s = src(C._async_watch_learning_drift)
    ok = best is not None and best["taken_at"].startswith("2026-01-01") and "auto_rollback_justified" in s and '"accuracy_drift_rolled_back" if rolled_back' in s
    return ok, f"source: auto rollback to best_restore={best and best['taken_at']}, newer unhealthy skipped"


@probe
def refit_advice():
    card = open(os.path.join(PKG, "www/heatpump-optimizer-card.js")).read()
    name = NB["entity"]["sensor"]["model_restart_advisor"]["name"]
    ok = (accuracy.REFIT_SETTLED_DAYS == 3.0 and accuracy.REFIT_BAND_PERCENT == 10 and name == "Modellomstartsrådgiver"
          and '"header.tab_advisor": "Rådgiver"' in card and "restore_snapshot" in card and "adopt_refit" in card
          and NB["services"]["restore_learned_snapshot"]["name"] == "Gjenopprett lært øyeblikksbilde")
    a = co.restart_advice(NS(alarmed=False), 1.0, None, None, 0.5)
    return ok and a["refit"] is None and a["restore"] is None, "3 settled days, band 10 %, card offers restore+refit, names match; no offer without alarm"


@probe
def refit_needs_accept():
    s = src(co.restart_advice)
    d = src(C._async_watch_learning_drift)
    return "adopt" not in s.split('"""')[-1] and "async_adopt_heat_loss_refit" not in d, "source: drift watch never adopts a refit; advice only"


# ---------------------------------------------------------------- frequency
@probe
def freq_fallback():
    from heatpump_optimizer import freq_control as fc
    w = fc.FrequencyWatchdog()
    w.note_command(50.0)
    hits = [w.note_report(20.0) for _ in range(5)]
    me = NS(_ctx=NS(_config=NS(compressor_freq_entity="number.f", compressor_freq_sensor=None, freq_control_mode="control")), _freq_fallback=True)
    mode = C._freq_mode(me)
    return any(hits) and mode == "observe", f"trips after {hits.index(True)+1} reports; latched mode={mode}"


@probe
def freq_rearm():
    h = FakeHass()
    issues.create_issue(h, c.DOMAIN, "freq_watchdog")
    cfg = NS(compressor_freq_entity="number.f", freq_control_mode="observe")
    me = NS(hass=h, _ctx=NS(_config=cfg), _freq_fallback=True, _freq_watchdog=NS(reset=lambda: None),
            _spawn=lambda x: None, _async_save_thermal_learning=lambda: None,
            _freq_entity_reading=lambda: (None, 20.0, 90.0, None))
    C._observe_frequency(me)
    lab = NB["options"]["step"]["entities_metering"]["sections"]["compressor"]["data"]["freq_control_mode"]
    return me._freq_fallback is False and not iss(h) and lab == "Frekvensmodus", f"observe pass re-arms, issue gone; label={lab}"


# ---------------------------------------------------------------- solve
@probe
def solve_count():
    h = FakeHass()
    last = dt_util.now() - timedelta(minutes=45)
    me = NS(hass=h, _solve_failures=0, _last_optimization=last)
    old = co.log_held
    co.log_held = lambda *a, **k: None
    try:
        for n in range(3):
            co._note_solve_failure(me, RuntimeError("x"))
    finally:
        co.log_held = old
    p = iss(h)["solve_failures"]["translation_placeholders"]
    limit = co.plan_stale_limit_minutes(NS(optimization_interval=15))
    still = 45 <= limit
    return not still, f"raised {p}; at 15-min interval the 45-min-old plan is still acted on (stale only past {limit:.0f} min), text says 'until recently acted on'"


@probe
def solve_let_go():
    lim = co.plan_stale_limit_minutes(NS(optimization_interval=30))
    me = NS(_mode=c.MODE_AUTO, _plan_is_stale=lambda: True)
    return lim == 90 and co._plan_let_go(me), f"limit {lim} min = 3 intervals (90 floor); stale plan is let go"


@probe
def solve_suspects():
    h = FakeHass()
    coord = C(h, FakeEntry(data={"tibber_token": "t", "weather_entity": "weather.gone"}))
    run(coord._fetch_weather_forecast())  # a lost weather connection is swallowed
    coord._prices = []
    got = [run(coord.async_run_optimization()) for _ in range(4)]
    counted = coord._solve_failures
    return counted > 0, f"lost price -> {got}; lost weather swallowed; _solve_failures={counted}, so neither raises this notice"


@probe
def solve_clears():
    s = src(C.async_run_optimization)
    return 'async_delete_issue(self.hass, DOMAIN, "solve_failures")' in s, "source: success deletes solve_failures unconditionally"


def fallback_run(n):
    h = FakeHass()
    ran = []
    old = (co._await_process, co.optimize_in_process)

    async def bad(*a):
        raise co.ProcessWorkerUnavailable("dead")
    co._await_process = bad
    co.optimize_in_process = lambda o, i: ran.append(1) or "plan"
    co._WORKER_FALLBACK_CAUSES.clear()
    got = []
    try:
        for _ in range(n):
            try:
                got.append(run(co._await_optimize(h, None, None)))
            except Exception as e:
                got.append(type(e).__name__)
        return h, ran, got
    finally:
        co._await_process, co.optimize_in_process = old


@probe
def worker_inprocess():
    h, ran, got = fallback_run(1)
    p = iss(h)["solve_worker_fallback"]["translation_placeholders"]
    return ran == [1] and p["cause"].endswith("dead"), f"ran in process, cause={p['cause']}"


@probe
def worker_each_time():
    h, ran, got = fallback_run(5)
    return len(ran) == 5, f"5 cycles -> {len(ran)} in-process solves, {got}"


@probe
def worker_clears():
    h, _, _ = fallback_run(1)
    co._clear_worker_fallback(h, None)
    return "solve_worker_fallback" not in iss(h), "a carried solve clears it"


# ---------------------------------------------------------------- floor return
@probe
def floor_silent():
    now = dt_util.utcnow()
    prob = [{"input": c.CONF_FLOOR_RETURN_TEMP_ENTITY, "entity_id": "sensor.fr"}]
    since, a = notifier.floor_return_silence(prob, None, now)
    _, b = notifier.floor_return_silence(prob, since, now + timedelta(minutes=59))
    _, d = notifier.floor_return_silence(prob, since, now + timedelta(minutes=60))
    return a is None and b is None and d == {"entity_id": "sensor.fr", "minutes": "60"}, d


@probe
def floor_carried():
    s = src(C._update_current_state)
    return "if floor_return.ok:" in s and "slab_seed.seed(" in s, "source: slab seeded only from a usable reading; else the model state is kept"


@probe
def floor_silent_clears():
    h = FakeHass()
    w = notifier.FloorReturnWatch(h)
    now = dt_util.utcnow()
    prob = [{"input": c.CONF_FLOOR_RETURN_TEMP_ENTITY, "entity_id": "sensor.fr"}]
    w.handle({"input_problems": prob}, now)
    w.handle({"input_problems": prob}, now + timedelta(minutes=61))
    up = "floor_return_silent" in iss(h)
    notifier.FloorReturnWatch(h).handle({"input_problems": []}, now)
    return up and not iss(h), "raised, then cleared by a reading even from a new watch"


# ---------------------------------------------------------------- pump mode
def mode_read(last_key, age):
    h = hass_with(select__m=S("unavailable"))
    reader = inp_mod.InputReader(h, {c.CONF_HEAT_PUMP_MODE_ENTITY: "select.m"})
    from heatpump_optimizer import pump_mode
    return ps.read(reader, last_good=pump_mode.MODES[last_key], last_good_age_minutes=age)


def mode_notice(h, source, flag, mode):
    me = NS(hass=h, _pump_signals=NS(mode_source=source), _pump_mode_expired_notice=flag, _pump_mode_last_good=mode)
    C._check_pump_mode_expired(me)
    return me


@probe
def mode_hours():
    from heatpump_optimizer import pump_mode
    h = FakeHass()
    mode_notice(h, ps.MODE_SOURCE_EXPIRED, False, pump_mode.MODES["COOL"] if "COOL" in pump_mode.MODES else list(pump_mode.MODES.values())[0])
    p = iss(h)["pump_mode_unreadable"]["translation_placeholders"]
    a = mode_read(list(pump_mode.MODES)[0], 179).mode_source
    b = mode_read(list(pump_mode.MODES)[0], 181).mode_source
    return p == {"hours": "3"} and b == ps.MODE_SOURCE_EXPIRED and a != b, f"{p}, 179min={a} 181min={b}"


@probe
def mode_held_then_released():
    from heatpump_optimizer import pump_mode
    rows = []
    ok = True
    for key, m in pump_mode.MODES.items():
        fresh, old = mode_read(key, 10).mode, mode_read(key, 181).mode
        ok &= fresh.label == m.label and old.space_heat and old.dhw and not old.cooling
        h = FakeHass()
        mode_notice(h, ps.MODE_SOURCE_EXPIRED, False, m)
        tk = iss(h)["pump_mode_unreadable"]["translation_key"]
        d = NB["issues"][tk]["description"]
        ok &= tk == f"pump_mode_unreadable_{m.text_key}"
        rows.append((tk, fresh.space_heat, fresh.dhw))
    return ok, rows


@probe
def mode_notice_clears_after_reload():
    from heatpump_optimizer import pump_mode
    h = FakeHass()
    m = list(pump_mode.MODES.values())[0]
    a = mode_notice(h, ps.MODE_SOURCE_EXPIRED, False, m)
    mode_notice(h, ps.MODE_SOURCE_LIVE, True, m)
    same = "pump_mode_unreadable" not in iss(h)
    mode_notice(h, ps.MODE_SOURCE_EXPIRED, False, m)
    mode_notice(h, ps.MODE_SOURCE_LIVE, False, None)  # new coordinator after reload, entity reporting
    return "pump_mode_unreadable" not in iss(h), f"same instance clears={same}; after a reload the live entity leaves {list(iss(h))}"


# ---------------------------------------------------------------- disinfection switch
def switch(states, service=None, mode="control"):
    async def svc(domain, name, data, blocking=False):
        if service:
            service(name, data)
    cfg = {c.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.d", "dhw_disinfection_mode": mode}
    return dis.DisinfectionSwitch(cfg, svc, lambda e: states.get(e)), cfg


@probe
def switch_lost():
    d, _ = switch({})
    d.owned = ["switch.old"]
    now = dt_util.now()
    run(d.release(now))
    run(d.release(now + timedelta(minutes=29)))
    a = list(d.lost)
    run(d.release(now + timedelta(minutes=31)))
    return a == [] and d.lost == ["switch.old"] and d.owned == [], f"at 29 min {a}; at 31 min lost={d.lost}, record dropped"


@probe
def switch_already_on():
    calls = []
    d, _ = switch({"switch.d": "on"}, lambda n, x: calls.append(n))
    d.observed = True
    run(d.turn_on(dhw_blocked=False))
    d._readings = {"switch.d": (True, None)}
    run(d.release(dt_util.now()))
    return calls == [] and d.owned == [], f"already-on switch: calls={calls} owned={d.owned}"


@probe
def switch_refused_call():
    d, _ = switch({"switch.d": "off"})  # the call returns without raising, state stays off
    ok = run(d.turn_on(dhw_blocked=False))
    return not d.failed, f"HA did not refuse (call returned), yet failed={d.failed} raises 'HA refused the call'"


@probe
def switch_retried_every_update():
    calls = []

    def boom(n, x):
        calls.append(n)
        raise RuntimeError("refused")
    d, _ = switch({"switch.d": "off"}, boom)
    for _ in range(6):
        d.observed = False
        run(d.turn_on(dhw_blocked=False))
    return len(calls) == 6, f"6 updates in one boost -> {len(calls)} writes (ON_ATTEMPTS_PER_BOOST={dis.ON_ATTEMPTS_PER_BOOST})"


def guard(h, d, params=None, config=None):
    p = params or ThermalParameters()
    g = lg.LegionellaGuard(h, "e", lambda: p, config or {}, action=lambda: {}, disinfect=d, dhw_blocked=lambda: False)
    g.async_save = lambda: asyncio.sleep(0)
    return g


@probe
def switch_write_notice_clears_after_reload():
    h = FakeHass()

    def boom(n, x):
        raise RuntimeError("refused")
    d, cfg = switch({"switch.d": "off"}, boom)
    a = guard(h, d)
    run(a._drive_switch(True))
    up = "dhw_disinfection_write_failed" in iss(h)
    d2, _ = switch({"switch.d": "off"}, mode="observe")  # user follows the text: mode back to observe -> reload
    run(guard(h, d2)._drive_switch(False))
    d3, _ = switch({"switch.d": "off"}, lambda n, x: None)
    run(guard(h, d3)._drive_switch(False))
    return up and "dhw_disinfection_write_failed" not in iss(h), f"raised={up}; after reload a healthy guard leaves {list(iss(h))}"


@probe
def switch_reverted_twice():
    h = FakeHass()
    states = {"switch.d": "off"}
    d, cfg = switch(states, lambda n, x: states.update({"switch.d": "on" if n == "turn_on" else "off"}))
    g = guard(h, d)
    seen = []
    for i in range(3):
        d.observed = states["switch.d"] == "on"
        if d.memo is True and d.observed is False:
            d.reverted, d.memo = True, None
        run(g._drive_switch(True))
        seen.append("dhw_disinfection_reverted" in iss(h))
        states["switch.d"] = "off"
    return seen == [False, False, True], f"notice per update while pump reverts: {seen}"


@probe
def switch_next_cycle():
    d, _ = switch({})
    d.on_attempts = 2
    d.end_boost()
    return d.on_attempts == 0 and d.memo is None, "end_boost resets the attempt count"


# ---------------------------------------------------------------- legionella
def old_guard(h, days, params=None, config=None):
    params = params or ThermalParameters(dhw_enabled=True)
    d, _ = switch({})
    g = guard(h, d, params, config)
    g.last_cycle = dt_util.now() - timedelta(days=days)
    return g


@probe
def blocked_days():
    got = []
    for extra_h in (1, 25):
        h = FakeHass()
        g = old_guard(h, 0)
        g.last_cycle = dt_util.now() - timedelta(hours=7 * 24 + extra_h)
        g.check_mode_block(True)
        got.append(iss(h)["dhw_legionella_mode_blocked"]["translation_placeholders"]["overdue_days"])
    return got == ["0", "1"], f"overdue by 1 h and by 25 h prints 'due {got} day(s) ago' (rounded up)"


@probe
def blocked_raise():
    h = FakeHass()
    old_guard(h, 20).check_mode_block(False)
    a = bool(iss(h))
    old_guard(h, 20).check_mode_block(True)
    p = iss(h)["dhw_legionella_mode_blocked"]["translation_placeholders"]
    o = src(__import__("heatpump_optimizer.optimizer", fromlist=["x"]))
    return not a and p["interval_days"] == "7" and "dhw_blocked" in o, f"raised only when blocked: {p}; source: optimizer honours dhw_blocked"


@probe
def blocked_clears_when_turned_off():
    h = FakeHass()
    g = old_guard(h, 20)
    g.check_mode_block(True)
    g.check_mode_block(False)
    same = not iss(h)
    g.check_mode_block(True)
    off = ThermalParameters(dhw_enabled=True, dhw_legionella_enabled=False)
    old_guard(h, 20, off).check_mode_block(False)  # options save turning the cycle off reloads
    return not iss(h), f"same instance clears={same}; after turning the cycle off (reload) notice stays: {list(iss(h))}"


@probe
def overdue_raise():
    h = FakeHass()
    old_guard(h, 20, config={c.CONF_DHW_TEMP_ENTITY: "sensor.t"}).check_overdue()
    p = iss(h)["dhw_legionella_overdue"]["translation_placeholders"]
    return p == {"days": "20", "interval_days": "7"}, p


@probe
def retry_a_day():
    g = old_guard(FakeHass(), 8, config={c.CONF_DHW_TEMP_ENTITY: "sensor.t"})
    g.attempt = dt_util.now()
    left = g.due_in_hours()
    return abs(left - 24.0) < 0.2, f"due again in {left} h after a short attempt"


@probe
def overdue_clears_on_credit():
    h = FakeHass()
    g = old_guard(h, 20, config={c.CONF_DHW_TEMP_ENTITY: "sensor.t"})
    g.check_overdue()
    g.store.async_wait_for_read = lambda: asyncio.sleep(0)
    g.raise_unreachable_issue(50.0, 60.0)
    g.raise_unverified_issue(60.0)
    run(g.async_track(61.0))
    return not iss(h), f"after a reading at temperature: {list(iss(h))}"


@probe
def no_reading_no_credit():
    g = old_guard(FakeHass(), 20, config={})
    run(g.async_observe(None, NS(read_bool=lambda *a, **k: NS(ok=False, flag=None, problem="x"))))
    return g.last_cycle < dt_util.now() - timedelta(days=19), "no tank reading: nothing confirms"


@probe
def unreachable_text():
    s = src(lg.LegionellaGuard.async_track_cycle)
    h = FakeHass()
    old_guard(h, 20).raise_unreachable_issue(48.2, 60.0)
    p = iss(h)["dhw_legionella_unreachable"]["translation_placeholders"]
    return p == {"reached": "48.2", "target": "60"} and "self.raise_unreachable_issue(float(peak), target)" in s, p


@probe
def unverified_reset():
    h = FakeHass()
    params = ThermalParameters()
    d, _ = switch({})
    g = guard(h, d, params, {})
    g.last_cycle = dt_util.now() - timedelta(days=8)
    g.boost_active, g.boost_started = True, dt_util.now() - timedelta(hours=1)
    run(g.async_track_cycle(None))
    due = g.due_in_hours()
    return "dhw_legionella_unverified" in iss(h) and due > 160, f"no probe: notice up, next due in {due} h"


@probe
def unverified_label():
    lab = NB["options"]["step"]["entities"]["sections"]["plant"]["data"]["dhw_temp_entity"]
    h = FakeHass()
    g = old_guard(h, 20, config={c.CONF_DHW_TEMP_ENTITY: "sensor.t"})
    g.store.async_wait_for_read = lambda: asyncio.sleep(0)
    g.raise_unverified_issue(60.0)
    run(g.async_track(61.0))
    return lab == "Temperatursensor for varmtvannsberederen" and not iss(h), f"{lab}; cleared by a reading at temperature"


def off_step_world(temp):
    h = hass_with(number__w=S("50", min=30, max=70, step=5, unit_of_measurement="°C"))
    cfg = {"pump_duty_mode": "control", "dhw_setpoint_entity": "number.w"}
    p = ThermalParameters(dhw_enabled=True, dhw_legionella_temp=temp)
    return h, cfg, p


@probe
def off_step_values():
    h, cfg, p = off_step_world(58.0)
    n = lg.OffStepNotice(h)
    n.check(p, cfg)
    v = iss(h)["dhw_legionella_off_step"]["translation_placeholders"]
    return v == {"legionella_temp": "58", "written": "55", "step": "5", "below": "55", "above": "60"}, v


@probe
def off_step_not_credited():
    p = ThermalParameters(dhw_legionella_temp=58.0)
    g = old_guard(FakeHass(), 8, p, {c.CONF_DHW_TEMP_ENTITY: "sensor.t"})
    before = g.last_cycle
    g.store.async_wait_for_read = lambda: asyncio.sleep(0)
    run(g.async_track(55.0))
    return g.last_cycle == before and g._retry_hours() == 24.0, "55 degC under a 58 target credits nothing; retry 24 h"


@probe
def off_step_clears_after_reload():
    h, cfg, p = off_step_world(58.0)
    lg.OffStepNotice(h).check(p, cfg)
    h2, cfg2, p2 = off_step_world(60.0)
    lg.OffStepNotice(h).check(p2, cfg2)  # options save reloads: a new notice object
    return "dhw_legionella_off_step" not in iss(h), f"setting now on the step, after reload: {list(iss(h))}"


@probe
def above_setpoint():
    h = FakeHass()
    p = ThermalParameters(dhw_enabled=True, dhw_setpoint=50.0, dhw_legionella_temp=60.0)
    old_guard(h, 1, p).check_ceiling()
    v = iss(h)["dhw_legionella_above_setpoint"]["translation_placeholders"]
    from heatpump_optimizer.thermal_model import dhw_step_target_c
    every, cyc = dhw_step_target_c(p, False, None), dhw_step_target_c(p, True, None)
    return v == {"legionella_temp": "60", "setpoint": "50", "interval_days": "7"} and every == 50 and cyc == 60, f"{v}; normal step {every}, cycle step {cyc}"


# ---------------------------------------------------------------- currency / price unit / fee
ENT = {"price_source": "entity", "price_entity": "sensor.p"}


def cur_world(unit, ha="SEK"):
    h = hass_with(sensor__p=S("1.0", unit_of_measurement=unit))
    h.config.currency = ha
    return h


@probe
def currency_text():
    h = cur_world("NOK/kWh")
    co._audit_price_units(h, ENT)
    v = iss(h)["price_currency"]["translation_placeholders"]
    return v == {"entity": "sensor.p", "feed": "NOK", "configured": "SEK"} and currency.figure_currency(h, "sensor.p") == "NOK", v


@probe
def currency_labels():
    h = cur_world("NOK/kWh")
    got = [config_flow._money(5, 0.01, h, ENT, p).config["unit_of_measurement"] for p in ("/kWh", "/m³")]
    return got[0] == "SEK/kWh", f"HA=SEK, feed=NOK: money field units {got}"


@probe
def currency_clears():
    h = cur_world("NOK/kWh")
    co._audit_price_units(h, ENT)
    h.config.currency = "NOK"
    co._audit_price_units(h, ENT)
    return "price_currency" not in iss(h) and "_audit_price_units(hass, cfg)" in src(C._fetch_tibber_prices), "cleared by next fetch cycle's audit"


@probe
def currency_reload_names():
    a = "self.currency = figure_currency(hass, price_feed(config))" in src(C.__init__)
    b = "self.currency = figure_currency(self.hass, price_feed(ctx._config), self.currency)" in src(C._update_current_state)
    return a and b, "source: currency resolved at setup (a reload re-resolves) and each cycle"


@probe
def unit_grammar():
    n = inp_mod.normalize_price_per_kwh
    ok = (n(100, "öre/kWh") == 1.0 and n(100, "cent/kWh") == 1.0 and n(1000, "SEK/MWh") == 1.0 and n(0.001, "SEK/Wh") == 1.0
          and n(1, "SEK/m3") is None and inp_mod.price_per_kwh("7", "points") == 7.0)
    h = hass_with(sensor__p=S("1", unit_of_measurement="points"))
    co._audit_price_units(h, ENT)
    v = iss(h)["price_unit_price"]["translation_placeholders"]
    return ok and v == {"entity": "sensor.p", "unit": "points"}, v


@probe
def unit_clears():
    h = hass_with(sensor__p=S("1", unit_of_measurement="points"))
    co._audit_price_units(h, ENT)
    h2 = hass_with(sensor__p=S("1", unit_of_measurement="SEK/kWh"))
    h2.issues = h.issues
    co._audit_price_units(h2, ENT)
    return "price_unit_price" not in iss(h2), "parseable unit clears on the next audit"


def fee_audit(h, fixed, notices=None):
    from heatpump_optimizer.grid_fee import GridFeeSchedule
    sch = GridFeeSchedule.from_config({c.CONF_GRID_FEE_FIXED: fixed, c.CONF_GRID_FEE_MODE: "rules"})
    me = NS(hass=h, currency="SEK", _config_notices=notices or sc.ConfigNotices())
    C._audit_grid_fee(me, sch, None)
    return sch


@probe
def fee_values():
    h = FakeHass()
    sch = fee_audit(h, 25.0)
    a = iss(h)["grid_fee_magnitude"]["translation_placeholders"]
    v = sch.fee_vector([dt_util.now()], None)[0]
    h2 = FakeHass()
    s2 = fee_audit(h2, -0.3)
    b = iss(h2)["grid_fee_sign"]["translation_placeholders"]
    v2 = s2.fee_vector([dt_util.now()], None)[0]
    return a["rate"] == "25.00" and v == 25.0 and b["rate"] == "-0.30" and abs(v2 + 0.3) < 1e-9, f"{a} planned={v}; {b} planned={v2}"


@probe
def fee_clears():
    h = FakeHass()
    fee_audit(h, 25.0)
    fee_audit(h, 0.25)
    title = NB["options"]["step"]["grid_fees"]["title"]
    return "grid_fee_magnitude" not in iss(h) and title == "Overføringsavgifter og avtale", f"cleared by a new instance; page={title}"


# ---------------------------------------------------------------- floor implausible / lower floor / valve / band
@probe
def implausible():
    h = FakeHass()
    n = sc.ConfigNotices()
    sig = NS(mode=NS(dhw=False, space_heat=True), mode_observed=False, defrosting=False)
    ok_hi = slab_seed.judge(n, h, NS(ok=True, value=33.5, entity_id="sensor.fr"), 21.0, sig)
    v = iss(h)["floor_return_implausible"]["translation_placeholders"]
    ok_lo = slab_seed.judge(n, h, NS(ok=True, value=28.0, entity_id="sensor.fr"), 21.0, sig)
    return v == {"entity": "sensor.fr", "reading": "33.5", "room": "21.0", "bound": "12"} and not ok_hi and ok_lo and not iss(h), f"{v}; refused={not ok_hi}; plausible clears"


@probe
def implausible_slab():
    m = ThermalModel(ThermalParameters())
    s = ThermalState(room_temperature=20.0, slab_temperature=21.0)
    m.update_slab_from_return_temp(s, 45.0)
    return s.slab_temperature > 35, f"an accepted 45 degC reading puts the slab at {s.slab_temperature:.1f}"


@probe
def lower_seed():
    s = src(C._update_current_state)
    h = FakeHass()
    me = NS(hass=h, _config_notices=sc.ConfigNotices(), _ctx=NS(_thermal_params=NS(two_zone_enabled=True), _config=NS(lower_floor_temp_entity=None)))
    C._audit_lower_floor_sensor(me)
    card = open(os.path.join(PKG, "www/heatpump-optimizer-card.js")).read()
    return ("state.lower_floor_temperature = state.room_temperature" in s and "lower_floor_modelled" in iss(h)
            and '"series.lower_floor_modelled": "Nedre etasje (modellert)"' in card and "slab_seed.seed(self._thermal_model" in s), \
        "no sensor: lower zone = room sensor, floor return seeds slab only; card trace label matches"


@probe
def lower_assign_page():
    lab = "lower_floor_temp_entity"
    zones = json.dumps(NB["options"]["step"]["thermal_model_zones"])
    ent = NB["options"]["step"]["entities"]["sections"]["plant"]["data"].get(lab)
    rows = [r for r in config_flow._OPTION_FIELDS if r.key == c.CONF_LOWER_FLOOR_TEMP_ENTITY]
    pages = [getattr(r, "page", None) or getattr(r, "step", None) for r in rows]
    return lab in zones, f"field {ent!r} is on page(s) {pages} ('Sensorer og entiteter'), not on the zone page 'Tosonemodell'"


@probe
def valve_notice():
    h = FakeHass()
    p = NS(mixing_valve_target=35.0, comfort_ceiling=23.0)
    mixing_valve.audit_target(sc.ConfigNotices(), h, p)
    v = iss(h)["valve_target_above_comfort"]["translation_placeholders"]
    t = p.mixing_valve_target
    mixing_valve.audit_target(sc.ConfigNotices(), h, NS(mixing_valve_target=0.0, comfort_ceiling=23.0))
    o = src(__import__("heatpump_optimizer.optimizer", fromlist=["x"]))
    return (v == {"target": "35", "ceiling": "23"} and t == 35.0 and not iss(h)
            and "params.mixing_valve_target or params.comfort_ceiling" in o), f"{v}; 0 means ceiling and clears; target unchanged"


@probe
def valve_reads_room():
    kw = dict(outdoor_temp=-5.0, heat_loss_coefficient=0.2, emitter_ua=0.5)
    room, typed = mixing_valve.flow_setpoint(target_temp=21.0, **kw), mixing_valve.flow_setpoint(target_temp=35.0, **kw)
    return typed - room > 14 and "mixing_valve.flow_setpoint" in src(ThermalModel), f"target 21 -> flow {room:.1f}; 35 typed -> {typed:.1f} (house held toward 35)"


@probe
def band_text():
    found = comfort_band.violations({}, {"target_temperature": 25.0, "max_temperature": 23.0})
    h = FakeHass()
    n = sc.ConfigNotices()
    n.report(h, "comfort_band_contradiction", comfort_band.describe(found), comfort_band.numbers(found),
             comfort_band.variant_key(found, "comfort_band_contradiction"))
    up = iss(h).get("comfort_band_contradiction")
    sc.ConfigNotices().report(h, "comfort_band_contradiction", None)
    return up is not None and not iss(h), f"{up and up['translation_key']}; stored values untouched; a new instance clears on a fixed band"


# ---------------------------------------------------------------- set-points
@probe
def dhw_setpoint_text():
    h = hass_with(number__w=S("45", min=30, max=70, step=1, unit_of_measurement="°C"))
    sc._dhw(h, {"dhw_setpoint_entity": "number.w"}, ThermalParameters(dhw_min_temp=50.0, dhw_legionella_enabled=False))
    i = iss(h)["dhw_setpoint_below_disinfection"]
    v, d = i["translation_placeholders"], i["data"]
    return v["entity"] == "number.w" and float(v["pump"]) < float(v["target"]) and d["value"] >= d["target"], f"{v} {d}"


@probe
def dhw_setpoint_writes_at_least():
    h = hass_with(number__w=S("45", min=30, max=55, step=1, unit_of_measurement="°C"))
    sc._dhw(h, {"dhw_setpoint_entity": "number.w"}, ThermalParameters(dhw_min_temp=60.0))
    d = iss(h)["dhw_setpoint_below_disinfection"]["data"]
    return d["value"] >= d["target"], f"entity max 55, configured 60: page says 'at least {d['target']:.0f}', Fix writes {d['value']:.0f}"


@probe
def space_unreadable():
    h = hass_with(number__s=S("unavailable"))
    sc._space(h, {"space_setpoint_entity": "number.s"})
    up = "space_setpoint_unreadable" in iss(h)
    h.states.set("number.s", S("30", unit_of_measurement="°C"))
    sc._space(h, {"space_setpoint_entity": "number.s"})
    s = src(sc._space)
    return up and not iss(h) and "fixable" not in s, "unreadable raises, readable clears; no recommendation in _space"


@probe
def dhw_start_text():
    h = hass_with(sensor__h=S("8", unit_of_measurement="K"))
    cfg = {"dhw_hysteresis_entity": "sensor.h"}
    sc._dhw_start(h, cfg, ThermalParameters(dhw_enabled=True, dhw_setpoint=50.0, dhw_min_temp=45.0))
    v = iss(h)["dhw_minimum_above_start"]["translation_placeholders"]
    sc._dhw_start(h, cfg, ThermalParameters(dhw_enabled=True, dhw_setpoint=50.0, dhw_min_temp=42.0))
    return v == {"floor": "45.0", "start": "42.0", "target": "50.0", "hysteresis": "8.0"} and not iss(h), f"{v}; at minimum=start it clears"


@probe
def dhw_start_plan():
    from heatpump_optimizer import dhw_planner, dhw_start, optimizer
    s = src(dhw_planner) + src(optimizer)
    return "start_below" in s, "source: planner gates charges on the start temperature (dhw_start_below_c)"


# ---------------------------------------------------------------- fault hold / cooling
@probe
def fault_text():
    h = hass_with(binary_sensor__f=S("on"))
    h.states.get("binary_sensor.f").last_changed = dt_util.utcnow() - timedelta(minutes=30)
    e = FakeEntry()
    cfg = {c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.f"}
    held = fault_hold.holding(e, h, cfg, off=False)
    v = iss(h)["pump_fault_hold"]["translation_placeholders"]
    off = fault_hold.gate(e, NS(supply_held=False), NS(hass=h, config=cfg, mode="auto", entry_released=False), False)
    s = src(pa._arbitrate)
    h.states.set("binary_sensor.f", S("off"))
    fault_hold.holding(e, h, cfg, off=False)
    return held and v["entity"] == "binary_sensor.f" and off is None and "_fault_stands" in s and not iss(h), f"{v}; OFF left alone; clears on fault off"


@probe
def fault_manual_off_within_minute():
    now = dt_util.now()
    held = pa.ArbiterState()
    step = pa.plan_step_start(now)
    writes = []

    async def write(v):
        writes.append(v)
    inp = NS(config={"heat_pump_switch_entity": "switch.p"}, entry_released=False)  # user just switched it off
    held.supply, held.step_cut, held.step_pending = (step, True), step, False
    old = pa.step_supply
    pa.step_supply = lambda *a: True
    try:
        w = pa.SupplyWiring(lambda: inp, None, write)
        for m in range(1, 4):
            run(pa.supply_tick(held, w, step + timedelta(minutes=m)))
    finally:
        pa.step_supply = old
    src_a = src(pa._arbitrate)
    return bool(writes), f"3 one-minute ticks after a manual off: supply writes={writes}; arbiter pass returns on a pump read off: {'_pump_off' in src_a}"


def cool_inp(h, extra=None, mode="auto"):
    cfg = {c.CONF_HEAT_PUMP_MODE_ENTITY: "select.m"}
    cfg.update(extra or {})
    return NS(hass=h, config=cfg, mode=mode, entry_released=False)


def cool_world(state="Cooling"):
    return hass_with(select__m=S(state, options=["Cooling", "Heating", "Heating + DHW", "Cooling + DHW"]))


SIG = NS(mode=NS(cooling=False, label="?"), space_blocked=False, dhw_blocked=False)


@probe
def cooling_asks():
    h = cool_world()
    held = pa.ArbiterState()
    run(sh.supply_write(FakeEntry(), held, cool_inp(h), True, SIG))
    tk = iss(h)["pump_mode_cooling"]["translation_key"]
    h2 = cool_world("Cooling + DHW")
    sh.note_cooling(pa.ArbiterState(), cool_inp(h2), SIG, True)
    return tk == "pump_mode_cooling_cool" and iss(h2)["pump_mode_cooling"]["translation_key"] == "pump_mode_cooling_cooldhw", tk


@probe
def cooling_hands_off():
    h = cool_world()
    held = pa.ArbiterState()
    got = [run(sh.supply_write(FakeEntry(), held, cool_inp(h), v, SIG)) for v in (True, False)]
    s = src(pa.desired)
    return got == [None, None] and "return PumpCommand(None, None, None)" in s and "if cooling_mode(inp):" in s, f"supply writes {got}; source: desired() commands nothing"


@probe
def cooling_clears_after_reload():
    h = cool_world()
    held = pa.ArbiterState()
    sh.note_cooling(held, cool_inp(h), SIG, True)
    h.states.set("select.m", S("Heating"))
    sh.note_cooling(held, cool_inp(h), SIG)
    same = not iss(h)
    h.states.set("select.m", S("Cooling"))
    sh.note_cooling(pa.ArbiterState(), cool_inp(h), SIG, True)
    h.states.set("select.m", S("Heating"))
    sh.note_cooling(pa.ArbiterState(), cool_inp(h), SIG)  # fresh state after a reload
    return not iss(h), f"same instance clears={same}; after a reload with mode Heating: {list(iss(h))}"


@probe
def cooling_kept():
    old = sh.pump_mode.write_mode
    wrote = []

    async def wm(hass, e, k):
        wrote.append(k)
        return True
    sh.pump_mode.write_mode = wm
    try:
        h = cool_world()
        held = pa.ArbiterState()
        inp = cool_inp(h, {"no_cooling_circuit": True})
        now = dt_util.utcnow()
        e = FakeEntry()
        run(sh.return_heating(e, held, inp, now))
        run(sh.return_heating(e, held, inp, now + timedelta(minutes=6)))
        tk = iss(h)["pump_mode_cooling_kept"]["translation_key"]
        h2 = cool_world("Cooling + DHW")
        held2 = pa.ArbiterState()
        inp2 = cool_inp(h2, {"no_cooling_circuit": True})
        run(sh.return_heating(e, held2, inp2, now))
        run(sh.return_heating(e, held2, inp2, now + timedelta(minutes=6)))
        tk2 = iss(h2)["pump_mode_cooling_kept"]["translation_key"]
    finally:
        sh.pump_mode.write_mode = old
    return len(wrote) >= 1 and (tk, tk2) == ("pump_mode_cooling_kept_cool", "pump_mode_cooling_kept_cooldhw"), f"wrote {wrote}, then {tk}, {tk2}"


@probe
def cooling_rewrite_every_5_min():
    held = pa.ArbiterState()
    step = pa.plan_step_start(dt_util.now())
    calls = []

    async def write(v):
        calls.append(v)
    held.supply, held.step_cut, held.step_pending = (step, True), step, False
    inp = NS(config={}, entry_released=False)  # no power switch configured
    for m in range(1, 15):
        run(pa.supply_tick(held, pa.SupplyWiring(lambda: inp, None, write), step + timedelta(minutes=m)))
    callers = [n for n, f in vars(sh).items() if inspect.isfunction(f) and f.__module__ == sh.__name__ and "await return_heating(" in src(f)]
    return bool(calls), f"14 one-minute ticks: gate calls={len(calls)}; return_heating only via {callers}, i.e. the cycle (default 30 min)"


# ---------------------------------------------------------------- pump writes / store / quiet / scenario
@probe
def write_ignored():
    s = src(pa.hold)
    ok = "held.misses[slot] > 1" in s and pa.RETRY_MINUTES == 5.0 and "issues.clear_issue(coord.hass, ISSUE_IGNORED)" in s
    h = FakeHass()
    pa._not_held(NS(hass=h), pa.ArbiterState(), "mode", {"entity": "a", "observed": "b", "value": "c"}, dt_util.now())
    v = iss(h)["pump_write_ignored"]["translation_placeholders"]
    lab = NB["entity"]["switch"]["optimizer_active"]["name"]
    return ok and set(v) == {"entity", "observed", "value"} and lab == "Optimalisering aktiv", f"second miss raises {v}; retry 5 min; clears when held; label {lab}"


def surfaced(old):
    h = FakeHass()
    me = NS(_key="hpo_x", key="hpo_x", _store_key="hpo_x", _major=2, _issue_hass=h)
    me._surface_version = lambda *a, **k: st.QuarantiningStore._surface_version(me, *a, **k)
    try:
        run(st.QuarantiningStore._async_migrate_func(me, old, 1, {}))
    except NotImplementedError:
        pass
    return h


@probe
def store_version():
    a, b = surfaced(1), surfaced(3)
    v = iss(a)["store_version_hpo_x"]["translation_placeholders"]
    return v == {"store": "hpo_x", "stored": "1", "reads": "2"} and "hpo_x" in st._NEWER_ON_DISK, f"{v}; a newer major marks the file unwritable"


@probe
def store_newer_not_overwritten():
    s = src(st.QuarantiningStore.async_save)
    t = src(st.QuarantiningStore.async_load)
    return "_NEWER_ON_DISK" in s and '"store_version_newer"' in t, "source: save skips a newer-release file; loader raises the newer text"


@probe
def quiet():
    cfg = {c.CONF_QUIET_SILENT_WINDOWS: "22:00-06:00", c.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "binary_sensor.n"}
    a = qw.silent_unenforceable(cfg, lambda e: None)
    b = qw.silent_unenforceable({**cfg, c.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.n"}, lambda e: None)
    spec, dropped = qw._silent_plan_spec(cfg, lambda e: None, dt_util.now(), "22:00-06:00")
    q = qw.compose(None, cfg, lambda e: None, dt_util.now(), 96, 0.25, 3.0)
    return a and not b and spec is None and dropped and q.caps is None and q.actions is None, f"unenforceable={a}, switch={b}, plan spec={spec}"


@probe
def scenario_detected():
    h = FakeHass()
    h.config.components.add("nuclear_whatif")
    ok = run(scenario_offer._external_installed(h))
    absent = run(scenario_offer._external_installed(FakeHass()))
    return ok and not absent, f"installed={ok}, not installed={absent}"


@probe
def scenario_flow():
    h = FakeHass()
    h.config.currency = "NOK"
    f = repairs.ScenarioExternalOfferRepairFlow()
    f.hass, f.data = h, {}
    got = {}
    f.async_show_form = lambda **k: got.update(k) or k
    run(f.async_step_confirm(None))
    keys = [str(k) for k in got["data_schema"].schema]
    return got["description_placeholders"] == {"currency": "NOK"} and {"offer_action", "scenario_entity"} <= set(keys), f"{got['description_placeholders']} {keys}"


@probe
def scenario_decline_permanent():
    s = src(scenario_offer.async_maybe_offer_external_integration)
    d = src(scenario_offer.async_mark_declined)
    a = src(repairs.ScenarioExternalOfferRepairFlow._apply_connect)
    return 'offer["connect_declined"]' in s and '"connect_declined": True' in d and "CONF_SCENARIO_SAVINGS_ENABLED: True" in a, \
        "source: connect enables savings; decline is stored and blocks re-offer"


@probe
def scenario_selector():
    sel = scenario_offer.entity_selector(FakeHass(), {c.CONF_SCENARIO_SOURCE: c.SCENARIO_SOURCE_EXTERNAL})
    flt = sel.config["filter"]
    return flt[0]["integration"] == "nuclear_whatif", flt


@probe
def scenario_multiplier():
    from heatpump_optimizer import scenario_savings
    s = src(scenario_savings)
    return "raw_p * float(cfg.scenario_currency_factor)" in s, "source: price = scenario price * factor"


@probe
def scenario_errors():
    h = hass_with(sensor__x=S("1", unit_of_measurement="EUR/kWh"))
    v = scenario_offer.validate_entity_selection
    a = v(h, "sensor.x", c.SCENARIO_SOURCE_TEMPLATE, "NOK", 1.0)
    b = v(h, "sensor.x", c.SCENARIO_SOURCE_TEMPLATE, "NOK", 11.0)
    f = repairs.ScenarioExternalOfferRepairFlow()
    f.hass = h
    lo = run(f._apply_connect(None, {"scenario_currency_factor": 0.0009}, "NOK"))
    hi = run(f._apply_connect(None, {"scenario_currency_factor": 1001}, "NOK"))
    return "scenario_currency_mismatch" in a.values() and not b and set(lo.values()) == set(hi.values()) == {"scenario_invalid_number"}, f"{a} {b} {lo} {hi}"


if __name__ == "__main__":
    sys.exit(main())
