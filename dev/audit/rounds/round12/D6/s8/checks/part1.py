"""Executed checks for part 1: repair-notice texts in translations/sv.json (issues.*)."""
from __future__ import annotations

import asyncio
import inspect
import json
import logging
from datetime import timedelta
from functools import lru_cache
from types import SimpleNamespace

from harness import FakeEntry, FakeHass, FakeState  # tests/harness.py

from homeassistant.helpers import storage as ha_storage
from homeassistant.util import dt as dt_util

from heatpump_optimizer import (
    accuracy, boost, config_flow, coordinator as co, disinfection, fault_hold,
    grid_fee, inputs, issues, legionella, mixing_valve, notifier, pump_arbiter,
    pump_mode, pump_signals, quiet_windows, repairs, scenario_offer,
    setpoint_check, slab_seed, snapshots, store, supply_hold,
)
from heatpump_optimizer import const as c
from heatpump_optimizer import price_model as pm
from heatpump_optimizer import thermal_model as tm

logging.disable(logging.CRITICAL)

SV = json.load(open("custom_components/heatpump_optimizer/translations/sv.json", encoding="utf-8"))
CARD = open("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", encoding="utf-8").read()
run = asyncio.run
Coord = co.HeatPumpOptimizerCoordinator
BASE = {"tibber_token": "t", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}


def iss(hass):
    return {i[1]: i[2] for i in getattr(hass, "issues", [])}


def ph(hass, key):
    return iss(hass)[key].get("translation_placeholders")


def coord(data=None, states=None, currency=None, hass=None):
    hass = hass or FakeHass(states or {})
    if currency:
        hass.config.currency = currency
    return Coord(hass, FakeEntry(data={**BASE, **(data or {})}))


def src(obj):
    return inspect.getsource(obj)


# -- price feed ------------------------------------------------------------
def rows_now():
    start = dt_util.now().replace(hour=0, minute=0, second=0, microsecond=0)
    return pm.prices_from_tibber_payload({"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {
        "today": [{"total": 1.0, "startsAt": (start + timedelta(hours=h)).isoformat()} for h in range(24)],
        "tomorrow": [{"total": 1.0, "startsAt": (start + timedelta(days=1, hours=h)).isoformat()} for h in range(24)],
    }}}]}}})


def fail(co_, reason, bridged=True):
    co_._prices = rows_now() if bridged else []
    co_._tibber_fetch_failed(reason)


def price_case(reason, key, extra=None):
    x = coord()
    fail(x, reason)
    i = iss(x.hass)["price_feed_stale"]
    return i["translation_key"] == key and (extra is None or i["translation_placeholders"] == extra)


def pull(config, entity_state=None, posts=None):
    old = pm._tibber_post
    if posts is not None:
        replies = list(posts)

        async def fake(*_a):
            return replies.pop(0) if len(replies) > 1 else replies[0]
        pm._tibber_post = fake
    try:
        return run(pm.pull_prices(None, config, entity_state))[1]
    finally:
        pm._tibber_post = old


def bridged_raw():
    x = coord()
    fail(x, pm.PriceFailure("boom"))
    i = iss(x.hass)["price_feed_stale"]
    return i["translation_key"] == "price_feed_stale" and i["translation_placeholders"] == {"error": "boom"}


def runs_out():
    x = coord()
    fail(x, pm.PriceFailure("boom"))
    try:
        fail(x, pm.PriceFailure("boom"), bridged=False)
    except co.UpdateFailed:
        return "price_feed_stale" in iss(x.hass)
    return False


def price_clears_after_reload():
    hass = FakeHass({})
    first = coord(hass=hass)
    fail(first, pm.PriceFailure("boom"))
    second = coord(hass=hass)  # entry reload (options save); unload clears no notice
    second._tibber_fetch_recovered()
    return "price_feed_stale" not in iss(hass)


# -- COP, drift, snapshots -------------------------------------------------
def cop_issue():
    x = coord(currency="SEK")
    x._prices = [{"total": 2.0}]
    x._ledger.month_summary = lambda *_: {"spot": {"kwh": 10.0 * dt_util.now().day}}
    x._measured_cop = SimpleNamespace(cop=2.0)
    x._raise_cop_issue(2.5)
    # 300 kWh/month * 2.0 * 20 % shortfall = 120
    return ph(x.hass, "cop_degradation") == {"shortfall_percent": "20", "cost_month": "120", "currency": x.currency}


def cop_clears():
    s = src(Coord._watch_cop_degradation) if hasattr(Coord, "_watch_cop_degradation") else src(co)
    return "self._raise_cop_issue(baseline * lift)" in s and 'async_delete_issue(self.hass, DOMAIN, "cop_degradation")' in s


def drift(healthy_snapshot):
    x = coord()
    x._snapshots_loaded = True
    ring = x._snapshot_ring
    old = dt_util.now() - timedelta(days=20)
    if healthy_snapshot:
        ring.take(old, x._learner_snapshot_payloads(), {"temperature_bias": 0.0}, True)
    ring._bias_days = snapshots.BIAS_TRIP_DAYS - 1
    ring._streak_started = (dt_util.now() - timedelta(days=4)).date().isoformat()
    x._accuracy.temperature_bias = lambda: 3.0
    x._inputs_unhealthy = lambda: None
    run(x._async_watch_learning_drift())
    return x


def refit_terms():
    return (accuracy.REFIT_SETTLED_DAYS == 3.0 and accuracy.REFIT_BAND_PERCENT == 10
            and SV["entity"]["sensor"]["model_restart_advisor"]["name"] == "Råd om omstart av modellen"
            and '"header.tab_advisor": "Rådgivare"' in CARD and '"advisor.act_adopt"' in CARD
            and '"advisor.act_restore"' in CARD)


def restore_name():
    x = drift(True)
    return (SV["services"]["restore_learned_snapshot"]["name"] == "Återställ inlärd ögonblicksbild"
            and x._snapshot_ring.best_restore() is not None)


# -- frequency watchdog ----------------------------------------------------
def freq(mode="control"):
    x = coord({"compressor_freq_entity": "number.f", "compressor_freq_sensor": "sensor.f", "freq_control_mode": mode},
              {"number.f": FakeState("50", attributes={"min": 20, "max": 90}), "sensor.f": FakeState("80", unit="Hz")})
    x._commanded_power = lambda: 3.0
    return x


def freq_trip():
    x = freq()
    x._freq_watchdog.commanded = 40.0
    x._freq_watchdog.grace = False
    x._spawn = lambda coro: coro.close()
    for _ in range(3):
        x._observe_frequency()
    return (ph(x.hass, "freq_watchdog") == {"entity": "number.f"} and x._freq_mode() == "observe"
            and run(x._command_frequency()) is False)


def freq_rearm():
    x = freq("observe")
    x._spawn = lambda coro: coro.close()
    x._freq_fallback = True
    issues.set_issue(x.hass, "freq_watchdog", True)
    x._observe_frequency()
    return (x._freq_fallback is False and "freq_watchdog" not in iss(x.hass)
            and SV["options"]["step"]["entities_metering"]["sections"]["compressor"]["data"]["freq_control_mode"] == "Frekvensläge")


# -- solve failures --------------------------------------------------------
def solve_fail(age_min, interval):
    x = coord({"optimization_interval": interval})
    x._last_optimization = dt_util.now() - timedelta(minutes=age_min)
    for _ in range(3):
        co._note_solve_failure(x, RuntimeError("x"))
    return x


def solve_count():
    x = solve_fail(100, 30)
    p = ph(x.hass, "solve_failures")
    return p["count"] == "3" and p["last_success"] == x._last_optimization.isoformat(sep=" ", timespec="minutes")


def solve_until_recently():
    # options slider allows 10..120 min; at 15 min the notice is raised 45 min after the last success
    x = solve_fail(45, 15)
    x._optimization_result = object()
    stale_after = co.plan_stale_limit_minutes(x.effective_config)
    acting_until_recently = 45 > stale_after  # False: the plan is still actuated
    return "solve_failures" in iss(x.hass) and acting_until_recently


def stale_let_go():
    return (co.plan_stale_limit_minutes(SimpleNamespace(optimization_interval=30)) == 90
            and co.plan_stale_limit_minutes(SimpleNamespace(optimization_interval=60)) == 180
            and "off_restore.async_cycle" in src(Coord._apply_action) and "if stale:" in src(Coord._apply_action))


def solve_clears():
    return 'async_delete_issue(self.hass, DOMAIN, "solve_failures")' in src(co)


def worker():
    hass = FakeHass({})
    co._note_worker_fallback(hass, RuntimeError("nope"), "e1")
    raised = ph(hass, "solve_worker_fallback") == {"cause": "RuntimeError: nope"}
    co._clear_worker_fallback(hass, "e1")
    return raised and "solve_worker_fallback" not in iss(hass)


# -- floor return ----------------------------------------------------------
def floor_silent():
    now = dt_util.now()
    prob = [{"input": c.CONF_FLOOR_RETURN_TEMP_ENTITY, "entity_id": "sensor.ret"}]
    hass = FakeHass({})
    w = notifier.FloorReturnWatch(hass)
    w.handle({"input_problems": prob}, now)
    w.handle({"input_problems": prob}, now + timedelta(minutes=59))
    early = "floor_return_silent" not in iss(hass)
    w.handle({"input_problems": prob}, now + timedelta(minutes=61))
    return early and ph(hass, "floor_return_silent") == {"entity_id": "sensor.ret", "minutes": "60"}


def floor_silent_clears():
    hass = FakeHass({})
    issues.set_issue(hass, "floor_return_silent", True)
    notifier.FloorReturnWatch(hass).handle({"input_problems": []})
    return "floor_return_silent" not in iss(hass)


def floor_model_only():
    calls = []
    model = SimpleNamespace(update_slab_from_return_temp=lambda s, t: calls.append(t))
    sig = pump_signals.PumpSignals() if hasattr(pump_signals, "PumpSignals") else None
    slab_seed.seed(model, SimpleNamespace(room_temperature=21.0), None, sig)
    return calls == []


def judge(value):
    notices = setpoint_check.ConfigNotices()
    hass = FakeHass({})
    sig = SimpleNamespace(mode=pump_mode.FULL_CAPABILITY, mode_observed=False, defrosting=None)
    used = slab_seed.judge(notices, hass, SimpleNamespace(ok=True, value=value, entity_id="sensor.ret"), 21.0, sig)
    return used, hass, notices, sig


def floor_implausible_numbers():
    used, hass, *_ = judge(34.0)
    return ph(hass, "floor_return_implausible") == {"entity": "sensor.ret", "reading": "34.0", "room": "21.0", "bound": "12"} \
        and "floor_return_implausible" not in iss(judge(33.0)[1])


def floor_ignored():
    used, hass, *_ = judge(34.0)
    return used is False and judge(25.0)[0] is True


def floor_clears():
    used, hass, notices, sig = judge(34.0)
    slab_seed.judge(notices, hass, SimpleNamespace(ok=True, value=25.0, entity_id="sensor.ret"), 21.0, sig)
    row = next(r for r in config_flow._OPTION_FIELDS if r.key == c.CONF_FLOOR_RETURN_TEMP_ENTITY)
    return "floor_return_implausible" not in iss(hass) and row.step == "entities"


# -- lower floor -----------------------------------------------------------
def lower_floor_raised():
    hass = FakeHass({})
    n = setpoint_check.ConfigNotices()
    fake = SimpleNamespace(_thermal_params=SimpleNamespace(two_zone_enabled=True),
                           _config=SimpleNamespace(lower_floor_temp_entity=None),
                           _config_notices=n, hass=hass)
    Coord._audit_lower_floor_sensor(fake)
    raised = "lower_floor_modelled" in iss(hass)
    fake._config.lower_floor_temp_entity = "sensor.low"
    Coord._audit_lower_floor_sensor(fake)
    return raised and "lower_floor_modelled" not in iss(hass) and '"series.lower_floor_modelled": "Nedre plan (modellerad)"' in CARD


def lower_floor_page():
    row = next(r for r in config_flow._OPTION_FIELDS if r.key == c.CONF_LOWER_FLOOR_TEMP_ENTITY)
    zone_keys = [r.key for r in config_flow._OPTION_FIELDS if r.step == "thermal_model_zones"]
    label = SV["options"]["step"]["entities"]["sections"]["plant"]["data"]["lower_floor_temp_entity"]
    assert label == "Givare för temperaturen på nedre plan"
    return row.step == "thermal_model_zones" or c.CONF_LOWER_FLOOR_TEMP_ENTITY in zone_keys


# -- valve, comfort --------------------------------------------------------
def valve(target=30.0):
    hass = FakeHass({})
    n = setpoint_check.ConfigNotices()
    mixing_valve.audit_target(n, hass, SimpleNamespace(mixing_valve_target=target, comfort_ceiling=23.0))
    return hass, n


def valve_numbers():
    return ph(valve()[0], "valve_target_above_comfort") == {"target": "30", "ceiling": "23"}


def valve_is_indoor():
    flow = mixing_valve.flow_setpoint(target_temp=21.0, outdoor_temp=0.0, heat_loss_coefficient=0.2, emitter_ua=0.5)
    return flow > 21.0 and "target_temp + q_hold" in src(mixing_valve.flow_setpoint)


def valve_untouched():
    return all(w not in src(mixing_valve.audit_target) for w in ("async_update_entry", "async_call")) and valve_numbers()


def valve_zero():
    s = src(tm)
    hass, n = valve()
    mixing_valve.audit_target(n, hass, SimpleNamespace(mixing_valve_target=0.0, comfort_ceiling=23.0))
    return "valve_target_above_comfort" not in iss(hass) and "comfort_ceiling" in s


def comfort():
    hass = FakeHass({})
    cfg = SimpleNamespace(mixing_valve_target=0.0, comfort_ceiling=23.0)
    fake = SimpleNamespace(_config={c.CONF_MAX_TEMP: 22.0, c.CONF_TARGET_TEMP: 23.0}, _thermal_params=cfg,
                           _config_notices=setpoint_check.ConfigNotices(), hass=hass)
    Coord._audit_comfort_band(fake)
    return hass, fake


def comfort_raised():
    hass, fake = comfort()
    return "comfort_band_contradiction" in iss(hass) and fake._config == {c.CONF_MAX_TEMP: 22.0, c.CONF_TARGET_TEMP: 23.0}


def comfort_clears():
    hass, fake = comfort()
    fake._config = {}
    Coord._audit_comfort_band(fake)
    row = next(r for r in config_flow._OPTION_FIELDS if r.key == c.CONF_MAX_TEMP)
    return "comfort_band_contradiction" not in iss(hass) and row.step == "comfort"


# -- pump mode unreadable --------------------------------------------------
def mode_notice(mode_key):
    hass = FakeHass({})
    fake = SimpleNamespace(_pump_signals=SimpleNamespace(mode_source=pump_signals.MODE_SOURCE_EXPIRED),
                           _pump_mode_expired_notice=False, hass=hass,
                           _pump_mode_last_good=pump_mode.MODES.get(mode_key, pump_mode.FULL_CAPABILITY))
    Coord._check_pump_mode_expired(fake)
    return hass, fake


def mode_variant(suffix, label):
    for m in [*pump_mode.MODES.values(), pump_mode.FULL_CAPABILITY]:
        if m.text_key == suffix:
            hass, _ = mode_notice(m.key)
            i = iss(hass)["pump_mode_unreadable"]
            body = SV["issues"][i["translation_key"]]["description"]
            return i["translation_key"] == f"pump_mode_unreadable_{suffix}" and f'"{label}"' in body \
                and i["translation_placeholders"] == {"hours": "3"}
    return False


def mode_hours():
    return c.MODE_LAST_GOOD_MAX_AGE_MINUTES == 180 and mode_variant("cool", "Kyla")


def mode_full():
    f = pump_mode.FULL_CAPABILITY
    return f.space_heat and f.dhw and not f.cooling and "capability = FULL_CAPABILITY" in src(pump_signals)


def mode_clears():
    hass, fake = mode_notice(None)
    fake._pump_signals.mode_source = "live"
    Coord._check_pump_mode_expired(fake)
    return "pump_mode_unreadable" not in iss(hass)


# -- disinfection switch ---------------------------------------------------
def switch_obj(state, service=None, config=None):
    calls = []
    st = {"switch.d": state}

    async def svc(domain, service_, data, blocking=False):
        calls.append(service_)
        if service:
            service(st, service_)
        else:
            st[data["entity_id"]] = "on" if service_ == "turn_on" else "off"
    cfg = config if config is not None else {c.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.d", "dhw_disinfection_mode": "control"}
    return disinfection.DisinfectionSwitch(cfg, svc, st.get), calls, st


def guard(sw, hass):
    g = legionella.LegionellaGuard(hass, "e", lambda: tm.ThermalParameters(), {}, action=lambda: {}, disinfect=sw,
                                   dhw_blocked=lambda: False)

    async def nosave():
        pass
    g.async_save = nosave
    sw.persist = nosave
    return g


def lost():
    sw, _calls, _ = switch_obj("off", config={})
    sw.owned = ["switch.d"]
    sw._readings = {"switch.d": (None, "missing_entity")}
    now = dt_util.now()
    hass = FakeHass({})
    g = guard(sw, hass)
    run(sw.release(now))
    run(sw.release(now + timedelta(minutes=29)))
    waited = sw.owned == ["switch.d"]
    run(sw.release(now + timedelta(minutes=30)))
    g_lost = sw.lost == ["switch.d"] and sw.owned == []
    run(g._drive_switch(False))
    return waited and g_lost and ph(hass, "dhw_disinfection_switch_lost_switch.d") == {"entity_id": "switch.d"}


def own_only():
    sw, calls, _ = switch_obj("on")
    sw.observed = True
    ok = run(sw.turn_on(dhw_blocked=False))
    page = next(r for r in config_flow._OPTION_FIELDS if r.key == c.CONF_DHW_DISINFECTION_SWITCH_ENTITY).step
    return ok and calls == [] and sw.owned == [] and page == "hot_water_tank"


def raising(st, service):
    raise RuntimeError("refused")


def write_refused():
    sw, _c, _ = switch_obj("off", service=raising)
    hass = FakeHass({})
    g = guard(sw, hass)
    run(g._drive_switch(True))
    return ph(hass, "dhw_disinfection_write_failed") == {"entity_id": "switch.d"}


def write_retried_every_update():
    sw, calls, _ = switch_obj("off", service=raising)
    g = guard(sw, FakeHass({}))
    for _ in range(6):  # six updates inside one commanded boost
        run(g._drive_switch(True))
    return calls.count("turn_on") == 6


def reverted():
    sw, calls, st = switch_obj("off")
    hass = FakeHass({})
    g = guard(sw, hass)

    def cycle():
        sw.observed = st["switch.d"] == "on"
        if sw.memo is True and not sw.observed:
            sw.reverted, sw.memo = True, None
        run(g._drive_switch(True))
    cycle()
    st["switch.d"] = "off"
    cycle()
    once = "dhw_disinfection_reverted" not in iss(hass)
    st["switch.d"] = "off"
    cycle()
    return once and ph(hass, "dhw_disinfection_reverted") == {"entity_id": "switch.d"}


def next_boost():
    sw, _c, _ = switch_obj("off")
    sw.on_attempts = 2
    sw.end_boost()
    return sw.on_attempts == 0 and run(sw.turn_on(dhw_blocked=False))


# -- legionella guard ------------------------------------------------------
def params(**kw):
    p = tm.ThermalParameters()
    p.dhw_enabled = True
    p.dhw_legionella_enabled = True
    for k, v in kw.items():
        setattr(p, k, v)
    assert p.legionella_cycle_active
    return p


def lg(p, config=None, hass=None, action=None):
    hass = hass or FakeHass({})
    sw, _c, _ = switch_obj("off", config={})
    g = legionella.LegionellaGuard(hass, "e", lambda: p, config or {}, action=action or (lambda: {}), disinfect=sw,
                                   dhw_blocked=lambda: False)

    async def nosave():
        pass
    g.async_save = nosave
    return g, hass


def mode_blocked(days_overdue=2):
    p = params()
    g, hass = lg(p)
    g.last_cycle = dt_util.now() - timedelta(days=p.dhw_legionella_interval_days + days_overdue, hours=-1)
    g.check_mode_block(True)
    return g, hass, p


def blocked_numbers():
    g, hass, p = mode_blocked()
    return ph(hass, "dhw_legionella_mode_blocked") == {"overdue_days": "2", "interval_days": "7"}


def blocked_never_planned():
    s = src(__import__("heatpump_optimizer.optimizer", fromlist=["x"]))
    return "release_dhw = None if dhw_blocked else dhw_pins" in s and "check_mode_block(limits.dhw_blocked)" in src(co) \
        and all(w not in src(legionella.LegionellaGuard.check_mode_block) for w in ("async_call", "cycle_write"))


def blocked_clears():
    g, hass, p = mode_blocked()
    g.check_mode_block(False)
    return "dhw_legionella_mode_blocked" not in iss(hass) and p.dhw_legionella_interval_days == 7


def overdue():
    g, hass = lg(params(), {"dhw_temp_entity": "sensor.t"})
    g.last_cycle = dt_util.now() - timedelta(days=10, hours=1)
    g.check_overdue()
    return g, hass


def overdue_numbers():
    return ph(overdue()[1], "dhw_legionella_overdue") == {"days": "10", "interval_days": "7"}


def retry_day():
    g, _ = lg(params(), {"dhw_temp_entity": "sensor.t"})
    g.last_cycle = dt_util.now() - timedelta(days=10)
    g.attempt = dt_util.now()
    return legionella.DHW_LEGIONELLA_RETRY_HOURS == 24 and abs(g.due_in_hours() - 24) < 0.2


def silent_probe():
    g, hass = overdue()
    run_it = g.async_observe
    before = g.last_cycle
    g.store.async_wait_for_read = lambda: asyncio.sleep(0)
    run(run_it(None, SimpleNamespace(read_bool=lambda *a, **k: SimpleNamespace(ok=False, flag=None, problem="unavailable"))))
    return g.last_cycle == before and "dhw_legionella_overdue" in iss(hass)


def overdue_clears():
    g, hass = overdue()
    g.store.async_wait_for_read = lambda: asyncio.sleep(0)
    run(g.async_track(60.0))
    return "dhw_legionella_overdue" not in iss(hass)


def short_cycle(peak, probe=True):
    act = {"dhw_reason": legionella.REASON_LEGIONELLA}
    g, hass = lg(params(), {"dhw_temp_entity": "sensor.t"} if probe else {}, action=lambda: act)
    g.last_cycle = dt_util.now() - timedelta(days=10)
    run(g.async_track_cycle(peak))
    act["dhw_reason"] = ""
    run(g.async_track_cycle(peak))
    return g, hass


def unreachable_numbers():
    g, hass = short_cycle(52.0)
    return ph(hass, "dhw_legionella_unreachable") == {"reached": "52.0", "target": "60"}


def unreachable_retry():
    g, hass = short_cycle(52.0)
    return abs(g.due_in_hours() - 24) < 0.2


def unreachable_clears():
    g, hass = short_cycle(52.0)
    g.store.async_wait_for_read = lambda: asyncio.sleep(0)
    run(g.async_track(60.0))
    return "dhw_legionella_unreachable" not in iss(hass)


def unverified_numbers():
    g, hass = short_cycle(None, probe=False)
    return ph(hass, "dhw_legionella_unverified") == {"target": "60"}


def unverified_reset():
    g, hass = short_cycle(None, probe=False)
    return g.hours_since() < 0.1 and (dt_util.now() - g.last_cycle).days >= 9


def unverified_clears():
    g, hass = short_cycle(None, probe=False)
    g.store.async_wait_for_read = lambda: asyncio.sleep(0)
    run(g.async_track(60.0))
    label = SV["options"]["step"]["entities"]["sections"]["plant"]["data"]["dhw_temp_entity"]
    return "dhw_legionella_unverified" not in iss(hass) and label == "Givare för varmvattenberedarens temperatur"


def step_hass(temp=63.0):
    return FakeHass({"number.sp": FakeState("50", attributes={"min": 20, "max": 75, "step": 5, "unit_of_measurement": "°C"})})


STEP_CFG = {"dhw_setpoint_entity": "number.sp", "pump_duty_mode": "control"}


def off_step(temp=63.0, hass=None, notice=None):
    hass = hass or step_hass()
    n = notice or legionella.OffStepNotice(hass)
    n.check(params(dhw_legionella_temp=temp, dhw_setpoint=50.0), STEP_CFG)
    return n, hass


def off_step_numbers():
    return ph(off_step()[1], "dhw_legionella_off_step") == {
        "legionella_temp": "63", "written": "60", "step": "5", "below": "60", "above": "65"}


def off_step_not_credited():
    n, hass = off_step()
    return n.signature[1] == 60 < 63 - legionella.CREDIT_INSTANT_MARGIN_K


def off_step_remedy():
    above_ok = "dhw_legionella_off_step" not in iss(off_step(65.0)[1])
    below_ok = "dhw_legionella_off_step" not in iss(off_step(60.0)[1])
    return above_ok and below_ok and off_step_numbers()


def off_step_clears():
    _, hass = off_step()
    off_step(65.0, hass=hass)  # options save reloads the entry: a new OffStepNotice on the same registry
    return "dhw_legionella_off_step" not in iss(hass)


def ceiling():
    g, hass = lg(params(dhw_setpoint=52.0, dhw_legionella_temp=60.0))
    g.check_ceiling()
    return hass


def ceiling_numbers():
    return ph(ceiling(), "dhw_legionella_above_setpoint") == {"legionella_temp": "60", "setpoint": "52", "interval_days": "7"}


def ceiling_behaviour():
    p = params(dhw_setpoint=52.0, dhw_legionella_temp=60.0)
    return ceiling_numbers() and tm.dhw_step_target_c(p, True) == 60 and tm.dhw_step_target_c(p, False) == 52


# -- setpoint check / repairs ----------------------------------------------
def dhw_fix(max_=75.0, pump="45"):
    hass = FakeHass({"number.sp": FakeState(pump, attributes={"min": 20, "max": max_, "step": 1, "unit_of_measurement": "°C"})})
    setpoint_check._dhw(hass, {"dhw_setpoint_entity": "number.sp"}, params(dhw_legionella_temp=60.0))
    return hass


def dhw_below():
    i = iss(dhw_fix())["dhw_setpoint_below_disinfection"]
    return i["data"]["target"] == 60 and "dhw_setpoint_below_disinfection" not in iss(dhw_fix(pump="60"))


def dhw_writes_at_least_target():
    hass = dhw_fix(max_=55.0)
    data = iss(hass)["dhw_setpoint_below_disinfection"]["data"]
    flow = repairs.DhwSetpointRepairFlow()
    flow.hass, flow.data = hass, data
    written = []

    async def w(h, e, v):
        written.append(v)
    old, repairs.write_setpoint = repairs.write_setpoint, w
    try:
        run(flow.async_step_confirm({}))
    finally:
        repairs.write_setpoint = old
    return written[0] >= data["target"]  # entity max 55, target 60: writes 55


def space(state):
    hass = FakeHass({} if state is None else {"number.s": FakeState(state, unit="°C")})
    setpoint_check._space(hass, {"space_setpoint_entity": "number.s"})
    return hass


def space_unreadable():
    return ph(space("unavailable"), "space_setpoint_unreadable") == {"entity": "number.s"} \
        and "space_setpoint_unreadable" not in iss(space("35"))


def space_never_recommended():
    return "space_setpoint_unreadable" not in iss(space("5")) and "space_setpoint_unreadable" not in iss(space("70"))


def space_clears():
    hass = space("unavailable")
    hass.states.set("number.s", FakeState("30", unit="°C"))
    setpoint_check._space(hass, {"space_setpoint_entity": "number.s"})
    return "space_setpoint_unreadable" not in iss(hass)


def quiet_case(entity):
    hass = FakeHass({})
    cfg = {c.CONF_QUIET_SILENT_WINDOWS: "22:00-06:00", c.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: entity}
    setpoint_check._quiet(hass, cfg)
    return hass, cfg


def quiet_raised():
    return ph(quiet_case("binary_sensor.x")[0], "quiet_silent_not_enforced") == {"entity": "binary_sensor.x"}


def quiet_switch_ok():
    return quiet_raised() and "quiet_silent_not_enforced" not in iss(quiet_case("switch.x")[0])


def quiet_uncapped():
    def caps(entity):
        cfg = quiet_case(entity)[1]
        cfg["silent_mode_power_fraction"] = 0.5
        cfg[c.CONF_SILENT_MODE_FRACTION] = 0.5
        start = dt_util.now().replace(hour=23, minute=0, second=0, microsecond=0)
        q = quiet_windows.compose(None, cfg, lambda e: None, start, 4, 0.25, 4.0)
        return q.caps
    return caps("binary_sensor.x") is None and caps("switch.x") is not None


def dhw_start(minimum=48.0, hyst="5"):
    hass = FakeHass({"sensor.h": FakeState(hyst, unit="K")})
    setpoint_check._dhw_start(hass, {"dhw_hysteresis_entity": "sensor.h"}, params(dhw_min_temp=minimum, dhw_setpoint=50.0))
    return hass


def dhw_start_numbers():
    return ph(dhw_start(), "dhw_minimum_above_start") == {
        "floor": "48.0", "start": "45.0", "target": "50.0", "hysteresis": "5.0"}


def dhw_start_model():
    return tm.dhw_start_below_c(50.0, 5.0) == 45.0 and "place_startable(schedule, start_below" in src(__import__("heatpump_optimizer.dhw_planner", fromlist=["x"]))


def dhw_start_remedy():
    return "dhw_minimum_above_start" not in iss(dhw_start(45.0)) and "dhw_minimum_above_start" not in iss(dhw_start(48.0, "2")) \
        and dhw_start_numbers()


# -- price unit / currency -------------------------------------------------
def price_hass(unit, currency="SEK"):
    hass = FakeHass({"sensor.price": FakeState("0.1", unit=unit)})
    hass.config.currency = currency
    return hass


PCFG = {"price_entity": "sensor.price", "price_source": "entity"}


def audit(unit, hass=None):
    hass = hass or price_hass(unit)
    co._audit_price_units(hass, PCFG)
    return hass


def currency_numbers():
    return ph(audit("EUR/kWh"), "price_currency") == {"entity": "sensor.price", "feed": "EUR", "configured": "SEK"}


def currency_published():
    x = coord(PCFG, {"sensor.price": FakeState("0.1", unit="EUR/kWh")}, currency="SEK")
    run(x._update_current_state())
    return x.currency == "EUR"


def money_labels_configured():
    hass = price_hass("EUR/kWh")
    units = {r.widget.of(hass, PCFG).config.get("unit_of_measurement")
             for r in config_flow._OPTION_FIELDS if r.key in ("grid_fee_fixed", "contract_fixed_price")}
    return units == {"SEK/kWh"}  # seen: {'EUR/kWh'}, the feed's currency


def currency_clears():
    hass = audit("EUR/kWh")
    hass.config.currency = "EUR"
    audit("EUR/kWh", hass)
    a = "price_currency" not in iss(hass)
    hass = audit("EUR/kWh")
    hass.states.set("sensor.price", FakeState("0.1", unit="SEK/kWh"))
    audit("SEK/kWh", hass)
    return a and "price_currency" not in iss(hass)


def unit_numbers():
    return ph(audit("kr/J"), "price_unit_price") == {"entity": "sensor.price", "unit": "kr/J"}


def unit_grammar():
    n = inputs.normalize_price_per_kwh
    return (n(100.0, "öre/kWh") == 1.0 and n(100.0, "cent/kWh") == 1.0 and abs(n(1000.0, "SEK/MWh") - 1.0) < 1e-9
            and abs(n(0.001, "SEK/Wh") - 1.0) < 1e-9 and n(1.0, "kr/J") is None and inputs.price_per_kwh("7", "kr/J") == 7.0)


def unit_clears():
    hass = audit("kr/J")
    hass.states.set("sensor.price", FakeState("0.1", unit="SEK/kWh"))
    audit("SEK/kWh", hass)
    return "price_unit_price" not in iss(hass)


# -- grid fee --------------------------------------------------------------
def fee(rule):
    x = coord({"grid_fee_mode": "rules", "grid_fee_rules": rule}, currency="SEK")
    start = dt_util.now()
    series = x._fee_series([start + timedelta(minutes=15 * i) for i in range(4)])
    return x, series


def fee_big():
    x, series = fee("= 25")
    p = ph(x.hass, "grid_fee_magnitude")
    return p["rate"] == "25.00" and p["currency"] == "SEK" and bool(p["source"]) and "grid_fee_magnitude" not in iss(fee("= 0.25")[0].hass)


def fee_unchanged():
    return float(fee("= 25")[1][0]) == 25.0


def fee_clears():
    x, _ = fee("= 25")
    x2 = coord({"grid_fee_mode": "rules", "grid_fee_rules": "= 0.25"}, hass=x.hass)
    x2._fee_series([dt_util.now()])
    page = SV["options"]["step"]["grid_fees"]["title"]
    return "grid_fee_magnitude" not in iss(x.hass) and page == "Överföringsavgifter och avtal"


def fee_neg():
    x = coord({"grid_fee_mode": "rules", "grid_fee_rules": "= 0"}, currency="SEK")
    x._audit_grid_fee(x._grid_fee_schedule(), None)
    old = co.grid_fee_min_component
    co.grid_fee_min_component = lambda *a: (-0.3, "rules")
    try:
        x._audit_grid_fee(x._grid_fee_schedule(), None)
    finally:
        co.grid_fee_min_component = old
    return ph(x.hass, "grid_fee_sign") == {"rate": "-0.30", "source": "rules", "currency": "SEK"}


def fee_neg_subsidy():
    x = coord({"grid_fee_mode": "entity", "grid_fee_entity": "sensor.fee"},
              {"sensor.fee": FakeState("-0.3", unit="SEK/kWh")}, currency="SEK")
    s = x._fee_series([dt_util.now()])
    return float(s[0]) < 0 and "grid_fee_sign" in iss(x.hass)


# -- store version ---------------------------------------------------------
def store_case(disk_version, key):
    hass = FakeHass({})
    ha_storage._DISK[key] = json.dumps({"a": 1})
    ha_storage._VERSIONS[key] = disk_version
    s = store.QuarantiningStore(hass, 2, key)

    async def go():
        data = await store.load_mapping(s, "x")
        await s.async_save({"a": 2})
        return data
    data = run(go())
    return hass, data, ha_storage._DISK[key]


def store_old():
    hass, data, _ = store_case(1, "p1_old")
    i = iss(hass)["store_version_p1_old"]
    return i["translation_key"] == "store_version" and i["translation_placeholders"] == {"store": "p1_old", "stored": "1", "reads": "2"}


def store_newer_key():
    hass, data, _ = store_case(3, "p1_newer")
    return iss(hass)["store_version_p1_newer"]["translation_key"].startswith("store_version") and not data


def store_fresh():
    hass, data, _ = store_case(1, "p1_fresh")
    return not data


def store_both_directions():
    return store_old() and store_newer_key()


def store_runs_on():
    hass, data, disk = store_case(1, "p1_run")
    return not data and json.loads(disk) == {"a": 2}


def store_newer_kept():
    hass, data, disk = store_case(3, "p1_keep")
    return json.loads(disk) == {"a": 1}


# -- fault hold ------------------------------------------------------------
def held():
    hass = FakeHass({"binary_sensor.f": FakeState("on", last_updated=dt_util.utcnow() - timedelta(hours=1))})
    entry = FakeEntry()
    cfg = {c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.f"}
    ok = fault_hold.holding(entry, hass, cfg, off=False)
    return ok, hass, entry, cfg


def fault_since():
    ok, hass, entry, cfg = held()
    p = ph(hass, "pump_fault_hold")
    since = hass.states.get("binary_sensor.f").last_changed
    return ok and p["entity"] == "binary_sensor.f" and p["since"] == since.isoformat()


def fault_stops():
    ok, hass, entry, cfg = held()
    inp = SimpleNamespace(hass=hass, config=cfg, mode="auto", entry_released=False)
    state = SimpleNamespace(supply_held=False)
    off = fault_hold.gate(entry, state, inp, False)
    stands = pump_arbiter._fault_stands(hass, SimpleNamespace(space_before=1, retry={}), True)
    hass.states.set("binary_sensor.f", FakeState("off"))
    cleared = not fault_hold.holding(entry, hass, cfg, off=False) and "pump_fault_hold" not in iss(hass)
    return ok and off is None and stands and cleared


def turned_on_within_minute():
    x = coord({"heat_pump_switch_entity": "switch.hp", "pump_duty_mode": "control"},
              {"switch.hp": FakeState("off")})
    now = dt_util.now()
    held_state = pump_arbiter.state_for(x)
    step = pump_arbiter.plan_step_start(now)
    held_state.supply, held_state.step_cut = (step, True), step  # the plan commanded ON, user then switched off
    writes = []

    async def write(on):
        writes.append(on)
    wiring = pump_arbiter.SupplyWiring(x.arbiter_inputs, boost.held_for(x), write)
    run(pump_arbiter.supply_tick(held_state, wiring, now))
    run(pump_arbiter.apply(x))
    on_calls = [call for call in x.hass.services.calls if call[1] == "turn_on"]
    return writes == [True] or bool(on_calls)


# -- cooling ---------------------------------------------------------------
def cool(mode_text, asks=True, extra=None):
    hass = FakeHass({"select.m": FakeState(mode_text)})
    cfg = {"heat_pump_mode_entity": "select.m", **(extra or {})}
    inp = SimpleNamespace(hass=hass, config=cfg, mode="auto", entry_released=False)
    state = pump_arbiter.ArbiterState()
    supply_hold.note_cooling(state, inp, SimpleNamespace(), asks)
    return hass, state, inp


def option_for(key):
    return pump_mode.MODES[key].options[0]


def cooling_variant(cooling_key, label):
    m = next(m for m in pump_mode.MODES.values() if m.text_key == cooling_key)
    hass, *_ = cool(m.options[0])
    i = iss(hass)["pump_mode_cooling"]
    body = SV["issues"][i["translation_key"]]["description"]
    return i["translation_key"] == f"pump_mode_cooling_{cooling_key}" and f'"{label}"' in body \
        and "pump_mode_cooling" not in iss(cool(m.options[0], asks=False)[0])


def cooling_handsoff():
    m = next(m for m in pump_mode.MODES.values() if m.text_key == "cool")
    hass, state, inp = cool(m.options[0])

    async def none(*a, **k):
        return False
    old = supply_hold.return_heating
    supply_hold.return_heating = none
    try:
        writes = [run(supply_hold.supply_write(None, pump_arbiter.ArbiterState(), inp, on, SimpleNamespace(mode=m, space_blocked=False, dhw_blocked=False))) for on in (True, False)]
    finally:
        supply_hold.return_heating = old
    d = src(pump_arbiter.desired)
    return writes == [None, None] and "return PumpCommand(None, None, None)" in d


def cooling_clears():
    m = next(m for m in pump_mode.MODES.values() if m.text_key == "cool")
    hass, state, inp = cool(m.options[0])
    heat = next(x for x in pump_mode.MODES.values() if x.space_heat and not x.cooling)
    hass.states.set("select.m", FakeState(heat.options[0]))
    supply_hold.note_cooling(state, inp, SimpleNamespace(), False)
    return "pump_mode_cooling" not in iss(hass)


def returned(key, label=None, minutes=1):
    m = next(m for m in pump_mode.MODES.values() if m.text_key == key)
    opts = [o for x in pump_mode.MODES.values() for o in x.options[:1]]
    hass = FakeHass({"select.m": FakeState(m.options[0], attributes={"options": opts})})
    entry = FakeEntry()
    cfg = {"heat_pump_mode_entity": "select.m", "no_cooling_circuit": True}
    inp = SimpleNamespace(hass=hass, config=cfg, mode="auto", entry_released=False)
    state = pump_arbiter.ArbiterState()
    now = dt_util.utcnow()
    first = run(supply_hold.return_heating(entry, state, inp, now))
    again = run(supply_hold.return_heating(entry, state, inp, now + timedelta(minutes=minutes)))
    return hass, first, again, state, inp, entry, now


def kept_variant(key, label):
    hass, first, *_ = returned(key)
    i = iss(hass)["pump_mode_cooling_kept"]
    return first and i["translation_key"] == f"pump_mode_cooling_kept_{key}" and f'"{label}"' in SV["issues"][i["translation_key"]]["description"]


def kept_retry():
    hass, first, again, state, inp, entry, now = returned("cool", minutes=4)
    later = run(supply_hold.return_heating(entry, state, inp, now + timedelta(minutes=5)))
    return first and not again and later and supply_hold.RETRY_MINUTES == 5


def ignored():
    x = coord({"heat_pump_mode_entity": "select.m"}, {"select.m": FakeState("Heating")})
    state = pump_arbiter.state_for(x)
    now = dt_util.now()
    pump_arbiter._not_held(x, state, "mode", {"entity": "select.m", "observed": "a", "value": "b"}, now)
    return x, state, now


def ignored_numbers():
    x, state, now = ignored()
    return ph(x.hass, "pump_write_ignored") == {"entity": "select.m", "observed": "a", "value": "b"} \
        and "held.misses[slot] > 1" in src(pump_arbiter.hold)


def ignored_names_switch_right():
    return SV["entity"]["switch"]["optimizer_active"]["name"] == "Optimerare aktiv"  # label is "Optimeraren aktiv"


# -- scenario offer --------------------------------------------------------
def offered():
    hass = FakeHass({})
    hass.config_entries.entries.append(FakeEntry(data=BASE))

    async def yes(_h):
        return True

    async def state(_h):
        return {"install_declined": False, "connect_declined": False, "connect_offered": False}
    old = scenario_offer._external_installed, scenario_offer.load_offer_state
    scenario_offer._external_installed, scenario_offer.load_offer_state = yes, state
    try:
        run(scenario_offer.async_maybe_offer_external_integration(hass))
    finally:
        scenario_offer._external_installed, scenario_offer.load_offer_state = old
    return scenario_offer.ISSUE_EXTERNAL_OFFER in iss(hass)


def offer_decline():
    hass = FakeHass({})
    flow = repairs.ScenarioExternalOfferRepairFlow()
    flow.hass, flow.data = hass, {}
    marked = []

    async def mark(_h, **kw):
        marked.append(kw)
    old, scenario_offer.async_mark_declined = scenario_offer.async_mark_declined, mark
    issues.set_issue(hass, scenario_offer.ISSUE_EXTERNAL_OFFER, True)
    try:
        run(flow.async_step_confirm({"offer_action": "decline"}))
    finally:
        scenario_offer.async_mark_declined = old
    return marked == [{"connect": True}] and scenario_offer.ISSUE_EXTERNAL_OFFER not in iss(hass) \
        and "connect_declined" in src(scenario_offer.async_maybe_offer_external_integration)


def offer_selector():
    sel = scenario_offer.entity_selector(FakeHass({}), {c.CONF_SCENARIO_SOURCE: c.SCENARIO_SOURCE_EXTERNAL})
    return "nuclear" in str(sel.config["filter"])


def offer_factor_direction():
    s = src(__import__("heatpump_optimizer.scenario_savings", fromlist=["x"]))
    return "p_h = raw_p * float(cfg.scenario_currency_factor)" in s


def offer_mismatch():
    hass = FakeHass({"sensor.s": FakeState("1", unit="EUR/kWh")})
    f = scenario_offer.validate_entity_selection
    e = f(hass, "sensor.s", "template", "SEK", 1.0)
    return e == {c.CONF_SCENARIO_CURRENCY_FACTOR: "scenario_currency_mismatch"} and f(hass, "sensor.s", "template", "SEK", 11.0) == {}


def offer_bounds():
    flow = repairs.ScenarioExternalOfferRepairFlow()
    flow.hass = FakeHass({"sensor.s": FakeState("1", unit="SEK/kWh")})
    old, scenario_offer.async_mark_accepted = scenario_offer.async_mark_accepted, lambda *a, **k: asyncio.sleep(0)

    def err(v):
        return run(flow._apply_connect(None, {c.CONF_SCENARIO_ENTITY: "sensor.s", c.CONF_SCENARIO_CURRENCY_FACTOR: v}, "SEK"))
    try:
        bad = [bool(err(v)) for v in (0.0009, 1000.1)]
        good = [bool(err(v)) for v in (0.001, 1000.0)]
    finally:
        scenario_offer.async_mark_accepted = old
    return bad == [True, True] and good == [False, False]


# -- table -----------------------------------------------------------------
CHECKS = {
    "af4d620a4a": (bridged_raw, "note_price_outage: RAW failure raises price_feed_stale with {error}"),
    "f0a179d214": (bridged_raw, "Coordinator._tibber_fetch_failed: bridged by published prices, no UpdateFailed"),
    "ab3d8941c5": (runs_out, "_tibber_fetch_failed with no covering price raises UpdateFailed"),
    "836bc487ce": (price_clears_after_reload, "coordinator._tibber_fetch_recovered clears only if _tibber_outage_cycles>0; after an entry reload (e.g. new price entity/token) a successful fetch leaves the notice (coordinator.py:6798)"),
    "07eaecbbef": (lambda: price_case(pull({}), "price_feed_stale_no_token"), "pull_prices: NO_TOKEN"),
    "17cf249a88": (lambda: price_case(pull({"tibber_token": "t"}, posts=[(503, None)]), "price_feed_stale_http_status", {"status": "503"}), "pull_prices: HTTP_STATUS 503"),
    "fdf61b4b1f": (lambda: price_case(pull({"tibber_token": "t"}, posts=[(200, None)]), "price_feed_stale_no_prices"), "pull_prices: NO_PRICES"),
    "576e18249f": (lambda: price_case(pull({"tibber_token": "t"}, posts=[(200, {"data": {"viewer": {"homes": []}}})]), "price_feed_stale_no_homes"), "prices_from_tibber_payload: NO_HOMES"),
    "4c978cf14a": (lambda: price_case(pm.fetch_error(TimeoutError(), "x"), "price_feed_stale_network"), "price_model.fetch_error: NETWORK"),
    "1f22678399": (lambda: price_case(pull(PCFG, None), "price_feed_stale_entity_empty"), "pull_prices: ENTITY_EMPTY"),
    "cd0ef73493": (lambda: price_case(pull(PCFG, FakeState("0.1", unit="SEK/kWh")), "price_feed_stale_entity_no_series"), "pull_prices: ENTITY_NO_SERIES"),
    "b497930cd7": (cop_issue, "Coordinator._raise_cop_issue: 20 %, 300 kWh*2.0*0.2=120 per month"),
    "57ec08ee0d": (cop_clears, "SRC: cop_degradation deleted when the CUSUM releases"),
    "e52aeda76b": (lambda: snapshots.BIAS_TRIP_DAYS == 5 and "accuracy_drift" in iss(drift(False).hass), "snapshots.BIAS_TRIP_DAYS=5 days raises accuracy_drift"),
    "0b82aa962a": (restore_name, "service label and SnapshotRing.best_restore"),
    "37e37f2507": (refit_terms, "REFIT_SETTLED_DAYS=3, REFIT_BAND_PERCENT=10, sensor/tab labels, card adopt+restore"),
    "1506120850": (lambda: (x := drift(True)) and co.model_restart_advice(x)["drift_alarm"] and "async_adopt_heat_loss_refit" not in src(co.restart_advice) and "_apply_learner_payloads" not in src(co.restart_advice), "SRC: restart_advice applies nothing"),
    "75f3311e84": (lambda: (x := drift(True)) and x._rollback_done_for_alarm and "await _async_save_restored(self)" in src(Coord._async_watch_learning_drift) and x._snapshot_ring.alarmed, "SRC: restored learners are saved and keep learning from that point"),
    "7868bb6a88": (lambda: iss(drift(True).hass)["accuracy_drift"]["translation_key"] == "accuracy_drift_rolled_back", "_async_watch_learning_drift: healthy drift rolls back"),
    "b4fdeaff65": (lambda: iss(drift(True).hass)["accuracy_drift"]["is_fixable"] is False, "notice not fixable; rollback already applied"),
    "f79afb3206": (refit_terms, "REFIT_SETTLED_DAYS=3, band 10, recommend-only refit"),
    "4e250e4041": (freq_trip, "_observe_frequency: 3 strikes, mode falls to observe, _command_frequency writes nothing"),
    "9b5789f30e": (freq_rearm, "_observe_frequency: observe mode clears latch and notice"),
    "fee013550d": (solve_until_recently, "_note_solve_failure raises at 3rd failure; at 15-min interval that is 45 min, below plan_stale limit 90, so the plan is still actuated, not 'until recently' (coordinator.py:673, :808)"),
    "e4efbf4695": (stale_let_go, "plan_stale_limit_minutes=max(3*interval,90); _apply_action hands back"),
    "4b91eaa6f7": (solve_clears, "SRC: solve_failures deleted on a successful solve"),
    "f3edd0f03c": (worker, "_note_worker_fallback/_clear_worker_fallback"),
    "6915e05172": (worker, "placeholder cause = 'RuntimeError: nope'"),
    "21e01865e0": (worker, "_clear_worker_fallback deletes the notice"),
    "61ebc80b1b": (floor_silent, "FloorReturnWatch: none at 59 min, raised at 61, minutes=60"),
    "e1f3e6694e": (floor_model_only, "slab_seed.seed with no reading leaves slab to the model"),
    "7c32e12937": (floor_silent_clears, "FloorReturnWatch clears on a usable reading"),
    "5ecd4a137e": (mode_hours, "MODE_LAST_GOOD_MAX_AGE_MINUTES=180 -> hours 3"),
    "ca88c292cd": (lambda: mode_variant("cool", "Kyla"), "_check_pump_mode_expired variant cool"),
    "7062cc4e77": (lambda: mode_variant("heat", "Värme"), "variant heat"),
    "7d7ae39dc5": (lambda: mode_variant("dhw", "Endast varmvatten"), "variant dhw"),
    "97073a6139": (lambda: mode_variant("cooldhw", "Kyla och varmvatten"), "variant cooldhw"),
    "f9ee16cbd3": (lambda: mode_variant("heatdhw", "Värme och varmvatten"), "variant heatdhw"),
    "4c448b9365": (lambda: mode_variant("unknown", "Okänt"), "variant unknown"),
    "27d48c123a": (mode_full, "pump_signals expiry -> FULL_CAPABILITY"),
    "8f1e71cdd0": (mode_full, "FULL_CAPABILITY: heat and hot water"),
    "ba5858b938": (mode_clears, "_check_pump_mode_expired deletes when not expired (same instance)"),
    "c754828a5a": (lost, "DisinfectionSwitch.release: dropped at 30 min, not 29; notice raised"),
    "224b3a550c": (own_only, "turn_on claims no already-on switch; field on hot_water_tank page"),
    "fd37e63c65": (write_refused, "_drive_switch: raising call raises write_failed"),
    "fa157cfb46": (write_retried_every_update, "ON writes are capped at ON_ATTEMPTS_PER_BOOST=2 per boost: 6 updates give 2 calls, not 6 (disinfection.py turn_on)"),
    "3bf38282f4": (reverted, "one revert: no notice; second: dhw_disinfection_reverted"),
    "f086181430": (next_boost, "end_boost resets attempts"),
    "b8844531f9": (blocked_numbers, "check_mode_block: overdue_days=started days"),
    "c7d62f7e2f": (blocked_never_planned, "SRC: dhw_blocked releases DHW pins; notice writes nothing"),
    "4ade4c19e6": (blocked_never_planned, "SRC: no DHW planned while blocked"),
    "3c4c2fbce1": (blocked_clears, "interval 7; check_mode_block(False) clears"),
    "5eec38c4bd": (overdue_numbers, "check_overdue: days=10, interval 7"),
    "9bec1f95c9": (retry_day, "hours_since: due 24 h after a short attempt"),
    "ea3ad57b84": (silent_probe, "no reading: no completion, notice stays"),
    "32ea28ec8d": (overdue_clears, "async_track at 60 clears overdue"),
    "340739b84c": (unreachable_numbers, "async_track_cycle: reached 52.0 target 60"),
    "fce6177aaa": (unreachable_retry, "due again after 24 h"),
    "09a622d8ed": (unreachable_clears, "async_track at target clears"),
    "44ea71e4c9": (off_step_numbers, "OffStepNotice: 63 on step 5 writes 60"),
    "ae9f34b2b1": (off_step_not_credited, "written 60 < target-1.0"),
    "2b2258d0c9": (off_step_remedy, "65 and 60 raise no notice"),
    "b0eefd9bcc": (off_step_clears, "OffStepNotice.check returns early when signature==None on a new instance (legionella.py:109); after the options save reloads the entry the notice is not cleared"),
    "b5a37ea67b": (unverified_numbers, "no probe: dhw_legionella_unverified target 60"),
    "b0ae2c8fdd": (unverified_reset, "hours_since ~0 after unverified attempt; last_cycle unchanged"),
    "3fd01187ea": (unverified_clears, "async_track clears; sensor label matches"),
    "929199f47e": (ceiling_numbers, "check_ceiling 60 over 52"),
    "b61bad303e": (ceiling_behaviour, "dhw_step_target_c: cycle 60, else 52"),
    "51607e5e7d": (ceiling_numbers, "notice raised from configuration; levers are those settings"),
    "c3aeaae9d8": (dhw_below, "setpoint_check._dhw raises when pump below 60"),
    "dac4364af3": (dhw_writes_at_least_target, "Fix writes the floor bounded by the entity max: max 55, target 60 -> writes 55 (setpoint_check.py:186, repairs.py)"),
    "91d88df913": (space_unreadable, "setpoint_check._space"),
    "4814217b6c": (space_never_recommended, "no notice for any readable value"),
    "7b547ad755": (space_clears, "_space clears on readable"),
    "6c5759de52": (fault_since, "fault_hold placeholders entity/since"),
    "4878828532": (fault_stops, "fault_hold.gate leaves OFF; arbiter _fault_stands; clears on off"),
    "5a027e5294": (turned_on_within_minute, "user-off switch with plan ON: the 1-min tick writes only on a changed or held command, arbiter.apply skips an off pump; next ON is the cycle (default 30 min) (pump_arbiter.py:2160)"),
    "1b67535916": (lambda: cooling_variant("cool", "Kyla"), "note_cooling raises only when asked for heat"),
    "e9776a0441": (cooling_handsoff, "supply_write returns None both ways; desired writes nothing (user full block not tested here)"),
    "c3ecaaaf7c": (cooling_clears, "note_cooling clears on heating mode (same instance)"),
    "d802853d4c": (lambda: cooling_variant("cooldhw", "Kyla och varmvatten"), "variant cooldhw"),
    "c8f395cd74": (lambda: kept_variant("cool", "Kyla"), "return_heating writes, then kept notice"),
    "56d7a4ffce": (kept_retry, "RETRY_MINUTES=5: no write at 4 min, write at 5"),
    "6df208f74b": (lambda: kept_variant("cooldhw", "Kyla och varmvatten"), "variant cooldhw"),
    "1227374823": (ignored_numbers, "_not_held after second miss"),
    "93fa84b48e": (ignored_names_switch_right, "quotes 'Optimerare aktiv'; the switch is labelled 'Optimeraren aktiv' (entity.switch.optimizer_active.name)"),
    "57ec6c020a": (ignored_names_switch_right, "quotes 'Optimerare aktiv'; the switch is labelled 'Optimeraren aktiv'"),
    "f55f4a75cd": (store_old, "QuarantiningStore v1 on disk, reads 2"),
    "4cd6b18f2b": (store_newer_key, "newer document raises store_version*"),
    "6ca1bff1fc": (store_fresh, "load_mapping returns nothing: starts from defaults"),
    "a75873eef3": (store_both_directions, "both version directions raise"),
    "d989477a02": (store_runs_on, "loader survives and saves afresh"),
    "f08b9e35e4": (store_newer_kept, "newer document not overwritten by save"),
    "52f5cf96bd": (quiet_raised, "setpoint_check._quiet"),
    "d8989f565b": (quiet_uncapped, "quiet_windows.compose: no caps without a holding control"),
    "4f4dc72d1a": (quiet_switch_ok, "a switch entity clears it"),
    "fff6930fe0": (dhw_start_numbers, "_dhw_start: 50-5=45, floor 48"),
    "82f29c4dee": (dhw_start_model, "SRC: DhwPlanner runs dhw_start.place_startable on dhw_start_temps"),
    "ddd14753b4": (dhw_start_remedy, "floor<=start or smaller hysteresis clears"),
    "6797349872": (offered, "offer raised only when installed"),
    "35977fc234": (offer_decline, "decline clears; currency placeholder is the feed's"),
    "cb26f43892": (offer_decline, "declined flag stops further offers"),
    "a0bc177104": (offer_selector, "entity selector filtered to the external integration"),
    "db75b2b722": (offer_factor_direction, "SRC: price * factor"),
    "bdf172bd28": (offer_factor_direction, "SRC: factor from scenario currency to feed"),
    "5376a645e3": (offer_mismatch, "validate_entity_selection"),
    "c950155339": (offer_bounds, "_apply_connect bounds 0.001..1000"),
    "c59524f18c": (currency_numbers, "_audit_price_units placeholders"),
    "2db1d0fb7c": (currency_published, "coordinator adopts the feed currency"),
    "760fffc3bd": (money_labels_configured, "options money fields are labelled in the feed currency (EUR/kWh on a SEK instance), currency.figure_currency (currency.py:77), not {configured}"),
    "6686550d2b": (currency_clears, "either remedy clears"),
    "60c3f4de49": (unit_numbers, "price_unit_unrecognised placeholders"),
    "67964d25b2": (unit_grammar, "normalize_price_per_kwh grammar; unknown keeps raw"),
    "46921974f0": (unit_grammar, "raw number used as price per kWh"),
    "54288328c6": (unit_clears, "clears on readable unit"),
    "455814d34a": (fee_big, "_audit_grid_fee 25 SEK"),
    "d0a2213991": (fee_unchanged, "fee series keeps 25.0"),
    "9648e9caf3": (fee_clears, "page title matches; clears next cycle"),
    "6bfeae7828": (fee_neg, "grid_fee_sign placeholders"),
    "04d67f445f": (fee_neg_subsidy, "negative fee enters the price series"),
    "43fc121d6e": (floor_implausible_numbers, "SLAB_SEED_MAX_ABOVE_ROOM_K=12"),
    "e47e195baa": (floor_ignored, "slab_seed.judge refuses the reading"),
    "0503eff3e7": (floor_clears, "judge clears; field on the sensor page"),
    "ef5fe0e84a": (lower_floor_raised, "_audit_lower_floor_sensor; card trace label"),
    "dfc0d1dac1": (lower_floor_page, "the field 'Givare för temperaturen på nedre plan' is on the options page 'Givare och entiteter' (page 'entities'), not under any zone page (config_flow.py:1598)"),
    "ff44e1e309": (valve_numbers, "audit_target 30 > 23"),
    "52142dc63f": (valve_is_indoor, "flow_setpoint treats target as room temperature"),
    "2bafbb92fd": (valve_untouched, "audit_target writes nothing"),
    "f2d08ba8ac": (valve_zero, "0 raises none and uses comfort ceiling"),
    "cb6d22da5c": (comfort_raised, "_audit_comfort_band"),
    "7a96c844cc": (comfort_raised, "notice only; nothing stops the plan"),
    "f27edfcf8b": (comfort_raised, "config left unchanged"),
    "1f2c4fb215": (comfort_clears, "fields on the comfort page; clears when consistent"),
}
UNVERIFIABLE = {
    "ba5fd17c1f": "hardware causes of lost efficiency",
    "3baeaa56cb": "hardware causes of a diverging frequency register",
    "7ac2fb63c1": "'usual suspects' is experience, not behaviour",
    "893cc62026": "GIL responsiveness felt in Home Assistant",
    "b2d25fe543": "behaviour of external heat pumps",
    "2ac48011dd": "hardware capability of external heat pumps",
    "7c36ce8be3": "claims the pump and tank are healthy; code only shows the cause is the step rounding",
    "62986c684e": "physical claim about which sensor was wired",
    "2ac1898236": "historical effect of a hot reading on a plan",
    "680088af58": "3-9 K return lift is a physical figure",
    "774b26f80a": "drift of a modelled zone over a cold spell",
    "54c0f532ec": "behaviour of releases before 5.1.7",
}
NO_CLAIM = {
    "102c2cfced": "instruction", "b0cf60260b": "instruction", "a80883e6fa": "instruction",
    "91c383b281": "instruction", "74e769938a": "instruction", "dc7d0e991e": "instruction",
    "655f05bb87": "instruction", "5a4ae7f07e": "heading", "39fbba1228": "instruction",
    "c0faf593c1": "instruction", "586d69a3d6": "instruction (hardware aside)", "d2b2cd9ae0": "instruction",
    "a2ac38946f": "instruction", "9c012f00ad": "heading",
    "fd59b9fe0f": "instruction", "a33b2bda99": "instruction",
}
