"""Executed checks of the sv.json claims in part 2 (exceptions, flow errors, aborts)."""
import asyncio, functools, inspect, json, logging
from datetime import datetime, timedelta, timezone
from pathlib import Path

from harness import FakeEntry, FakeHass, FakeState, FakeServiceCall
from homeassistant.config_entries import ConfigEntryState
from homeassistant.data_entry_flow import AbortFlow
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from heatpump_optimizer import (
    assistant, assistant_flow, boost, button, comfort_band, config_flow as cf, const, coordinator as C,
    cop_law, debugger, dhw_schedule, flow_meter, grid_fee, heat_curve, hybrid_source, manual_plan,
    price_model, pv_forecast, quiet_windows, room_source, services as S, settings_index, silent_mode,
    snapshots, solve_gate, sysid, thermal_model as tm, wood_fuel,
)

logging.disable(logging.CRITICAL)
_PKG = Path(cf.__file__).parent
SV = json.loads((_PKG / "translations/sv.json").read_text(encoding="utf-8"))
run = asyncio.run
NOW = datetime(2027, 1, 12, 12, 0, tzinfo=timezone.utc)


def raised(fn):
    """The exception ``fn`` (callable or coroutine) raises, else None."""
    try:
        r = fn() if callable(fn) else fn
        if inspect.iscoroutine(r):
            run(r)
    except Exception as e:  # noqa: BLE001
        return e
    return None


def key_of(fn):
    return getattr(raised(fn), "translation_key", None)


def ph(fn):
    return getattr(raised(fn), "translation_placeholders", None) or {}


# ---- flows ---------------------------------------------------------------
class Resp:
    def __init__(self, status, payload=None):
        self.status, self.payload = status, payload
    async def json(self):
        return self.payload
    async def __aenter__(self):
        return self
    async def __aexit__(self, *a):
        return False


class Session:
    def __init__(self, status=200, payload=None, exc=None):
        self.a = (status, payload, exc)
    def post(self, *a, **k):
        if self.a[2]:
            raise self.a[2]
        return Resp(self.a[0], self.a[1])


def session(mod, **k):
    mod.async_get_clientsession = lambda hass, **kw: Session(**k)


OK = {"data": {"viewer": {"name": "x"}}}
BASE = {const.CONF_TIBBER_TOKEN: "old", const.CONF_WEATHER_ENTITY: "weather.x", "name": "n"}


def entry(data=None, hass=None, loaded=True, eid="test_entry"):
    hass = hass or FakeHass()
    e = FakeEntry(data={**BASE, **(data or {})}, entry_id=eid)
    if loaded:
        e.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(e)
    return hass, e


def opt_flow(data=None, states=None):
    hass, e = entry(data, FakeHass(states or {}))
    f = cf.HeatPumpOptimizerConfigFlow.async_get_options_flow(e)
    f.hass = hass
    return f


def errs(step, submit, data=None, states=None):
    r = run(getattr(opt_flow(data, states), "async_step_" + step)(dict(submit)))
    return r.get("errors") or {}


def has(step, submit, code, data=None, states=None):
    return code in errs(step, submit, data, states).values()


def cfg_flow(data=None, hass=None):
    f = cf.HeatPumpOptimizerConfigFlow()
    f.hass = hass or FakeHass()
    f._data.update(data or {})
    return f


def token_errors(**resp):
    session(cf, **resp)
    r = run(cfg_flow().async_step_user({**BASE, const.CONF_TIBBER_TOKEN: "bad"}))
    return r.get("errors") or {}


# ---- coordinator ---------------------------------------------------------
def coordinator(data=None, hass=None):
    hass = hass or FakeHass({"weather.x": FakeState("sunny")})
    hass, e = entry(data, hass)
    co = C.HeatPumpOptimizerCoordinator(hass, e)
    e.runtime_data = co
    return hass, e, co


def call(data):
    return FakeServiceCall(const.DOMAIN, "x", data)


class Coord:
    """A service-handler target: the attributes each handler reads."""
    def __init__(self, **k):
        self.__dict__.update(k)


def page_keys(step):
    out = []
    for m, v in cf._page_schema(step, {}, FakeHass()).schema.items():
        inner = getattr(getattr(v, "schema", None), "schema", None)
        out += [str(k) for k in inner] if inner is not None else [str(m)]
    return out


def target(coord, data=None, eid="test_entry"):
    hass, e = entry(data, eid=eid)
    e.runtime_data = coord
    return hass


# ---- config errors -------------------------------------------------------
def c_bad_token():
    return token_errors(status=401).get(const.CONF_TIBBER_TOKEN) == "invalid_tibber_token" and token_errors(status=200, payload=OK) == {}


def c_cannot_connect():
    return token_errors(exc=OSError()).get(const.CONF_TIBBER_TOKEN) == "cannot_connect"


def c_windows_invalid():
    return has("hot_water", {const.CONF_DHW_WINDOWS: "morgon"}, "invalid_dhw_windows")


def c_windows_format():
    return dhw_schedule.spec_problem("06:00-08:30, 17:00-22:00") is None and len(dhw_schedule.parse_windows("06:00-08:30, 17:00-22:00")) == 2


def c_dhw_short():
    return (dhw_schedule.spec_problem("06:00-06:14") == "dhw_window_too_short"
            and dhw_schedule.spec_problem("06:00-06:15") is None and cf.MIN_WINDOW_MINUTES == 15)


def c_dhw_step():
    s, e = dhw_schedule.binding_windows(dhw_schedule.parse_windows("06:05-06:15"))[0]
    from heatpump_optimizer.optimizer import OptimizationConfig
    return OptimizationConfig().time_step_minutes == 15 and s == 6.0 and e - s > 10 / 60


def c_silent_short():
    return has("grid_connection", {const.CONF_SILENT_MODE_WINDOWS: "06:00-06:14"}, "silent_mode_window_too_short")


def _caps(spec, frac=0.5):
    return silent_mode.compose(None, {const.CONF_SILENT_MODE_WINDOWS: spec, const.CONF_SILENT_MODE_FRACTION: frac},
                               NOW.replace(hour=6), 8, 0.25, 5.0)


def c_silent_step():
    return _caps("06:01-06:10") is None and _caps("06:00-06:10") is not None


def c_fraction():
    bad = cf._silent_schedule_errors({const.CONF_SILENT_MODE_WINDOWS: "22:00-06:00", const.CONF_SILENT_MODE_FRACTION: 1.0}, {})
    ok = cf._silent_schedule_errors({const.CONF_SILENT_MODE_WINDOWS: "22:00-06:00", const.CONF_SILENT_MODE_FRACTION: 0.99}, {})
    return list(bad.values()) == ["silent_mode_fraction_uncapped"] and ok == {} and _caps("06:00-07:00", 1.0) is None


def c_under_floor():
    """At fractions the slider offers (>= 0.6): refused under the floor, on/off only, and then every window step is off."""
    cur = {const.CONF_COMPRESSOR_MODULATION: "on_off", const.CONF_HEAT_PUMP_MIN_POWER: 3.5, const.CONF_HEAT_PUMP_MAX_POWER: 5.0,
           const.CONF_SILENT_MODE_WINDOWS: "22:00-06:00", const.CONF_SILENT_MODE_FRACTION: 0.6}
    return (silent_mode.no_level_left(cur) and not silent_mode.no_level_left({**cur, const.CONF_SILENT_MODE_FRACTION: 0.7})
            and not silent_mode.no_level_left({**cur, const.CONF_COMPRESSOR_MODULATION: "modulating"}))


def c_dhw_min():
    f = lambda m: cf._dhw_min_too_close({const.CONF_DHW_SETPOINT: 50.0, const.CONF_DHW_MIN_TEMP: m}, {})
    return f(45.5) and not f(45.0)


def band(d):
    return comfort_band.errors(d, {})


def c_min_above():
    return band({const.CONF_MIN_TEMP: 22.0, const.CONF_TARGET_TEMP: 21.0}).get(const.CONF_MIN_TEMP) == "min_above_target"


def c_max_below():
    return band({const.CONF_MAX_TEMP: 20.0, const.CONF_TARGET_TEMP: 21.0}).get(const.CONF_MAX_TEMP) == "max_below_target"


def c_night():
    return band({const.CONF_COMFORT_TEMP_NIGHT: 22.0, const.CONF_COMFORT_TEMP_DAY: 21.0}).get(const.CONF_COMFORT_TEMP_NIGHT) == "night_above_day"


def c_day_empty_text():
    # the text says the day would end BEFORE it starts; is that so whenever it is raised?
    start = end = 6
    refused = "day_window_empty" in band({const.CONF_DAY_START_HOUR: start, const.CONF_DAY_END_HOUR: end}).values()
    return not (refused and not end < start)


def c_outside():
    return (band({const.CONF_MIN_TEMP: 19.0, const.CONF_TARGET_TEMP: 21.0, const.CONF_MAX_TEMP: 23.0,
                  const.CONF_COMFORT_TEMP_DAY: 24.0}).get(const.CONF_COMFORT_TEMP_DAY) == "comfort_outside_band"
            and "comfort_outside_band" in band({const.CONF_MIN_TEMP: 19.0, const.CONF_COMFORT_TEMP_NIGHT: 18.0}).values())


def c_power():
    return cf._power_errors({const.CONF_HEAT_PUMP_MIN_POWER: 6.0, const.CONF_HEAT_PUMP_MAX_POWER: 5.0}, {}) == {const.CONF_HEAT_PUMP_MIN_POWER: "min_power_above_max"}


def c_stored_range():
    """A kept AI-review value that is in range but off the step grid gets this same text."""
    item = assistant._CatalogItem
    fields = {f: None for f in item._fields}
    fields.update(key="k", kind="number", minimum=0.0, maximum=10.0, step=0.5)
    snap = assistant.CatalogSnapshot(items={"k": item(**fields)}, marked_keys=frozenset({"k"}),
                                     all_option_keys=frozenset({"k"}), owning_pages={"k": "tuning"})
    got = assistant_flow._recheck_kept_errors({"k": 1.3}, snap, {})  # 0 <= 1.3 <= 10
    return "stored_value_out_of_range" not in got.values()


def c_token_required():
    r = run(cfg_flow().async_step_user({**BASE, const.CONF_TIBBER_TOKEN: ""}))
    return r["errors"].get(const.CONF_TIBBER_TOKEN) == "tibber_token_required"


def c_price_entity_required():
    r = run(cfg_flow().async_step_user({**BASE, const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY}))
    return r["errors"].get(const.CONF_PRICE_ENTITY) == "price_entity_required"


def c_flow_two_zone():
    sel = SV["selector"]["mixing_valve_write_target_kind"]["options"]
    got = errs("building", {const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: "flow"}, {const.CONF_TWO_ZONE_MODE: "off"})
    return (got.get(const.CONF_MIXING_VALVE_WRITE_TARGET_KIND) == "flow_target_needs_two_zone"
            and sel["flow"] == "Framledningstemperatur" and sel["indoor"] == "Inomhustemperatur"
            and "flow_target_for_indoor" in inspect.getsource(C.HeatPumpOptimizerCoordinator))


def c_prefill_unreadable():
    f = cfg_flow()
    f._device_prefill = None
    cf._device_records = lambda hass, d: []
    r = run(f.async_step_device_prefill({"prefill_device": "dev1"}))
    return (r.get("errors") or {}).get("base") == "prefill_device_unreadable"


def c_prefill_cause():
    """A device WITH a source mapping and readable values, but suggesting nothing new, gets this text."""
    saved = (cf._device_records, cf.device_prefill.resolve_with_fallback, cf.prefill_offer.qualifies,
             cf.modbus_prefill.snapshot, cf.modbus_prefill.infer)

    class Res:
        roles = {"role": "sensor.x"}
    try:
        cf._device_records = lambda hass, d: []
        cf.device_prefill.resolve_with_fallback = lambda r: Res()
        cf.prefill_offer.qualifies = lambda r: True
        cf.modbus_prefill.snapshot = lambda get, roles: {"role": 1.0}  # mapped, holds a value
        cf.modbus_prefill.infer = lambda snap, cur: {}                  # nothing to suggest
        f = cfg_flow()
        f._device_prefill = None
        r = run(f.async_step_device_prefill({"prefill_device": "dev1"}))
        return (r.get("errors") or {}).get("base") != "prefill_device_unreadable"
    finally:
        (cf._device_records, cf.device_prefill.resolve_with_fallback, cf.prefill_offer.qualifies,
         cf.modbus_prefill.snapshot, cf.modbus_prefill.infer) = saved


def c_prefill_skip():
    f = cfg_flow()
    f._device_prefill = None
    r = run(f.async_step_device_prefill({}))
    st = SV["options"]["step"]
    return (r.get("step_id") == "finish_setup" and st["menu_overview_setup"]["menu_options"]["modbus_prefill"] == "Förifyll från en värmepumpsenhet"
            and const.CONF_MODBUS_PREFILL_PREFIX in [str(k) for k in opt_flow()._prefill_phase_one({}).schema])


def c_curve_in_use():
    return all(cf._written_entity_collision({const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.a", k: "number.a"}) == {"base": "heat_curve_entity_in_use"}
               for k in (const.CONF_SPACE_SETPOINT_ENTITY, const.CONF_DHW_SETPOINT_ENTITY, const.CONF_MIXING_VALVE_WRITE_ENTITY,
                         const.CONF_COMPRESSOR_FREQ_ENTITY, const.CONF_HEAT_PUMP_MODE_ENTITY))


def _scen(entity, source, attrs=None, factor=1.0):
    so = cf.scenario_offer
    hass = FakeHass({entity: FakeState("1", attributes=attrs or {})} if entity else {})
    return so.validate_entity_selection(hass, entity, source, "SEK", factor)


def c_scen_required():
    T = const.SCENARIO_SOURCE_TEMPLATE
    return "scenario_entity_required" in _scen(None, T).values() and "scenario_entity_required" in _scen(None, const.SCENARIO_SOURCE_EXTERNAL).values()


def c_scen_not_price():
    return "scenario_entity_not_price" in _scen("sensor.a", const.SCENARIO_SOURCE_EXTERNAL, {"hypothetical": False}).values()


def c_scen_currency():
    a = {"unit_of_measurement": "EUR/kWh"}
    T = const.SCENARIO_SOURCE_TEMPLATE
    return "scenario_currency_mismatch" in _scen("sensor.a", T, a).values() and not _scen("sensor.a", T, a, 11.0)


def c_scen_number():
    e = {}
    cf.scenario_offer._finite_field(e, {"k": "nan"}, "k")
    return e == {"k": "scenario_invalid_number"}


VALID_UNKNOWN = json.dumps({"format": assistant.ANSWER_FORMAT_VERSION, "items": [{"key": "nope", "value": 1, "reason": "r"}]})


def c_bad_format():
    """The setup flow gives this text to a reply that IS a well-formed hpo-suggest/1 object."""
    assert assistant.parse_setup_answer(VALID_UNKNOWN).error is None
    f = cfg_flow()
    f._assistant_multiline = cf._multiline_text
    r = run(f.async_step_assistant_setup({assistant.ANSWER_FIELD: VALID_UNKNOWN}))
    return (r.get("errors") or {}).get(assistant.ANSWER_FIELD) != "assistant_bad_format"


def c_assist_back():
    f = cfg_flow()
    r = run(f.async_step_assistant_setup({assistant.ANSWER_FIELD: ""}))
    return r.get("step_id") == "finish_setup"


def _many():
    return json.dumps({"format": assistant.ANSWER_FORMAT_VERSION, "items": [{"key": str(i), "value": 1, "reason": ""} for i in range(13)]})


def c_too_many():
    twelve = json.loads(_many())
    twelve["items"] = twelve["items"][:12]
    return assistant.parse_setup_answer(_many()).error == "too-many-items" and assistant.parse_setup_answer(json.dumps(twelve)).error is None


def _ai_hass(exc):
    hass = FakeHass({"ai_task.a": FakeState("on", attributes={"supported_features": assistant_flow.AI_TASK_FEATURE_GENERATE_DATA})})
    hass.states.get("ai_task.a").entity_id = "ai_task.a"
    hass.services.async_register(assistant_flow.AI_TASK_DOMAIN, assistant_flow.AI_TASK_SERVICE_GENERATE_DATA, None)

    async def fail(*a, **k):
        raise exc
    hass.services.async_call = fail
    return hass


def c_ai_unavailable():
    """With a capable AI Task entity present, a schema refusal (vol.Invalid) still says none is available."""
    import voluptuous as vol
    hass = _ai_hass(vol.Invalid("extra keys not allowed @ structure"))
    assert assistant_flow.ai_task_available(hass)
    err = raised(assistant_flow.async_answer_from_ai_task(hass, "ai_task.a", "x", ("a",)))
    return err.kind != "unavailable"


def c_ai_failed():
    err = raised(assistant_flow.async_answer_from_ai_task(_ai_hass(HomeAssistantError("x")), "ai_task.a", "x", ("a",)))
    return err.kind == "failed" and assistant_flow.AI_TASK_TIMEOUT_SECONDS == 60


def c_already():
    d = {const.CONF_TIBBER_TOKEN: "old", const.CONF_WEATHER_ENTITY: "weather.x"}
    hass = FakeHass()
    hass.config_entries.entries.append(FakeEntry(data=d, unique_id=cf.entry_identity(d)))
    f = cfg_flow(d, hass)
    err = raised(f.async_step_user_sensors({}))
    return isinstance(err, AbortFlow) and err.reason == "already_configured"


def c_reauth():
    session(cf, payload=OK)
    hass, e = entry()
    f = cfg_flow(hass=hass)
    f._reauth_entry = e
    r = run(f.async_step_reauth_confirm({const.CONF_TIBBER_TOKEN: "new"}))
    return r["reason"] == "reauth_successful" and hass.config_entries.reloaded == [e.entry_id] and {**e.data, **e.options}[const.CONF_TIBBER_TOKEN] == "new"


def c_reconf():
    hass, e = entry()
    f = cfg_flow(hass=hass)
    f._reconfigure_entry = e
    r = run(f._async_save_reconfigure({**BASE, "name": "new name"}))
    return r["reason"] == "reconfigure_successful" and hass.config_entries.reloaded == [e.entry_id] and e.title == "new name"


# ---- exceptions ----------------------------------------------------------
def c_not_found():
    f = lambda: S._loaded_entries(FakeHass(), "zz")
    return key_of(f) == "config_entry_not_found" and ph(f) == {"entry_id": "zz"}


def c_not_loaded():
    hass, e = entry(loaded=False)
    return key_of(lambda: S._loaded_entries(hass, e.entry_id)) == "config_entry_not_loaded"


def c_none_loaded():
    return key_of(lambda: S._loaded_entries(FakeHass())) == "no_loaded_config_entry"


def c_no_hot_water():
    saved = S.has_hot_water
    S.has_hot_water = lambda c: False
    try:
        f = lambda: S._refuse_presence_without_tank({const.CONF_DHW_WINDOWS: "06:00-07:00"}, [("e1", None)])
        return key_of(f) == "set_thermal_params_no_hot_water" and ph(f) == {"entry_ids": "e1", "keys": const.CONF_DHW_WINDOWS}
    finally:
        S.has_hot_water = saved


def c_set_dhw_min():
    co = Coord(effective_config={}, thermal_params=Coord(dhw_setpoint=50.0, dhw_min_temp=40.0))
    f = lambda: S.handle_set_thermal_params(target(co), call({"dhw_min_temperature": 46.0}))
    return key_of(f) == "set_thermal_params_dhw_min_no_deadband" and ph(f) == {"minimum": "46", "setpoint": "50", "ceiling": "45"}


def c_house_field():
    f = lambda: S._refuse_house_fields_on_two_zones([("e", Coord(effective_config={const.CONF_TWO_ZONE_MODE: "on"}))], {"house_thermal_mass": 5.0})
    return key_of(f) == "set_thermal_params_house_field_two_zone" and "house_thermal_mass" in S.SINGLE_ZONE_HOUSE_FIELDS


def c_house_alt():
    keys = [str(k) for k in S.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema]
    page = page_keys("thermal_model_zones")
    return (all(k in keys for k in ("upper_floor_thermal_mass", "lower_floor_thermal_mass"))
            and {"upper_floor_heat_loss", "lower_floor_heat_loss"} <= set(page)
            and SV["options"]["step"]["menu_thermal_model"]["menu_options"]["thermal_model_zones"] == "Tvåzonsmodell")


def c_zone_field():
    f = lambda: S._refuse_zone_fields_on_one_zone([("e", Coord(effective_config={const.CONF_TWO_ZONE_MODE: "off"}))], {"upper_floor_thermal_mass": 5.0})
    return key_of(f) == "set_thermal_params_zone_field_one_zone"


def c_zone_alt():
    keys = [str(k) for k in S.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema]
    page = page_keys("thermal_model_zones")
    return {"house_thermal_mass", "house_heat_loss_coefficient"} <= set(keys) and const.CONF_TWO_ZONE_MODE in page


def c_assign_word():
    """The text calls a Home Assistant entity 'enhet', which sv.json uses for a device."""
    f = lambda: S.handle_assign_entity(FakeHass(), call({"key": "indoor_temp_entity", "entity_id": "sensor.nope"}))
    assert key_of(f) == "assign_entity_missing"
    device = SV["config"]["step"]["device_prefill"]["data"]["prefill_device"]  # "Värmepumpens enhet" = device
    msg = SV["exceptions"]["assign_entity_missing"]["message"]
    return not ("enhet" in device and msg.startswith("Enheten"))


def c_assign_domain_word():
    hass = FakeHass({"switch.a": FakeState("on")})
    f = lambda: S.handle_assign_entity(hass, call({"key": "indoor_temp_entity", "entity_id": "switch.a"}))
    assert key_of(f) == "assign_entity_wrong_domain"
    return "}-enhet" not in SV["exceptions"]["assign_entity_wrong_domain"]["message"]


def c_exchanger():
    ans = {k: "x" for k in list(S.process_plant.DHW_ANSWERS)[:1]}
    f = lambda: S._refuse_plumbing("single_tank_valve", ans, {const.CONF_DHW_ENABLED: False}, False)
    return key_of(f) == "apply_topology_exchanger_tank"


def c_plumbing():
    a = {next(iter(S.valve_store.PLUMBING_ANSWERS)): 1}
    f = lambda: S._refuse_plumbing("single_tank_valve", a, {}, None)
    return key_of(f) == "apply_topology_plumbing_layout" and S.valve_store.PLUMBING_LAYOUT == const.TOPOLOGY_TWO_TANK_4WAY


def c_unsupported():
    hass, e = entry()
    f = lambda: S.handle_apply_topology(hass, call({"layout": "two_tank_4way"}))
    return key_of(f) == "apply_topology_unsupported" and bool(ph(f)["requirement"])


def win(spec, reason):
    return raised(lambda: dhw_schedule.parse_windows(spec)).reason == reason


def c_w_hour():
    return win("06:00-24:30", "invalid_hour") and win("06:00-25:00", "invalid_hour") and dhw_schedule.parse_windows("06:00-24:00")


def cb(updates, variant):
    found = comfort_band.violations(updates, {})
    return next((v for v in found if v.variant == variant), None)


def c_cb(updates, variant, nums):
    v = cb(updates, variant)
    return v is not None and v.numbers == nums


def c_count():
    f = comfort_band.violations({const.CONF_MIN_TEMP: 25.0, const.CONF_TARGET_TEMP: 21.0}, {})
    return comfort_band.numbers(f)["count"] == str(len(f)) and len(f) > 1


def c_expires():
    f = lambda: S.handle_apply_manual_plan(FakeHass(), call({"expires_at": "soon"}))
    return key_of(f) == "manual_plan_invalid_expires_at"


def c_return_time():
    f = lambda: S.handle_set_away(FakeHass(), call({"return_time": "soon"}))
    return key_of(f) == "away_invalid_return_time"


def c_boost_len():
    f = lambda: S._boost_minutes(call({"duration": 5.0}), "duration")
    return (key_of(f) == "boost_invalid_duration" and ph(f)["min"] == "15" and ph(f)["max"] == "480"
            and S._boost_minutes(call({"duration": 480.0}), "duration") and S._boost_minutes(call({"duration": 15.0}), "duration"))


def c_boost_all():
    f = lambda: S._refuse_block_shape(call({}), boost.CHANNEL_ALL, False)
    return key_of(f) == "boost_all_needs_block" and boost.CHANNEL_ALL == "all"


def c_block_len():
    f = lambda: S._refuse_block_shape(call({"duration": 60}), boost.CHANNEL_DHW, True)
    return key_of(f) == "block_length_needs_all" and boost.BOOST_HOURS == 2 and raised(lambda: S._refuse_block_shape(call({}), boost.CHANNEL_DHW, True)) is None


def c_boost_tank():
    saved = S.has_hot_water
    S.has_hot_water = lambda c: False
    try:
        f = lambda: S.handle_set_boost(target(Coord()), call({"channel": boost.CHANNEL_DHW, "active": True, "block": False}))
        return key_of(f) == "boost_no_hot_water"
    finally:
        S.has_hot_water = saved


def mp(slots, reason, expires=NOW + timedelta(hours=10)):
    e = raised(lambda: manual_plan.build_override(dhw_slots=slots, space_slots=None, expires_at=expires, now=NOW))
    return getattr(e, "reason", None) == reason


def iso(h):
    return (NOW + timedelta(hours=h)).isoformat()


def c_beyond():
    return const.MANUAL_PLAN_WINDOW_HOURS == 20 and mp([{"start": iso(21), "end": iso(22)}], "slot_beyond_window")


def _run_opt(exc, ok=False):
    class Co:
        mode, last_update_success, last_exception = const.MODE_AUTO, ok, exc

        async def async_refresh(self):
            pass
    return key_of(lambda: S.handle_run_optimization(target(Co()), call({})))


def _update_exc(kind, auth=False):
    return raised(lambda: C._raise_price_failed(price_model.PriceFailure("x", kind, 401 if auth else None), auth))


def c_no_prices():
    src = inspect.getsource(C.HeatPumpOptimizerCoordinator.async_run_optimization)
    return "len(prices) < 4" in src and _run_opt(_update_exc(price_model.NO_PRICES)) == "run_optimization_no_prices"


def c_solve_failed():
    """A refused Tibber token (ConfigEntryAuthFailed out of the refresh) is reported as a failed solve."""
    return _run_opt(_update_exc(price_model.AUTH, auth=True)) != "run_optimization_solve_failed"


def c_reset_refused():
    hass, e, co = coordinator()

    async def no(eid):
        return False
    hass.config_entries.async_unload = no
    f = lambda: S.handle_factory_reset(hass, call({"entry_id": e.entry_id, "scope": const.FACTORY_RESET_SCOPES[2]}))
    before = (dict(e.data), dict(e.options))
    return key_of(f) == "factory_reset_not_applied" and (dict(e.data), dict(e.options)) == before and len(co._snapshot_ring.snapshots) == 1


def c_no_snapshot():
    """Restoring a factory reset's undo point with the unload refused says no snapshot qualifies."""
    hass, e, co = coordinator()

    async def no(eid):
        return False
    hass.config_entries.async_unload = no
    f = lambda: S.handle_factory_reset(hass, call({"entry_id": e.entry_id, "scope": const.FACTORY_RESET_SCOPES[2]}))
    assert raised(f) is not None and co._snapshot_ring.undo_target() is not None
    g = lambda: S.handle_restore_snapshot(hass, call({"entry_id": e.entry_id}))
    return key_of(g) != "restore_learned_snapshot_no_snapshot"


def _sim(answer):
    async def sim(o, steady=False):
        return answer
    return key_of(lambda: S.handle_simulate_plan(target(Coord(async_simulate=sim, effective_config={})), call({})))


def c_sim_no_plan():
    hass, e, co = coordinator()
    return run(co.async_simulate({})).get("error") == "no_plan" and _sim({"error": "no_plan"}) == "simulate_plan_no_plan"


def c_sim_no_prices():
    return "len(horizon.prices) < 4" in inspect.getsource(C.HeatPumpOptimizerCoordinator.async_simulate) and _sim({"error": "no_prices"}) == "simulate_plan_no_prices"


def c_wood_slots():
    st = [NOW + timedelta(hours=i) for i in range(5)]
    f = wood_fuel._wood_slots_error
    good = {"start": st[1].isoformat(), "end": st[2].isoformat(), "liters": 5}
    return (f([good], st) is None and f({}, st) and f([{**good, "liters": 0}], st) and f([{**good, "end": good["start"]}], st)
            and _sim({"error": "invalid_wood_slots"}) == "simulate_plan_invalid_wood_slots")


def c_wood_ready():
    base = {const.CONF_WOOD_TYPE: "birch", const.CONF_WOOD_PACKING: next(iter(wood_fuel.WOOD_KWH_M3["birch"])),
            const.CONF_WOOD_PRICE_SEK_M3: 900, const.CONF_WOOD_FURNACE_EFFICIENCY: 75}
    f = lambda **k: wood_fuel._wood_override_fuel({}, {**base, **k})
    E = const.CONF_WOOD_FURNACE_EFFICIENCY
    return (f() and f(**{E: 10}) and f(**{E: 95}) and f(**{E: 9}) is None and f(**{E: 96}) is None
            and f(**{const.CONF_WOOD_PRICE_SEK_M3: 0}) is None and _sim({"error": "wood_fuel_not_ready"}) == "simulate_plan_wood_fuel_not_ready")


def c_sim_failed():
    return _sim({"error": "boom"}) == "simulate_plan_failed"


def c_diag():
    async def diag():
        raise C.ProcessWorkerUnavailable("x")
    return key_of(lambda: S.handle_diagnose_interval(target(Coord(async_diagnose_interval=diag)), call({}))) == "diagnose_interval_failed"


def press(refused):
    co = Coord(arm_system_identification=lambda sweep=False: refused, async_request_refresh=lambda: None)
    b = object.__new__(button.SystemIdentificationButton)
    b.coordinator, b._entry = co, Coord(entry_id="e")
    saved = button.off_the_action
    button.off_the_action = lambda *a: None
    try:
        return key_of(b.async_press())
    finally:
        button.off_the_action = saved


def c_sysid_disabled():
    label = SV["options"]["step"]["learning"]
    text = json.dumps(label, ensure_ascii=False)
    return press(sysid.ARM_REFUSED_DISABLED) == "system_identification_disabled" and "Tillåt ett engångsförsök för att mäta huset" in text


def c_running():
    ident = Coord(active=True, result=None)
    saved = sysid.arm_from_config
    sysid.arm_from_config = lambda *a, **k: False
    try:
        r = sysid.arm_refusal(ident, NOW, Coord(system_identification_enabled=True), None, 0, None)
    finally:
        sysid.arm_from_config = saved
    return r.key == "running" and press(r) == "system_identification_not_armed_running"


def armed_why(samples=0, last=None, probe=None, probe_run=None, sweep=None):
    kind, why = sysid.armable(sysid.SysIdConfig(), NOW, last, samples, probe, probe_run, sweep)
    return why if kind is None else None


class Probe:
    def learned_max_kw(self, t):
        return 4.0

    def probe_since(self):
        return (NOW - timedelta(days=1)).timestamp()


CONV = sysid.SysIdConfig().converged_samples
RECENT = NOW - timedelta(days=1)


def cause(key, **kw):
    w = armed_why(**kw)
    return w is not None and w.key == key and press(w) == f"system_identification_not_armed_{key}" and w.values


def c_sweep_noflow():
    w = armed_why(sweep=[(0, 1.0)] * 5)
    return w.key == "sweep_no_flow" and "ceiling_probe_install" in inspect.getsource(sysid.arm_from_config) and "measured_power" in inspect.getsource(tm.ceiling_probe_install)


def c_sweep_narrow():
    return armed_why(probe=Probe(), sweep=[(0, 1.0)]).key == "sweep_narrow" and len(sysid.sweep_levels_kw(3.0, 3.0)) < sysid.SWEEP_MIN_LEVELS


def c_slab():
    p = tm.ThermalParameters()
    p.slab_thermal_mass = 0.0
    ok, why = sysid.slab_mode_identifiability(p)
    return not ok and why.key == "slab_unconfigured"


def c_cannot_arm():
    ident = Coord(active=False, result=Coord(reason="something"))
    saved = sysid.arm_from_config
    sysid.arm_from_config = lambda *a, **k: False
    try:
        r = sysid.arm_refusal(ident, NOW, Coord(system_identification_enabled=True), None, 0, None)
    finally:
        sysid.arm_from_config = saved
    return r.key == "cannot_arm"


def c_converged_noflow():
    w = armed_why(samples=CONV)
    return w.key == "converged_no_flow"


def c_recent_noflow():
    w = armed_why(last=RECENT)
    return w.key == "fit_recent_no_flow" and w.values == {"fit_days": "1.0", "fit_min_days": f"{sysid.SysIdConfig().min_days_between_runs:.0f}"}


def c_conv_probe():
    w = armed_why(samples=CONV, probe=Probe())
    return w.key == "converged_probe_recent" and w.values["probe_days"] == "1.0"


def c_both_recent():
    w = armed_why(last=RECENT, probe=Probe())
    return w.key == "fit_recent_probe_recent" and w.values["fit_days"] == "1.0" and w.values["probe_days"] == "1.0"


def c_no_refit():
    async def no(c):
        return False
    saved = S.async_adopt_heat_loss_refit
    S.async_adopt_heat_loss_refit = no
    try:
        k = key_of(lambda: S.handle_restore_snapshot(target(Coord()), call({"source": "refit"})))
    finally:
        S.async_adopt_heat_loss_refit = saved
    return (k == "restore_learned_snapshot_no_refit" and S.REFIT_SETTLED_DAYS == 3
            and C.restart_advice(Coord(alarmed=False), 1.0, None, None, 0.25)["refit"] is None
            and "ring.alarmed" in inspect.getsource(C.restart_advice))


def c_worker_timeout():
    async def boom(*a, **k):
        raise C.ProcessWorkerTimeout("x")
    saved = C._await_process
    C._await_process = boom
    try:
        e = raised(C._await_optimize(FakeHass(), None, None))
    finally:
        C._await_process = saved
    return e.translation_key == "process_worker_timeout" and e.translation_placeholders["minutes"] == f"{C.PROCESS_REPLY_TIMEOUT_S / 60:.0f}"


def c_worker_unusable():
    async def boom(*a, **k):
        raise C.ProcessWorkerUnavailable("x")
    saved = C._await_process
    C._await_process = boom
    hass = FakeHass()
    try:
        C.optimize_in_process, orig = (lambda *a: None), C.optimize_in_process
        errs_ = [raised(C._await_optimize(hass, None, None)) for _ in range(C.WORKER_FALLBACK_CAP + 1)]
    finally:
        C._await_process = saved
        C.optimize_in_process = orig
    last = errs_[-1]
    return last.translation_key == "process_worker_unusable" and last.translation_placeholders["cycles"] == str(C.WORKER_FALLBACK_CAP + 1)


def c_update_failed():
    e = raised(lambda: C._raise_update_failed("update_failed", "m", None, error="boom"))
    return e.translation_key == "update_failed" and "_raise_update_failed(\"update_failed\"" in inspect.getsource(C._fail_update_held)


def pull(status=200, payload=None, cfg=None, state=None):
    cfg = cfg if cfg is not None else {const.CONF_TIBBER_TOKEN: "t"}
    return run(price_model.pull_prices(Session(status, payload), cfg, state))


def kind(k, **kw):
    v, f = pull(**kw)
    return v in ("fail", "reauth") and f.kind == k and _update_exc(k).translation_key == f"tibber_fetch_failed_{k}"


def c_auth():
    v, f = pull(401)
    hass, e, co = coordinator()
    session(C, status=401)
    run(solve_gate.async_optimize_now(co))
    return v == "reauth" and f.status == "401" and co.last_exception.translation_key == "tibber_auth_failed" and e.reauth_starts >= 1


def c_raw():
    f = price_model.fetch_error(ValueError("boom"), "boom")
    exc = raised(lambda: C._raise_price_failed(f, False))
    return exc.translation_key == "tibber_fetch_failed" and exc.translation_placeholders == {"error": "boom"}


ENT = {const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_PRICE_ENTITY: "sensor.p"}


def c_no_token():
    return kind(price_model.NO_TOKEN, cfg={})


def c_http():
    v, f = pull(500)
    return kind(price_model.HTTP_STATUS, status=500) and f.status == "500"


def c_noprices():
    return kind(price_model.NO_PRICES, payload={"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {}}}]}}})


def c_nohomes():
    return kind(price_model.NO_HOMES, payload={"data": {"viewer": {"homes": []}}})


def c_network():
    import aiohttp
    return price_model.fetch_error(aiohttp.ClientError(), "x").kind == price_model.NETWORK == price_model.fetch_error(TimeoutError(), "x").kind


def c_empty():
    return kind(price_model.ENTITY_EMPTY, cfg=ENT, state=None)


def c_noseries():
    return kind(price_model.ENTITY_NO_SERIES, cfg=ENT, state=FakeState("1.0", attributes={"unit_of_measurement": "SEK/kWh"}))


def c_debug():
    e = Coord(runtime_data=Coord(), entry_id="e", options={})
    saved = debugger.collector_for
    debugger.collector_for = lambda c: None
    try:
        f = lambda: debugger.async_command(None, e, "stop")
        return key_of(f) == "debug_collect_inactive" and ph(f) == {"entry_id": "e"} and debugger.async_command(None, e, "status") is not None
    finally:
        debugger.collector_for = saved


def overlap(kind_, silent="", dhw=""):
    f = lambda: S._refuse_quiet({"quiet_off_windows": "06:00-08:00"}, silent, "", dhw)
    return key_of(f) == f"quiet_windows_overlap_{kind_}" and set(ph(f)) == {"window", "other", "day"}


def c_entry_required():
    hass, _ = entry(eid="a")
    entry(hass=hass, eid="b")
    return key_of(lambda: S._assistant_target_entry(hass, None)) == "assistant_entry_id_required"


def c_brief():
    saved = assistant_flow.build_entry_brief

    def boom(*a):
        raise ValueError("x")
    assistant_flow.build_entry_brief = boom
    try:
        return key_of(lambda: S._entry_brief(None, None, None, {})) == "assistant_brief_failed"
    finally:
        assistant_flow.build_entry_brief = saved


def c_one_source():
    return key_of(lambda: S.handle_suggest_settings(FakeHass(), call({"answer": "x", "ai_task_entity": "ai_task.a"}))) == "assistant_one_source"


# ---- options errors ------------------------------------------------------
def c_freq():
    return has("entities_metering", {const.CONF_FREQ_CONTROL_MODE: "control"}, "freq_control_needs_number")


def c_freq_observe():
    label = SV["selector"]["freq_control_mode"]["options"]["observe"]
    return (label.startswith("Observera") and errs("entities_metering", {const.CONF_FREQ_CONTROL_MODE: "observe", const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.f"}) == {}
            and has("entities_metering", {const.CONF_FREQ_CONTROL_MODE: "control", const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.f"}, "freq_control_needs_number"))


def c_flow_probes():
    f = flow_meter.needs_probes
    k = flow_meter.FLOW_HEAT_KEYS
    return (f({k[0]: "sensor.f"}, {}) == {"base": "flow_meter_needs_probes"} and f({k[0]: "sensor.f", k[1]: "a"}, {})
            and f({k[0]: "sensor.f", k[1]: "a", k[2]: "b"}, {}) == {} and set(k[1:]) == {"heat_pump_supply_temp_entity", "heat_pump_return_temp_entity"})


def c_flow_page():
    page = page_keys("entities_pump")
    return set(flow_meter.FLOW_HEAT_KEYS[1:]) <= set(page)


def c_cop_entity():
    f = flow_meter.cop_entity_needs_power
    return (f({const.CONF_COP_ENTITY: "sensor.c"}, {}) == {"base": "cop_entity_needs_power"}
            and f({const.CONF_COP_ENTITY: "sensor.c", const.CONF_POWER_ENTITY: "p"}, {}) == {}
            and f({const.CONF_COP_ENTITY: "sensor.c", const.CONF_HEAT_ENERGY_ENTITY: "h"}, {}) == {})


def c_house_probes():
    k = flow_meter.HOUSE_HEAT_KEYS
    f = flow_meter.house_meter_refusal
    return f({k[0]: "s", k[1]: "a"}, {}) == {"base": "house_flow_meter_needs_probes"} and f({k[0]: "s", k[1]: "a", k[2]: "b"}, {}) == {}


def c_house_slab():
    k = flow_meter.HOUSE_HEAT_KEYS
    cur = {const.CONF_MIXING_VALVE_MODE: "smart_write", const.CONF_TWO_ZONE_MODE: "on", const.CONF_TOPOLOGY_LAYOUT: const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB}
    return flow_meter.house_meter_refusal({k[0]: "s", k[1]: "a", k[2]: "b"}, cur) == {"base": "house_flow_meter_direct_slab"}


def c_disinf():
    return has("hot_water_tank", {const.CONF_DHW_DISINFECTION_MODE: "control"}, "disinfection_control_needs_entity")


def c_disinf_above():
    sec = next(v for k, v in cf._page_schema("hot_water_tank", {}, FakeHass()).schema.items() if str(k) == "disinfection")
    order = [str(k) for k in sec.schema.schema]
    return (order.index(const.CONF_DHW_DISINFECTION_SWITCH_ENTITY) < order.index(const.CONF_DHW_DISINFECTION_MODE)
            and SV["selector"]["dhw_disinfection_mode"]["options"]["observe"].startswith("Observera"))


def fee(spec, code):
    return grid_fee.spec_problem(spec, "SEK") == code


def c_fee_example():
    r = grid_fee.parse_rules("Nov-Mar Mån-Fre 06:00-22:00 = 0.25")
    return len(r) == 1 and r[0].days == frozenset(range(5)) and len(grid_fee.parse_rules("Jul = 0.1\nAug = 0.2")) == 2


def cm(text, code):
    return cop_law.map_errors(text, "f").get("f") == code


def c_cop_sep():
    return all(cop_law.parse_map(f"-7{s}2\n35{s}3{s}4\n45{s}2{s}3") for s in (" ", "\t", ";"))


def axis(n):
    return " ".join(str(i) for i in range(n))


def mk(out, sup, cop=3):
    return out + "\n" + "\n".join(f"{s} " + " ".join([str(cop)] * len(out.split())) for s in sup)


def c_points():
    return (cm(mk("0", [30, 40]), "cop_map_points") and cm(mk(axis(17), [30, 40]), "cop_map_points") and cm(mk("0 5", [30]), "cop_map_points")
            and cm(mk("0 5", range(30, 47)), "cop_map_points") and not cop_law.map_errors(mk(axis(16), range(30, 46)), "f"))


def c_order():
    return cm(mk("5 0", [30, 40]), "cop_map_axis_order") and cm(mk("0 5", [40, 30]), "cop_map_axis_order") and cm(mk("0 0", [30, 40]), "cop_map_axis_order")


def c_out_range():
    return cm(mk("-41 0", [30, 40]), "cop_map_outdoor_range") and cm(mk("0 41", [30, 40]), "cop_map_outdoor_range") and not cop_law.map_errors(mk("-40 40", [30, 40]), "f")


def c_sup_range():
    return cm(mk("0 5", [19, 40]), "cop_map_supply_range") and cm(mk("0 5", [30, 81]), "cop_map_supply_range") and not cop_law.map_errors(mk("0 5", [20, 80]), "f")


def c_cop_range():
    return cm(mk("0 5", [30, 40], 0.9), "cop_map_cop_range") and cm(mk("0 5", [30, 40], 10.1), "cop_map_cop_range") and not cop_law.map_errors(mk("0 5", [30, 40], 10), "f") and not cop_law.map_errors(mk("0 5", [30, 40], 1), "f")


def c_fee_impl():
    return (grid_fee.spec_problem(f"= {grid_fee.fee_bound('SEK') + 1}", "SEK") == "grid_fee_rules_implausible"
                                                        and grid_fee.spec_problem(f"= {grid_fee.fee_bound('SEK')}", "SEK") is None)


def c_months():
    return has("grid", {const.CONF_PEAK_TARIFF_MONTHS: "vinter"}, "invalid_peak_months")


def c_months_fmt():
    return grid_fee.valid_months_spec("Nov-Mar") and grid_fee.valid_months_spec("Jul")


def c_hours():
    return has("grid", {const.CONF_PEAK_TARIFF_HOURS: "dag"}, "invalid_peak_hours")


def c_hours_fmt():
    return dhw_schedule.is_valid_spec("07:00-19:00")


def c_partload():
    lim = tm.partload_derate_limit
    hit = cf._partload_errors({const.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: 0.45, const.CONF_HEAT_PUMP_MIN_POWER: 1.0, const.CONF_HEAT_PUMP_MAX_POWER: 5.0}, {})
    return bool(hit) and abs(lim(1.0, 5.0) - 4 / 9) < 1e-9


def c_partload_num():
    lim = tm.partload_derate_limit
    return abs(lim(1, 5) - 4 / (4 + 5)) < 1e-9 and f"{lim(1, 5):.2f}" == "0.44" and abs(lim(4, 5) - 1 / 6) < 1e-9 and f"{lim(4, 5):.2f}" == "0.17"


def c_curve_direct():
    return errs("building", {const.CONF_FLOW_CURVE_COP_ENABLED: True}, {const.CONF_MIXING_VALVE_MODE: "smart_write"}).get(const.CONF_FLOW_CURVE_COP_ENABLED) == "flow_curve_needs_direct_plant"


def c_curve_label():
    return SV["selector"]["mixing_valve_mode"]["options"]["none"] == "Ingen shuntventil" and not has("building", {const.CONF_FLOW_CURVE_COP_ENABLED: True}, "flow_curve_needs_direct_plant", {const.CONF_MIXING_VALVE_MODE: "none"})


def c_day_sel():
    return dhw_schedule.day_spec_problem("weekdays 06:00-08:30") == "dhw_windows_day_selector" and dhw_schedule.day_spec_problem("06:00-08:30") is None


def c_day_sel_main():
    sec = next(v for k, v in cf._page_schema("hot_water", {const.CONF_DHW_WINDOWS_BY_DAY: True}, FakeHass()).schema.items() if str(k) == "schedule")
    order = [str(k) for k in sec.schema.schema]
    return (dhw_schedule.spec_problem("weekdays 06:00-08:30") is None
            and order.index(const.CONF_DHW_WINDOWS) < order.index(const.CONF_DHW_WINDOWS_BY_DAY))


def c_combi():
    good = {const.CONF_DHW_COMBI_TANK_ENABLED: True, const.CONF_MIXING_VALVE_MODE: "smart_write", const.CONF_BUFFER_TANK_VOLUME: 100.0, const.CONF_DHW_ENABLED: True}
    a = lambda **k: tm.ThermalParameters.from_config({**good, **k}).combi_tank_active
    coil = {const.CONF_DHW_WOOD_COIL_ENABLED: True, const.CONF_WOOD_FURNACE_ENABLED: True, const.CONF_TWO_ZONE_MODE: "on",
            const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.w", const.CONF_TOPOLOGY_LAYOUT: const.TOPOLOGY_TWO_TANK_4WAY}
    assert tm.ThermalParameters.from_config({**good, **coil}).dhw_coil_active
    return (a() and not a(**{const.CONF_MIXING_VALVE_MODE: "none"}) and not a(**{const.CONF_BUFFER_TANK_VOLUME: 99.0})
            and not a(**{const.CONF_DHW_ENABLED: False}) and not a(**coil))


def _reading(value, lo, hi, kind_=None):
    st = FakeState(value, attributes={"min": lo, "max": hi})
    data = {const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.a"}
    if kind_:
        data[const.CONF_HEAT_CURVE_TARGET_KIND] = kind_
    return run(cf._heat_curve_errors(FakeHass({"number.a": st}), data, {}))


def c_not_offset():
    return "heat_curve_not_offset" in _reading("30", 20, 60).values() and _reading("0", -5, 5) == {}


def c_unreadable():
    return "heat_curve_unreadable" in _reading("unavailable", -5, 5, cf.HEAT_CURVE_KIND_PERSISTENT).values()


def c_outside_own():
    return "heat_curve_out_of_range" in _reading("30", -5, 5, cf.HEAT_CURVE_KIND_PERSISTENT).values()


def c_rooms():
    f = lambda n: run(cf._room_list_errors(None, {const.CONF_ROOM_TEMPERATURE_ENTITIES: ["s"] * n}, {}))
    return f(32) == {} and "too_many_rooms" in f(33).values()


def c_faults():
    f = lambda n: run(cf._fault_text_errors(None, {const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["s"] * n}, {}))
    return f(4) == {} and "too_many_fault_text_entities" in f(5).values()


HY = {const.CONF_HYBRID_SOURCE_ENABLED: True}
VALVE = {**HY, const.CONF_MIXING_VALVE_MODE: "smart_write"}


def c_hy_valve():
    return hybrid_source.refusal({**HY, const.CONF_MIXING_VALVE_MODE: "none"}) == "hybrid_needs_valve" and hybrid_source.refusal(VALVE) is None


def c_hy_slab():
    return hybrid_source.refusal({**VALVE, const.CONF_TWO_ZONE_MODE: "on", const.CONF_TOPOLOGY_LAYOUT: const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB}) == "hybrid_direct_slab"


def c_hy_two():
    cfg = {**VALVE, const.CONF_TWO_ZONE_MODE: "on", const.CONF_TOPOLOGY_LAYOUT: const.TOPOLOGY_TWO_TANK_4WAY,
           const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.w", const.CONF_WOOD_FURNACE_ENABLED: True}
    return hybrid_source.refusal(cfg) == "hybrid_two_tank"


def c_hy_shunt():
    return hybrid_source.refusal({**VALVE, const.CONF_TOPOLOGY_LAYOUT: const.TOPOLOGY_SLAB_SHUNT}) == "hybrid_slab_shunt"


def c_hy_wood():
    return hybrid_source.refusal({**VALVE, const.CONF_WOOD_FURNACE_ENABLED: True}) == "hybrid_with_wood"


def c_room_input():
    r = room_source.refusal({"room_source_a_kind": "masonry"})
    return "room_source_needs_input" in r.values() and not room_source.refusal({"room_source_a_kind": "masonry", "room_source_a_flag_entity": "binary_sensor.f"})


def c_room_shared():
    r = room_source.refusal({"room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.s",
                             "room_source_b_kind": "stove", "room_source_b_surface_entity": "sensor.s"})
    return "room_source_entity_shared" in r.values()


def c_no_setting():
    f = opt_flow()
    r = run(f.async_step_find_setting({settings_index.FIND_FIELD: "qqqzzzxxx"}))
    return settings_index._NO_MATCH in (r.get("errors") or {}).values()


def c_pv_many():
    f = lambda n: run(pv_forecast.save_errors(None, ["sensor.a"] * n))
    return f(8) == {} and "too_many_pv_forecast_entities" in f(9).values()


def pv(attrs):
    return run(pv_forecast.save_errors(FakeHass({"sensor.a": FakeState("1", attributes=attrs)}), ["sensor.a"])).get(const.CONF_PV_FORECAST_ENTITIES)


ROWS = [{"period_start": NOW.isoformat(), "pv_estimate": 1.0}]


def c_pv_unreadable():
    names = {n for n, _ in pv_forecast.PV_FORECAST_SPELLING}
    return pv({}) == "pv_forecast_unreadable" and names == {"forecast", "detailedForecast", "detailedHourly", "watts"}


def c_pv_state_only():
    return pv({"unit_of_measurement": "W"}) == "pv_forecast_unreadable"


SER = {"forecast": [{"start": NOW.isoformat(), "end": (NOW + timedelta(hours=1)).isoformat(), "value": 1.0}]}


def c_pv_no_unit():
    """A sample series in Wh -- a unit the text itself lists -- is told its unit is not recognised."""
    assert pv(SER) == "pv_forecast_no_unit"
    return pv({**SER, "forecast_unit": "Wh", "forecast_kind": "sample"}) != "pv_forecast_no_unit"


def c_pv_set_unit():
    return all(pv({**SER, k: "kW"}) is None for k in ("forecast_unit", "unit_of_measurement"))


def c_no_source():
    return assistant_flow.assistant_source({}, None)[2] == "assistant_no_source"


def c_reset_done():
    hass, e, co = coordinator()
    done = run(C.async_factory_reset(co, const.FACTORY_RESET_SCOPES[2]))
    return done is True


def c_reset_reload():
    hass, e, co = coordinator()
    run(C.async_factory_reset(co, const.FACTORY_RESET_SCOPES[2]))
    return hass.config_entries.unloaded == [e.entry_id] and hass.config_entries.set_up == [e.entry_id]


def c_reset_undo():
    hass, e, co = coordinator()
    run(C.async_factory_reset(co, const.FACTORY_RESET_SCOPES[2]))
    name = SV["services"]["restore_learned_snapshot"]["name"]
    return name == "Återställ inlärd ögonblicksbild" and "before_reset" in (co._snapshot_ring.undo_target() or {})


def c_reset_not_loaded():
    f = opt_flow()
    r = run(f.async_step_factory_reset({"confirm": True, "scope": "x"}))
    return r["reason"] == "factory_reset_not_loaded"


def c_reset_not_applied():
    f = opt_flow()
    hass, e, co = coordinator()

    async def no(eid):
        return False
    hass.config_entries.async_unload = no
    type(f)._entry = property(lambda s: e)
    before = (dict(e.data), dict(e.options))
    try:
        r = run(f.async_step_factory_reset({"confirm": True, "scope": const.FACTORY_RESET_SCOPES[2]}))
    finally:
        del type(f)._entry
    return r["reason"] == "factory_reset_not_applied" and (dict(e.data), dict(e.options)) == before


def P(f, *a, **k):
    return functools.partial(f, *a, **k)


def T(fn, note):
    return (lambda: bool(fn()), note)


CHECKS = {
    "205e34d0fb": T(c_bad_token, "config_flow.async_step_user/validate_tibber_token: 401 -> invalid_tibber_token"),
    "4282315e3e": T(c_cannot_connect, "validate_tibber_token: connect error -> cannot_connect"),
    "f80532a726": T(c_windows_invalid, "dhw_schedule.spec_problem via hot_water step"),
    "f613f36083": T(c_windows_format, "parse_windows reads the two-range comma example"),
    "59e98950ee": T(c_dhw_short, "spec_problem: 14 min refused, 15 accepted"),
    "a9f3374413": T(c_dhw_step, "time_step_minutes=15; binding_windows opens 06:05 at 06:00"),
    "205da7cbfe": T(c_silent_short, "grid_connection step: 14 min -> silent_mode_window_too_short"),
    "b91994dfeb": T(c_silent_step, "silent_mode.compose: 06:01-06:10 caps no step"),
    "58844a82df": T(c_fraction, "_silent_schedule_errors: 1.0 refused, 0.99 not; compose caps nothing at 1.0"),
    "6bc3e9e981": T(c_under_floor, "silent_mode.no_level_left: on_off only, 0.6x5=3.0 < 3.5 (below 0.6, reachable only by service, the ceiling is floored at 0.6 x max)"),
    "edd1285dee": T(c_dhw_min, "_dhw_min_too_close: setpoint-5 allowed, above refused"),
    "c23ba90d2f": T(c_min_above, "comfort_band.errors"),
    "7ebd1706fc": T(c_max_below, "comfort_band.errors"),
    "2e421a6a33": T(c_night, "comfort_band.errors"),
    "bf9d15ecaf": T(c_day_empty_text, "comfort_band.violations refuses start>=end, so start==end (6/6) gets 'ends before it starts'; EN says 'at or before'"),
    "177970f27b": T(c_outside, "comfort_band.violations day/night outside band"),
    "88b05d4bec": T(c_power, "_power_errors"),
    "3c3c726efe": T(c_stored_range, "assistant_flow._recheck_kept_errors: 1.3 within 0-10 (off step 0.5) returns stored_value_out_of_range"),
    "6d0ecb4c45": T(c_stored_range, "same path: nothing widened and the review page does not save (assistant_flow._recheck_kept_errors)"),
    "9943afc180": T(c_token_required, "async_step_user"),
    "de7168e1a9": T(c_price_entity_required, "async_step_user"),
    "ca52df2ede": T(c_flow_two_zone, "_plumbing_errors on one zone; selector labels match; flow_target_for_indoor"),
    "b6a00393f0": T(c_prefill_unreadable, "async_step_device_prefill, unreadable device"),
    "f9a4815794": T(c_prefill_cause, "async_step_device_prefill: mapped device with values but no suggestion (or below qualifies()) gets prefill_device_unreadable"),
    "cd5f03751d": T(c_prefill_skip, "empty device -> finish_setup; menu label and prefix row"),
    "bdcd328a24": T(c_curve_in_use, "_written_entity_collision, five keys"),
    "45517e6e29": T(c_scen_required, "scenario_offer.validate_entity_selection"),
    "9629a8705d": T(c_scen_not_price, "validate_entity_selection external, hypothetical False"),
    "7581a313d4": T(c_scen_currency, "EUR vs SEK factor 1.0 refused, 11 accepted"),
    "1c90d0c84b": T(c_scen_number, "scenario_offer._finite_field"),
    "aae493600f": T(c_bad_format, "async_step_assistant_setup: well-formed hpo-suggest/1 reply with only refused keys gets assistant_bad_format"),
    "dc416119e6": T(c_assist_back, "empty reply -> finish_setup"),
    "c300addd4a": T(c_too_many, "parse_setup_answer: 13 refused, 12 ok"),
    "cc241acb04": T(c_ai_unavailable, "async_answer_from_ai_task: vol.Invalid with a capable entity present -> 'unavailable'"),
    "7c33bc92ac": T(c_ai_failed, "AI_TASK_TIMEOUT_SECONDS=60; failure -> failed"),
    "e4a19a9202": T(c_already, "async_step_user_sensors duplicate -> already_configured"),
    "463734ca49": T(c_reauth, "async_step_reauth_confirm reloads with new token"),
    "7e3142f565": T(c_reconf, "_async_save_reconfigure reloads"),
    "7063f5e696": T(c_not_found, "services._loaded_entries"),
    "0e289969d6": T(c_not_loaded, "services._loaded_entries"),
    "6860e3ad69": T(c_none_loaded, "services._loaded_entries"),
    "903739a1c5": T(c_no_hot_water, "_refuse_presence_without_tank"),
    "76fd2caab3": T(c_set_dhw_min, "handle_set_thermal_params: ceiling 45 at setpoint 50"),
    "5c98f8be44": T(c_house_field, "_refuse_house_fields_on_two_zones"),
    "3afd90ce9b": T(c_house_alt, "schema keys, thermal_model_zones heat-loss rows, menu label"),
    "c07f83e01d": T(c_zone_field, "_refuse_zone_fields_on_one_zone"),
    "b20576dc0b": T(c_zone_alt, "schema keys; two_zone_mode on thermal_model_zones page"),
    "8dcbb9c35b": T(c_assign_word, "handle_assign_entity: missing ENTITY; sv says 'Enheten' (device) instead of 'Entiteten'"),
    "dfe2fe5cbe": T(c_assign_domain_word, "handle_assign_entity: '{domain}-enhet' calls an entity a device; should be '{domain}-entitet'"),
    "6d5638b054": T(c_exchanger, "_refuse_plumbing/dhw_answers_refused"),
    "76442f45a2": T(c_plumbing, "_refuse_plumbing: two_tank_4way only"),
    "21e6cedb05": T(c_unsupported, "handle_apply_topology"),
    "5b1bb244f4": T(P(win, "8h-9h", "invalid_time"), "parse_windows reason invalid_time"),
    "1b7a4176c4": T(P(win, "06:60-07:00", "invalid_minute"), "parse_windows: minute>=60"),
    "d69ca3de5e": T(c_w_hour, "24:30/25:00 refused, 24:00 accepted"),
    "b4bb788fcc": T(P(win, "weekdays", "selector_without_range"), "parse_windows"),
    "d3511d557f": T(P(win, "0600", "invalid_range"), "parse_windows"),
    "64dda720ed": T(P(win, "06:00-06:00", "empty_range"), "parse_windows"),
    "38b8a3ee75": T(P(c_cb, {const.CONF_MIN_TEMP: 22.0, const.CONF_TARGET_TEMP: 21.0}, "min_above_target", {"minimum": "22", "target": "21"}), "comfort_band.violations"),
    "20d643b8e8": T(c_count, "comfort_band.numbers count"),
    "0a1d72a33b": T(P(c_cb, {const.CONF_MAX_TEMP: 20.0, const.CONF_TARGET_TEMP: 21.0}, "max_below_target", {"maximum": "20", "target": "21"}), "comfort_band.violations"),
    "cabcad8ff3": T(P(c_cb, {const.CONF_COMFORT_TEMP_NIGHT: 22.0, const.CONF_COMFORT_TEMP_DAY: 21.0}, "night_above_day", {"night": "22", "day": "21"}), "comfort_band.violations"),
    "df638c0097": T(P(c_cb, {const.CONF_DAY_START_HOUR: 7, const.CONF_DAY_END_HOUR: 6}, "day_window_empty", {"start": "7", "end": "6"}), "comfort_band.violations"),
    "00b7b0df19": T(P(c_cb, {const.CONF_MIN_TEMP: 19.0, const.CONF_MAX_TEMP: 23.0, const.CONF_COMFORT_TEMP_DAY: 24.0}, "day_outside_band", {"value": "24", "minimum": "19", "maximum": "23"}), "comfort_band variant day"),
    "e119f637bb": T(P(c_cb, {const.CONF_MIN_TEMP: 19.0, const.CONF_MAX_TEMP: 23.0, const.CONF_COMFORT_TEMP_NIGHT: 18.0}, "night_outside_band", {"value": "18", "minimum": "19", "maximum": "23"}), "comfort_band variant night"),
    "3a87af186d": T(c_expires, "handle_apply_manual_plan"),
    "4ce3bd8c17": T(c_return_time, "handle_set_away"),
    "102c55ec86": T(c_boost_len, "_boost_minutes: 15..480"),
    "34fbf4b3e8": T(c_boost_all, "_refuse_block_shape"),
    "f83c68ed75": T(c_block_len, "_refuse_block_shape; BOOST_HOURS=2"),
    "28ad6355be": T(c_boost_tank, "handle_set_boost"),
    "5264e4529d": T(P(mp, "x", "slots_not_a_list"), "manual_plan.build_override"),
    "c24c98e9ac": T(P(mp, [{"start": iso(1)}], "invalid_slot"), "build_override"),
    "b3d0026194": T(P(mp, [{"start": "x", "end": "y"}], "invalid_datetime"), "build_override"),
    "81434d64a8": T(P(mp, [{"start": iso(2), "end": iso(2)}], "end_not_after_start"), "build_override"),
    "e4b1e330dd": T(P(mp, [{"start": iso(1), "end": iso(3)}, {"start": iso(2), "end": iso(4)}], "slots_overlap"), "build_override"),
    "464d7a923d": T(P(mp, None, "expiry_not_future", NOW), "build_override"),
    "a9dce0f812": T(c_beyond, "MANUAL_PLAN_WINDOW_HOURS=20"),
    "9aace0b78b": T(c_no_prices, "SRC: len(prices)<4; price failure -> run_optimization_no_prices"),
    "c7356593aa": T(c_reset_refused, "handle_factory_reset with unload refused: settings same, one snapshot"),
    "e67aaaebb9": T(c_solve_failed, "async_optimize_now: tibber_auth_failed (refused token) maps to solve_failed -> 'the solver failed' although nothing was solved"),
    "2396146955": T(c_sim_no_plan, "async_simulate no_plan"),
    "a4ed78aade": T(c_sim_no_prices, "SRC: <4 in async_simulate; refusal key"),
    "af26beb6f4": T(c_wood_slots, "wood_fuel._wood_slots_error"),
    "506b566f3f": T(c_wood_ready, "_wood_override_fuel: efficiency 10..95, price>0"),
    "22c43e7b84": T(c_diag, "handle_diagnose_interval"),
    "b372b6d123": T(c_sysid_disabled, "button press; option label on learning page"),
    "9955f3885e": T(c_running, "sysid.arm_refusal running"),
    "a4049a288e": T(c_sweep_noflow, "armable sweep without probe install"),
    "519eecd55f": T(c_sweep_narrow, "armable: too few sweep levels"),
    "4a2d26d114": T(c_slab, "slab_mode_identifiability"),
    "1a55221e7d": T(c_cannot_arm, "arm_refusal fallback"),
    "7c0d86feb3": T(c_converged_noflow, "armable converged, no probe"),
    "531b276ccf": T(c_recent_noflow, "armable fit_recent, no probe"),
    "704508f5b9": T(c_conv_probe, "armable converged + probe recent"),
    "9db274ab59": T(c_both_recent, "armable fit+probe recent"),
    "891efcaa63": T(c_sim_failed, "_simulate_refused fallback"),
    "15c7aa5c25": T(c_no_snapshot, "handle_restore_snapshot: factory-reset undo point exists but unload refused -> restore_learned_snapshot_no_snapshot ('no snapshot qualifies')"),
    "f522a5f04e": T(c_no_refit, "REFIT_SETTLED_DAYS=3; restart_advice offers no refit without ring.alarmed"),
    "9dba667942": T(c_worker_timeout, "_await_optimize timeout"),
    "81195f5902": T(c_worker_unusable, "_await_optimize fallback cap"),
    "508a32d1b3": T(c_update_failed, "_raise_update_failed via _fail_update_held"),
    "60d6b12b5f": T(c_auth, "pull_prices 401 -> reauth flow started"),
    "20b3498b7b": T(c_raw, "RAW PriceFailure -> tibber_fetch_failed{error}"),
    "1a93b2f6bc": T(c_no_token, "pull_prices NO_TOKEN"),
    "197e5d8122": T(c_http, "pull_prices 500"),
    "07020d7c92": T(c_noprices, "pull_prices NO_PRICES"),
    "553017c733": T(c_nohomes, "pull_prices NO_HOMES"),
    "a58aa8e9e1": T(c_network, "fetch_error NETWORK"),
    "1100006ab2": T(c_empty, "pull_prices ENTITY_EMPTY"),
    "6048c96497": T(c_noseries, "pull_prices ENTITY_NO_SERIES"),
    "7b02927d79": T(c_debug, "debugger.async_command stop"),
    "52aab9b943": T(P(overlap, "hot_water", dhw="07:00-09:00"), "_refuse_quiet"),
    "01e6db5ff6": T(P(overlap, "silent", silent="07:00-09:00"), "_refuse_quiet"),
    "dc69e7744d": T(c_entry_required, "_assistant_target_entry"),
    "e85c154c92": T(c_brief, "_entry_brief"),
    "6f404bea53": T(c_one_source, "handle_suggest_settings"),
    "ccad7b9e32": T(c_freq, "_metering_errors"),
    "20302152d9": T(c_freq_observe, "_metering_errors: sensor alone only in observe"),
    "ca09d38cac": T(c_flow_probes, "flow_meter.needs_probes"),
    "59d604fc28": T(c_flow_page, "probe rows are on entities_pump"),
    "1457719d09": T(c_cop_entity, "flow_meter.cop_entity_needs_power"),
    "c630fa4725": T(c_house_probes, "house_meter_refusal"),
    "4cc6499b12": T(c_house_slab, "house_meter_refusal direct slab"),
    "6c39ac9bdb": T(c_disinf, "_disinfection_errors"),
    "1bcec2ed1b": T(c_disinf_above, "switch row above mode row; observe label"),
    "9d3b0d8fa5": T(P(fee, "abc", "invalid_grid_fee_rules"), "grid_fee.spec_problem"),
    "288a73fda9": T(c_fee_example, "parse_rules example with Swedish days"),
    "4ed2b52476": T(P(cm, "a b", "cop_map_invalid"), "cop_law.map_errors"),
    "f943dbd603": T(c_cop_sep, "parse_map separators"),
    "2312e8cbd1": T(P(cm, "0 5\n35 3", "cop_map_ragged"), "map_errors ragged"),
    "542cf75e7b": T(c_points, "2..16 points on both axes"),
    "59e989eaa6": T(c_order, "strictly increasing"),
    "b6fec1e677": T(c_out_range, "-40..40"),
    "80a6a366f4": T(c_sup_range, "20..80"),
    "37ff995f6c": T(c_cop_range, "1..10"),
    "cc6e9cd02f": T(P(fee, "= -1", "grid_fee_rules_negative"), "spec_problem negative"),
    "ecd3ec6425": T(P(fee, "= -1", "grid_fee_rules_negative"), "negative refused, zero allowed (spec_problem)"),
    "ebc15a5deb": T(c_fee_impl, "spec_problem above fee_bound"),
    "deb56ea416": T(c_months, "_peak_tariff_errors months"),
    "e1770647a5": T(c_months_fmt, "valid_months_spec"),
    "61c570200d": T(c_hours, "_peak_tariff_errors hours"),
    "0f650d5761": T(c_hours_fmt, "is_valid_spec"),
    "4a7d7f82bb": T(c_partload, "_partload_errors"),
    "f77a1d83d7": T(c_partload_num, "partload_derate_limit 0.444 and 0.167"),
    "b2123aa8a9": T(c_curve_direct, "_plumbing_errors throttling valve"),
    "f63f1bdec7": T(c_curve_direct, "refused behind a throttling valve"),
    "07469b42e0": T(c_curve_label, "label 'Ingen shuntventil' accepts"),
    "858297d570": T(c_day_sel, "day_spec_problem"),
    "234aff0da9": T(c_day_sel_main, "main field accepts selectors and is above day fields"),
    "906ef47e96": T(c_combi, "ThermalParameters.combi_tank_active: valve, >=100 L, DHW, no coil"),
    "3eddae33cc": T(c_not_offset, "_heat_curve_errors"),
    "b6fdfc05ca": T(c_unreadable, "_heat_curve_errors persistent"),
    "6fca0768f6": T(c_outside_own, "_heat_curve_errors persistent"),
    "5b6bd3e826": T(c_rooms, "32 ok, 33 refused"),
    "178e883e15": T(c_faults, "4 ok, 5 refused"),
    "814b77a399": T(c_hy_valve, "hybrid_source.refusal"),
    "c91f08c6fd": T(c_hy_slab, "hybrid_source.refusal"),
    "fbc61bce09": T(c_hy_two, "hybrid_source.refusal"),
    "4ab1371133": T(c_hy_shunt, "hybrid_source.refusal"),
    "81ee7b1fcd": T(c_hy_wood, "hybrid_source.refusal"),
    "17acbf0b9c": T(c_room_input, "room_source.refusal"),
    "65b8f7a7ee": T(c_room_shared, "room_source.refusal shared"),
    "ab5e67f1be": T(c_no_setting, "find_setting step"),
    "5a4c30d47f": T(c_pv_many, "pv_forecast.save_errors: 8 ok, 9 refused"),
    "f29f75130d": T(c_pv_unreadable, "save_errors; PV_FORECAST_SPELLING names"),
    "3b7fc0672d": T(c_pv_state_only, "state-only sensor refused"),
    "c7729de85e": T(c_pv_no_unit, "pv_forecast._unit_scale: Wh/kWh/MWh only for forecast_kind=period; a sample series in Wh gets pv_forecast_no_unit (narrow path)"),
    "6910c09c61": T(c_pv_set_unit, "forecast_unit / unit_of_measurement honoured"),
    "d6a715ae6a": T(c_no_source, "assistant_source"),
    "5173b026a4": T(c_reset_done, "async_factory_reset True"),
    "f6c82eb4eb": T(c_reset_reload, "unload then setup"),
    "3d05192e7e": T(c_reset_undo, "undo_target is the reset point; service name"),
    "07697048a9": T(c_reset_not_loaded, "async_step_factory_reset without runtime_data"),
    "7f95b3c6c7": T(c_reset_not_applied, "unload refused: settings unchanged (an undo snapshot is still saved)"),
}

UNVERIFIABLE = {}

_I = "instruction"
NO_CLAIM = {h: _I for h in (
    "8d9c4c6c53", "4eb82b8087", "2ea3cfa562", "42f5eecb62", "944d02b3b3", "01978cbf0e", "7f16a72454", "4c0b6f053c",
    "ef7bd04bdd", "706c6c1e14", "14d8c5407f", "398a8a8642", "9cec79f368", "5a9fefd97c", "855811d58a", "0eb4317a16",
    "c89453db0d", "1286345ad9", "c9a9680d93", "3a480cb2cf", "10c4205bd0", "87e19f5bef")}
