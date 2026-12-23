"""Probes for chunk c7: issue texts, pump/entity names and states."""
import ast
import asyncio
import inspect
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS

from custom_components.heatpump_optimizer import (
    boost, config_flow, const, coordinator as co, currency, disinfection, draw_range, duty_ledger,
    fault_hold, grid_fee, hybrid_source, inputs, legionella, mixing_valve, narrative, pump_arbiter,
    pump_mode, pump_signals, quiet_windows, runs, sensor, setpoint_check, slab_seed, store,
    supply_hold, thermal_model, topology, comfort_band, price_model, repairs, scenario_offer)

ROOT = Path(sensor.__file__).parent
NOW = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
RUN = asyncio.run


class States(dict):
    def get(self, key, default=None):
        return dict.get(self, key, default)


def st(state, attrs=None, changed=None):
    t = changed or NOW
    return NS(state=state, attributes=attrs or {}, last_changed=t, last_updated=t, last_reported=t)


def hass(states=None, cur="SEK"):
    return NS(states=States(states or {}), config=NS(currency=cur), issues=[], data={})


def raised(h):
    return {i[1]: i[2] for i in h.issues}


def src(fn):
    return inspect.getsource(fn)


# -- pump mode -----------------------------------------------------------------
def _read(age):
    cfg = {const.CONF_HEAT_PUMP_MODE_ENTITY: "select.m"}
    h = hass({"select.m": st("unavailable")})
    return pump_signals.read(inputs.InputReader(h, cfg), last_good=pump_mode.capability("Cooling"),
                             last_good_age_minutes=age)


def c7_mode_expiry():
    old, new = _read(181), _read(10)
    ok = (old.mode is pump_mode.FULL_CAPABILITY and not old.space_blocked and not old.dhw_blocked
          and new.mode.cooling)
    return ok, f"age181 -> {old.mode.label}/{old.mode_source}; age10 -> {new.mode.label}"


def _expired(cap, source):
    h = hass()
    me = NS(hass=h, _pump_signals=NS(mode_source=source), _pump_mode_expired_notice=False,
            _pump_mode_last_good=cap)
    co.HeatPumpOptimizerCoordinator._check_pump_mode_expired(me)
    return h, me


def c7_mode_text_per_mode():
    got = {}
    for label in ("Heating", "DHW (Hot Water)", "Cooling and hot water", "Heating + DHW"):
        cap = pump_mode.capability(label)
        h, _ = _expired(cap, pump_signals.MODE_SOURCE_EXPIRED)
        got[cap.label] = raised(h)["pump_mode_unreadable"]["translation_key"]
    h, _ = _expired(None, pump_signals.MODE_SOURCE_EXPIRED)
    got["Unknown"] = raised(h)["pump_mode_unreadable"]["translation_key"]
    en = json.loads((ROOT / "translations/en.json").read_text())["issues"]
    ok = all(f'"{label}"' in en[key]["description"] for label, key in got.items()) and len(got) == 5
    return ok, str(got)


def c7_mode_notice_clears():
    cap = pump_mode.capability("Heating")
    h, me = _expired(cap, pump_signals.MODE_SOURCE_EXPIRED)
    me._pump_signals = NS(mode_source=pump_signals.MODE_SOURCE_LIVE)
    co.HeatPumpOptimizerCoordinator._check_pump_mode_expired(me)
    return "pump_mode_unreadable" not in raised(h), str(raised(h))


# -- disinfection switch -----------------------------------------------------------
def _switch(state, mode="control", effect=True):
    cfg = {const.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.d",
           "dhw_disinfection_mode": mode}
    box = {"v": state, "calls": []}

    async def service(domain, name, data, blocking=False):
        box["calls"].append(name)
        if effect:
            box["v"] = "on" if name == "turn_on" else "off"

    return disinfection.DisinfectionSwitch(cfg, service, lambda e: box["v"]), box


def c7_switch_lost_half_hour():
    sw, _ = _switch("off")
    sw.owned = ["switch.old"]
    RUN(sw.release(NOW))
    RUN(sw.release(NOW + timedelta(minutes=29)))
    early = list(sw.lost)
    RUN(sw.release(NOW + timedelta(minutes=31)))
    return early == [] and sw.lost == ["switch.old"] and sw.owned == [], f"29min={early} 31min={sw.lost}"


def c7_switch_only_off_owned():
    sw, box = _switch("on")
    sw.observed = True
    RUN(sw.turn_on(dhw_blocked=False))
    sw.end_boost()
    RUN(sw.release(NOW))
    return box["calls"] == [] and sw.owned == [], f"calls={box['calls']} owned={sw.owned}"


def c7_switch_write_failed_means_refused():
    sw, box = _switch("off", effect=False)
    RUN(sw.turn_on(dhw_blocked=False))
    # the service call returned without raising
    return not sw.failed, f"service accepted ({box['calls']}) yet failed={sw.failed}"


def c7_switch_write_retried_every_update():
    sw, box = _switch("off", effect=False)
    for _ in range(6):
        RUN(sw.turn_on(dhw_blocked=False))
    n = len(box["calls"])
    return n == 6, f"6 updates -> {n} ON writes, notice flag failed={sw.failed}"


def c7_switch_write_notice_clears():
    sw, box = _switch("off")
    sw.failed = True
    ok = RUN(sw.turn_on(dhw_blocked=False))
    return ok and not sw.failed, f"failed after landed write={sw.failed}"


def c7_switch_observe_never_writes():
    sw, box = _switch("off", mode="observe")
    RUN(sw.turn_on(dhw_blocked=False))
    return box["calls"] == [], str(box["calls"])


def c7_switch_revert_twice():
    sw, box = _switch("off")
    reader = NS(read_bool=lambda *a, **k: NS(ok=True, flag=box["v"] == "on", problem=None))
    seen = []
    RUN(sw.turn_on(dhw_blocked=False))
    for _ in range(2):
        box["v"] = "off"
        sw.observe(reader)
        RUN(sw.turn_on(dhw_blocked=False))
        seen.append(sw.unhonoured)
    sw.end_boost()
    return seen == [False, True] and sw.on_attempts == 0, f"unhonoured after revert 1,2={seen}; attempts reset"


# -- legionella -------------------------------------------------------------------
def params(**kw):
    p = thermal_model.ThermalParameters()
    for k, v in {"dhw_enabled": True, "dhw_legionella_enabled": True, **kw}.items():
        setattr(p, k, v)
    return p


def guard(h=None, p=None, cfg=None):
    sw = disinfection.DisinfectionSwitch({}, None, lambda e: None)
    return legionella.LegionellaGuard(h or hass(), "e", lambda: p or params(), cfg or {},
                                      action=lambda: {}, disinfect=sw, dhw_blocked=lambda: False)


def _mode_block(hours_overdue):
    h, p = hass(), params()
    g = guard(h, p)
    g.hours_since = lambda: p.dhw_legionella_interval_days * 24.0 + hours_overdue
    g.check_mode_block(True)
    return h, g


def c7_mode_block_raise_and_clear():
    h, g = _mode_block(30)
    a = raised(h)["dhw_legionella_mode_blocked"]["translation_placeholders"]
    g.check_mode_block(False)
    return "dhw_legionella_mode_blocked" not in raised(h) and a["interval_days"] == "7", f"placeholders={a}; cleared"


def c7_mode_block_days_ago():
    h, _ = _mode_block(1)
    a = raised(h)["dhw_legionella_mode_blocked"]["translation_placeholders"]
    return a["overdue_days"] == "0", f"due 1 hour ago -> overdue_days={a['overdue_days']}"


def c7_mode_block_not_planned():
    text = (ROOT / "optimizer.py").read_text()
    ok = "release_dhw = None if dhw_blocked else dhw_pins" in text
    return ok, "optimizer.py: release_dhw = None if dhw_blocked else dhw_pins"


def c7_overdue_days():
    d = legionella.days_since_confirmed(NOW - timedelta(days=9, hours=2), NOW, 7.0, watched=True)
    h = hass()
    g = guard(h, params(), {const.CONF_DHW_TEMP_ENTITY: "sensor.t"})
    from homeassistant.util import dt as dt_util
    g.last_cycle = dt_util.now() - timedelta(days=9, hours=2)
    g.check_overdue()
    ph = raised(h)["dhw_legionella_overdue"]["translation_placeholders"]
    g.last_cycle = dt_util.now()
    g.check_overdue()
    return d == 9 and ph == {"days": "9", "interval_days": "7"} and not raised(h), f"{ph}, cleared on a fresh cycle"


def c7_retry_about_a_day():
    g = guard(cfg={const.CONF_DHW_TEMP_ENTITY: "sensor.t"})
    return g._retry_hours() == 24.0, f"with probe retry={g._retry_hours()} h"


def c7_retry_without_probe():
    g = guard()
    return g._retry_hours() == 24.0, f"no tank sensor: retry={g._retry_hours()} h (whole interval)"


def c7_silent_probe_never_confirms():
    g = guard(cfg={const.CONF_DHW_TEMP_ENTITY: "sensor.t"})
    from homeassistant.util import dt as dt_util
    old = g.last_cycle = dt_util.now() - timedelta(days=9)
    ok = "if dhw_temp is not None:\n            await self.async_track(dhw_temp)" in src(g.async_observe)
    return ok and g.last_cycle == old, "async_observe credits only a non-None tank reading"


def _track(temp):
    h = hass()
    g = guard(h, params())
    g.store.async_wait_for_read = lambda: asyncio.sleep(0)

    async def save():
        return None

    g.async_save = save
    from homeassistant.util import dt as dt_util
    g.last_cycle = dt_util.now() - timedelta(days=9)
    g.raise_unreachable_issue(50.0, 60.0)
    g.raise_unverified_issue(60.0)
    before = set(raised(h))
    RUN(g.async_track(temp))
    return before, set(raised(h))


def c7_cycle_at_temp_clears():
    before, after = _track(60.0)
    _, cold = _track(50.0)
    return len(before) == 2 and not after and len(cold) == 2, f"before={before} at60={after} at50={cold}"


def c7_unreachable_values():
    h = hass()
    g = guard(h)
    g.raise_unreachable_issue(52.34, 60.0)
    ph = raised(h)["dhw_legionella_unreachable"]["translation_placeholders"]
    ok = ph == {"reached": "52.3", "target": "60"} and "peak >= target - 1.0" in src(g.async_track_cycle)
    return ok, str(ph)


def c7_unverified_resets_countdown():
    g = guard()

    async def save():
        return None

    g.async_save = save
    from homeassistant.util import dt as dt_util
    g.last_cycle = dt_util.now() - timedelta(days=9)
    g.attempt = dt_util.now()
    since = g.hours_since()
    code = src(g.async_track_cycle)
    ok = since < 1.0 and "if not self._has_probe():" in code and "self.raise_unverified_issue(target)" in code
    return ok, f"no probe: hours_since after attempt={since:.2f}; unverified raised on that branch"


def _off_step(h, target, step=5.0):
    cfg = {const.CONF_DHW_SETPOINT_ENTITY: "number.s", "pump_duty_mode": "control"}
    h.states["number.s"] = st("55", {"min": 20, "max": 70, "step": step, "unit_of_measurement": "°C"})
    p = params(dhw_legionella_temp=target, dhw_setpoint=50.0)
    n = legionella.OffStepNotice(h)
    n.check(p, cfg)
    return n, p, cfg


def c7_off_step_raise():
    h = hass()
    _off_step(h, 63.0)
    ph = raised(h)["dhw_legionella_off_step"]["translation_placeholders"]
    ok = ph == {"legionella_temp": "63", "written": "60", "step": "5", "below": "60", "above": "65"}
    return ok, str(ph)


def c7_off_step_clears_after_fix_by_options():
    h = hass()
    _off_step(h, 63.0)
    had = "dhw_legionella_off_step" in raised(h)
    # options save reloads the entry: a new notice instance, the setting now on the step
    _off_step(h, 65.0)
    left = "dhw_legionella_off_step" in raised(h)
    unload = (ROOT / "__init__.py").read_text().split("async def async_unload_entry")[1].split("async def ")[0]
    return had and not left, (f"raised={had}; still raised after reload with 65 degC={left}; "
                              f"unload deletes issues: {'delete_issue' in unload}")


def c7_above_setpoint():
    h = hass()
    p = params(dhw_legionella_temp=60.0, dhw_setpoint=52.0)
    guard(h, p).check_ceiling()
    ph = raised(h)["dhw_legionella_above_setpoint"]["translation_placeholders"]
    every = thermal_model.dhw_step_target_c(p, False)
    cyc = thermal_model.dhw_step_target_c(p, True)
    ok = ph == {"legionella_temp": "60", "setpoint": "52", "interval_days": "7"} and every == 52.0 and cyc == 60.0
    return ok and p.dhw_max_temp == 52.0, f"{ph}; everyday write={every}, cycle write={cyc}"


# -- prices, grid fees -----------------------------------------------------------
def _audit(cfg, states, cur="SEK"):
    h = hass(states, cur)
    co._audit_price_units(h, cfg)
    return h


PCFG = {const.CONF_PRICE_SOURCE: "entity", const.CONF_PRICE_ENTITY: "sensor.p"}


def c7_currency_mismatch():
    h = _audit(PCFG, {"sensor.p": st("1", {"unit_of_measurement": "EUR/kWh"})}, "SEK")
    ph = raised(h)["price_currency"]["translation_placeholders"]
    h.config.currency = "EUR"
    co._audit_price_units(h, PCFG)
    ok = ph == {"entity": "sensor.p", "feed": "EUR", "configured": "SEK"} and "price_currency" not in raised(h)
    ok = ok and currency.figure_currency(h, "sensor.p") == "EUR"
    return ok, f"{ph}; cleared when HA currency=EUR"


def c7_money_labels_currency():
    h = hass({"sensor.p": st("1", {"unit_of_measurement": "EUR/kWh"})}, "SEK")
    unit = config_flow._money(10, 0.01, h, PCFG, "/kWh").config["unit_of_measurement"]
    return unit.startswith("SEK"), f"options money field labelled {unit!r} with HA currency SEK, feed EUR"


def c7_price_unit_notice():
    bad = _audit(PCFG, {"sensor.p": st("5", {"unit_of_measurement": "widgets"})})
    ph = raised(bad)["price_unit_price"]["translation_placeholders"]
    raw = inputs.price_per_kwh("5", "widgets")
    bad.states["sensor.p"] = st("5", {"unit_of_measurement": "öre/kWh"})
    co._audit_price_units(bad, PCFG)
    ok = ph == {"entity": "sensor.p", "unit": "widgets"} and raw == 5.0 and "price_unit_price" not in raised(bad)
    return ok, f"{ph}; raw={raw}; cleared by öre/kWh"


def c7_price_grammar():
    f = inputs.normalize_price_per_kwh
    got = [f(100, "öre/kWh"), f(100, "cent/kWh"), f(1000, "EUR/MWh"), f(1, "SEK/Wh"), f(1, "SEK/GJ")]
    return got == [1.0, 1.0, 1.0, 1000, None], str(got)


def c7_fee_magnitude_and_sign():
    cfg = {"grid_fee_mode": "entity"}
    sched = grid_fee.GridFeeSchedule.from_config(cfg)
    h = hass()
    notices = setpoint_check.ConfigNotices()
    me = NS(currency="SEK", _config_notices=notices, hass=h)
    co.HeatPumpOptimizerCoordinator._audit_grid_fee(me, sched, 25.0)
    hi = raised(h)["grid_fee_magnitude"]["translation_placeholders"]
    vec = sched.fee_vector([NOW], 25.0)
    co.HeatPumpOptimizerCoordinator._audit_grid_fee(me, sched, -0.5)
    lo = raised(h)
    neg = sched.fee_vector([NOW], -0.5)
    ok = (hi["rate"] == "25.00" and vec[0] == 25.0 and "grid_fee_magnitude" not in lo
          and "grid_fee_sign" in lo and neg[0] == -0.5)
    return ok, f"{hi}; priced {vec[0]}; negative priced {neg[0]}"


def c7_fee_scale_text():
    b = grid_fee.fee_bound("HUF")
    return b == grid_fee.fee_bound("SEK"), f"fee_bound SEK={grid_fee.fee_bound('SEK')} HUF={b}: a normal HUF fee is tens per kWh"


# -- floor return, lower floor ---------------------------------------------------
def c7_floor_return_refused():
    h = hass()
    n = setpoint_check.ConfigNotices()
    sig = NS(mode=pump_mode.FULL_CAPABILITY, mode_observed=False, defrosting=None)
    bad = slab_seed.judge(n, h, NS(ok=True, value=40.0, entity_id="sensor.r"), 21.0, sig)
    ph = raised(h)["floor_return_implausible"]["translation_placeholders"]
    good = slab_seed.judge(n, h, NS(ok=True, value=27.0, entity_id="sensor.r"), 21.0, sig)
    ok = not bad and good and not raised(h) and ph["bound"] == "12"
    return ok, f"{ph}; 40C seeds={bad}; 27C seeds={good}, cleared"


def c7_floor_return_past_tense():
    calls = []
    model = NS(update_slab_from_return_temp=lambda s, t: calls.append(t))
    sig = NS(mode=pump_mode.FULL_CAPABILITY, mode_observed=False, defrosting=None)
    slab_seed.seed(model, NS(room_temperature=21.0), 40.0, sig)
    return bool(calls), f"a 40 degC reading in a 21 degC room seeds the slab: {bool(calls)}"


def c7_lower_modelled():
    h = hass()
    me = NS(hass=h, _config_notices=setpoint_check.ConfigNotices(),
            _thermal_params=NS(two_zone_enabled=True), _config=NS(lower_floor_temp_entity=None))
    co.HeatPumpOptimizerCoordinator._audit_lower_floor_sensor(me)
    up = "lower_floor_modelled" in raised(h)
    me._config = NS(lower_floor_temp_entity="sensor.l")
    co.HeatPumpOptimizerCoordinator._audit_lower_floor_sensor(me)
    card = (ROOT / "www/heatpump-optimizer-card.js").read_text()
    ok = up and not raised(h) and '"series.lower_floor_modelled": "Alakerta (mallinnettu)"' in card
    code = (ROOT / "coordinator.py").read_text()
    ok = ok and "state.lower_floor_temperature = state.room_temperature" in code \
        and "slab_seed.seed(self._thermal_model, state, floor_return.value" in code
    return ok, f"raised={up}, cleared with a sensor; card fi label; room stand-in and slab seed present"


def c7_lower_field_page():
    pages = sorted({f.step for f in config_flow._OPTION_FIELDS if f.key == const.CONF_LOWER_FLOOR_TEMP_ENTITY})
    return "thermal_model_zones" in pages, f"lower_floor_temp_entity is on options page(s) {pages}"


# -- valve, comfort band ------------------------------------------------------------
def c7_valve_target():
    h = hass()
    n = setpoint_check.ConfigNotices()
    mixing_valve.audit_target(n, h, NS(mixing_valve_target=24.0, comfort_ceiling=23.0))
    ph = raised(h)["valve_target_above_comfort"]["translation_placeholders"]
    mixing_valve.audit_target(n, h, NS(mixing_valve_target=0.0, comfort_ceiling=23.0))
    ok = ph == {"target": "24", "ceiling": "23"} and not raised(h)
    zero = "comfort_ceiling" in src(thermal_model) and "mixing_valve_target" in src(thermal_model)
    return ok and zero, f"{ph}; 0 clears"


def c7_comfort_band():
    found = comfort_band.violations({}, {const.CONF_TARGET_TEMP: 24, const.CONF_MAX_TEMP: 23})
    ph = comfort_band.numbers(found)
    ok = bool(found) and not comfort_band.violations({}, {}) and "notice" not in ph
    code = src(co.HeatPumpOptimizerCoordinator._audit_comfort_band)
    return ok and "async_update_entry" not in code, f"{found[0].variant} {ph}; audit only reports"


def c7_comfort_page():
    keys = {const.CONF_TARGET_TEMP, const.CONF_MIN_TEMP, const.CONF_MAX_TEMP, const.CONF_HOLIDAY_COMFORT_DAY}
    got = {f.key: f.step for f in config_flow._OPTION_FIELDS if f.key in keys}
    return set(got.values()) == {"comfort"} and len(got) == 4, str(got)


# -- set-points ------------------------------------------------------------------------
def _dhw(pump, maxv, legion=60.0):
    h = hass({"number.s": st(str(pump), {"min": 30, "max": maxv, "step": 1, "unit_of_measurement": "°C"})})
    p = params(dhw_legionella_temp=legion, dhw_setpoint=55.0, dhw_min_temp=45.0)
    setpoint_check._dhw(h, {const.CONF_DHW_SETPOINT_ENTITY: "number.s"}, p)
    return raised(h).get("dhw_setpoint_below_disinfection")


def c7_dhw_below_raised():
    a = _dhw(50, 70)
    ok = a["data"] == {"entity_id": "number.s", "target": 60.0, "value": 60.0} and a["is_fixable"]
    return ok and _dhw(60, 70) is None, str(a["data"])


def c7_dhw_fix_at_least():
    a = _dhw(50, 55)
    d = a["data"]
    return d["value"] >= d["target"], f"entity max 55: notice says at least {d['target']}, Fix writes {d['value']}"


def c7_space_unreadable():
    cfg = {const.CONF_SPACE_SETPOINT_ENTITY: "number.x"}
    h = hass({"number.x": st("unavailable")})
    setpoint_check._space(h, cfg)
    a = raised(h)["space_setpoint_unreadable"]
    h.states["number.x"] = st("22", {"unit_of_measurement": "°C"})
    setpoint_check._space(h, cfg)
    ok = not raised(h) and a["translation_placeholders"] == {"entity": "number.x"} and not a["is_fixable"]
    return ok, f"raised while unavailable ({a['translation_placeholders']}), cleared on 22"


def c7_min_above_start():
    cfg = {"dhw_hysteresis_entity": "sensor.h"}
    h = hass({"sensor.h": st("10", {"unit_of_measurement": "K"})})
    p = params(dhw_setpoint=50.0, dhw_min_temp=45.0, dhw_legionella_enabled=False)
    setpoint_check._dhw_start(h, cfg, p)
    ph = raised(h)["dhw_minimum_above_start"]["translation_placeholders"]
    p.dhw_min_temp = 40.0
    setpoint_check._dhw_start(h, cfg, p)
    ok = ph == {"floor": "45.0", "start": "40.0", "target": "50.0", "hysteresis": "10.0"} and not raised(h)
    return ok, f"{ph}; floor=start clears"


# -- quiet windows -------------------------------------------------------------------
def c7_quiet_enforcement():
    key = const.CONF_QUIET_SILENT_WINDOWS
    ck = const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY
    bad = quiet_windows.silent_unenforceable({key: "22:00-06:00", ck: "binary_sensor.n"}, {}.get)
    good = quiet_windows.silent_unenforceable({key: "22:00-06:00", ck: "switch.n"}, {}.get)
    sel = config_flow._flag_entity().config["filter"][0]["domain"]
    return bad and not good and "switch" in sel, f"binary_sensor unenforceable={bad}, switch={good}, domains={sel}"


def c7_quiet_not_capped():
    args = (datetime(2026, 1, 15, 22, 0, tzinfo=timezone.utc), 8, 0.25, 4.0)
    cfg = {const.CONF_QUIET_SILENT_WINDOWS: "22:00-06:00",
           const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "binary_sensor.n", const.CONF_SILENT_MODE_FRACTION: 0.5}
    r = quiet_windows.compose(None, cfg, {}.get, *args)
    caps = r.caps
    sw = quiet_windows.compose(None, {**cfg, const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.n"}, {}.get, *args)
    swcaps = sw.caps
    return caps is None and swcaps is not None, f"unholdable row caps={caps}; switch caps={swcaps}"


# -- store -----------------------------------------------------------------------------
def c7_store_version():
    h = hass()
    s = store.QuarantiningStore(h, 1, "heatpump_optimizer_x")
    try:
        RUN(s._async_migrate_func(0, 1, {}))
    except NotImplementedError:
        pass
    a = raised(h)["store_version_heatpump_optimizer_x"]
    h2 = hass()
    s2 = store.QuarantiningStore(h2, 1, "heatpump_optimizer_y")
    try:
        RUN(s2._async_migrate_func(2, 1, {}))
    except NotImplementedError:
        pass
    ok = (a["translation_key"] == "store_version"
          and a["translation_placeholders"] == {"store": "heatpump_optimizer_x", "stored": "0", "reads": "1"}
          and "_NEWER_ON_DISK" in src(store.QuarantiningStore.async_save)
          and "heatpump_optimizer_y" in store._NEWER_ON_DISK)
    store._NEWER_ON_DISK.discard("heatpump_optimizer_y")
    ok = ok and '"store_version_newer", "it was saved by a newer release' in src(store.QuarantiningStore.async_load)
    return ok, f"{a['translation_placeholders']}; newer document marked, save refused"


# -- scenario ------------------------------------------------------------------------
def c7_scenario_offer():
    f = scenario_offer.validate_entity_selection
    same = f(hass({"sensor.s": st("1", {"unit_of_measurement": "EUR/kWh"})}), "sensor.s", "external_integration", "SEK", 1.0)
    none = f(hass(), None, "external_integration", "SEK", 1.0)
    code = src(repairs.ScenarioExternalOfferRepairFlow)
    ok = (none == {"scenario_entity": "scenario_entity_required"}
          and "0.001 <= factor <= 1000.0" in code and 'options=["connect", "decline"]' in code
          and "async_mark_declined(self.hass, connect=True)" in code
          and 'offer["connect_declined"]' in src(scenario_offer.async_maybe_offer_external_integration))
    return ok, f"no entity={none}; factor 1.0 EUR->SEK={same}"


def c7_scenario_currency():
    h = hass({"sensor.s": st("1", {"unit_of_measurement": "EUR/kWh", "forecast": []})})
    code = src(scenario_offer.validate_entity_selection)
    ok = "ent_cur != feed_currency and abs(currency_factor - 1.0) < 1e-12" in code
    mul = "raw_p * float(cfg.scenario_currency_factor)" in (ROOT / "scenario_savings.py").read_text()
    return ok and mul, f"mismatch needs factor != 1; scenario_savings multiplies by factor={mul}"


# -- fault hold, supply -----------------------------------------------------------------
def c7_fault_hold():
    cfg = {const.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.f"}
    since = NOW - timedelta(minutes=20)
    h = type("H", (), {})()
    h.__dict__.update(vars(hass({"binary_sensor.f": st("on", changed=since)})))
    entry = type("E", (), {})()
    on = fault_hold.holding(entry, h, cfg, off=False, now=NOW)
    ph = raised(h)["pump_fault_hold"]["translation_placeholders"]
    held = NS(supply_held=False)
    inp = NS(hass=h, config=cfg, mode="auto", entry_released=False)
    off = fault_hold.gate(entry, held, inp, False)
    onw = fault_hold.gate(entry, held, inp, True)
    arb = "_fault_stands(inp.hass, held, faulted)" in src(pump_arbiter._arbitrate)
    h.states["binary_sensor.f"] = st("off")
    fault_hold.holding(entry, h, cfg, off=False, now=NOW)
    ok = on and ph["entity"] == "binary_sensor.f" and ph["since"] == since.isoformat() and off is None \
        and onw is True and arb and not raised(h)
    return ok, f"{ph}; OFF->{off}, arbiter returns while faulted={arb}, cleared on off"


def c7_on_again_within_minute():
    h = hass({"switch.p": st("off", changed=NOW - timedelta(seconds=30))})
    inp = NS(hass=h, config={const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p"}, mode="auto", action={}, plan=None,
             plan_stale=False)
    out = supply_hold.hold_supply(NS(supply_held=False, held_until=None), lambda: inp,
                                  NS(active=lambda *a: False), True, now=NOW)
    return out is True, (f"pump switched off by hand 30 s ago, plan asks on: write={out} "
                         f"(held for MIN_PAUSE={runs.MIN_PAUSE})")


def _sup(cfg_extra, state="Cooling"):
    cfg = {const.CONF_HEAT_PUMP_MODE_ENTITY: "select.m", **cfg_extra}
    h = hass({"select.m": st(state, {"options": ["Cooling", "Heating", "Heating + DHW"]})})
    return h, NS(hass=h, config=cfg, mode="auto", entry_released=False)


def c7_cooling_notice():
    h, inp = _sup({})
    held = pump_arbiter.ArbiterState()
    sig = NS(mode=pump_mode.FULL_CAPABILITY, space_blocked=False, dhw_blocked=False)
    wrote = RUN(supply_hold.supply_write(type("E", (), {})(), held, inp, True, sig))
    wrote_off = RUN(supply_hold.supply_write(type("E", (), {})(), held, inp, False, sig))
    key = raised(h)["pump_mode_cooling"]["translation_key"]
    desired = "return PumpCommand(None, None, None)" in src(pump_arbiter.desired)
    h.states["select.m"] = st("Heating")
    supply_hold.note_cooling(held, inp, sig)
    ok = wrote is None and wrote_off is None and key == "pump_mode_cooling_cool" and desired and not raised(h)
    h2, inp2 = _sup({}, "Cooling and hot water")
    supply_hold.note_cooling(pump_arbiter.ArbiterState(), inp2, sig, True)
    k2 = raised(h2)["pump_mode_cooling"]["translation_key"]
    return ok and k2 == "pump_mode_cooling_cooldhw", f"{key},{k2}; on/off writes {wrote}/{wrote_off}; cleared on Heating"


def c7_cooling_return_notice():
    out = {}
    for mode in ("Cooling", "Cooling and hot water"):
        h, inp = _sup({const.CONF_NO_COOLING_CIRCUIT: True}, mode)
        held = pump_arbiter.ArbiterState()
        held.cooling_returned = NOW - timedelta(minutes=1)
        orig = pump_mode.write_mode

        async def w(*a):
            return True

        pump_mode.write_mode = w
        try:
            RUN(supply_hold.return_heating(type("E", (), {})(), held, inp, NOW))
        finally:
            pump_mode.write_mode = orig
        out[mode] = raised(h)["pump_mode_cooling_kept"]["translation_key"]
    ok = list(out.values()) == ["pump_mode_cooling_kept_cool", "pump_mode_cooling_kept_cooldhw"]
    return ok, str(out)


def c7_cooling_return_every_5_min():
    code = src(supply_hold)
    calls = [n for n in ("cycle_pass", "supply_write") if f"await return_heating(entry, held, inp)" in src(getattr(supply_hold, n))]
    tick = src(pump_arbiter.supply_tick)
    gated_by_switch = "if EntryConfig.from_mapping(wiring.inputs().config).heat_pump_switch_entity:" in tick
    arb = "return_heating" in src(pump_arbiter)
    iv = const.DEFAULT_OPTIMIZATION_INTERVAL
    return (not gated_by_switch or arb) and iv <= 5, (
        f"return_heating called only from {calls}; the 1-min arbiter never calls it ({arb}); step tick needs a "
        f"power switch ({gated_by_switch}); cycle every {iv} min (RETRY_MINUTES={pump_arbiter.RETRY_MINUTES} is a floor)")


def c7_write_ignored():
    code = src(pump_arbiter.hold)
    nh = src(pump_arbiter._not_held)
    ok = (pump_arbiter.RETRY_MINUTES == 5.0 and "held.misses[slot] > 1" in code
          and "issues.clear_issue(coord.hass, ISSUE_IGNORED)" in code and "RETRY_MINUTES" in nh
          and "translation_placeholders=seen" in nh
          and not pump_arbiter._controls(NS(mode=const.MODE_OFF, config={})))
    return ok, "second miss raises; retry 5 min; clears when held; mode Off => no control"


# -- entities ---------------------------------------------------------------------------
def _entity_keys():
    keys = set()
    for name in ("sensor.py", "climate.py"):
        tree = ast.parse((ROOT / name).read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name) and t.id == "_attr_translation_key":
                        keys.add(ast.literal_eval(node.value))
                    if isinstance(t, ast.Tuple) and isinstance(node.value, ast.Tuple):
                        for tt, v in zip(t.elts, node.value.elts):
                            if getattr(tt, "id", "") == "_attr_translation_key" and isinstance(v, ast.Constant):
                                keys.add(v.value)
            if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "__init__":
                if len(node.args) >= 4 and isinstance(node.args[3], ast.Constant):
                    keys.add(node.args[3].value)
    return keys


def c7_entity_names():
    want = set(json.loads((ROOT / "translations/fi.json").read_text())["entity"]["sensor"])
    want.add("heat_pump_optimizer")
    missing = want - _entity_keys()
    return not missing, f"{len(want)} translation keys; missing={sorted(missing)}"


def c7_next_24h():
    from custom_components.heatpump_optimizer import optimizer
    h = optimizer.OptimizationConfig().horizon_hours
    return h == 24.0, f"horizon_hours={h}"


def c7_states():
    from custom_components.heatpump_optimizer import climate
    want = json.loads((ROOT / "translations/fi.json").read_text())["entity"]["sensor"]
    have = {
        "duty_step": duty_ledger.VERDICTS, "heat_pump_action": const.HEAT_PUMP_ACTION_STATES,
        "optimization_mode": const.OPTIMIZATION_MODE_STATES, "plan_narrative": narrative.TEMPLATES["en"],
        "learning_model_status": sensor.MODEL_STATUS_STATES, "hybrid_source": hybrid_source.STATES,
    }
    bad = {k: sorted(set(want[k]["state"]) - set(v)) for k, v in have.items() if set(want[k]["state"]) - set(v)}
    return not bad, f"states not produced: {bad}"


def c7_refusals():
    got = sorted([*hybrid_source._LAYOUT_REFUSALS.values(), hybrid_source.REFUSED_WITH_WOOD])
    want = sorted(json.loads((ROOT / "translations/fi.json").read_text())["entity"]["sensor"]["hybrid_source"]
                  ["state_attributes"]["refusal"]["state"])
    return got == want, str(got)


def _band(max_learned=None, samples_min=None, echo=False, floor=None, low=None, applies=False):
    draw = NS(config=(1.0, 4.0), floor_kw=floor, ceiling=[0] * 99, ceiling_since=lambda: 0.0,
              learned_max_kw=lambda now: max_learned)
    o1, o2 = draw_range.floor_evidence, draw_range.solve_approach
    draw_range.floor_evidence = lambda d: (low, 3)
    draw_range.solve_approach = lambda *a: None
    try:
        return draw_range.solve_band(draw, NS(min_electrical_power=1.0, max_electrical_power=4.0),
                                     NS(plan_writes_power=lambda: echo), 0.0, applies_floor=applies)
    finally:
        draw_range.floor_evidence, draw_range.solve_approach = o1, o2


def c7_power_reasons():
    got = [_band(echo=True).reason, _band().reason, _band(max_learned=3.95).reason, _band(max_learned=2.0).reason,
           _band().min_reason, _band(low=1.1).min_reason, _band(floor=2.0, applies=True).min_reason,
           _band(floor=2.0).min_reason]
    want = ["plan_writes_power", "lapsed", "not_below_configured", "measured_below_configured",
            "awaiting", "unexceeded", "measured", "cycled"]
    short = draw_range.CEILING_MIN_SAMPLES
    fi = json.loads((ROOT / "translations/fi.json").read_text())["entity"]["sensor"]["learning_model_status"]["state_attributes"]
    keys = set(fi["pump_max_power_reason"]["state"]) | set(fi["pump_min_power_reason"]["state"])
    ok = got == want and keys <= set(want) | {"awaiting_probe"} and "awaiting_probe" in src(draw_range.solve_band)
    ok = ok and set(fi["pump_max_power_source"]["state"]) == {"configured", "ceiling_probe"} \
        and set(fi["pump_min_power_source"]["state"]) == {"configured", "metered"}
    return ok, str(got)


def c7_max_agrees():
    r = _band(max_learned=6.0)
    return r.reason != "not_below_configured", f"learned 6 kW vs configured 4 kW -> {r.reason}"


def c7_switch_write_failed_raised():
    h = hass()
    g = guard(h)
    sw, _ = _switch("off", effect=False)
    g.disinfect = sw

    async def save():
        return None

    sw.persist = g.async_save = save
    RUN(g._drive_switch(True))
    ph = raised(h)["dhw_disinfection_write_failed"]["translation_placeholders"]
    return ph == {"entity_id": "switch.d"}, str(ph)


def c7_disinfection_page():
    got = {f.step for f in config_flow._OPTION_FIELDS if f.key == const.CONF_DHW_DISINFECTION_SWITCH_ENTITY}
    return got == {"hot_water_tank"}, str(got)


def c7_grid_fee_page():
    out = {}
    for lang in ("en", "fi"):
        d = json.loads((ROOT / f"translations/{lang}.json").read_text())["options"]["step"]
        out[lang] = d["grid_fees"]["title"]
    fields = {f.step for f in config_flow._OPTION_FIELDS if f.key in ("grid_fee_entity", const.CONF_GRID_FEE_FIXED)}
    return out == {"en": "Transfer fees and contract", "fi": "Siirtomaksut ja sopimus"} and fields == {"grid_fees"}, str(out)


def c7_valve_room_temp():
    flow = mixing_valve.flow_setpoint(target_temp=22.0, outdoor_temp=0.0, heat_loss_coefficient=0.2, emitter_ua=1.0)
    return abs(flow - 26.4) < 1e-9, f"target 22 (room) -> flow {flow}: the target is the indoor temperature held"


def c7_external_offer():
    made = []

    async def run(installed):
        h = hass()
        h.config_entries = NS(async_entries=lambda d: [NS(data={}, options={}, entry_id="e")])

        async def inst(_):
            return installed

        async def load(_):
            return {"install_declined": False, "connect_declined": False, "connect_offered": False}

        o1, o2 = scenario_offer._external_installed, scenario_offer.load_offer_state
        scenario_offer._external_installed, scenario_offer.load_offer_state = inst, load
        try:
            await scenario_offer.async_maybe_offer_external_integration(h)
        finally:
            scenario_offer._external_installed, scenario_offer.load_offer_state = o1, o2
        return raised(h)

    a, b = RUN(run(True)), RUN(run(False))
    ok = "scenario_external_offer" in a and a["scenario_external_offer"]["is_fixable"] and not b
    return ok, f"installed -> {sorted(a)}; absent -> {sorted(b)}"


def c7_scenario_selector():
    cfg = scenario_offer.entity_selector(hass(), {const.CONF_SCENARIO_SOURCE: "external_integration"}).config
    return cfg["filter"][0]["integration"] == "nuclear_whatif", str(cfg["filter"])


def c7_climate_presets():
    from custom_components.heatpump_optimizer import climate
    want = set(json.loads((ROOT / "translations/fi.json").read_text())["entity"]["climate"]["heat_pump_optimizer"]
               ["state_attributes"]["preset_mode"]["state"])
    text = (ROOT / "climate.py").read_text()
    modes = climate.HeatPumpOptimizerClimate._attr_preset_modes
    return want <= set(modes), f"preset_modes={modes}"


PROBES = {n: f for n, f in list(globals().items()) if n.startswith("c7_") and callable(f)}

if __name__ == "__main__":
    for n, f in PROBES.items():
        try:
            print(n, *f())
        except Exception as e:  # noqa: BLE001
            print(n, "ERR", repr(e))
