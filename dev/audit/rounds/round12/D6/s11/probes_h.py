"""D6-s11 list H: config/options flow errors and aborts, and service exceptions, against production.

Command (from the export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_h.py
Expected: one PROBE line per claim group; HOLDS where the Norwegian sentence matches the code.
Baseline: 3b7bae2f. Machine: 4-CPU Linux container.
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from probe_lib import probe, main

import asyncio, copy, inspect, json, math, re
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from harness import FakeEntry, FakeHass, FakeState, FakeServiceCall
from heatpump_optimizer import (assistant, assistant_flow, boost, comfort_band, config_flow, const, cop_law,
                                coordinator as co, dhw_schedule as ds, flow_meter, grid_fee, heat_curve,
                                hybrid_source, manual_plan, plan_step, price_model, pv_forecast, quiet_windows,
                                room_source, rooms, services, silent_mode, snapshots, sysid, wood_fuel)
from heatpump_optimizer import prefill_offer, scenario_offer, process_plant, thermal_model as tm
from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError

PKG = os.path.dirname(config_flow.__file__)
NB = json.load(open(os.path.join(PKG, "translations", "nb.json")))
OF = config_flow.HeatPumpOptimizerOptionsFlow
UTC = timezone.utc
run = asyncio.run


def msg(key, ph=None):
    return NB["exceptions"][key]["message"].format(**(ph or {}))


def labels(flow, step):
    s = NB[flow]["step"][step]
    out = dict(s.get("data", {}))
    for sec in s.get("sections", {}).values():
        out.update(sec.get("data", {}))
    return out


def cflow(data=None, hass=None):
    f = config_flow.HeatPumpOptimizerConfigFlow()
    f.hass = hass or FakeHass()
    f._data.update(data or {})
    return f


def oflow(options=None, hass=None, data=None):
    f = OF(FakeEntry(data=data or {}, options=options or {}))
    f.hass = hass or FakeHass()
    return f


class _Resp:
    def __init__(self, status): self.status = status
    async def json(self): return {"data": {}}
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False


class _Session:
    def __init__(self, status): self.status = status
    def post(self, *a, **k): return _Resp(self.status)


def token_errors(status):
    with patch.object(config_flow, "async_get_clientsession", lambda h: _Session(status)):
        c = run(cflow().async_step_user({const.CONF_TIBBER_TOKEN: "x"}))["errors"]
        o = run(oflow()._entities_errors({const.CONF_TIBBER_TOKEN: "x"}, {}))
    return c, o


@probe
def token_rejected():
    r = [token_errors(s) for s in (401, 403)]
    ok = all(set(d.values()) == {"invalid_tibber_token"} for p in r for d in p)
    return ok, r


@probe
def token_unreachable():
    c, o = token_errors(500)
    return set(c.values()) == set(o.values()) == {"cannot_connect"}, (c, o)


@probe
def token_required():
    c = run(cflow().async_step_user({}))["errors"]
    o = run(oflow()._entities_errors({}, {}))
    e = run(oflow()._entities_errors({}, {const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_PRICE_ENTITY: "sensor.p"}))
    return set(c.values()) == set(o.values()) == {"tibber_token_required"} and not e, (c, o, e)


@probe
def price_entity_required():
    s = {const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY}
    c = run(cflow().async_step_user(dict(s)))["errors"]
    o = run(oflow()._entities_errors(dict(s), {}))
    return set(c.values()) == set(o.values()) == {"price_entity_required"}, (c, o)


@probe
def dhw_grammar():
    good = ds.spec_problem("06:00-08:30, 17:00-22:00")
    bad = ds.spec_problem("6pm-8pm")
    o = run(oflow()._hot_water_errors({const.CONF_DHW_WINDOWS: "6pm-8pm"}, {}))
    return good is None and bad == "invalid_dhw_windows" and o == {const.CONF_DHW_WINDOWS: bad}, (good, bad, o)


@probe
def dhw_min_window():
    short, ok = ds.spec_problem("06:00-06:14"), ds.spec_problem("06:00-06:15")
    ph = config_flow._WINDOW_PLACEHOLDERS["min_window_minutes"]
    return (short == "dhw_window_too_short" and ok is None and ph == "15" and plan_step.PLAN_STEP_MINUTES == 15), (short, ok, ph)


@probe
def dhw_short_binds_whole_step():
    bad, seen = [], {}
    for start in range(360, 390):
        for length in range(1, 15):
            w = [(start / 60.0, (start + length) / 60.0)]
            n = sum(ds.hour_in_windows(h / 4, ds.binding_windows(w)) for h in range(96))
            if n < 1 or n * 15 <= length:
                bad.append((start, length, n))
            seen[n] = seen.get(n, 0) + 1
    return not bad, f"all 1-14 min frames over 30 start minutes bind {sorted(seen)} whole step(s), none bind 0 or less than typed"


@probe
def silent_short_can_miss():
    spec = "06:01-06:14"
    start = datetime(2026, 1, 5, tzinfo=UTC)
    c = silent_mode.caps(start, 96, 0.25, ds.parse_windows(spec), 0.5, 5.0)
    err = run(oflow()._silent_window_errors({const.CONF_SILENT_MODE_WINDOWS: spec}, {}))
    return c is None and err == {const.CONF_SILENT_MODE_WINDOWS: "silent_mode_window_too_short"}, (c, err)


@probe
def silent_uncapped():
    saved = {const.CONF_SILENT_MODE_WINDOWS: "22:00-06:00", const.CONF_SILENT_MODE_FRACTION: 1.0}
    e = config_flow._prefill_errors(saved, {})
    c = silent_mode.caps(datetime(2026, 1, 5, tzinfo=UTC), 96, 0.25, ds.parse_windows("22:00-06:00"), 1.0, 5.0)
    return e == {const.CONF_SILENT_MODE_FRACTION: "silent_mode_fraction_uncapped"} and c is None, (e, c)


@probe
def silent_floor():
    cfg = {const.CONF_SILENT_MODE_WINDOWS: "22:00-06:00", const.CONF_SILENT_MODE_FRACTION: 0.3,
           const.CONF_HEAT_PUMP_MAX_POWER: 5.0, const.CONF_HEAT_PUMP_MIN_POWER: 2.0,
           const.CONF_COMPRESSOR_MODULATION: "on_off"}
    claimed = 0.3 * 5.0 < 2.0
    got = silent_mode.no_level_left(cfg)
    raised = silent_mode.no_level_left({**cfg, const.CONF_SILENT_MODE_FRACTION: 0.55, const.CONF_HEAT_PUMP_MIN_POWER: 3.5})
    before = silent_mode.no_level_left({**cfg, const.CONF_HEAT_PUMP_MIN_POWER: 3.5})
    return got == claimed, (f"fraction 0.3 x max 5 = 1.5 kW < min 2.0 but refused={got}; ceiling_kw={silent_mode.ceiling_kw(0.3, 5.0)} "
                            f"(floor fraction {const.CAPACITY_FLOOR_FRACTION}); min 3.5: fraction 0.3 refused={before}, raised to 0.55 refused={raised}")


@probe
def dhw_margin():
    cur = {const.CONF_DHW_SETPOINT: 50.0}
    at = config_flow._dhw_min_too_close({const.CONF_DHW_MIN_TEMP: 45.0}, cur)
    over = config_flow._dhw_min_too_close({const.CONF_DHW_MIN_TEMP: 45.1}, cur)
    return (not at) and over and const.DHW_MIN_TEMP_SETPOINT_MARGIN == 5.0, (at, over)


def band(**kw):
    base = {const.CONF_TARGET_TEMP: 21, const.CONF_MIN_TEMP: 19, const.CONF_MAX_TEMP: 23,
            const.CONF_COMFORT_TEMP_DAY: 21, const.CONF_COMFORT_TEMP_NIGHT: 20,
            const.CONF_DAY_START_HOUR: 7, const.CONF_DAY_END_HOUR: 22}
    base.update({getattr(const, k): v for k, v in kw.items()})
    return comfort_band.errors(base, {})


@probe
def band_rules():
    r = {"min": band(CONF_MIN_TEMP=22), "max": band(CONF_MAX_TEMP=20), "night": band(CONF_COMFORT_TEMP_NIGHT=22),
         "day_empty": band(CONF_DAY_END_HOUR=7), "outside": band(CONF_COMFORT_TEMP_DAY=24), "ok": band()}
    ok = ("min_above_target" in r["min"].values() and "max_below_target" in r["max"].values()
          and "night_above_day" in r["night"].values() and "day_window_empty" in r["day_empty"].values()
          and "comfort_outside_band" in r["outside"].values() and not r["ok"])
    flow = run(cflow().async_step_temperature({const.CONF_MIN_TEMP: 22, const.CONF_TARGET_TEMP: 21}))["errors"]
    return ok and "min_above_target" in flow.values(), r


@probe
def min_power_above_max():
    e = config_flow._power_errors({const.CONF_HEAT_PUMP_MIN_POWER: 6, const.CONF_HEAT_PUMP_MAX_POWER: 5}, {})
    f = config_flow._power_errors({const.CONF_HEAT_PUMP_MIN_POWER: 5, const.CONF_HEAT_PUMP_MAX_POWER: 5}, {})
    return list(e.values()) == ["min_power_above_max"] and not f, (e, f)


@probe
def stored_out_of_range():
    from homeassistant.helpers import selector
    import voluptuous as vol
    sel = selector.NumberSelector(selector.NumberSelectorConfig(min=0, max=10))
    schema = vol.Schema({vol.Optional("x", description={"suggested_value": 50}): sel})
    fitted, widened = config_flow._fit_stored_values(schema)
    saved = fitted({"x": 50})
    return widened == ["x"] and saved == {"x": 50}, (widened, saved)


@probe
def flow_target_two_zone():
    sub = {const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: "flow"}
    one = run(oflow()._plumbing_errors(sub, {}))
    two = run(oflow()._plumbing_errors(sub, {const.CONF_TWO_ZONE_MODE: "on"}))
    lab = NB["selector"]["mixing_valve_write_target_kind"]["options"]
    return (one.get(const.CONF_MIXING_VALVE_WRITE_TARGET_KIND) == "flow_target_needs_two_zone"
            and const.CONF_MIXING_VALVE_WRITE_TARGET_KIND not in two
            and lab == {"indoor": "Innetemperatur", "flow": "Turtemperatur"}), (one, two, lab)


def prefill_cflow(records, states, offer_empty=False):
    hass = FakeHass(states)
    f = cflow(hass=hass)
    with patch.object(config_flow, "_device_records", lambda h, d: records):
        return run(f.async_step_device_prefill({} if offer_empty else {config_flow._PREFILL_DEVICE: "d1"}))


@probe
def prefill_unreadable_triggers():
    c = prefill_cflow([], {})
    with patch.object(config_flow, "_device_records", lambda h, d: []):
        o = run(oflow().async_step_modbus_prefill({config_flow._PREFILL_DEVICE: "d1"}))
    return (c["errors"] == o["errors"] == {"base": "prefill_device_unreadable"}
            and prefill_offer.QUALIFYING_MINIMUM == 1), (c["errors"], o["errors"])


@probe
def prefill_empty_device_in_options():
    # nb (same text under options.error) says an empty device skips the pre-fill and continues setup
    o = run(oflow().async_step_modbus_prefill({}))
    c = prefill_cflow([], {}, offer_empty=True)
    skipped = o.get("step_id") != "modbus_prefill"
    title = NB["options"]["step"]["modbus_prefill"]["title"]
    same = NB["options"]["error"]["prefill_device_unreadable"] == NB["config"]["error"]["prefill_device_unreadable"]
    return skipped, (f"options flow, empty device: step={o.get('step_id')} keys={len(o['data_schema'].schema)} "
                     f"(prefix preview, not skipped); config flow step={c.get('step_id')}; same_text={same}; title={title}")


@probe
def curve_in_use():
    r = {}
    for k in config_flow._WRITTEN_ENTITY_KEYS:
        r[k] = config_flow._written_entity_collision({const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.x", k: "number.x"})
    want = {const.CONF_SPACE_SETPOINT_ENTITY, const.CONF_DHW_SETPOINT_ENTITY, const.CONF_MIXING_VALVE_WRITE_ENTITY,
            const.CONF_COMPRESSOR_FREQ_ENTITY, const.CONF_HEAT_PUMP_MODE_ENTITY}
    return set(r) == want and all(v == {"base": "heat_curve_entity_in_use"} for v in r.values()), list(r)


def scen(**kw):
    cfg = {const.CONF_SCENARIO_SAVINGS_ENABLED: True}
    cfg.update({getattr(const, k): v for k, v in kw.items()})
    return scenario_offer.validate_scenario_input(FakeHass(kw.get("states")), cfg, {})


@probe
def scenario_entity_required():
    r = {s: scen(CONF_SCENARIO_SOURCE=s, CONF_SCENARIO_CURRENCY_FACTOR=1.0) for s in (const.SCENARIO_SOURCE_EXTERNAL, "entity")}
    t = scen(CONF_SCENARIO_SOURCE=const.SCENARIO_SOURCE_TEMPLATE, CONF_SCENARIO_TEMPLATE=const.SCENARIO_TEMPLATE_FLAT,
             CONF_SCENARIO_FLAT_PRICE=1.0)
    return all("scenario_entity_required" in v.values() for v in r.values()) and not t, (r, t)


class _Reg:
    entities = {}
    def __init__(self, e): self.entities = e


class _E:
    def __init__(self, i, p): self.entity_id, self.platform = i, p


@probe
def scenario_not_price():
    with patch.object(scenario_offer.er, "async_get", lambda h: _Reg({"sensor.a": _E("sensor.a", "other")})):
        a = scenario_offer.validate_entity_selection(FakeHass({}), "sensor.a", const.SCENARIO_SOURCE_EXTERNAL, "NOK", 1.0)
    with patch.object(scenario_offer.er, "async_get", lambda h: _Reg({})):
        h = FakeHass({"sensor.b": FakeState("1", attributes={"hypothetical": False})})
        b = scenario_offer.validate_entity_selection(h, "sensor.b", const.SCENARIO_SOURCE_EXTERNAL, "NOK", 1.0)
    return set(a.values()) == set(b.values()) == {"scenario_entity_not_price"}, (a, b)


@probe
def scenario_currency():
    h = FakeHass({"sensor.c": FakeState("1", unit="EUR/kWh")})
    a = scenario_offer.validate_entity_selection(h, "sensor.c", "entity", "NOK", 1.0)
    b = scenario_offer.validate_entity_selection(h, "sensor.c", "entity", "NOK", 11.0)
    return list(a.values()) == ["scenario_currency_mismatch"] and not b, (a, b)


@probe
def scenario_number():
    a = scen(CONF_SCENARIO_SOURCE="template", CONF_SCENARIO_TEMPLATE=const.SCENARIO_TEMPLATE_FLAT, CONF_SCENARIO_FLAT_PRICE=float("inf"))
    b = scen(CONF_SCENARIO_SOURCE="template", CONF_SCENARIO_TEMPLATE=const.SCENARIO_TEMPLATE_FLAT, CONF_SCENARIO_FLAT_PRICE=-1)
    return set(a.values()) == set(b.values()) == {"scenario_invalid_number"}, (a, b)


def parse(text):
    class Cat:
        items = {}
        all_option_keys = marked_keys = frozenset()
    return assistant.parse_tuning_answer(text, Cat(), {}, lambda c: (False,) * 5)


@probe
def assistant_format():
    errs = [parse(t).error for t in ("hello", "[]", '{"format":"x"}')]
    keys = [assistant_flow._ERROR_KEYS.get(e, "assistant_bad_format") for e in errs]
    return all(errs) and set(keys) == {"assistant_bad_format"}, errs


@probe
def assistant_limit12():
    def reply(n):
        return json.dumps({"format": "hpo-suggest/1", "items": [{"key": f"k{i}", "value": 1, "reason": "r"} for i in range(n)]})
    a, b = parse(reply(12)), parse(reply(13))
    return a.error != "too-many-items" and b.error == "too-many-items", (a.error, b.error)


@probe
def assistant_empty_goes_back():
    s = run(cflow().async_step_assistant_setup({assistant.ANSWER_FIELD: ""}))
    o = oflow()
    src = inspect.getsource(assistant_flow.OptionsAssistantMixin.async_step_assistant)
    srcm = assistant_flow.assistant_source({assistant.ANSWER_FIELD: ""}, None)
    return s.get("type") is not None and s.get("step_id") == "finish_setup", (f"config: empty -> {s.get('step_id')}; "
            f"options flow raises {NB['options']['error']['assistant_bad_format'][-40:]!r} only on bad format; empty -> {srcm[2]}")


@probe
def ai_unavailable():
    async def go():
        try:
            await assistant_flow.async_answer_from_ai_task(FakeHass(), "ai_task.x", "p", ())
        except assistant_flow.AssistantTransportError as e:
            return e.kind
    k = run(go())
    return k == "unavailable" and assistant_flow.TRANSPORT_ERROR_KEYS[k] == "assistant_ai_task_unavailable", k


@probe
def ai_timeout60():
    src = inspect.getsource(assistant_flow.async_answer_from_ai_task)
    ok = assistant_flow.AI_TASK_TIMEOUT_SECONDS == 60 and "asyncio.timeout(AI_TASK_TIMEOUT_SECONDS)" in src
    return ok and assistant_flow.TRANSPORT_ERROR_KEYS["failed"] == "assistant_ai_task_failed", "source: timeout=%s" % assistant_flow.AI_TASK_TIMEOUT_SECONDS


@probe
def abort_already_configured():
    hass = FakeHass()
    data = {const.CONF_TIBBER_TOKEN: "t", const.CONF_WEATHER_ENTITY: "weather.a"}
    e = FakeEntry(data=data, unique_id=config_flow.entry_identity(data))
    hass.config_entries.entries.append(e)
    f = cflow(dict(data), hass)
    try:
        r = run(f.async_step_user_sensors({}))
    except Exception as ex:
        return "already_configured" in repr(ex) or "already_configured" in str(getattr(ex, "reason", "")), repr(ex)
    return r.get("reason") == "already_configured", r


@probe
def abort_reauth():
    hass = FakeHass()
    e = FakeEntry(data={const.CONF_TIBBER_TOKEN: "old"}, entry_id="e1")
    hass.config_entries.entries.append(e)
    f = cflow(hass=hass)
    f.context = {"entry_id": "e1"}
    with patch.object(config_flow, "async_get_clientsession", lambda h: _Session(200)):
        run(f.async_step_reauth(e.data))
        r = run(f.async_step_reauth_confirm({const.CONF_TIBBER_TOKEN: "new"}))
    tok = {**e.data, **e.options}[const.CONF_TIBBER_TOKEN]
    return r["reason"] == "reauth_successful" and hass.config_entries.reloaded == ["e1"] and tok == "new", (r["reason"], tok, hass.config_entries.reloaded)


@probe
def abort_reconfigure():
    hass = FakeHass()
    e = FakeEntry(data={const.CONF_TIBBER_TOKEN: "old"}, entry_id="e1")
    hass.config_entries.entries.append(e)
    f = cflow(hass=hass)
    f._reconfigure_entry = e
    r = run(f._async_save_reconfigure({const.CONF_TIBBER_TOKEN: "new"}))
    return r["reason"] == "reconfigure_successful" and hass.config_entries.reloaded == ["e1"], (r, hass.config_entries.reloaded)


class Coord:
    def __init__(self, cfg=None, tank=True, prices=None):
        self.effective_config = cfg or {}
        self.thermal_params = tm.ThermalParameters.from_config(self.effective_config)
        self._t = tank
        self.data = {}
    def configured_dhw_windows(self): return ""
    async def async_update_thermal_params(self, p): pass
    async def async_restore_learned_snapshot(self): return False


def shass(*coords, options=None):
    hass = FakeHass()
    for i, c in enumerate(coords):
        e = FakeEntry(data={}, options=options or {}, entry_id=f"e{i}")
        e.state = ConfigEntryState.LOADED
        e.runtime_data = c
        hass.config_entries.entries.append(e)
    return hass


def call(handler, hass, **data):
    async def go():
        try:
            return ("ok", await handler(hass, FakeServiceCall("d", "s", data)))
        except HomeAssistantError as e:
            return (getattr(e, "translation_key", None), getattr(e, "translation_placeholders", None) or {})
        except Exception as e:
            return ("EXC", repr(e))
    return run(go())


@probe
def entry_resolution():
    a = call(services.handle_clear_manual_plan, shass(), entry_id="nope")
    h = shass(Coord())
    h.config_entries.entries[0].state = ConfigEntryState.NOT_LOADED
    b = call(services.handle_clear_manual_plan, h, entry_id="e0")
    c = call(services.handle_clear_manual_plan, shass())
    r = [a[0], b[0], c[0]]
    texts = [msg(a[0], a[1]), msg(b[0], b[1])]
    return r == ["config_entry_not_found", "config_entry_not_loaded", "no_loaded_config_entry"], (r, texts)


@probe
def no_hot_water():
    with patch.object(services, "has_hot_water", lambda c: False):
        a = call(services.handle_set_thermal_params, shass(Coord()), dhw_tank_volume=200)
    b = call(services.handle_set_thermal_params, shass(Coord()), dhw_windows="")
    keys = sorted(services._HOT_WATER_PRESENCE_KEYS)
    return (a[0] == "set_thermal_params_no_hot_water" and a[1]["keys"] == "dhw_tank_volume"
            and "entry_id" in services.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema), (a, keys, msg(a[0], a[1]))


@probe
def deadband_service():
    r = call(services.handle_set_thermal_params, shass(Coord()), dhw_min_temperature=48, dhw_setpoint=50)
    s = call(services.handle_apply_schedule, shass(Coord()), dhw_min_temperature=48, dhw_setpoint=50)
    ok = r[0] == "set_thermal_params_dhw_min_no_deadband" and s[0] == "apply_schedule_dhw_min_no_deadband" and r[1]["ceiling"] == "45"
    return ok, (r, s[0], msg(r[0], r[1]))


@probe
def house_field_two_zone():
    two = {const.CONF_TWO_ZONE_MODE: "on"}
    r = call(services.handle_set_thermal_params, shass(Coord(two)), house_thermal_mass=10)
    fields = [f.key for f in config_flow._OPTION_FIELDS if f.page == "thermal_model_zones"] if hasattr(config_flow._OPTION_FIELDS[0], "page") else None
    lab = labels("options", "thermal_model_zones") if "thermal_model_zones" in NB["options"]["step"] else {}
    names = {"upper_floor_thermal_mass", "lower_floor_thermal_mass"} <= set(services.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema)
    loss = const.CONF_UPPER_FLOOR_HEAT_LOSS in lab and const.CONF_LOWER_FLOOR_HEAT_LOSS in lab
    title = NB["options"]["step"]["thermal_model_zones"]["title"]
    return (r[0] == "set_thermal_params_house_field_two_zone" and names and loss and title == "Tosonemodell"), (r, loss, title, msg(r[0], r[1]))


@probe
def zone_field_one_zone():
    one = {const.CONF_TWO_ZONE_MODE: "off"}
    r = call(services.handle_set_thermal_params, shass(Coord(one)), upper_floor_thermal_mass=4)
    s = set(services.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema)
    mode = const.CONF_TWO_ZONE_MODE in labels("options", "thermal_model_zones")
    return (r[0] == "set_thermal_params_zone_field_one_zone" and {"house_thermal_mass", "house_heat_loss_coefficient"} <= s and mode), (r, mode)


@probe
def assign_checks():
    a = call(services.handle_assign_entity, shass(Coord()), key="dhw_temp_entity", entity_id="sensor.nope")
    h = shass(Coord())
    h.states.set("switch.x", FakeState("on"))
    b = call(services.handle_assign_entity, h, key="dhw_temp_entity", entity_id="switch.x")
    return a[0] == "assign_entity_missing" and b[0] == "assign_entity_wrong_domain", (msg(a[0], a[1]), msg(b[0], b[1]))


@probe
def topology_refusals():
    a = call(services.handle_apply_topology, shass(Coord()), layout="two_tank_4way")
    keys = list(services.valve_store.PLUMBING_ANSWERS)
    try:
        services._refuse_plumbing("no_valve", {keys[0]: "x"}, {}, None)
        p = None
    except ServiceValidationError as e:
        p = e.translation_key
    dk = list(process_plant.DHW_ANSWERS)[0]
    try:
        services._refuse_plumbing("no_valve", {dk: "x"}, {const.CONF_DHW_ENABLED: False}, None)
        x = None
    except ServiceValidationError as e:
        x = e.translation_key
    combi = process_plant.dhw_answers_refused({dk: "x"}, {const.CONF_DHW_ENABLED: True}, None)
    return (a[0] == "apply_topology_unsupported" and p == "apply_topology_plumbing_layout"
            and x == "apply_topology_exchanger_tank" and not combi), (a, p, x, combi, dk)


@probe
def window_errors():
    def why(s):
        try:
            ds.parse_windows(s)
        except ds.DHWWindowError as e:
            return e.reason, e.token
        return None
    r = [why(s) for s in ("ab:cd-10:00", "06:75-08:00", "25:00-26:00", "weekdays", "0600", "08:00-08:00", "24:30-25:00")]
    want = ["invalid_time", "invalid_minute", "invalid_hour", "selector_without_range", "invalid_range", "empty_range", "invalid_hour"]
    ex = ds.parse_weekly_windows("weekdays 06:00-08:30")
    return [x and x[0] for x in r] == want and ex is not None, r


@probe
def comfort_messages():
    out = {}
    for name, kw in {"min_above_target": {const.CONF_MIN_TEMP: 22}, "max_below_target": {const.CONF_MAX_TEMP: 20},
                     "night_above_day": {const.CONF_COMFORT_TEMP_NIGHT: 22}, "day_window_empty": {const.CONF_DAY_END_HOUR: 7},
                     "day_outside_band": {const.CONF_COMFORT_TEMP_DAY: 24}, "night_outside_band": {const.CONF_COMFORT_TEMP_NIGHT: 18}}.items():
        found = comfort_band.violations(kw, {const.CONF_TARGET_TEMP: 21, const.CONF_MIN_TEMP: 19, const.CONF_MAX_TEMP: 23,
                                              const.CONF_COMFORT_TEMP_DAY: 21, const.CONF_COMFORT_TEMP_NIGHT: 20})
        first = [v for v in found if v.variant == name]
        if not first:
            return False, (name, found)
        nums = comfort_band.numbers(first)
        out[name] = msg(f"comfort_band_{name}", nums)
    two = comfort_band.violations({const.CONF_MIN_TEMP: 22, const.CONF_MAX_TEMP: 20}, {})
    n = comfort_band.numbers(two)["count"]
    return len(out) == 6 and n == str(len(two)) and int(n) >= 2, (out, n)


@probe
def manual_plan_errors():
    now = datetime(2026, 1, 5, 12, tzinfo=UTC)
    def why(d=None, exp=None):
        try:
            manual_plan.build_override(dhw_slots=d, space_slots=None, expires_at=exp or now + timedelta(hours=10), now=now)
        except manual_plan.ManualPlanError as e:
            return e.reason, e.placeholders
        return None
    s = lambda a, b: {"start": (now + timedelta(hours=a)).isoformat(), "end": (now + timedelta(hours=b)).isoformat()}
    r = {"list": why("x"), "slot": why([{"start": "x"}]), "dt": why([{"start": "x", "end": "y"}]),
         "end": why([s(2, 2)]), "overlap": why([s(1, 3), s(2, 4)]), "past": why([], now), "beyond": why([s(25, 26)])}
    want = {"list": "slots_not_a_list", "slot": "invalid_slot", "dt": "invalid_datetime", "end": "end_not_after_start",
            "overlap": "slots_overlap", "past": "expiry_not_future", "beyond": "slot_beyond_window"}
    ok = all(r[k] and r[k][0] == v for k, v in want.items()) and r["beyond"][1]["hours"] == "20"
    none = why(None) is None and why([]) is None
    for k, v in r.items():
        msg("manual_plan_" + v[0], v[1])
    return ok and none, r


@probe
def expires_and_return_time():
    a = call(services.handle_apply_manual_plan, shass(Coord()), expires_at="banana")
    b = call(services.handle_set_away, shass(Coord()), return_time="banana")
    return a[0] == "manual_plan_invalid_expires_at" and b[0] == "away_invalid_return_time", (a, b)


@probe
def boost_bounds():
    r = call(services.handle_set_boost, shass(Coord()), channel="dhw", active=True, block=False, duration=5)
    hi = call(services.handle_set_boost, shass(Coord()), channel="dhw", active=True, block=False, extend=100000)
    ok = r[0] == "boost_invalid_duration" and r[1]["min"] == str(int(boost.BOOST_MIN.total_seconds() // 60))
    ok = ok and r[1]["max"] == str(int(boost.BOOST_MAX.total_seconds() // 60)) and hi[0] == r[0]
    return ok, (r, msg(r[0], r[1]))


@probe
def boost_block_shape():
    a = call(services.handle_set_boost, shass(Coord()), channel="all", active=True, block=False)
    b = call(services.handle_set_boost, shass(Coord()), channel="dhw", active=True, block=True, duration=30)
    return a[0] == "boost_all_needs_block" and b[0] == "block_length_needs_all" and boost.BOOST_HOURS == 2, (a, b, boost.BOOST_HOURS)


@probe
def boost_no_tank():
    with patch.object(services, "has_hot_water", lambda c: False):
        a = call(services.handle_set_boost, shass(Coord()), channel="dhw", active=True, block=False)
    return a[0] == "boost_no_hot_water", msg(a[0], a[1])


@probe
def run_optimization():
    async def now_np(c): return "no_prices"
    async def now_sf(c): return "solve_failed"
    with patch.object(services, "async_optimize_now", now_np):
        a = call(services.handle_run_optimization, shass(Coord()))
    with patch.object(services, "async_optimize_now", now_sf):
        b = call(services.handle_run_optimization, shass(Coord()))
    src = inspect.getsource(co)
    four = "if len(prices) < 4:" in src
    return a[0] == "run_optimization_no_prices" and b[0] == "run_optimization_solve_failed" and four, (a, b, four)


@probe
def reset_not_applied():
    src = inspect.getsource(co.async_factory_reset)
    take = src.index("_snapshot_ring.take") < src.index("_async_save_snapshots()") < src.index("_async_rewrite_entry")
    rw = inspect.getsource(co._async_rewrite_entry)
    early = rw.index("return False") < rw.index("await documents()")
    async def fr(c, s): return False
    with patch.object(services, "async_factory_reset", fr):
        a = call(services.handle_factory_reset, shass(Coord()), entry_id="e0", scope="both")
    return take and early and a[0] == "factory_reset_not_applied", (f"source: undo snapshot taken+saved before unload={take}; refused unload returns before writes={early}", a)


@probe
def reset_menu_not_applied_nothing_changed():
    ring = snapshots.SnapshotRing()
    for i in range(8):
        ring.take(datetime(2026, 1, 1, tzinfo=UTC) + timedelta(days=7 * i), {}, {}, True)
    oldest = ring.snapshots[0]["taken_at"]
    ring.take(datetime(2026, 3, 1, tzinfo=UTC), {}, {}, True, {"scope": "both"})
    src = inspect.getsource(co.async_factory_reset)
    saved_first = src.index("_async_save_snapshots()") < src.index("_async_rewrite_entry")
    unchanged = not (saved_first and ring.snapshots[0]["taken_at"] != oldest and "before_reset" in ring.snapshots[-1])
    return unchanged, ("source: async_factory_reset takes and saves an undo snapshot before the unload; a full ring of 8 drops its "
                       f"oldest ({oldest} -> {ring.snapshots[0]['taken_at']}) and the newest is the undo point")


@probe
def reset_done_reload():
    hass = FakeHass()
    class C:
        entry = FakeEntry(entry_id="e1")
    C.hass = hass
    async def docs(): return {}
    with patch.object(co, "_restored_stores", lambda c: []):
        ok = run(co._async_rewrite_entry(C, docs, ({}, {})))
    title = ok and hass.config_entries.unloaded == ["e1"] and hass.config_entries.set_up == ["e1"]
    f = oflow()
    f._entry.runtime_data = object()
    async def fr(c, s): return True
    with patch.object(co, "async_factory_reset", fr):
        r = run(f.async_step_factory_reset({"confirm": True, "scope": "both"}))
    return title and r["reason"] == "factory_reset_done", (ok, r["reason"], hass.config_entries.set_up)


@probe
def reset_undo_action():
    ring = snapshots.SnapshotRing()
    ring.take(datetime(2026, 1, 1, tzinfo=UTC), {}, {}, False, {"scope": "both"})
    name = NB["services"]["restore_learned_snapshot"]["name"]
    return "before_reset" in ring.undo_target() and name == "Gjenopprett lært øyeblikksbilde", (name, "undo point is the restore target while newest")


@probe
def reset_not_loaded_trigger():
    f = oflow()
    r = run(f.async_step_factory_reset({"confirm": True, "scope": "both"}))
    return r["reason"] == "factory_reset_not_loaded", r["reason"]


@probe
def reset_not_loaded_nothing_to_reset():
    f = oflow(options={const.CONF_TARGET_TEMP: 23.5, const.CONF_MAX_TEMP: 25.0})
    r = run(f.async_step_factory_reset({"confirm": True, "scope": "both"}))
    left = dict(f._entry.options)
    return not left, f"abort={r['reason']} while the not-running entry still holds stored settings {left} (learned stores live on disk)"


@probe
def simulate_refusals():
    base = lambda a: services._simulate_refused("e0", a)
    a, b = base({"error": "no_plan"}), base({"error": "no_prices"})
    c, d = base({"error": wood_fuel.INVALID_WOOD_SLOTS}), base({"error": wood_fuel.WOOD_FUEL_NOT_READY})
    e = base({"error": "x"})
    keys = [x.translation_key for x in (a, b, c, d, e)]
    want = ["simulate_plan_no_plan", "simulate_plan_no_prices", "simulate_plan_invalid_wood_slots",
            "simulate_plan_wood_fuel_not_ready", "simulate_plan_failed"]
    four = "len(horizon.prices) < 4" in inspect.getsource(co)
    return keys == want and four, keys


@probe
def wood_slot_rules():
    st = [datetime(2026, 1, 5, tzinfo=UTC) + timedelta(hours=i) for i in range(24)]
    s = {"start": st[1].isoformat(), "end": st[3].isoformat(), "liters": 10}
    bad = [wood_fuel._wood_slots_error(x, st) for x in ("x", [dict(s, liters=0)], [dict(s, end=s["start"])])]
    good = wood_fuel._wood_slots_error([s], st)
    return all(b == "invalid_wood_slots" for b in bad) and good is None, (bad, good)


@probe
def wood_ready_rules():
    from heatpump_optimizer.wood_fuel import WOOD_KWH_M3
    cfg = {const.CONF_WOOD_TYPE: "birch", const.CONF_WOOD_PACKING: list(WOOD_KWH_M3["birch"])[0],
           const.CONF_WOOD_PRICE_SEK_M3: 500, const.CONF_WOOD_FURNACE_EFFICIENCY: 75}
    f = lambda **k: wood_fuel._wood_override_fuel({}, {**cfg, **k}) is not None
    r = [f(), f(wood_furnace_efficiency=10), f(wood_furnace_efficiency=95), f(wood_furnace_efficiency=9),
         f(wood_furnace_efficiency=96), f(wood_price_sek_m3=0), f(wood_type="x"), f(wood_packing="x")]
    return r == [True, True, True, False, False, False, False, False], r


@probe
def diagnose_failed():
    class D(Coord):
        async def async_diagnose_interval(self):
            raise co.ProcessWorkerUnavailable("x")
    a = call(services.handle_diagnose_interval, shass(D()))
    return a[0] == "diagnose_interval_failed", msg(a[0], a[1])


@probe
def sysid_refusals():
    from heatpump_optimizer import button
    src = inspect.getsource(button.SystemIdentificationButton.async_press)
    disabled = "system_identification_disabled" in src and "ARM_REFUSED_DISABLED" in src
    label = labels("options", "learning")[const.CONF_SYSID_ENABLED]
    now = datetime(2026, 1, 5, tzinfo=UTC)
    cfg = sysid.SysIdConfig()
    c = sysid._fit_waits(cfg, now, None, cfg.converged_samples)
    r = sysid._fit_waits(cfg, now, now - timedelta(days=1), 0)
    nar = sysid._sweep_armable(object(), [(0, 1.0)])[1]
    nof = sysid._sweep_armable(None, [])[1]
    keys = set(sysid.ARM_REFUSAL_KEYS)
    class P:
        room_thermal_mass = 1.0; slab_thermal_mass = 0.0; slab_heat_transfer = 1.0
    fn = next(o for n, o in vars(sysid).items() if inspect.isfunction(o) and o.__name__ != "arm_refusal"
              and 'ArmCause("slab_unconfigured")' in inspect.getsource(o))
    sl = fn(*([P(), sysid.SysIdConfig()][:len(inspect.signature(fn).parameters)]))[1].key
    for k in keys:
        msg(f"system_identification_not_armed_{k}", {"entry_ids": "e", "fit_days": "1", "fit_min_days": "2", "probe_days": "1", "probe_min_days": "2"})
    res = (c.key, r.key, r.values, nar.key, nof.key, sl, label)
    return (disabled and c.key == "converged" and r.key == "fit_recent" and nar.key == "sweep_narrow" and nof.key == "sweep_no_flow"
            and label == "Tillat et engangs måleeksperiment" and sl == "slab_unconfigured"), res


@probe
def sysid_composites():
    now = datetime(2026, 1, 5, tzinfo=UTC)
    cfg = sysid.SysIdConfig()
    class Probe:
        def learned_max_kw(self, s): return 1.0
        def probe_since(self): return (now - timedelta(days=1)).timestamp()
    out = []
    for samples, last in ((cfg.converged_samples, None), (0, now - timedelta(days=1))):
        out.append(sysid.armable(cfg, now, last, samples, None, None)[1])
        out.append(sysid.armable(cfg, now, last, samples, Probe(), None)[1])
    keys = [o.key for o in out]
    running = "an experiment is already armed" in sysid._ARM_CAUSE_TEXT["running"] and "if ident.active:" in inspect.getsource(sysid.arm_refusal)
    fall = 'ArmCause("cannot_arm")' in inspect.getsource(sysid.arm_refusal)
    return keys == ["converged_no_flow", "converged_probe_recent", "fit_recent_no_flow", "fit_recent_probe_recent"] and running and fall, keys


@probe
def snapshot_refusals():
    a = call(services.handle_restore_snapshot, shass(Coord()), source="snapshot")
    async def no(c): return False
    with patch.object(services, "async_adopt_heat_loss_refit", no):
        b = call(services.handle_restore_snapshot, shass(Coord()), source="refit")
    ring = snapshots.SnapshotRing()
    t = datetime(2026, 1, 1, tzinfo=UTC)
    ring.take(t, {}, {"temperature_bias": 0.1}, False)
    ring.take(t, {}, {"temperature_bias": 2.0}, True)
    none = ring.best_restore() is None
    ring.take(t, {}, {"temperature_bias": 0.1}, True)
    good = ring.best_restore() is not None
    from heatpump_optimizer import accuracy
    days = accuracy.REFIT_SETTLED_DAYS == 3.0
    alarm = "if ring is None or not ring.alarmed:" in inspect.getsource(co.restart_advice)
    return (a[0] == "restore_learned_snapshot_no_snapshot" and b[0] == "restore_learned_snapshot_no_refit" and none and good and days and alarm), (a[0], b[0], none, good)


@probe
def worker_errors():
    src = inspect.getsource(co._await_optimize)
    mins = f"{co.PROCESS_REPLY_TIMEOUT_S / 60:.0f}"
    restart = "_reap_killed" in inspect.getsource(co) and "ProcessWorkerTimeout" in src
    cyc = 'cycles=str(n)' in src and "n > WORKER_FALLBACK_CAP" in src
    return restart and cyc and "last plan stays in effect" in src, f"source: timeout {mins} min, cap {co.WORKER_FALLBACK_CAP}"


@probe
def update_failed():
    try:
        class E:
            entry = FakeEntry()
        co._fail_update_held(E, ValueError("boom"))
    except Exception as e:
        return e.translation_key == "update_failed" and e.translation_placeholders == {"error": "boom"}, msg("update_failed", e.translation_placeholders)
    return False, "no raise"


def price_raise(failure, auth=False):
    try:
        co._raise_price_failed(failure, auth)
    except Exception as e:
        return e.translation_key, msg(e.translation_key, e.translation_placeholders)


@probe
def tibber_errors():
    cfg = {}
    async def pull(session, c, st):
        return await price_model.pull_prices(session, c, st)
    class S:
        def __init__(self, status): self.status = status
        def post(self, *a, **k): return _Resp(self.status)
    out = {}
    out["auth"] = run(pull(S(401), {const.CONF_TIBBER_TOKEN: "t"}, None))
    out["http"] = run(pull(S(500), {const.CONF_TIBBER_TOKEN: "t"}, None))
    out["notoken"] = run(pull(S(200), {}, None))
    r = {}
    r["auth"] = price_raise(out["auth"][1], out["auth"][0] == "reauth")
    r["http"] = price_raise(out["http"][1])
    r["notoken"] = price_raise(out["notoken"][1])
    r["nohomes"] = price_raise(price_model.PriceFailure("x", price_model.NO_HOMES))
    r["noprices"] = price_raise(price_model.PriceFailure("x", price_model.NO_PRICES))
    r["net"] = price_raise(price_model.fetch_error(TimeoutError(), "x"))
    r["empty"] = price_raise(price_model.PriceFailure("x", price_model.ENTITY_EMPTY))
    r["series"] = price_raise(price_model.PriceFailure("x", price_model.ENTITY_NO_SERIES))
    r["raw"] = price_raise(price_model.PriceFailure("zzz"))
    r["homes_parse"] = price_model.parse_tibber_payload({"data": {"viewer": {"homes": []}}}).kind if hasattr(price_model, "parse_tibber_payload") else None
    want = {"auth": "tibber_auth_failed", "http": "tibber_fetch_failed_http_status", "notoken": "tibber_fetch_failed_no_token",
            "nohomes": "tibber_fetch_failed_no_homes", "noprices": "tibber_fetch_failed_no_prices",
            "net": "tibber_fetch_failed_network", "empty": "tibber_fetch_failed_entity_empty",
            "series": "tibber_fetch_failed_entity_no_series", "raw": "tibber_fetch_failed"}
    return all(r[k][0] == v for k, v in want.items()) and "401" in r["auth"][1] and "500" in r["http"][1], {k: r[k] for k in ("auth", "http", "notoken")}


@probe
def debug_inactive():
    class C:
        debug = None
    from heatpump_optimizer import debugger
    with patch.object(debugger, "collector_for", lambda c: None):
        r = call(services.handle_debug_collect, shass(C()), action="stop")
    return r[0] == "debug_collect_inactive", msg(r[0], r[1])


@probe
def quiet_overlaps():
    a = quiet_windows.overlap_problem(None, "06:00-07:00", "06:30-08:00")
    b = quiet_windows.overlap_problem("06:30-08:00", "06:00-07:00", None)
    w = quiet_windows.overlap_problem("06:30-08:00", None, "06:00-09:00")
    return a.kind == "hot_water" and b.kind == "silent" and w is None, (str(a), str(b), w)


@probe
def assistant_services():
    a = call(services.handle_export_tuning_brief, shass(Coord(), Coord()))
    b = call(services.handle_suggest_settings, shass(Coord()))
    c = call(services.handle_suggest_settings, shass(Coord()), answer="x", ai_task_entity="ai_task.y")
    def boom(*x): raise ValueError("x")
    async def lt(*x): return {}
    with patch.object(assistant_flow, "build_entry_brief", boom), patch.object(services.settings_index, "load_translations", lt):
        d = call(services.handle_export_tuning_brief, shass(Coord()))
    r = [a[0], b[0], c[0], d[0]]
    return r == ["assistant_entry_id_required", "assistant_one_source", "assistant_one_source", "assistant_brief_failed"], r


@probe
def freq_needs_number():
    e = run(oflow()._metering_errors({const.CONF_FREQ_CONTROL_MODE: "control"}, {}))
    o = run(oflow()._metering_errors({const.CONF_FREQ_CONTROL_MODE: "observe", "compressor_freq_sensor": "sensor.f"}, {}))
    writes = '"number", "set_value"' in inspect.getsource(co)
    return list(e.values()) == ["freq_control_needs_number"] and not o and writes, (e, o)


@probe
def flow_probes():
    f = const.CONF_FLOW_METER_ENTITY if hasattr(const, "CONF_FLOW_METER_ENTITY") else flow_meter.FLOW_HEAT_KEYS[0]
    fk, *probes = flow_meter.FLOW_HEAT_KEYS
    a = flow_meter.needs_probes({fk: "sensor.f", probes[0]: "sensor.s"}, {})
    b = flow_meter.needs_probes({fk: "sensor.f", **{p: "sensor." + p for p in probes}}, {})
    tele = labels("options", "entities_pump")
    return (a == {"base": "flow_meter_needs_probes"} and not b and all(p in tele for p in probes)), (a, b, probes)


@probe
def cop_needs_power():
    a = flow_meter.cop_entity_needs_power({const.CONF_COP_ENTITY: "sensor.c"}, {})
    p = flow_meter.cop_entity_needs_power({const.CONF_COP_ENTITY: "sensor.c", const.CONF_POWER_ENTITY: "sensor.p"}, {})
    h = flow_meter.cop_entity_needs_power({const.CONF_COP_ENTITY: "sensor.c", const.CONF_HEAT_ENERGY_ENTITY: "sensor.h"}, {})
    return a == {"base": "cop_entity_needs_power"} and not p and not h, (a, p, h)


@probe
def house_meter():
    fk, *probes = flow_meter.HOUSE_HEAT_KEYS
    a = flow_meter.house_meter_refusal({fk: "sensor.f"}, {})
    full = {fk: "sensor.f", **{p: "sensor." + p for p in probes}}
    b = flow_meter.house_meter_refusal(full, {})
    class P:
        two_zone_enabled = True; slab_fed_direct = True
    with patch.object(flow_meter.ThermalParameters, "from_config", classmethod(lambda cls, c: P())):
        c = flow_meter.house_meter_refusal(full, {})
    return a == {"base": "house_flow_meter_needs_probes"} and not b and c == {"base": "house_flow_meter_direct_slab"}, (a, b, c)


@probe
def disinfection():
    e = run(oflow()._disinfection_errors({const.CONF_DHW_DISINFECTION_MODE: "control"}, {}))
    ok = run(oflow()._disinfection_errors({const.CONF_DHW_DISINFECTION_MODE: "control", const.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.a"}, {}))
    order = [f.key for f in config_flow._OPTION_FIELDS if getattr(f, "page", getattr(f, "step", None)) == "hot_water_tank"]
    above = order.index(const.CONF_DHW_DISINFECTION_SWITCH_ENTITY) < order.index(const.CONF_DHW_DISINFECTION_MODE)
    return list(e.values()) == ["disinfection_control_needs_entity"] and not ok and above, (e, above)


@probe
def fee_format():
    ex = "Nov-Mar Mon-Fri 06:00-22:00 = 0.25"
    a, b = grid_fee.spec_problem(ex), grid_fee.spec_problem(ex + "\nApr-Oct = 0.1")
    c = grid_fee.spec_problem("nonsense")
    return a is None and b is None and c == "invalid_grid_fee_rules", (a, b, c)


@probe
def fee_negative():
    a = grid_fee.spec_problem("Nov-Mar = -0.25")
    return a == "grid_fee_rules_negative", a


@probe
def fee_implausible():
    r = {c: grid_fee.fee_bound(c) for c in ("SEK", "NOK", "EUR", "HUF", None)}
    a = grid_fee.spec_problem("Nov-Mar = 25", "NOK")
    b = grid_fee.spec_problem("Nov-Mar = 0.25", "NOK")
    return a == "grid_fee_rules_implausible" and b is None, (a, b, r)


@probe
def peak_specs():
    good = (grid_fee.valid_months_spec("Nov-Mar"), grid_fee.valid_months_spec("Jul"), config_flow.is_valid_spec("07:00-19:00"))
    bad = run(oflow()._peak_tariff_errors({const.CONF_PEAK_TARIFF_MONTHS: "zzz", const.CONF_PEAK_TARIFF_HOURS: "zzz"}, {}))
    return all(good) and set(bad.values()) == {"invalid_peak_months", "invalid_peak_hours"}, (good, bad)


def cmap(text):
    return cop_law.map_errors(text, "m").get("m")


@probe
def cop_map_rules():
    good = "-10 0 10\n35 2 3 4\n55 1.5 2 3"
    r = {"ok": cmap(good), "sep": cmap(good.replace(" ", ";")), "tab": cmap(good.replace(" ", "\t")),
         "inv": cmap("a b\n1 2 3"), "ragged": cmap("-10 0\n35 2"), "pts": cmap("0\n35 2\n55 2"),
         "order": cmap("0 -10\n35 2 3\n55 2 3"), "out": cmap("-41 0\n35 2 3\n55 2 3"), "sup": cmap("0 10\n19 2 3\n55 2 3"),
         "cop": cmap("0 10\n35 0.9 3\n55 2 3"),
         "p17": cmap(" ".join(str(i) for i in range(17)) + "\n35 " + " ".join(["2"] * 17) + "\n55 " + " ".join(["2"] * 17))}
    want = {"ok": None, "sep": None, "tab": None, "inv": "cop_map_invalid", "ragged": "cop_map_ragged", "pts": "cop_map_points",
            "order": "cop_map_axis_order", "out": "cop_map_outdoor_range", "sup": "cop_map_supply_range", "cop": "cop_map_cop_range",
            "p17": "cop_map_points"}
    ranges = (cop_law.MAP_OUTDOOR_RANGE_C, cop_law.MAP_SUPPLY_RANGE_C, cop_law.MAP_COP_RANGE, cop_law.MAP_POINTS_MIN, cop_law.MAP_POINTS_MAX)
    return r == want and ranges == ((-40, 40), (20, 80), (1, 10), 2, 16), r


@probe
def partload():
    lim = tm.partload_derate_limit
    a, b = lim(1, 5), lim(4, 5)
    e = config_flow._partload_errors({const.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: a, const.CONF_HEAT_PUMP_MIN_POWER: 1, const.CONF_HEAT_PUMP_MAX_POWER: 5}, {})
    ok = math.isclose(a, 4 / 9) and math.isclose(b, 1 / 6) and bool(e)
    def delivered(d, p):
        return p * (1 - d * (p - 1) / 4)
    return ok, (a, b, e)


@probe
def flow_curve_direct():
    sub = {const.CONF_FLOW_CURVE_COP_ENABLED: True}
    r = {m: run(oflow()._plumbing_errors(sub, {const.CONF_MIXING_VALVE_MODE: m})).get(const.CONF_FLOW_CURVE_COP_ENABLED)
         for m in ("none", "manual", "smart_read", "smart_write")}
    lab = NB["selector"]["mixing_valve_mode"]["options"]["none"]
    return r["none"] is None and all(r[m] == "flow_curve_needs_direct_plant" for m in r if m != "none") and lab == "Ingen shuntventil", r


@probe
def day_selector_refusal():
    a = ds.parse_weekly_windows  # noqa
    p = ds.day_spec_problem if hasattr(ds, "day_spec_problem") else config_flow.day_spec_problem
    r = p("weekdays 06:00-08:00")
    order = [f.key for f in config_flow._OPTION_FIELDS if getattr(f, "page", getattr(f, "step", None)) == "hot_water"]
    above = order.index(const.CONF_DHW_WINDOWS) < order.index(const.CONF_DHW_WINDOWS_DAY[0])
    weekly = ds.spec_problem("weekdays 06:00-08:00") is None
    return r == "dhw_windows_day_selector" and above and weekly, (r, above, weekly)


@probe
def combi_needs():
    cfg = {const.CONF_DHW_COMBI_TANK_ENABLED: True, const.CONF_MIXING_VALVE_MODE: "smart_write",
           const.CONF_BUFFER_TANK_VOLUME: 100.0, const.CONF_DHW_ENABLED: True}
    def refused(**k):
        return const.CONF_DHW_COMBI_TANK_ENABLED in run(oflow()._plumbing_errors({}, {**cfg, **k}))
    r = [refused(), refused(mixing_valve_mode="none"), refused(buffer_tank_volume=99.0), refused(dhw_enabled=False),
         refused(dhw_wood_coil_enabled=True, wood_furnace_enabled=True,
                 wood_tank_top_entity="sensor.w", two_zone_mode="on")]
    return r == [False, True, True, True, True], r


@probe
def curve_entity_checks():
    R = lambda v, lo, hi: type("R", (), {"value": v, "lo": lo, "hi": hi})()
    kind = const.HEAT_CURVE_KIND_PERSISTENT
    def go(reading, persistent):
        cur = {const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.c"}
        if persistent:
            cur[const.CONF_HEAT_CURVE_TARGET_KIND] = kind
        with patch.object(config_flow, "number_reading", lambda h, e: reading):
            return run(config_flow._heat_curve_errors(None, {}, cur)).get(const.CONF_HEAT_CURVE_DISPLACE_ENTITY)
    r = [go(R(1, 5, 10), False), go(R(1, -5, 5), False), go(R(None, 0, 10), True), go(R(20, 0, 10), True)]
    return r == ["heat_curve_not_offset", None, "heat_curve_unreadable", "heat_curve_out_of_range"], r


@probe
def list_caps():
    a = run(config_flow._room_list_errors(None, {const.CONF_ROOM_TEMPERATURE_ENTITIES: ["s"] * 33}, {}))
    a0 = run(config_flow._room_list_errors(None, {const.CONF_ROOM_TEMPERATURE_ENTITIES: ["s"] * 32}, {}))
    b = run(config_flow._fault_text_errors(None, {const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["s"] * 5}, {}))
    b0 = run(config_flow._fault_text_errors(None, {const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["s"] * 4}, {}))
    c = run(pv_forecast.save_errors(None, ["s"] * 9))
    c0 = run(pv_forecast.save_errors(None, ["s"] * 8))
    return bool(a) and not a0 and bool(b) and not b0 and list(c.values()) == ["too_many_pv_forecast_entities"] and not c0, (a, b, c)


@probe
def pv_forecast_checks():
    def err(attrs):
        h = FakeHass({"sensor.p": FakeState("1", attributes=attrs)})
        return run(pv_forecast.save_errors(h, ["sensor.p"])).get(const.CONF_PV_FORECAST_ENTITIES)
    t = datetime(2026, 1, 5, tzinfo=UTC)
    rows = [{"start": (t + timedelta(hours=i)).isoformat(), "value": 1.0} for i in range(3)]
    r = {"state_only": err({}), "no_unit": err({"forecast": rows}),
         "unit": err({"forecast": rows, "unit_of_measurement": "kW"}), "funit": err({"forecast": rows, "forecast_unit": "W"})}
    for u in ("W", "kW", "MW", "mW", "Wh", "kWh", "MWh"):
        r.setdefault("units_ok", []).append(u in pv_forecast.POWER_UNIT_TO_KW or u in pv_forecast.ENERGY_UNIT_TO_KWH)
    from heatpump_optimizer import replay_doc
    names = [n for n, _ in replay_doc.PV_FORECAST_SPELLING] == ["forecast", "detailedForecast", "detailedHourly", "watts"]
    return (r["state_only"] == "pv_forecast_unreadable" and r["no_unit"] == "pv_forecast_no_unit" and r["unit"] is None
            and r["funit"] is None and all(r["units_ok"]) and names), r


@probe
def hybrid_refusals():
    def ref(**k):
        cfg = {const.CONF_HYBRID_SOURCE_ENABLED: True, **{getattr(const, a): v for a, v in k.items()}}
        with patch.object(hybrid_source, "configured", lambda c: True):
            return hybrid_source.refusal(cfg)
    m = hybrid_source._LAYOUT_REFUSALS
    got = {}
    class P:
        def __init__(self, layout): self.topology_layout = layout
    for layout, key in m.items():
        with patch.object(hybrid_source.ThermalParameters, "from_config", classmethod(lambda cls, c, l=layout: P(l))):
            got[key] = ref()
    with patch.object(hybrid_source.ThermalParameters, "from_config", classmethod(lambda cls, c: P("single_tank_valve"))):
        ok = ref()
        wood = ref(CONF_WOOD_FURNACE_ENABLED=True)
    real = {mode: tm.ThermalParameters.from_config({const.CONF_MIXING_VALVE_MODE: mode, const.CONF_BUFFER_TANK_VOLUME: 500}).topology_layout
            for mode in ("none", "smart_write")}
    return (got == {v: v for v in m.values()} and ok is None and wood == "hybrid_with_wood"
            and real["none"] == "no_valve" and m.get(real["smart_write"]) is None), (got, ok, wood, real)


@probe
def room_source_rules():
    class S:
        slot, stored, surface_entity, power_entity, flag_entity = "a", False, None, None, None
    k = room_source._SLOT_CONF["a"]
    with patch.object(room_source, "specs", lambda ec: [S()]):
        a = room_source.refusal({})
    class T(S):
        power_entity = "sensor.shared"
    fk = next(iter(room_source._FOREIGN_ENTITY_KEYS))
    with patch.object(room_source, "specs", lambda ec: [T()]):
        b = room_source.refusal({fk: "sensor.shared"})
    return a == {k["kind"]: "room_source_needs_input"} and b == {k["power"]: "room_source_entity_shared"}, (a, b)


@probe
def no_setting_found():
    f = oflow(hass=FakeHass())
    r = run(f.async_step_find_setting({"setting": "qqqzzzxxx"}))
    errs = (r or {}).get("errors")
    return "no_setting_found" in (errs or {}).values(), errs


@probe
def fee_tenths_per_currency():
    ok20 = grid_fee.spec_problem("Nov-Mar = 20", "HUF")
    err = grid_fee.spec_problem("Nov-Mar = 600", "HUF")
    text = NB["options"]["error"]["grid_fee_rules_implausible"].format(currency="HUF", fee_bound=grid_fee.fee_bound("HUF"))
    return not (ok20 is None and err == "grid_fee_rules_implausible"), (
        f"HUF bound {grid_fee.fee_bound('HUF')}/kWh, a 20 HUF/kWh fee is accepted as normal={ok20 is None}; refusal shown says: {text[-150:]}")


@probe
def ai_unavailable_while_others_exist():
    from homeassistant.exceptions import ServiceValidationError as SVE
    class Svc:
        def has_service(self, d, s): return True
        async def async_call(self, *a, **k): raise SVE("entity ai_task.wrong does not support generating data")
    hass = FakeHass({"ai_task.good": FakeState("ok", attributes={"supported_features": assistant_flow.AI_TASK_FEATURE_GENERATE_DATA})})
    hass.services = Svc()
    async def go():
        try:
            await assistant_flow.async_answer_from_ai_task(hass, "ai_task.wrong", "p", ())
        except assistant_flow.AssistantTransportError as e:
            return e.kind
    avail = assistant_flow.ai_task_entity_ids(hass)
    k = run(go())
    return not (k == "unavailable" and avail), f"capable entities={avail}, chosen one refused -> {assistant_flow.TRANSPORT_ERROR_KEYS[k]}"


if __name__ == "__main__":
    sys.exit(main())
