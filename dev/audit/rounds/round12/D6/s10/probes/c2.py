"""D6/s10 chunk 2 probes (see example.py)."""
import ast
import asyncio
import inspect
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS

from custom_components.heatpump_optimizer import (
    assistant, assistant_flow, boost, comfort_band, config_flow as cf, const, coordinator,
    device_prefill, dhw_schedule, diagnostics, duty_switch, external_heat, fault_log,
    manual_plan, modbus_prefill, price_model, quick_setup, quiet_windows, services,
    settings_index, silent_mode, snapshots, sysid, thermal_model, topology, wood_fuel,
)

ROOT = Path(cf.__file__).parent
EN = json.loads((ROOT / "translations/en.json").read_text(encoding="utf-8"))
UTC = timezone.utc
NOW = datetime(2026, 1, 5, 0, 0, tzinfo=UTC)
PAGES = {r.step: r for r in cf._OPTION_PAGES}


def src(f):
    return inspect.getsource(f)


def keys_on(page):
    return {r.key for r in cf._OPTION_FIELDS if r.step == page} if hasattr(cf._OPTION_FIELDS[0], "step") \
        else {r[1] for r in cf._OPTION_FIELDS if r[0] == page}


def check(*conds, **shown):
    return all(conds), " ".join(f"{k}={v}" for k, v in shown.items())


def raised(fn, *a, **k):
    try:
        r = fn(*a, **k)
        if inspect.iscoroutine(r):
            asyncio.run(r)
    except Exception as e:  # noqa: BLE001
        return e
    return None


def tkey(e):
    return getattr(e, "translation_key", None) or getattr(e, "reason", None)


# -- quick setup ------------------------------------------------------------
def qs_buffer():
    d = quick_setup.derive({"buffer_tank": True}).get("buffer_tank_volume")
    off = quick_setup.derive({"buffer_tank": False}).get("buffer_tank_volume")
    return check(d == 500, const.DEFAULT_BUFFER_TANK_VOLUME == 35, off is None, on=d, default=const.DEFAULT_BUFFER_TANK_VOLUME)


def qs_store_gate():
    def store(mode, vol):
        return thermal_model.ThermalParameters.from_config(
            {"mixing_valve_mode": mode, "buffer_tank_volume": vol}).buffer_is_store
    from custom_components.heatpump_optimizer import mixing_valve
    modes = {m: store(m, 500) for m in mixing_valve.MODES}
    thr = [m for m in mixing_valve.MODES if mixing_valve.is_throttling(m)]
    return check(all(modes[m] == (m in thr) for m in modes), bool(thr), modes=modes)


def qs_questions():
    f = {str(k) for k in cf._quick_setup_schema({}).schema}
    a = quick_setup.derive({"dhw_tank": True, "wood_furnace": True, "wood_buffer_tank": True})
    return check(set(quick_setup.FIELD_QUESTIONS) <= f, a["dhw_enabled"] is True,
                 a["wood_furnace_enabled"] is True, "wood_tank_volume" in a,
                 {"wood_tank_top_entity", "wood_tank_bottom_entity"} <= f,
                 quick_setup.SHIPPED_ANSWERS["dhw_tank"] is True, fields=len(f))


def qs_wood_settings_recorded():
    on = quick_setup.derive({"wood_furnace": True})
    off = quick_setup.derive({"wood_furnace": False})
    diff = sorted(k for k in on if on.get(k) != off.get(k))
    # claim: the furnace AND its wood settings are recorded
    return check(any(k.startswith("wood_") and k != "wood_furnace_enabled" for k in diff), changed=diff)


def qs_fire_gate():
    s = src(coordinator.HeatPumpOptimizerCoordinator._external_heat_config)
    lab = EN["options"]["step"]["building"]["sections"]["wood"]["data"]["external_heat_detection_enabled"]
    return check("wood_furnace_on(ctx._config) and ctx._config.external_heat_detection_enabled" in s,
                 lab == "Detect a wood furnace or other heat source",
                 external_heat.ExternalHeatDetector.suppressing.fget(NS(state=NS(active=True, fading=False))) is True,
                 label=lab)


def qs_two_tank_needs_only_probe_and_valve():
    base = {"wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.t", "mixing_valve_mode": None}
    from custom_components.heatpump_optimizer import mixing_valve
    base["mixing_valve_mode"] = next(m for m in mixing_valve.MODES if mixing_valve.is_throttling(m))
    one = thermal_model.ThermalParameters.from_config({**base, "two_zone_mode": "off"})
    two = thermal_model.ThermalParameters.from_config({**base, "two_zone_mode": "on"})
    return check(one.two_tank_modelled, one_zone=one.topology_layout, two_zone=two.topology_layout)


def qs_wood_energy():
    f = external_heat.wood_mean_temperature
    s = src(external_heat.ExternalHeatDetector)
    c = src(coordinator)
    return check(f(60, 40) == 50, f(60, None) == 55, f(None, 40) is None, const.WOOD_TANK_MIN_MARGIN == 2,
                 "useful_floor = obs.hp_tank_temp + WOOD_TANK_MIN_MARGIN" in s,
                 "if ctx._thermal_params.two_tank_modelled else None, now)[1]" in c,
                 both=f(60, 40), top=f(60, None), bottom=f(None, 40), margin=const.WOOD_TANK_MIN_MARGIN)


# -- overview ---------------------------------------------------------------
def overview():
    setup = topology.describe_setup({"weather_entity": "weather.x"}, "en")
    txt = topology.render_text_summary(setup)
    s = src(cf._setup_overview_form)
    low = txt.lower()
    return check("topology.describe_setup(dict(data)" in s, "indoor" in low,
                 ("—" in txt or "not " in low or "empty" in low or "○" in txt), excerpt=repr(txt[:300]))


# -- device pre-fill ----------------------------------------------------------
def prefill_flow():
    s = src(cf.HeatPumpOptimizerConfigFlow.async_step_device_prefill)
    return check("if not device_id:\n                return await self.async_step_finish_setup()" in s,
                 "self._device_prefill is None" in s,
                 s.index("self._data.update(") > s.index("keys, notes = self._device_prefill"),
                 "modbus_prefill.notes(snapshot)" in s, ok="empty->finish_setup; writes only on 2nd submit")


def prefill_notes():
    n = modbus_prefill.notes({"r601": ("sensor.x", "3", 1.0)})
    rec = device_prefill.EntityRecord("x", "u", "sensor.hp_outdoor_temperature", "Outdoor temperature", None, "temperature", "°C")
    res = device_prefill.resolve_with_fallback([rec])
    d = device_prefill.disclaimer(res, {"sensor.hp_outdoor_temperature": "Out"})
    tab = device_prefill.disclaimer(device_prefill.Resolution({}, {"a": "tuya_local"}))
    return check(n["found"] == "1", n["backup_heater_type"] == "3", "outdoor_temp_entity -> Out" in d["name_matched"],
                 tab["matched_sources"] == "tuya_local", notes=n, disc=d)


def prefill_labels():
    d = EN["config"]["step"]["device_prefill"]["data"]
    opt = {r.key for r in cf._OPTION_FIELDS}
    miss = [k for k in d if k != "prefill_device" and k not in opt]
    return check(not miss, "prefill_device" in {str(k) for k in cf._prefill_device_schema()}, missing=miss)


def _tuya_records():
    mk = lambda d, k: device_prefill.EntityRecord("tuya_heat_pump", f"x_{k}", f"{d}.hp_{k.lower()}")
    return [mk("sensor", "T4"), mk("sensor", "Tin"), mk("switch", "night_mode"), mk("number", "DHWSET"),
            mk("binary_sensor", "fault"), mk("sensor", "fault_description"), mk("sensor", "temp_current"),
            mk("sensor", "temp_current_f")]


def device_dhw_setpoint_is_register_times_tenth():
    res = device_prefill.resolve_with_fallback(_tuya_records())
    role = res.roles["r404"]
    snap = {"r404": (role.entity_ids[0], "52", role.scale)}
    got = modbus_prefill.infer(snap, {}).get("dhw_setpoint")
    return check(role.scale == 0.1, scale=role.scale, entity=role.entity_ids[0], state="52", suggested=got)


def _name_role(name, eid):
    rec = device_prefill.EntityRecord("foo", eid, eid, name, None, "temperature", "°C")
    res = device_prefill.resolve_with_fallback([rec])
    return {k: (v.scale) for k, v in res.roles.items()}


def device_dhw_min_is_register_times_tenth():
    r = _name_role("DHW minimum temperature", "number.hp_dhw_minimum_temperature")
    return check(r.get("r406") == 0.1, roles_scale=r)


def device_legionella_is_register_times_tenth():
    r = _name_role("Legionella temperature", "number.hp_legionella_temperature")
    return check(r.get("r405") == 0.1, roles_scale=r)


def prefill_windows_turns_dhw_on():
    cur = quick_setup.derive({"dhw_tank": False})
    merged = {**cur, **cf._omit_unstored_defaults({"dhw_windows": "05:00-07:00"}, cur)}
    on = thermal_model.dhw_enabled_from_config(merged)
    return check(on, dhw_enabled_after_saving_window=on, stored=merged.get("dhw_enabled"))


def modbus_registers():
    g = {"r404": "520", "r405": "600", "r406": "450", "r711": "62", "r712": str(6 * 256 + 30), "r713": str(8 * 256),
         "r714": str(0b110), "r518": str(22 * 256), "r519": str(6 * 256), "r4109": "0"}
    snap = {k: ("sensor." + k, v, 0.1 if k in ("r404", "r405", "r406") else 1.0) for k, v in g.items()}
    s = modbus_prefill.infer(snap, {})
    none = modbus_prefill.infer({**snap, "r711": ("s", "0", 1.0)}, {})
    addrs = (0x194, 0x195, 0x196, 0x2C8, 0x2C9, 0x2CA, 0x206, 0x207, 0x100D)
    return check(s["dhw_setpoint"] == 52, s["dhw_legionella_temperature"] == 60, s["dhw_min_temperature"] == 45,
                 s["dhw_windows"] == "06:30-08:00", "dhw_windows" not in none,
                 s["dhw_legionella_interval_days"] == 3, s["silent_mode_windows"] == "22:00-06:00",
                 s["space_setpoint_unit"] == "flow", "mixing_valve_write_target_kind" not in s,
                 addrs == (404, 405, 406, 712, 713, 714, 518, 519, 4109), sugg=s)


def modbus_capacity_and_kind():
    snap = {"unit_capacity": ("s", "12", 1.0), "r4109": ("s", "0", 1.0)}
    s = modbus_prefill.infer(snap, {"heat_pump_cop_nominal": 4.0})
    two = modbus_prefill.infer(snap, {"two_zone_mode": "on"})
    return check(s["heat_pump_max_power"] == 3.0, two.get("mixing_valve_write_target_kind") == "flow",
                 "mixing_valve_write_target_kind" not in s, power=s["heat_pump_max_power"])


def modbus_slots():
    snap = {k: (v.entity_ids[0], "1", 1.0) for k, v in modbus_prefill.candidates("p").items() if k in modbus_prefill._NAMED}
    empty = modbus_prefill.infer(snap, {})
    full = modbus_prefill.infer(snap, {k: "sensor.z" for k in modbus_prefill._NAMED})
    slots = ["compressor_freq_sensor", "outdoor_temp_entity", "dhw_temp_entity", "heat_pump_supply_temp_entity",
             "heat_pump_return_temp_entity", "heat_pump_capacity_limited_entity", "heat_pump_fault_entity"]
    ids = {k: empty.get(k) for k in slots}
    return check(all(empty.get(k) for k in slots), not any(k in full for k in slots),
                 ids["heat_pump_supply_temp_entity"].endswith("leaving_water_temperature_t1"),
                 ids["heat_pump_return_temp_entity"].endswith("entering_water_temperature_tw_in"),
                 ids["compressor_freq_sensor"].endswith("actual_compressor_frequency"),
                 ids["heat_pump_capacity_limited_entity"].endswith("night_mode_frequency_reduction_active"), ids=ids)


def tuya_fault_slots():
    res = device_prefill.resolve_with_fallback(_tuya_records())
    snap = {k: (v.entity_ids[0], "1", v.scale) for k, v in res.roles.items()}
    s = modbus_prefill.infer(snap, {})
    full = modbus_prefill.infer(snap, {"heat_pump_fault_entity": "b.z", "heat_pump_fault_text_entities": ["s.z"]})
    return check(s.get("heat_pump_fault_entity") == "binary_sensor.hp_fault",
                 s.get("heat_pump_fault_text_entities") == ["sensor.hp_fault_description"],
                 "heat_pump_fault_entity" not in full, "heat_pump_fault_text_entities" not in full,
                 fault=s.get("heat_pump_fault_entity"))


def fault_effects():
    void = duty_switch.SwitchContext(fault=True).void_cause()
    from custom_components.heatpump_optimizer import pump_signals
    p = src(pump_signals.read)
    d = src(diagnostics)
    fl = src(fault_log.diagnostics_view)
    return check(void == "fault", "elif fault is True:" in p, "FREEZE_FAULT" in p,
                 "fault_log.diagnostics_view" in d, '"start"' in fl, '"end"' in fl, '"code' in fl, void=void)


def silent_fraction():
    cap = silent_mode.ceiling_kw(0.7, 5.0)
    one = silent_mode.compose(None, {"silent_mode_windows": "22:00-06:00", "silent_mode_power_fraction": 1.0}, NOW, 96, 0.25, 5.0)
    w = cf._prefill_row("silent_mode_power_fraction").widget.config
    return check(abs(cap - 3.5) < 1e-9, one is None, w["min"] == const.CAPACITY_FLOOR_FRACTION == 0.6, cap=cap, slider_min=w["min"])


def fallback_nothing_written():
    s = src(cf.HeatPumpOptimizerConfigFlow.async_step_device_prefill)
    return check('{"base": "prefill_device_unreadable"}' in s, "if not suggested:" in s, ok="unreadable when nothing suggested")


# -- assistant -----------------------------------------------------------------
def assistant_setup():
    brief = assistant.build_setup_brief()
    temps = [k for k in assistant.SETUP_KEYS if "temp" in k]
    s = src(assistant_flow.ConfigAssistantMixin.async_step_assistant_setup)
    body = json.dumps({"format": "hpo-suggest/1", "items": []})
    return check(list(brief) == ["questions"], not temps, "return await self.async_step_finish_setup()" in s,
                 "return await self.async_step_quick_setup()" in s, assistant._MAX_SUGGESTIONS == 12,
                 assistant.ANSWER_FORMAT_VERSION == "hpo-suggest/1", temps=temps, max=assistant._MAX_SUGGESTIONS)


def assistant_ai_task():
    s = src(assistant_flow.ConfigAssistantMixin.async_step_assistant_setup_ai_task)
    p = assistant.render_setup_prompt(assistant.build_setup_brief(), "en", "ZZNOTE")
    sel = assistant_flow.ai_task_entity_selector
    return check("ZZNOTE" in p, "assistant.render_setup_prompt(brief, lang, notes)" in s, "self._data" not in s,
                 "async_answer_from_ai_task(self.hass, entity, instructions" in s, callable(sel),
                 assistant.NOTES_FIELD == "assistant_notes", assistant.AI_TASK_FIELD == "ai_task_entity",
                 assistant_flow.AI_TASK_TIMEOUT_SECONDS == 60, ok="notes in prompt, not stored")


def assistant_errors():
    s = src(services.handle_suggest_settings)
    a = src(assistant_flow.async_answer_from_ai_task)
    p1 = assistant.parse_setup_answer("nonsense").error
    items = [{"key": f"k{i}", "value": 1, "reason": "r"} for i in range(13)]
    p2 = assistant.parse_setup_answer(json.dumps({"format": "hpo-suggest/1", "suggestions": items})).error
    p3 = assistant.parse_setup_answer(json.dumps({"format": "hpo-suggest/1", "items": items})).error
    orig = assistant_flow.ai_task_available
    try:
        assistant_flow.ai_task_available = lambda h: False
        err = raised(assistant_flow.async_answer_from_ai_task, NS(), "x.y", "p", [])
    finally:
        assistant_flow.ai_task_available = orig
    return check(getattr(err, "kind", None) == "unavailable", '"assistant_ai_task_unavailable"' in s, bool(p1), "too-many-items" in (p2, p3), assistant_flow.AI_TASK_TIMEOUT_SECONDS == 60,
                 "within 60 seconds" in s, "AI_TASK_TIMEOUT_SECONDS" in a, bad=p1, many=(p2, p3))


# -- config errors -----------------------------------------------------------
def tibber_errors():
    s = src(cf.HeatPumpOptimizerConfigFlow.async_step_user)

    class R:
        def __init__(self, st): self.status = st
        async def __aenter__(self): return self
        async def __aexit__(self, *a): return False
        async def json(self): return {}

    out = {}
    orig = cf.async_get_clientsession
    try:
        for st in (401, 500):
            cf.async_get_clientsession = lambda h, st=st: NS(post=lambda *a, **k: R(st))
            out[st] = asyncio.run(cf.validate_tibber_token(None, "t"))
    finally:
        cf.async_get_clientsession = orig
    return check(out == {401: "invalid_auth", 500: "cannot_connect"}, '"tibber_token_required"' in s,
                 '"price_entity_required"' in s, "PRICE_SOURCE_ENTITY" in s, verdicts=out)


def window_errors():
    f = dhw_schedule.spec_problem
    ok = f("06:00-08:30, 17:00-22:00")
    return check(ok is None, f("foo") == "invalid_dhw_windows", f("06:00-06:14") == "dhw_window_too_short",
                 f("06:00-06:15") is None, dhw_schedule.MIN_WINDOW_MINUTES == 15, ok=ok)


def window_step_effect():
    silent = silent_mode.compose(None, {"silent_mode_windows": "06:02-06:14", "silent_mode_power_fraction": 0.7}, NOW, 96, 0.25, 5.0)
    w = dhw_schedule.binding_windows(dhw_schedule.parse_windows("06:05-06:10"), 0.25)
    hits = [q / 4 for q in range(96) if dhw_schedule.hour_in_windows(q / 4, w)]
    ex = dhw_schedule.binding_windows(dhw_schedule.parse_windows("06:20-07:00"), 0.25)
    from custom_components.heatpump_optimizer.plan_step import PLAN_STEP_MINUTES
    return check(PLAN_STEP_MINUTES == 15, silent is None, hits == [6.0], ex[0][0] == 6.25,
                 silent=silent, dhw_steps=hits, bound=ex)


def silent_errors():
    cur = dict(cf._ABSENT_FALLBACKS)
    e1 = cf._silent_schedule_errors({"silent_mode_windows": "22:00-06:00", "silent_mode_power_fraction": 1.0}, cur)
    onoff = {"silent_mode_windows": "22:00-06:00", "silent_mode_power_fraction": 0.6,
             "heat_pump_max_power": 3.0, "heat_pump_min_power": 2.5}
    s = src(silent_mode.declared_modulation)
    from custom_components.heatpump_optimizer import entry_config
    cand = [dict(onoff, compressor_modulation=v) for v in ("on_off", False, "fixed")]
    cand.append(dict(onoff, heat_pump_modulation="on_off"))
    res = [silent_mode.no_level_left(c) for c in cand]
    orig = silent_mode.declared_modulation
    try:
        silent_mode.declared_modulation = lambda c: False
        e2 = cf._silent_schedule_errors(onoff, cur)
        lower = cf._silent_schedule_errors(dict(onoff, heat_pump_min_power=1.0), cur)
    finally:
        silent_mode.declared_modulation = orig
    return check(e1.get("silent_mode_power_fraction") == "silent_mode_fraction_uncapped",
                 e2.get("silent_mode_power_fraction") == "silent_mode_under_floor", not lower, e1=e1, on_off=e2)


def band_errors():
    E = comfort_band.errors
    d = cf._ABSENT_FALLBACKS
    got = {}
    for c in ({"min_temperature": 23, "target_temperature": 21}, {"max_temperature": 19, "target_temperature": 21},
              {"comfort_temp_day": 19, "comfort_temp_night": 22}, {"day_start_hour": 8, "day_end_hour": 8},
              {"comfort_temp_day": 28}):
        got.update({v: k for k, v in E(c, dict(d)).items()})
    want = {"min_above_target", "max_below_target", "night_above_day", "day_window_empty", "comfort_outside_band"}
    dmin = cf._dhw_min_too_close({"dhw_min_temperature": 46, "dhw_setpoint": 50}, {})
    ok5 = not cf._dhw_min_too_close({"dhw_min_temperature": 45, "dhw_setpoint": 50}, {})
    pw = cf._power_errors({"heat_pump_min_power": 5, "heat_pump_max_power": 3}, {})
    return check(want <= set(got), dmin, ok5, const.DHW_MIN_TEMP_SETPOINT_MARGIN == 5,
                 "min_power_above_max" in pw.values(), got=sorted(got))


def stored_range():
    s = src(cf._fit_stored_values) + src(cf._StoredValuesAlwaysFit)
    return check("ERROR_STORED_VALUE_OUT_OF_RANGE" in s, "_widen_to_fit" in s, ok="widen then error")


def flow_target():
    bad = cf._prefill_errors({"mixing_valve_write_target_kind": "flow"}, {"two_zone_mode": "off"})
    two = cf._prefill_errors({"mixing_valve_write_target_kind": "flow"}, {"two_zone_mode": "on"})
    ind = cf._prefill_errors({"mixing_valve_write_target_kind": "indoor"}, {"two_zone_mode": "off"})
    return check(bad.get("mixing_valve_write_target_kind") == "flow_target_needs_two_zone", not two, not ind,
                 EN["selector"]["mixing_valve_write_target_kind"]["options"]["indoor"] == "Indoor temperature", bad=bad)


def prefill_route():
    opt = EN["options"]["step"]["modbus_prefill"]["title"]
    return check(opt == "Pre-fill from a heat pump device", "modbus_prefill_prefix" in {r.key for r in cf._OPTION_FIELDS}, title=opt)


def heat_curve_collision():
    out = {k: cf._written_entity_collision({"heat_curve_displace_entity": "number.a", k: "number.a"})
           for k in cf._WRITTEN_ENTITY_KEYS}
    ek = const.CONF_HEAT_CURVE_DISPLACE_ENTITY
    out = {k: cf._written_entity_collision({ek: "number.a", k: "number.a"}) for k in cf._WRITTEN_ENTITY_KEYS}
    return check(all(v.get("base") == "heat_curve_entity_in_use" for v in out.values()), keys=cf._WRITTEN_ENTITY_KEYS)


def scenario_errors():
    from custom_components.heatpump_optimizer import scenario_offer
    s = src(scenario_offer)
    return check('"scenario_entity_required"' in s, '"scenario_entity_not_price"' in s,
                 'attrs.get("hypothetical") is False' in s, "abs(currency_factor - 1.0) < 1e-12" in s,
                 "not math.isfinite(val)" in s, ok="scenario verdicts")


def aborts():
    s = src(cf.HeatPumpOptimizerConfigFlow)
    return check("_abort_if_unique_id_configured" in s, 'reason="reauth_successful"' in s,
                 'reason="reconfigure_successful"' in s, "async_update_reload_and_abort" in s or "async_schedule_reload" in s or "async_reload" in s, ok="aborts")


def reload_on_abort():
    a = src(cf.HeatPumpOptimizerConfigFlow.async_step_reauth_confirm)
    b = src(cf.HeatPumpOptimizerConfigFlow._async_save_reconfigure)
    return check("reload" in a, "reload" in b, reauth="reload" in a, reconfigure="reload" in b)


# -- service exceptions ---------------------------------------------------------
def _hass(entries):
    return NS(config_entries=NS(async_get_entry=lambda i: entries.get(i), async_entries=lambda d: list(entries.values())))


def entry_lookup():
    from homeassistant.config_entries import ConfigEntryState
    a = raised(services._loaded_entries, _hass({}), "zz")
    ent = NS(domain=const.DOMAIN, state=ConfigEntryState.NOT_LOADED)
    b = raised(services._loaded_entries, _hass({"q": ent}), "q")
    c = raised(services._loaded_entries, _hass({}))
    two = NS(domain=const.DOMAIN, state=ConfigEntryState.LOADED)
    d = raised(services._assistant_target_entry, _hass({"a": two, "b": two}), None)
    k = [tkey(x) for x in (a, b, c, d)]
    return check(k == ["config_entry_not_found", "config_entry_not_loaded", "no_loaded_config_entry", "assistant_entry_id_required"], keys=k)


def _coords(cfg, dhw=True):
    return [("e1", NS(effective_config=cfg))]


def thermal_refusals():
    a = raised(services._refuse_house_fields_on_two_zones, _coords({"two_zone_mode": "on"}), {"house_thermal_mass": 5})
    b = raised(services._refuse_zone_fields_on_one_zone, _coords({"two_zone_mode": "off"}), {"upper_floor_thermal_mass": 5})
    zk = {r.key for r in cf._OPTION_FIELDS if r.step == "thermal_model_zones"}
    sch = {str(k) for k in services.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema}
    return check(tkey(a) == "set_thermal_params_house_field_two_zone", tkey(b) == "set_thermal_params_zone_field_one_zone",
                 {"upper_floor_heat_loss", "lower_floor_heat_loss", "two_zone_mode"} <= zk,
                 {"upper_floor_thermal_mass", "lower_floor_thermal_mass", "house_thermal_mass",
                  "house_heat_loss_coefficient"} <= sch, keys=(tkey(a), tkey(b)))


def dhw_refusals():
    orig = services.has_hot_water
    try:
        services.has_hot_water = lambda c: False
        a = raised(services._refuse_presence_without_tank, {"dhw_tank_volume": 200}, [("e", NS())])
        b = raised(services._refuse_hot_water_without_tank, [("e", NS())], "boost_no_hot_water", "x")
    finally:
        services.has_hot_water = orig
    coord = NS(thermal_params=NS(dhw_setpoint=50.0, dhw_min_temp=40.0), effective_config={})
    o2 = services._loaded_coordinators
    try:
        services._loaded_coordinators = lambda h, t=None: [("e", coord)]
        c = raised(services.handle_set_thermal_params, None, NS(data={"dhw_min_temperature": 46.0}))
    finally:
        services._loaded_coordinators = o2
    ph = getattr(c, "translation_placeholders", {})
    return check(tkey(a) == "set_thermal_params_no_hot_water", tkey(b) == "boost_no_hot_water",
                 tkey(c) == "set_thermal_params_dhw_min_no_deadband", ph.get("ceiling") == "45", ph=ph)


def assign_refusals():
    hass = NS(states=NS(get=lambda e: None if e == "sensor.no" else object()))
    a = raised(services.handle_assign_entity, hass, NS(data={"key": "indoor_temp_entity", "entity_id": "sensor.no"}))
    b = raised(services.handle_assign_entity, hass, NS(data={"key": "indoor_temp_entity", "entity_id": "switch.a"}))
    return check(tkey(a) == "assign_entity_missing", tkey(b) == "assign_entity_wrong_domain", keys=(tkey(a), tkey(b)))


def topology_refusals():
    a = raised(services._refuse_plumbing, "single_tank_valve", {next(iter(services.valve_store.PLUMBING_ANSWERS)): 1}, {}, None)
    orig = services.process_plant.dhw_answers_refused
    try:
        services.process_plant.dhw_answers_refused = lambda *a: True
        b = raised(services._refuse_plumbing, "x", {}, {}, None)
    finally:
        services.process_plant.dhw_answers_refused = orig
    o2 = services._loaded_entries
    try:
        services._loaded_entries = lambda h, t=None: [NS(data={}, options={})]
        c = raised(services.handle_apply_topology, None, NS(data={"layout": "two_tank_4way"}))
    finally:
        services._loaded_entries = o2
    k = (tkey(a), tkey(b), tkey(c))
    return check(k == ("apply_topology_plumbing_layout", "apply_topology_exchanger_tank", "apply_topology_unsupported"), keys=k)


def window_reasons():
    out = {}
    for name, spec in {"invalid_time": "aa-bb", "invalid_minute": "06:75-07:00", "invalid_hour": "25:00-26:00",
                       "selector_without_range": "weekdays", "invalid_range": "06:00", "empty_range": "06:00-06:00"}.items():
        e = raised(dhw_schedule.parse_windows, spec)
        out[name] = getattr(e, "reason", None)
    late = getattr(raised(dhw_schedule.parse_windows, "06:00-24:30"), "reason", None)
    sm = services._windows_refused("invalid_hour", "x")
    return check(all(k == v for k, v in out.items()), sm.translation_key == "windows_invalid_hour", got=out, late=late)


def band_service_refusals():
    cur = {"min_temperature": 18.0, "max_temperature": 23.0, "target_temperature": 21.0}
    v = {}
    for c in ({"min_temperature": 22}, {"max_temperature": 20}, {"comfort_temp_day": 19, "comfort_temp_night": 22},
              {"day_start_hour": 9, "day_end_hour": 9}, {"comfort_temp_day": 24}, {"comfort_temp_night": 17}):
        for x in comfort_band.violations(c, {**cf._ABSENT_FALLBACKS, **cur}):
            v[x.variant] = x.numbers
    want = {"min_above_target", "max_below_target", "night_above_day", "day_window_empty", "day_outside_band", "night_outside_band"}
    f = comfort_band.numbers(comfort_band.violations({"min_temperature": 22}, cur))
    return check(want <= set(v), "count" in f, got=sorted(v), count=f.get("count"))


def manual_plan_refusals():
    def r(**k):
        a = dict(dhw_slots=None, space_slots=None, expires_at=NOW + timedelta(hours=10), now=NOW)
        a.update(k)
        e = raised(manual_plan.build_override, **a)
        return getattr(e, "reason", None)
    t = lambda h: (NOW + timedelta(hours=h)).isoformat()
    got = [r(space_slots="x"), r(space_slots=[{"start": t(1)}]), r(space_slots=[{"start": "zz", "end": t(1)}]),
           r(space_slots=[{"start": t(2), "end": t(1)}]),
           r(space_slots=[{"start": t(1), "end": t(3)}, {"start": t(2), "end": t(4)}]),
           r(expires_at=NOW), r(space_slots=[{"start": t(21), "end": t(22)}])]
    none_ok = r(space_slots=None)
    want = ["slots_not_a_list", "invalid_slot", "invalid_datetime", "end_not_after_start", "slots_overlap",
            "expiry_not_future", "slot_beyond_window"]
    s = src(services.handle_apply_manual_plan)
    return check(got == want, none_ok is None, const.MANUAL_PLAN_WINDOW_HOURS == 20,
                 '"manual_plan_invalid_expires_at"' in s or 'manual_plan_invalid_expires_at' in s, got=got)


def away_refusal():
    o = services._loaded_coordinators
    services._loaded_coordinators = lambda h, t=None: []
    try:
        e = raised(services.handle_set_away, None, NS(data={"return_time": "nonsense"}))
    finally:
        services._loaded_coordinators = o
    return check(tkey(e) == "away_invalid_return_time", key=tkey(e))


def boost_refusals():
    a = raised(services._boost_minutes, NS(data={"duration": 1}), "duration")
    b = raised(services._refuse_block_shape, NS(data={}), "all", False)
    c = raised(services._refuse_block_shape, NS(data={"duration": 30}), "dhw", True)
    ok = raised(services._refuse_block_shape, NS(data={}), "dhw", True)
    ph = a.translation_placeholders
    return check(tkey(a) == "boost_invalid_duration", tkey(b) == "boost_all_needs_block",
                 tkey(c) == "block_length_needs_all", ok is None, boost.BOOST_HOURS == 2, ph=ph)


def run_and_sim_refusals():
    async def none(c): return "no_prices"
    async def other(c): return "boom"
    o1, o2 = services._loaded_coordinators, services.async_optimize_now
    try:
        services._loaded_coordinators = lambda h, t=None: [("e", None)]
        services.async_optimize_now = none
        a = raised(services.handle_run_optimization, None, NS(data={}))
        services.async_optimize_now = other
        b = raised(services.handle_run_optimization, None, NS(data={}))
    finally:
        services._loaded_coordinators, services.async_optimize_now = o1, o2
    s = src(coordinator.HeatPumpOptimizerCoordinator)
    ks = [services._simulate_refused("e", {"error": x}).translation_key
          for x in ("no_plan", "no_prices", "invalid_wood_slots", "wood_fuel_not_ready", "zz")]
    return check(tkey(a) == "run_optimization_no_prices", tkey(b) == "run_optimization_solve_failed",
                 "if len(prices) < 4:" in s,
                 ks == ["simulate_plan_no_plan", "simulate_plan_no_prices", "simulate_plan_invalid_wood_slots",
                        "simulate_plan_wood_fuel_not_ready", "simulate_plan_failed"], keys=ks)


def wood_slot_rules():
    st = [NOW + timedelta(hours=i) for i in range(24)]
    f = lambda x: wood_fuel._wood_slots_error(x, st)
    g = {"start": st[1].isoformat(), "end": st[3].isoformat(), "liters": 40}
    ready = {"wood_type": next(iter(wood_fuel.WOOD_KWH_M3)), "wood_packing": next(iter(wood_fuel.WOOD_KWH_M3["birch"])),
             "wood_price_sek_m3": 500, "wood_furnace_efficiency": 70}
    r = lambda **k: wood_fuel._wood_override_fuel({}, {**ready, **k})
    return check(f("x") == "invalid_wood_slots", f([g]) is None, f([{**g, "end": g["start"]}]) == "invalid_wood_slots",
                 f([{**g, "liters": 0}]) == "invalid_wood_slots", r() is not None, r(wood_type=None) is None,
                 r(wood_packing=None) is None, r(wood_price_sek_m3=0) is None, r(wood_furnace_efficiency=9) is None,
                 r(wood_furnace_efficiency=96) is None, ok="slot and fuel rules")


def restore_and_diag_and_reset():
    d = src(services.handle_diagnose_interval)
    rs = src(services.handle_restore_snapshot)
    fr = src(services.handle_factory_reset)
    b = src(snapshots.SnapshotStore.best_restore) if hasattr(snapshots, "SnapshotStore") else src(snapshots)
    from custom_components.heatpump_optimizer import accuracy
    return check("ProcessWorkerUnavailable" in d, "diagnose_interval_failed" in d,
                 "restore_learned_snapshot_no_refit" in rs, "restore_learned_snapshot_no_snapshot" in rs,
                 accuracy.REFIT_SETTLED_DAYS == 3, "healthy" in b, "BIAS_BAND_C" in src(snapshots),
                 "if not await async_factory_reset" in fr, "factory_reset_not_applied" in fr, settled=accuracy.REFIT_SETTLED_DAYS)


def factory_reset_unload():
    s = src(coordinator.async_factory_reset)
    w = src(coordinator._async_rewrite_entry)
    return check(s.index("_async_save_snapshots") < s.index("_async_rewrite_entry"),
                 "async_unload" in w, "return False" in w, w.index("return False") < w.index("await documents()") if "await documents()" in w else True,
                 ok="undo snapshot saved first; refused unload returns False")


def sysid_refusals():
    cfg = sysid.SysIdConfig()
    a = sysid.armable(cfg, NOW, None, 0, None, None, sweep=[(1, 1.0)])[1]
    probe = NS()
    b = sysid.armable(cfg, NOW, None, 0, probe, None, sweep=[])[1]
    c = sysid.armable(cfg, NOW, None, cfg.converged_samples, None, None)[1]
    d = sysid.armable(cfg, NOW, NOW - timedelta(days=0.5), 0, None, None)[1]
    keys = [getattr(x, "key", None) for x in (a, b, c, d)]
    s = src(sysid.arm_refusal)
    av = src(sysid)
    return check(keys == ["sweep_no_flow", "sweep_narrow", "converged_no_flow", "fit_recent_no_flow"],
                 'ArmCause("running")' in s, 'ArmCause("cannot_arm")' in s, "ARM_REFUSED_DISABLED" in s,
                 "converged_probe_recent" in sysid.ARM_REFUSAL_KEYS, "fit_recent_probe_recent" in sysid.ARM_REFUSAL_KEYS,
                 'ArmCause("slab_unconfigured")' in av, 'return None, ArmCause(f"{why.key}_{waits.key}"' in av, keys=keys,
                 fit_min=cfg.min_days_between_runs)


def sysid_disabled():
    lab = EN["options"]["step"]["learning"]["data"]["system_identification_enabled"]
    from custom_components.heatpump_optimizer import button
    s = src(button)
    return check(lab == "Allow a one-off measurement experiment", "system_identification_enabled" in
                 {r.key for r in cf._OPTION_FIELDS}, "system_identification_disabled" in s, label=lab)


def update_errors():
    t = src(coordinator._fail_update_held)
    w = src(coordinator._optimize_in_process) if hasattr(coordinator, "_optimize_in_process") else src(coordinator)
    return check('"update_failed"' in t or "_UPDATE_FAILED" in t, '"process_worker_timeout"' in w,
                 "the last plan stays in effect" in w, "n > WORKER_FALLBACK_CAP" in w, "cycles=str(n)" in w, ok="worker and update raises")


def price_errors():
    def run(cfg, state=None):
        st, f = asyncio.run(price_model.pull_prices(None, cfg, state))
        return f.price_suffix
    a = run({"price_source": "tibber"})
    b = run({"price_source": const.PRICE_SOURCE_ENTITY, "price_entity": "sensor.p"}, None)
    c = run({"price_source": const.PRICE_SOURCE_ENTITY, "price_entity": "sensor.p"}, NS(state="1", attributes={"a": 1}))
    d = price_model.prices_from_tibber_payload({"data": {"viewer": {"homes": []}}}).price_suffix
    e = price_model.prices_from_tibber_payload({"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {}}}]}}}).price_suffix
    n = price_model.fetch_error(asyncio.TimeoutError(), "x").price_suffix
    out = {}
    orig = price_model._tibber_post
    try:
        for code in (401, 503):
            async def fake(*a, code=code): return code, None
            price_model._tibber_post = fake
            out[code] = asyncio.run(price_model.pull_prices(None, {"tibber_token": "t"}))
    finally:
        price_model._tibber_post = orig
    r = src(coordinator._raise_price_failed)
    return check(a == "_no_token", b == "_entity_empty", c == "_entity_no_series", d == "_no_homes", e == "_no_prices",
                 n == "_network", out[401][0] == "reauth", out[503][1].price_suffix == "_http_status",
                 '"tibber_auth_failed"' in r, got=(a, b, c, d, e, n))


def debug_inactive():
    from custom_components.heatpump_optimizer import debugger
    o = debugger.collector_for
    debugger.collector_for = lambda c: None
    try:
        e = raised(debugger.async_command, None, NS(runtime_data=None, entry_id="e"), "stop")
    finally:
        debugger.collector_for = o
    return check(tkey(e) == "debug_collect_inactive", key=tkey(e))


def quiet_overlap():
    a = quiet_windows.overlap_problem("", "10:00-12:00", "11:00-13:00")
    b = quiet_windows.overlap_problem("11:00-13:00", "10:00-12:00", "")
    return check(a.kind == "hot_water", b.kind == "silent", a.window == "10:00-12:00", a=a, b=b)


def assistant_service_errors():
    a = raised(services.handle_suggest_settings, None, NS(data={}))
    b = raised(services.handle_suggest_settings, None, NS(data={"answer": "x", "ai_task_entity": "a.b"}))
    s = src(services.handle_suggest_settings) + src(services._entry_brief)
    return check(tkey(a) == "assistant_one_source", tkey(b) == "assistant_one_source",
                 all(k in s for k in ('"assistant_brief_failed"', '"assistant_bad_format"', '"assistant_too_many"')), keys=(tkey(a), tkey(b)))


# -- options menus ------------------------------------------------------------
def menus():
    nodes = {n.step: n for n in cf._MENU_NODES}
    bad = []
    for step, page in EN["options"]["step"].items():
        for k, lab in page.get("menu_options", {}).items():
            if step == "find_setting" or k == "back":
                continue
            n = nodes.get(k)
            if n is None or n.menu != step:
                bad.append((step, k))
    return check(not bad, len(nodes) > 30, bad=bad)


def menu_contents():
    kids = {}
    for n in cf._MENU_NODES:
        kids.setdefault(n.menu, []).append(n.step)
    want = {"menu_overview_setup": {"setup_overview", "quick_setup", "modbus_prefill", "all_settings"},
            "menu_comfort_hot_water": {"comfort", "away", "rooms", "hot_water"},
            "menu_hot_water_hardware": {"hot_water_tank", "hot_water_pumps"},
            "menu_savings_energy": {"tuning", "menu_grid", "solar_pv"},
            "menu_grid": {"grid", "grid_fees", "grid_connection"},
            "menu_heating_building": {"building", "building_preset", "heat_curve", "menu_thermal_model"},
            "menu_thermal_model": {"thermal_model", "thermal_model_zones"},
            "menu_sensors": {"entities", "entities_metering", "entities_pump"},
            "menu_learning_system": {"learning", "learning_features", "factory_reset"}}
    miss = {m: sorted(v - set(kids.get(m, []))) for m, v in want.items() if v - set(kids.get(m, []))}
    g = {r.key for r in cf._OPTION_FIELDS if r.step == "grid_connection"}
    return check(not miss, "find_setting" in kids[settings_index.INIT_STEP],
                 {"fuse_guard_enabled", "peak_guard_enabled"} <= g, missing=miss)


def find_and_text():
    s = [settings_index.Setting("p", "Page", None, "k", "Fuse size", "the main thing", "")]
    a = settings_index.matches(s, "fuse")
    b = settings_index.matches(s, "main thing")
    f = src(settings_index.find_step)
    red = diagnostics.TO_REDACT
    return check(bool(a), bool(b), "custom_value=True" in f, "return await flow.async_step_init()" in f,
                 "async_show_menu(step_id=FIND_STEP, menu_options=found)" in f,
                 {const.CONF_TIBBER_TOKEN, "name", *diagnostics.LOCATION_KEYS, *diagnostics.AWAY_ENTITY_KEYS} <= set(red), "redacted(" in src(settings_index.index),
                 "async_update_entry" not in src(settings_index.text_step), "```text" in src(settings_index.render), redact=sorted(red))


def entities_page():
    rows = [r for r in cf._OPTION_FIELDS if r.step == "entities"]
    req = [r.key for r in rows if r.required is True]
    k = {r.key for r in rows}
    s = src(cf._clear_absent)
    return check(req == ["weather_entity"], {"heat_pump_switch_entity", "space_setpoint_entity", "tibber_token", "price_entity"} <= k,
                 "row.default is _STORED and not cleaned.get(row.key)" in s, "after_save" in {str(x) for x in cf._options_schema({}).schema},
                 "price_entity_required" in src(cf.HeatPumpOptimizerOptionsFlow._entities_errors),
                 "tibber_token_required" in src(cf.HeatPumpOptimizerOptionsFlow._entities_errors), required=req)


PROBES = {f"c2_{f.__name__}": f for f in [
    qs_buffer, qs_store_gate, qs_questions, qs_wood_settings_recorded, qs_fire_gate,
    qs_two_tank_needs_only_probe_and_valve, qs_wood_energy, overview, prefill_flow, prefill_notes, prefill_labels,
    device_dhw_setpoint_is_register_times_tenth, device_dhw_min_is_register_times_tenth,
    device_legionella_is_register_times_tenth, prefill_windows_turns_dhw_on, modbus_registers, modbus_capacity_and_kind,
    modbus_slots, tuya_fault_slots, fault_effects, silent_fraction, fallback_nothing_written, assistant_setup,
    assistant_ai_task, assistant_errors, tibber_errors, window_errors, window_step_effect, silent_errors, band_errors,
    stored_range, flow_target, prefill_route, heat_curve_collision, scenario_errors, aborts, reload_on_abort,
    entry_lookup, thermal_refusals, dhw_refusals, assign_refusals, topology_refusals, window_reasons,
    band_service_refusals, manual_plan_refusals, away_refusal, boost_refusals, run_and_sim_refusals, wood_slot_rules,
    restore_and_diag_and_reset, factory_reset_unload, sysid_refusals, sysid_disabled, update_errors, price_errors,
    debug_inactive, quiet_overlap, assistant_service_errors, menus, menu_contents, find_and_text, entities_page]}
