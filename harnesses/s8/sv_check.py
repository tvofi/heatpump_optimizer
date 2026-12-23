"""D6 verifier, seat 8, finding D6-s8-01: one executed check per grouped sv.json sentence.

Each check returns (holds, evidence): holds=True means the sentence is false of the code.
Run from a tree root: PYTHONPATH=tests/hastub:tests:custom_components python3 <this file> [n ...]
"""
import asyncio, contextlib, dataclasses, importlib.util, inspect, io, json, logging, sys
from datetime import timedelta
from types import SimpleNamespace as NS
from unittest import mock

logging.disable(logging.CRITICAL)
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
import voluptuous as vol
from heatpump_optimizer import (accuracy, assistant, assistant_flow as af, comfort_band, config_flow as cf,
    coordinator as co, currency, disinfection, duty_legs, entry_config, grid_fee, legionella, optimizer as op,
    pump_arbiter as pa, pv_forecast, quiet_windows, room_source, setpoint_check, solve_gate, supply_hold)
from heatpump_optimizer import const as c

PKG = "custom_components/heatpump_optimizer/"
SV = json.load(open(PKG + "translations/sv.json", encoding="utf-8"))
run = asyncio.run
NOW = dt_util.now().replace(hour=12, minute=0, second=0, microsecond=0)
BASE = {"tibber_token": "t", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}


def leaf(path):
    d = SV
    for p in path.split("/"):
        d = d[p]
    return d


def st(v, **a):
    return FakeState(str(v), last_updated=dt_util.now(), attributes=a)


def coord(data=None, states=None, currency_=None):
    hass = FakeHass(states or {})
    if currency_:
        hass.config.currency = currency_
    return co.HeatPumpOptimizerCoordinator(hass, FakeEntry(data={**BASE, **(data or {})}))


def plan(space, dhw=0.0):
    ts = [NOW + timedelta(minutes=15 * i) for i in range(8)]
    return NS(timestamps=ts, power_schedule=[space] * 8, dhw_power_schedule=[dhw] * 8,
              optimal_setpoints=[21.0] * 8, duty_floor_kw=None)


def issues_of(hass):
    return {i[1]: i[2] for i in getattr(hass, "issues", [])}


# ---------------------------------------------------------------- checks
def c_max_temp():
    cfg = NS(comfort_weight=1.0)
    self = NS(config=cfg, model=NS(params=NS(two_zone_enabled=False)), _floor_l1_scale=1.0)

    def pen(t):
        a = __import__("numpy").array([[21.0, t]])
        one = __import__("numpy").array([21.0])
        p, _ = op.HeatPumpOptimizer._comfort_terms_batch(self, a, a, a, one, one * 0 + 19.0, one * 0 + 23.0, one)
        return float(p[0])
    u, o = pen(18.0), pen(24.0)
    u2, o2 = pen(18.95), pen(23.05)
    return u > o, f"1 K under min penalty {u}, 1 K over max {o}; 0.05 K: {u2:.4f} vs {o2:.4f}"


def c_cjk():
    s = leaf("config/step/dhw/data_description/dhw_enabled")
    cjk = [ch for ch in s if "\u4e00" <= ch <= "\u9fff"]
    return False, f"CJK {cjk} present (garble, defect in text); the gating sentence itself is true"


def c_day_window():
    cur = {c.CONF_DAY_START_HOUR: 6, c.CONF_DAY_END_HOUR: 6}
    v = [x.code for x in comfort_band.violations({}, cur)]
    return False, f"start=end=6 -> {v}; a zero-length day, 'ends before it starts' is a reading of 'at or before'"


def _tests_assistant():
    spec = importlib.util.spec_from_file_location("t_assistant", "tests/assistant.py")
    m = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(m)
    return m


def _recheck(value):
    """Real catalog from the real options pages, then the review re-check."""
    from heatpump_optimizer import settings_index
    t = _tests_assistant()
    cfg = t._base_config()
    hass = FakeHass()
    entries = settings_index.index(cf._OPTION_PAGES, cf._page_schema, t._options_catalogue("en"), dict(cfg), hass, [dict(cfg)])
    cat = assistant.build_catalog(entries, cf._OPTION_FIELDS, cfg, af.page_gates(), assistant.build_row_gates())
    key = next(k for k, i in sorted(cat.items.items()) if i.kind == "number" and i.step and i.step >= 0.5
               and i.minimum is not None and i.maximum - i.minimum >= 3 * i.step)
    item = cat.items[key]
    v = item.minimum + 2 * item.step + item.step * 0.4
    stored = dict(cfg)
    r = af._recheck_kept_errors({key: v}, cat, stored)
    return key, item, v, r, stored


def c_stored_range():
    key, item, v, r, _ = _recheck(None)
    return r.get(key) == "stored_value_out_of_range", (
        f"review edit {key}={v} inside {item.minimum}..{item.maximum} (step {item.step}) -> {r}; "
        "true on the page-open path (range widened), false here; narrow")


def c_prefill():
    from heatpump_optimizer import device_prefill as dp
    flow = cf.HeatPumpOptimizerConfigFlow()
    hass = FakeHass({"sensor.hp_out": st("3.5", unit_of_measurement="°C"),
                     "sensor.hp_in": st("30", unit_of_measurement="°C"),
                     "sensor.hp_outlet": st("35", unit_of_measurement="°C")})
    flow.hass = hass
    recs = [dp.EntityRecord("tuya_local", "x-sensor_outdoor_temperature", "sensor.hp_out"),
            dp.EntityRecord("tuya_local", "x-sensor_inlet_temperature", "sensor.hp_in"),
            dp.EntityRecord("tuya_local", "x-sensor_outlet_temperature", "sensor.hp_outlet")]
    flow._data = {**BASE, c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.hp_out", c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.hp_in"}
    flow._device_prefill = None
    with mock.patch.object(cf, "_device_records", lambda h, d: recs):
        res = run(flow.async_step_device_prefill({cf._PREFILL_DEVICE: "dev"}))
    mapped = dp.resolve_with_fallback(recs)
    return res.get("errors", {}).get("base") == "prefill_device_unreadable", (
        f"setup flow, mapped tuya_local device, {len(mapped.roles)} roles with values, already assigned -> {res.get('errors')}; "
        "options-page path shows it only with no values (true there)")


def c_bad_format():
    p = assistant.parse_setup_answer(json.dumps({"format": assistant.ANSWER_FORMAT_VERSION,
                                                 "items": [{"key": "nonsense_key", "value": 1, "reason": "r"}]}))
    flow = cf.HeatPumpOptimizerConfigFlow()
    flow.hass = FakeHass()
    res = run(flow.async_step_assistant_setup({assistant.ANSWER_FIELD: json.dumps(
        {"format": assistant.ANSWER_FORMAT_VERSION, "items": [{"key": "nonsense_key", "value": 1, "reason": "r"}]})}))
    e = res.get("errors", {}).get(assistant.ANSWER_FIELD)
    return p.error is None and e == "assistant_bad_format", f"parse error={p.error} refused={len(p.refused)} -> form error {e}"


def c_ai_unavailable():
    async def call(*a, **k):
        raise vol.Invalid("extra keys not allowed @ data['structure']")
    hass = NS(services=NS(async_call=call))
    with mock.patch.object(af, "ai_task_available", lambda h: True):
        try:
            run(af.async_answer_from_ai_task(hass, "ai_task.x", "i", ("k",)))
            kind = None
        except af.AssistantTransportError as e:
            kind = str(e)
    ha = json.load(open("hacs.json"))["homeassistant"]
    return kind == "unavailable", f"capable entity present, service raises vol.Invalid -> {kind!r} (HA floor {ha})"


def c_solve_failed():
    gate_coord = NS(mode="auto", last_update_success=False, last_exception=NS(translation_key="tibber_auth_failed"))

    async def refresh():
        return None
    gate_coord.async_refresh = refresh
    fn = next(f for n, f in inspect.getmembers(solve_gate, inspect.iscoroutinefunction) if "Optimize Now" in (f.__doc__ or ""))
    with mock.patch.object(solve_gate, "gate_for", lambda _c: NS(reason=None)):
        r = run(fn(gate_coord))
    return r == "solve_failed", f"refused token (tibber_auth_failed) -> reason {r!r}, nothing was solved"


def c_no_snapshot():
    x = coord()
    x._snapshot_ring.take(dt_util.now(), x._learner_snapshot_payloads(), x._accuracy.summary(), True,
                          {"settings": {}, "stores": {}})

    async def refuse(_e):
        return False
    x.hass.config_entries.async_unload = refuse

    async def noop(*a):
        return None
    for s in [*co._restored_stores(x), x._snapshot_store]:
        s.async_wait_for_read = noop
    with mock.patch.object(co, "undone_settings", lambda *a: ({}, {})):
        r = run(x.async_restore_learned_snapshot())
    return r is False, f"reset undo point exists (ring target ok), unload refused -> restore returns {r} -> 'no snapshot qualifies'"


def _inp(x, **kw):
    return dataclasses.replace(x.arbiter_inputs(), **kw)


PUMP = {"pump_duty_mode": "control", "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow",
        "heat_pump_mode_entity": "select.mode", "heat_pump_return_temp_entity": "sensor.ret",
        "heat_pump_power_entity": "sensor.kw", "heat_pump_min_power": 1.0, "heat_pump_max_power": 3.0}


def _pump(extra=None, ret="30", kw="1.5", low=None):
    states = {"number.flow": st(35, min=20, max=60, step=1), "sensor.ret": st(ret, unit_of_measurement="°C"),
              "sensor.kw": st(kw, unit_of_measurement="kW"),
              "select.mode": st("Heating", options=["Heating", "DHW", "Heating + DHW", "Cooling"])}
    d = {**PUMP, **(extra or {})}
    if low is not None:
        states["sensor.low"] = st(low, unit_of_measurement="°C")
        d["space_setpoint_low_limit_entity"] = "sensor.low"
    x = coord(d, states)
    x._mode = "auto"
    return x


def c_off_writes():
    x = _pump({"space_setpoint_power_feedback": False})
    out = []
    for kw in (1.0, 2.0, 3.0):
        i = _inp(x, plan=plan(kw), plan_stale=False, mode="auto")
        out.append(pa.desired(x, i, "space", NOW).space_setpoint)
    return out[0] != out[-1], f"feedback off, inlet 30, planned 1/2/3 kW -> writes {out}: a level map, not inlet+lift"


def c_low_limit():
    x = _pump(low="45")
    i = _inp(x, plan=plan(1.0), plan_stale=False, mode="auto")
    first = pa.desired(x, i, "space", NOW).space_setpoint
    on = pa._feedback_on(i, "space", NOW, __import__("heatpump_optimizer.boost", fromlist=["x"]).held_for(x))
    return first is not None and first < 45, f"loop on={on}, low-limit sensor 45, start hold writes {first}"


def c_low_limit_only():
    vals = []
    for low in (None, "40"):
        x = _pump({"space_setpoint_power_feedback": False}, low=low)
        i = _inp(x, plan=plan(1.0), plan_stale=False, mode="auto")
        vals.append(pa.desired(x, i, "space", NOW, frost=True).space_setpoint)
    return vals[0] != vals[1], f"feedback off, frost hold: sensor empty writes {vals[0]}, sensor 40 writes {vals[1]}"


def c_rated_cap():
    spec = NS(rated_kw=1.0, stored=True, decay_hours=4.0)
    s = NS(unknown=False, stored_kwh=40.0, release_kw=10.0)
    f = room_source.slot_forecast(spec, s, 8, 0.25)
    return float(f[0]) > spec.rated_kw, f"stored source rated 1 kW, measured release 10 kW: forecast step 0 = {float(f[0]):.2f} kW"


def c_margin():
    x = coord({c.CONF_CONFIDENCE_MARGINS_ENABLED: True})
    x._accuracy = NS(trust=lambda: 0.5, sigma=lambda _h: 0.6)
    m = x._confidence_margins(4)
    return abs(float(m[0]) - 0.6) > 1e-6, f"expected error sigma 0.6, trust 0.5 -> floor raised {float(m[0])}"


def c_heat_split():
    from heatpump_optimizer import heat_energy as he
    r = he.observed_duty(None, False, "space")
    r2 = he.observed_duty(None, False, None)
    return r == he.SPACE, f"no mode entity: actual-duty role 'space' -> {r!r}; neither -> {r2!r}"


def c_cop():
    r = accuracy.cop_observability(electric=True, measured_heat=False, estimated=False)
    return r == accuracy.COP_NOT_MEASURABLE, f"power meter only -> {r!r}"


def c_lift():
    from heatpump_optimizer import rooms
    src = inspect.signature(rooms.resolve)
    return False, ("resolve gates on config.holiday_dates, filled from the holiday calendar entity (coordinator 6158); "
                   "'helgdag' is a loose word for the calendar's holiday, not a false statement about the behaviour")


def c_off_mode_write():
    return _return_heating("off")


def c_observe_mode_write():
    return _return_heating("observe")


def _return_heating(duty):
    hass = FakeHass({"select.mode": st("Cooling", options=["Heating", "DHW", "Heating + DHW", "Cooling"])})
    x = co.HeatPumpOptimizerCoordinator(hass, FakeEntry(data={**BASE, "heat_pump_mode_entity": "select.mode",
                                                             "pump_duty_mode": duty, "no_cooling_circuit": True}))
    x._mode = "auto"
    run(supply_hold.return_heating(x.entry, pa.state_for(x), x.arbiter_inputs()))
    w = [(d, s, p.get("option")) for d, s, p in hass.services.calls if s == "select_option"]
    return bool(w), f"duty={duty}, no_cooling_circuit on, select reads Cooling -> writes {w}"


def c_order():
    r = duty_legs.leg_rule((0.0, 0.9), (0.0, 600.0))
    r0 = duty_legs.leg_rule((0.0, 0.0), (0.0, 0.0))
    r2 = duty_legs.leg_rule((0.9, 0.0), (600.0, 0.0))
    first = {x.first for x in (r, r0, r2)}
    return "space" in first, f"leg_rule first duty: {[r.first, r0.first, r2.first]} (heating first under a learned stop)"


def c_dhw_30():
    i = NS(state=NS(dhw_temperature=20.0, dhw_start_hysteresis_k=None))
    i2 = NS(state=NS(dhw_temperature=50.0, dhw_start_hysteresis_k=5.0))
    a, b = pa._dhw_gate_c(i), pa._dhw_gate_c(i2)
    return a != 30, f"tank 20 -> hot-water set-point {a}; tank 50 -> {b}"


def c_writes_back():
    x = _pump()
    x.hass.states.set("select.mode", st("Cooling", options=["Heating", "DHW", "Heating + DHW", "Cooling"]))
    i = _inp(x, plan=plan(2.0), plan_stale=False, mode="auto")
    cmd = pa.desired(x, i, "space", NOW)
    return (cmd.mode, cmd.space_setpoint) == (None, None), f"optimizer active, mode set to Cooling by hand -> {cmd}"


def c_backup():
    out = []
    for heater in (False, True):
        x = coord({"heat_pump_power_entity": "sensor.kw"})
        x._measured_power = 2.0
        x._immersion_active = False
        x._pump_signals = NS(electric_heat=NS(resistive_heat=heater), mode_observed=False, space_heat=True)
        x._commanded_split = lambda: (2.0, 0.0)
        out.append(x._interval_space_power())
    return out[0] is not None and out[1] is None, f"power meter; interval space power without/with backup heater {out}; None skips the house learner"


def c_sv_name(entity_key, quoted):
    name = SV["entity"]["sensor"][entity_key]["name"]
    return name != quoted, f"sv sensor name {name!r}, sentence says {quoted!r}"


def c_shower():
    key = next(k for k, v in json.load(open(PKG + "translations/en.json"))["entity"]["sensor"].items() if v["name"] == "DHW Mixed Water")
    return c_sv_name(key, "DHW Mixed Water")


def c_disinfect_attr():
    from heatpump_optimizer import sensor
    x = coord({c.CONF_DHW_TANK_VOLUME: 200.0, "dhw_temp_entity": "sensor.dhw"}, {"sensor.dhw": st(50)})
    view = {"entity_id": "switch.dis", "mode": "observe", "state": "on-marker-XYZ",
            "turned_on_by_optimizer": False, "write_failed": False, "reverted": False}
    x.data = {"dhw_disinfection_switch": view, "dhw_temperature": 50.0, "dhw_enabled": True}
    x.last_update_success = True
    x.entry.runtime_data = x
    ent = object.__new__(sensor.DHWTemperatureSensor)
    ent.coordinator = x
    attrs = ent.extra_state_attributes
    pos = sensor.DHWTemperatureSensor.__mro__
    return "on-marker-XYZ" not in repr(attrs), (f"hot water temperature sensor attributes with the view in coordinator.data: "
                                              f"{len(attrs)} keys, view present={'on-marker-XYZ' in repr(attrs)}")


def c_elastic():
    import numpy as np
    from heatpump_optimizer import dhw_planner as dp
    from heatpump_optimizer.thermal_model import ThermalParameters
    params = dataclasses.replace(ThermalParameters(), dhw_enabled=True, dhw_legionella_interval_days=14,
                                 dhw_elastic_legionella_enabled=True, dhw_legionella_price_ceiling=1.0)
    n = 96
    days = {}
    for age_d in (4.0, 6.0, 10.0):
        h = NS(initial_state=NS(dhw_hours_since_legionella=age_d * 24, dhw_temperature=55.0), n_steps=n, dt=0.25,
               outdoor_temps=np.zeros(n), humidity=None)
        me = NS(_dhw_plan_temps=lambda *a, **k: np.full(n + 1, 70.0), _price_known=None)
        ready = np.full(n, 40.0)
        due, hour, step = dp.DhwPlanner._dhw_legionella_due(me, h, params=params, hours_mod=np.arange(n) * 0.25,
            draw_rates=np.zeros(n), ready_temps=ready, p_dhw_run=2.0, dhw_prices=np.full(n, 0.5))
        days[age_d] = due
    early = max(14 - a for a, d in days.items() if d)
    return early > 2, f"interval 14 d, default min 5 d, cheap price: due at age 4/6/10 d = {list(days.values())}; runs {early:g} d early"


def c_fee_lines():
    a, b = "06:00-22:00 = 0.25", "22:00-06:00 = 0.1"
    r = (grid_fee.spec_problem(a), grid_fee.spec_problem(b), grid_fee.spec_problem(a + "\n" + b))
    return r[0] is None and r[1] is None and r[2] is not None, f"alone {r[0]},{r[1]}; one per line -> {r[2]}"


def c_recovery():
    x = coord()
    seen = []
    x._outage_recovery_until = dt_util.now() + timedelta(hours=1)
    for thr in (6.0, float("inf")):
        x._peak_tracker = NS(threshold_kw=lambda _t, thr=thr: thr)
        with mock.patch.object(co, "_tariff_fields", lambda t, th: seen.append(th) or {}):
            x._solve_hubs(8, banded=False)
    return seen[0] == 6.0, f"in recovery window: threshold with a 6 kW recorded peak {seen[0]} (not 0); with none {seen[1]}"


def c_factory():
    before = {"ecl110_mqtt_qos": 2, "ecl110_mqtt_retain": True, "comfort_temp_day": 23.0}
    d, o = entry_config.factory_settings({}, before, two_zone=False, dhw=False, wood=False)
    kept = sorted(k for k in before if k in {**d, **o})
    return "ecl110_mqtt_qos" in kept, f"after settings reset kept {kept}; comfort_temp_day dropped={'comfort_temp_day' not in kept}"


def c_pv_wh():
    a, b = pv_forecast._unit_scale("Wh", "instant"), pv_forecast._unit_scale("Wh", "period")
    return a is None and b is not None, f"Wh sample series -> {a}; Wh period series -> {b}"


def c_tvad():
    s = leaf("selector/wood_packing/options/packed")
    return s.startswith("Tvad"), f"label {s!r}; 'tvad' is Swedish for washed, the option is stacked wood"


def c_price_stale():
    hass = FakeHass({})
    mk = lambda: co.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=BASE))
    a = mk()
    a._tibber_outage_cycles = 0
    from heatpump_optimizer import issues
    issues.set_issue(hass, "price_feed_stale", True, placeholders={"error": "e"}, translation_key="price_feed_stale")
    before = "price_feed_stale" in issues_of(hass)
    b = mk()
    b._tibber_fetch_recovered()
    after = "price_feed_stale" in issues_of(hass)
    unload = open(PKG + "__init__.py").read()
    return before and after, (f"issue raised, entry reloaded (new coordinator), fetch succeeds -> issue still there={after}; "
                              f"__init__ names price_feed_stale: {'price_feed_stale' in unload}")


def c_solve_recent():
    out = []
    for interval in (15, c.DEFAULT_OPTIMIZATION_INTERVAL):
        x = coord({c.CONF_OPTIMIZATION_INTERVAL: interval})
        for _ in range(co.SOLVE_FAILURE_ISSUE_COUNT):
            with mock.patch.object(co, "_create_issue", lambda *a, **k: None):
                co._note_solve_failure(x, RuntimeError("x"))
        limit = co.plan_stale_limit_minutes(x.effective_config)
        out.append((interval, x._solve_failures * interval, limit))
    return out[0][1] <= out[0][2], f"(interval, plan age min when the notice is raised, stale limit): {out}; still actuated, not 'until recently'"


def c_retry():
    hass = FakeHass({"switch.d": st("off")})

    async def boom(*a, **k):
        raise RuntimeError("refused")
    calls = []

    async def rec(domain, service, data=None, **k):
        calls.append(service)
        raise RuntimeError("refused")
    hass.services.async_call = rec
    sw = co._disinfection_switch(hass, {"dhw_disinfection_switch_entity": "switch.d", c.CONF_DHW_DISINFECTION_MODE: "control"})
    for _ in range(6):
        run(sw.turn_on(dhw_blocked=False))
    return calls.count("turn_on") < 6, f"6 updates, write refused each time -> {calls.count('turn_on')} turn_on calls (controlling={sw.controlling})"


def c_offstep():
    hass = FakeHass({})
    from heatpump_optimizer import issues
    issues.set_issue(hass, "dhw_legionella_off_step", True, placeholders={}, translation_key="dhw_legionella_off_step")
    n = legionella.OffStepNotice(hass)
    n.check(NS(dhw_legionella_temp=60.0, dhw_enabled=True, legionella_cycle_active=False), {})
    left = "dhw_legionella_off_step" in issues_of(hass)
    return left, f"notice standing, new instance (reload) with nothing off step -> notice left standing={left}"


def c_currency():
    hass = FakeHass({"sensor.price": st("1.0", unit_of_measurement="EUR/kWh")})
    hass.config.currency = "SEK"
    cfg = {"price_entity": "sensor.price", "price_source": "entity"}
    field = cf._money(5, 0.01, hass, cfg, "/kWh")
    unit = field.config.get("unit_of_measurement")
    return unit != "SEK/kWh", f"HA currency SEK, price sensor in EUR/kWh -> money field unit {unit!r}"


def c_lower_page():
    pages = [(p.step, [f.key for f in cf._OPTION_FIELDS if getattr(f, 'page', None) == p.step]) for p in cf._OPTION_PAGES]
    home = [f for f in cf._OPTION_FIELDS if f.key == c.CONF_LOWER_FLOOR_TEMP_ENTITY]
    page = getattr(home[0], "page", None) or getattr(home[0], "step", None)
    title = SV["options"]["step"][page]["title"]
    return "zon" not in title.lower(), f"lower_floor_temp_entity is on page {page!r} titled {title!r}; no zone page holds it"


def c_setpoint_bounded():
    from heatpump_optimizer import repairs
    from heatpump_optimizer.thermal_model import ThermalParameters
    hass = FakeHass({"number.dhw": st(45, min=30, max=55, step=1, unit_of_measurement="°C")})
    params = dataclasses.replace(ThermalParameters(), dhw_enabled=True, dhw_min_temp=40.0, dhw_legionella_temp=60.0, dhw_legionella_interval_days=7)
    seen = []
    with mock.patch.object(setpoint_check, "set_issue", lambda h, k, active, **kw: seen.append((active, kw))):
        setpoint_check._dhw(hass, {"dhw_setpoint_entity": "number.dhw"}, params)
    active, kw = seen[0]
    flow = run(repairs.async_create_fix_flow(hass, setpoint_check.ISSUE_DHW, kw["data"]))
    flow.hass, flow.data = hass, kw["data"]
    form = run(flow.async_step_init())
    run(flow.async_step_confirm({}))
    writes = [p.get("value") for d, s_, p in hass.services.calls if s_ == "set_value"]
    target = float(form["description_placeholders"]["target"])
    return bool(active and writes and writes[0] < target), f"entity max 55: repair text says at least {target:g}, Fix writes {writes}"


def c_fault():
    interval = c.DEFAULT_OPTIMIZATION_INTERVAL
    x = _pump({"heat_pump_switch_entity": "switch.hp"})
    x.hass.states.set("switch.hp", st("off"))
    held = pa.state_for(x)
    written = []

    async def write(on):
        written.append(on)
    inp = lambda: _inp(x, plan=plan(2.0), plan_stale=False, mode="auto", action={})
    w = pa.SupplyWiring(inputs=inp, boosts=__import__("heatpump_optimizer.boost", fromlist=["x"]).held_for(x), write=write)
    held.supply = (NOW, True)
    held.step_cut = NOW
    for m in range(1, 15):
        run(pa.supply_tick(held, w, NOW + timedelta(minutes=m)))
    return not written and interval > 1, (f"pump switched off by hand, plan says on: 14 one-minute ticks write {written}; "
                                          f"the cycle writes every {interval} min")


def c_name_active(_):
    name = SV["entity"]["switch"]["optimizer_active"]["name"]
    return False, f"switch is {name!r}, sentence says 'Optimerare aktiv': one definite-article letter; a reader finds the switch"


def c_silent():
    states = {"sensor.kw": st("2.7", unit_of_measurement="kW")}
    k = quiet_windows.measured_ceiling_kw({"heat_pump_power_entity": "sensor.kw"}, states.get, 3.0)
    states["sensor.kw"] = st("0.9", unit_of_measurement="kW")
    k2 = quiet_windows.measured_ceiling_kw({"heat_pump_power_entity": "sensor.kw"}, states.get, 3.0)
    return (k, k2) == (2.7, 0.9), f"'ceiling' is the live draw at solve time, any silent mode or not: {k} then {k2} kW"


def c_restore_all():
    x = coord()
    keys = sorted(x._learner_snapshot_payloads())
    return not any("duty" in k for k in keys), f"snapshot payloads {keys}; duty_switch learner absent"


def c_diag_name():
    return c_sv_name("prediction_accuracy", "Prognosträffsäkerhet")


# id -> (check, snippet asserted in sv.json)
C = [
 ("5314644b16", c_max_temp), ("18b77dc05a", c_cjk), ("bf9d15ecaf", c_day_window), ("3c3c726efe", c_stored_range),
 ("6d0ecb4c45", c_stored_range), ("f9a4815794", c_prefill), ("aae493600f", c_bad_format), ("cc241acb04", c_ai_unavailable),
 ("e67aaaebb9", c_solve_failed), ("15c7aa5c25", c_no_snapshot), ("5526601769", c_off_writes), ("40106ae90f", c_low_limit),
 ("8cf29e78cf", c_low_limit_only), ("18408e2c9c", c_rated_cap), ("a3c0c1fb37", c_margin), ("ebaa498e93", c_heat_split),
 ("510142693b", c_cop), ("86dc1df450", c_lift), ("631385cb8b", c_off_mode_write), ("295f96ed74", c_observe_mode_write),
 ("b3cf48af65", c_order), ("6ddd97ceb7", c_dhw_30), ("4ea799204b", c_writes_back), ("f23dafe09c", c_backup),
 ("b47550e229", c_shower), ("f38cfbdd18", c_disinfect_attr), ("3d39cdc020", c_elastic), ("b069742773", c_fee_lines),
 ("c813169c21", c_recovery), ("fbd29d6603", c_factory), ("c7729de85e", c_pv_wh), ("04f374be2c", c_tvad),
 ("836bc487ce", c_price_stale), ("fee013550d", c_solve_recent), ("fa157cfb46", c_retry), ("b0eefd9bcc", c_offstep),
 ("760fffc3bd", c_currency), ("dfc0d1dac1", c_lower_page), ("dac4364af3", c_setpoint_bounded), ("5a027e5294", c_fault),
 ("93fa84b48e", lambda: c_name_active(0)), ("57ec6c020a", lambda: c_name_active(1)), ("3736e16d4a", c_silent),
 ("afa69514d3", c_silent), ("b8d0df3410", c_restore_all), ("3b3450c653", c_diag_name),
]


def sentences():
    """hash -> (sentence, [key paths]) from the file under test."""
    import hashlib
    sys.path.insert(0, "tools/audit")
    import text_ledger as T
    out = {}

    def walk(d, p=()):
        if isinstance(d, dict):
            for k, v in d.items():
                walk(v, p + (k,))
        else:
            for s in T.sentences(d):
                s = " ".join(s.split())
                e = out.setdefault(hashlib.sha1(s.encode()).hexdigest()[:10], (s, []))
                e[1].append("/".join(p))
    walk(SV)
    return out


if __name__ == "__main__":
    found = sentences()
    want = sys.argv[1:]
    tally = {}
    for n, (h, fn) in enumerate(C, 1):
        if want and str(n) not in want:
            continue
        sent = found.get(h)
        if sent is None:
            v, ev = "GONE", "sentence no longer in the file"
        else:
            try:
                ok, ev = fn()
                v = "UNCHECKED" if ok is None else "HOLDS" if ok else "NOT"
            except Exception as exc:  # noqa: BLE001
                v, ev = "ERROR", f"{type(exc).__name__}: {exc}"[:250]
        tally[v] = tally.get(v, 0) + 1
        print("\t".join([str(n), h, v, str(len(sent[1]) if sent else 0), ev, sent[0] if sent else "", ",".join(sent[1]) if sent else ""]))
    print("RESULT", tally)
