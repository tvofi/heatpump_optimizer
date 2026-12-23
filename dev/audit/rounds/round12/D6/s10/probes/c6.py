"""D6/s10 chunk 6 probes. ok is True when production agrees with the English/Finnish text."""
import inspect
import itertools
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS

from custom_components import heatpump_optimizer as pkg
from custom_components.heatpump_optimizer import (
    accuracy, away, config_flow as cf, const, coordinator as co, cop_law, curve_learning,
    dhw_schedule, entry_config, flow_meter, grid_fee, hybrid_source, mixing_valve,
    modbus_prefill, name_match, presets, price_model, pump_arbiter, pump_signals,
    pv_forecast, replay_doc, room_source, snapshots, tariff, thermal_model,
)

ROOT = Path(pkg.__file__).parent
UTC = timezone.utc
T0 = datetime(2026, 1, 5, 12, 0, tzinfo=UTC)  # a Monday
src = inspect.getsource
FI = json.loads((ROOT / "translations/fi.json").read_text())


def keys(step):
    return {r.key for r in cf._page_rows(step, {"wood_furnace_enabled": True, "dhw_enabled": True, "two_zone_mode": "on"})}


def has(step, *want):
    got = keys(step)
    return set(want) <= got, f"{step}: missing={sorted(set(want) - got)}"


def allof(*pairs):
    bad = [n for n, ok in pairs if not ok]
    return not bad, "ok" if not bad else f"failed: {bad}"


# -- grid fees -------------------------------------------------------------
def _sched(mode, **kw):
    cfg = {"grid_fee_mode": mode, "grid_fee_fixed": 0.1, "grid_fee_rules": "= 0.2", **kw}
    return grid_fee.GridFeeSchedule.from_config(cfg)


def fee_fixed_modes():
    v = {m: round(_sched(m).current_fee(T0, 0.5), 3) for m in ("none", "rules", "entity")}
    return v == {"none": 0.0, "rules": 0.3, "entity": 0.6}, str(v)


def fee_rules_grammar():
    r = grid_fee.parse_rules("Nov-Mar Mon-Fri 06:00-22:00 = 0.25\n= 0,25\nJul = 0.1")
    s = grid_fee.GridFeeSchedule("rules", 0.0, grid_fee.parse_rules("= 0.1\nNov-Mar Mon-Fri 06:00-22:00 = 0.25"))
    both = s.current_fee(T0)
    c = grid_fee.parse_rules("Nov-Mar Mon-Fri 06:00-22:00 = 0,25")
    ok = [x.rate for x in r] == [0.25, 0.25, 0.1] and abs(both - 0.35) < 1e-9 and len(c) == 1 and c[0].rate == 0.25
    return ok, f"rates={[x.rate for x in r]} overlap={both} comma={[x.rate for x in c]}"


def fee_entity_every_step():
    s = grid_fee.GridFeeSchedule("entity", 0.0, [])
    v = list(s.fee_vector([T0 + timedelta(minutes=15 * i) for i in range(4)], 0.4))
    st = NS(state="40", attributes={"unit_of_measurement": "öre/kWh"})
    val = co._entity_price(NS(states=NS(get=lambda _e: st)), "sensor.x")
    return v == [0.4] * 4 and abs(val - 0.4) < 1e-9, f"vector={v} ore->{val}"


def contract_fixed():
    s = src(co.HeatPumpOptimizerCoordinator._contract_comparison)
    ok = "if kwh > 0 and fixed_price > 0:" in s and "fixed_cost = kwh * fixed_price" in s and "month = month or month_key(dt_util.now())" in s
    name = FI["entity"]["sensor"]["cost_contract_comparison"]["name"]
    return ok and name == "Kustannus: sopimusvertailu", f"gate fixed_price>0={ok} fi={name}"


# -- learning features ------------------------------------------------------
def lf_fields():
    got = {r.key for r in cf._OPTION_FIELDS if r.step == "learning_features"}
    want = {"open_window_relax_enabled", "outage_recovery_enabled", "precip_type_enabled", "snow_roof_factor_enabled",
            "capacity_curve_enabled", "curve_learning_enabled", "internal_gains_learning_enabled",
            "solar_aperture_learning_enabled", "immersion_feedback_enabled"}
    groups = {r.key: r.group for r in cf._OPTION_FIELDS if r.step == "learning_features"}
    ok = want <= got and groups["open_window_relax_enabled"] == "weather" and groups["capacity_curve_enabled"] == "model" \
        and groups["immersion_feedback_enabled"] == "plant"
    return ok, f"{sorted(got)}"


def open_window_detector_free():
    s = src(__import__("custom_components.heatpump_optimizer.learning_freeze", fromlist=["x"]))
    ok = "if sample in _ROOM_AIR_KINDS and facts.ventilation:" in s and "open_window_relax" not in s
    return ok, "freeze on facts.ventilation, not gated by the option" if ok else "gated"


def _bands(min_temp):
    cfg = NS(**{n: 21.0 for n in away._CONFIG_FIELDS}) if hasattr(away, "_CONFIG_FIELDS") else None
    orig = away._setback_fields
    away._setback_fields = lambda _c, _s: {"min_temp": min_temp}
    try:
        th = NS(**{n: 50.0 for n in away._DHW_FIELDS})
        return away.solve_bands(cfg, th, None, (const.OPEN_WINDOW_RELAX_C,))[0]["min_temp"]
    finally:
        away._setback_fields = orig


def open_window_relax_amount():
    a, b = _bands(19.0), _bands(14.0)
    default_off = const.DEFAULT_OPEN_WINDOW_RELAX_ENABLED is False
    # "lowers by 1 C, never below 15 C": min 19 -> 18, and min 14 must not be RAISED
    return a == 18.0 and b <= 14.0 and default_off, f"19->{a}, 14->{b} (form allows min 14), default_off={default_off}"


def open_window_default_off():
    return const.DEFAULT_OPEN_WINDOW_RELAX_ENABLED is False, str(const.DEFAULT_OPEN_WINDOW_RELAX_ENABLED)


def outage_why():
    s = src(co._outage_reading)
    return const.OUTAGE_GAP_MINUTES == 90.0 and "Update gap" in s, f"gap={const.OUTAGE_GAP_MINUTES}"


def outage_first_kw():
    tr = tariff.PeakTracker(month="2026-01", peaks=[6.0, 5.0, 4.0])
    thr = tr.threshold_kw(NS(peaks_averaged=3))
    s = src(co.HeatPumpOptimizerCoordinator._solve_inputs) if hasattr(co.HeatPumpOptimizerCoordinator, "_solve_inputs") else src(co)
    cond = "self._outage_recovery_active(now) and not np.isfinite(threshold)" in s
    ok = not cond or not math.isfinite(thr)
    return ok, (f"2 h={const.OUTAGE_RECOVERY_HOURS} dhw={const.OUTAGE_DHW_DELAY_MINUTES}; threshold forced to 0 only when "
                f"not finite (cond={cond}); with peaks recorded this month the threshold stays {thr} kW")


def precip_snow():
    import numpy as np
    share = co._liquid_fraction(np.array([1.0, 1.0]), np.array([0.7, 0.0]))
    s = src(co.HeatPumpOptimizerCoordinator._fetch_solar_forecast)
    ok = list(share) == [0.0, 1.0] and const.DEFAULT_PRECIP_TYPE_ENABLED is False and "SOLAR_SOURCE_OPEN_METEO" in s
    body = src(co)
    ok = ok and "snow = self._open_meteo.snowfall_for(step_start, step)" in body and "precip_array * _liquid_fraction(" in body
    return ok, f"liquid={list(share)}; snowfall read only from self._open_meteo"


def snow_roof():
    ok = const.SNOW_ROOF_DAYS == 2.0 and const.SNOW_ROOF_DAMPING == 0.5 and "s * SNOW_ROOF_DAMPING" in src(co)
    return ok, f"days={const.SNOW_ROOF_DAYS} damping={const.SNOW_ROOF_DAMPING} heavy={const.SNOW_HEAVY_CM}cm"


def capacity_curve():
    s = src(co.HeatPumpOptimizerCoordinator._capacity_caps)
    f = src(co.HeatPumpOptimizerCoordinator._fold_capacity_envelope)
    ok = const.CAPACITY_FLOOR_FRACTION == 0.6 and "floor = max(CAPACITY_FLOOR_FRACTION * p_max" in s \
        and "/ 3.0" in f and "np.clip(power_for_heat_per_cop_kw" in s
    return ok, f"floor={const.CAPACITY_FLOOR_FRACTION}, 3 C outdoor buckets of delivered heat"


def _run_curve(margin, days):
    c = curve_learning.CurveLearner()
    hist = []
    for d in range(days):
        c.record_day(T0 + timedelta(days=d), margin)
        hist.append(c.bias)
    return c, hist


def curve_rate():
    c, h = _run_curve(1.0, 40)
    worst = max(h[i] - h[i + 6] for i in range(len(h) - 6))
    worst = max(worst, -h[6])
    c.record_day(T0 + timedelta(days=41), -0.1)
    nothing, h2 = _run_curve(0.1, 20)
    ok = worst <= 0.6 + 1e-9 and c.bias == 0.0 and nothing.bias == 0.0
    return ok, f"max creep in 7 days={worst:.2f} K; after miss={c.bias}; margin 0.1 gives {nothing.bias}"


def curve_only_cools():
    c, _ = _run_curve(5.0, 200)
    return curve_learning.BIAS_MAX == 0.0 and c.bias <= 0.0, f"range=[{curve_learning.BIAS_MIN},{curve_learning.BIAS_MAX}]"


def gains_tether():
    p = thermal_model.ThermalParameters(internal_gains=0.3)
    prof = [0.8] * 24
    fl = __import__("custom_components.heatpump_optimizer.fabric_learning", fromlist=["x"])
    kept = fl.fold_internal_gains(prof, p, T0, 0.0, 1.0)[12]
    cur = None
    for _ in range(2000):
        cur = fl.fold_internal_gains(cur, p, T0, 0.5, 1.0)
    top = cur[12]
    # "gently tethered to the configured value": a drifted hour must move back toward 0.3
    return kept < 0.8, (f"configured 0.3: hour at 0.8 with zero residual stays {kept}; it climbs to {top:.2f} "
                        f"(hard clip {const.INTERNAL_GAINS_MAX_FACTOR}x), no pull back")


def gains_dark():
    s = src(co.HeatPumpOptimizerCoordinator._fold_internal_gains)
    return "if is_sunlit_interval(previous_state.solar_radiation):\n            return" in s and "int(previous_time.hour) % 24" in src(
        __import__("custom_components.heatpump_optimizer.fabric_learning", fromlist=["x"]).fold_internal_gains), "sunlit skipped, per hour"


def aperture_range():
    v = (const.SOLAR_APERTURE_MIN, const.SOLAR_APERTURE_MAX)
    return abs(v[0] - 1 / 3) < 0.005 and v[1] == 2.0, f"SOLAR_APERTURE_MIN/MAX={v}"


def immersion_margin():
    now = T0
    mk = lambda n, on: co.HeatPumpOptimizerCoordinator._immersion_dhw_margin(
        NS(_config=NS(immersion_feedback_enabled=on), _immersion_events=[(now - timedelta(days=i)).isoformat() for i in range(n)],
           _ctx=NS(_config=NS(immersion_feedback_enabled=on))), now)
    v = (mk(3, True), mk(2, True), mk(3, False))
    line = pump_signals.resistive_carve_out(NS(dhw_booster=None, backup_heater=None), latched=True, immersion_element=True,
                                            actual_kw=8.0, threshold_kw=6.0, hours=1.0)
    return v == (2.0, 0.0, 0.0) and line is not None, f"margin={v} ledger={line}"


def immersion_late():
    s = src(co.HeatPumpOptimizerCoordinator._immersion_dhw_margin)
    return "return 2.0 if recent >= 3 else 0.0" in s, "3 events in 14 days raise the DHW ready margin"


# -- zones -------------------------------------------------------------------
def zones_page():
    return has(
        "thermal_model_zones", const.CONF_TWO_ZONE_MODE, const.CONF_INTER_ZONE_TRANSFER, const.CONF_SOLAR_ORIENTATION_FACTOR,
        const.CONF_RADIATOR_POWER_FRACTION, const.CONF_UPPER_FLOOR_THERMAL_MASS)


def two_zone_modes():
    f = thermal_model.two_zone_from_config
    z = thermal_model.TWO_ZONE_FIELDS
    one = {next(iter(z)): 5.0}
    v = (f({"two_zone_mode": "off", **one}), f({"two_zone_mode": "on"}), f({"two_zone_mode": "auto", **one}), f({"two_zone_mode": "auto"}))
    every = all(f({k: 1.0}) for k in z)
    p = thermal_model.ThermalParameters.from_config({"two_zone_mode": "on"})
    return v == (False, True, True, False) and every and p.upper_floor_thermal_mass > 0, f"{v}"


# -- modbus prefill -------------------------------------------------------------
def _snap():
    c = modbus_prefill.candidates("hp")
    states = {}
    for role, rr in c.items():
        states[rr.entity_ids[0]] = "1"
    vals = {"sensor.hp_gchv_r404": "500", "sensor.hp_gchv_r405": "600", "sensor.hp_gchv_r406": "450",
            "sensor.hp_gchv_r518": str(22 * 256), "sensor.hp_gchv_r519": str(6 * 256), "sensor.hp_gchv_r711": "2",
            "sensor.hp_gchv_r712": str(5 * 256), "sensor.hp_gchv_r713": str(7 * 256), "sensor.hp_gchv_r714": "2",
            "sensor.hp_gchv_r4109": "0", "sensor.hp_unit_capacity": "8"}
    states.update(vals)
    return modbus_prefill.snapshot(lambda e: NS(state=states[e]) if e in states else None, c)


def prefill_values():
    got = modbus_prefill.infer(_snap(), {})
    want = {const.CONF_DHW_SETPOINT, const.CONF_DHW_MIN_TEMP, const.CONF_DHW_WINDOWS,
            const.CONF_DHW_LEGIONELLA_TEMP, const.CONF_DHW_LEGIONELLA_INTERVAL_DAYS, const.CONF_SILENT_MODE_WINDOWS,
            const.CONF_HEAT_PUMP_MAX_POWER, const.CONF_SPACE_SETPOINT_UNIT, const.CONF_OUTDOOR_TEMP_ENTITY,
            const.CONF_DHW_TEMP_ENTITY, const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY}
    return want <= set(got), f"missing={want - set(got)}"


def prefill_no_house():
    got = set(modbus_prefill.infer(_snap(), {}))
    house = set(thermal_model.TWO_ZONE_FIELDS) | {const.CONF_BUILDING_ERA, const.CONF_BUILDING_STRUCTURE, const.CONF_HEATED_AREA,
                                          const.CONF_UPPER_EMITTER, const.CONF_LOWER_EMITTER, const.CONF_MIXING_VALVE_MODE}
    return not got & house, f"house keys suggested={got & house}"


def prefill_clear_left():
    s = src(cf.HeatPumpOptimizerOptionsFlow.async_step_modbus_prefill)
    ok = 'if value not in (None, "")' in s and "saved[CONF_MODBUS_PREFILL_PREFIX] = matched_prefix" in s \
        and "prefix if snap else None" in s and "if device_id:" in s
    return ok, "blank dropped; prefix saved only when snap non-empty; device wins over prefix"


def prefill_fields():
    s = cf._prefill_device_schema()
    got = {r.key for r in cf._OPTION_FIELDS if r.step == "modbus_prefill"}
    ok = "prefill_device" in {str(k.schema) for k in s} and {"modbus_prefill_prefix", "prefill_offer"} <= got
    return ok, f"{got}"


def prefill_slots():
    snap = _snap()
    ids = {k: snap[k][0] for k in (const.CONF_OUTDOOR_TEMP_ENTITY, const.CONF_DHW_TEMP_ENTITY,
                                   const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY,
                                   const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY)}
    empty = modbus_prefill.infer(snap, {})
    full = modbus_prefill.infer(snap, {k: "sensor.other" for k in ids})
    want = ["outdoor_air_temperature", "dhw_tank_temperature", "leaving_water_temperature_t1",
            "entering_water_temperature_tw_in", "night_mode_frequency_reduction_active"]
    ok = all(empty[k] == v for k, v in ids.items()) and not set(ids) & set(full) \
        and all(v.endswith("hp_" + w) for v, w in zip(ids.values(), want))
    return ok, f"{list(ids.values())}"


def offer_heatpump_only():
    R = __import__("custom_components.heatpump_optimizer.device_prefill", fromlist=["x"])
    po = __import__("custom_components.heatpump_optimizer.prefill_offer", fromlist=["x"])
    fields = R.EntityRecord._fields
    base = dict(entity_id="sensor.weather_station_outdoor_temperature", platform="netatmo", unique_id="x1",
                translation_key=None, device_class="temperature", unit="°C", unit_of_measurement="°C",
                original_name="Outdoor temperature", name=None, device_id="d")
    rec = R.EntityRecord(**{f: base.get(f) for f in fields})
    got = po.offered({"d": [rec]})
    return not got, f"a lone weather-station outdoor temperature sensor is offered: {bool(got)} roles={[list(r.roles) for r in got.values()]}"


def offer_default_off():
    ok = const.DEFAULT_PREFILL_OFFER is False and "entry.options.get(CONF_PREFILL_OFFER" in src(cf._prefill_offer_stored)
    return ok, f"default={const.DEFAULT_PREFILL_OFFER}, stored in entry options"


# -- factory reset --------------------------------------------------------------
def reset_kept_learned():
    names = [n for n, _ in co._FACTORY_VOID]
    st = room_source.SlotState
    learned = [f for f in getattr(st, "__dataclass_fields__", {}) if f in ("coeff_kw_per_k", "tau_h")]
    stores = src(co._restored_stores) + src(co.async_factory_reset) + src(co._async_rewrite_entry)
    cleared = any("room_source" in n for n in names) or "room_source" in stores
    return (not learned) or cleared, f"room_source store holds learned {learned}; voided stores={names}; cleared={cleared}"


def reset_settings_all():
    dropped_data, dropped_opts = entry_config.factory_settings(
        {}, {"solar_forecast_source": "open_meteo", "ecl110_qos": 2, "ecl110_command_topic": "a/b", "price_weight": 3},
        two_zone=False, dhw=False, wood=False)
    left = {k for k in dropped_opts if k in ("solar_forecast_source", "ecl110_qos", "ecl110_command_topic")}
    return not left, f"survive a settings reset though not in the kept list: {sorted(left)}"


def reset_kept_wiring():
    k = entry_config.FACTORY_KEPT
    want = ["outdoor_temp_entity", const.CONF_PRICE_SOURCE, const.CONF_MAIN_FUSE_A, const.CONF_UPPER_EMITTER,
            const.CONF_MIXING_VALVE_MODE, const.CONF_DHW_ENABLED, const.CONF_WOOD_FURNACE_ENABLED, const.CONF_TWO_ZONE_MODE]
    return all(x in k for x in want) and "price_weight" not in k, "wiring kept, settings dropped"


def reset_snapshot_week():
    s = src(co.async_factory_reset)
    r = snapshots.SnapshotRing()
    r.take(T0, {}, {}, False, {"scope": "both"})
    undo = r.undo_target() is r.snapshots[-1] and not r.due(T0 + timedelta(days=6.9)) and r.due(T0 + timedelta(days=7))
    order = s.index("_snapshot_ring.take(") < s.index("_async_rewrite_entry(")
    rw = src(co._async_rewrite_entry)
    return undo and order and "async_unload" in rw and "async_setup" in rw, f"undo={undo} snapshot-first={order}"


def reset_form():
    keys_ = {str(k.schema) for k in cf._FACTORY_RESET_SCHEMA.schema}
    s = src(cf.HeatPumpOptimizerOptionsFlow.async_step_factory_reset)
    ok = keys_ == {"scope", "confirm"} and 'if not user_input.get("confirm"):' in s and "_parent_menu" in s \
        and set(const.FACTORY_RESET_SCOPES) == {"settings", "learners", "both"}
    return ok, f"{keys_} scopes={const.FACTORY_RESET_SCOPES}"


def reset_aborts():
    s = src(cf.HeatPumpOptimizerOptionsFlow.async_step_factory_reset)
    rw = src(co._async_rewrite_entry)
    ok = "factory_reset_not_loaded" in s and '"factory_reset_done" if done else "factory_reset_not_applied"' in s \
        and "if not await hass.config_entries.async_unload(entry.entry_id):\n        return False" in rw \
        and FI["services"]["restore_learned_snapshot"]["name"] == "Palauta opittu tilannekuva"
    return ok, "aborts and unload-refusal path"


# -- assistant ------------------------------------------------------------------
def assistant_no_comfort_temps():
    marked = {r.key for r in cf._OPTION_FIELDS if r.suggest}
    temps = {const.CONF_TARGET_TEMP, const.CONF_MIN_TEMP, const.CONF_MAX_TEMP, const.CONF_DHW_MIN_TEMP,
             const.CONF_DHW_SETPOINT, const.CONF_DHW_LEGIONELLA_TEMP, const.CONF_COMFORT_TEMP_DAY}
    return not marked & temps, f"marked temps={marked & temps}"


def assistant_review_first():
    af = __import__("custom_components.heatpump_optimizer.assistant_flow", fromlist=["x"])
    s = src(af)
    step = s[s.index("async def async_step_assistant("):s.index("async def _render_assistant_export")]
    return "return await self._render_assistant_review()" in step and "_save" not in step.replace("_submit_assistant_review", ""), "reply leads to a review form, no save"


def assistant_limits():
    a = __import__("custom_components.heatpump_optimizer.assistant", fromlist=["x"])
    af = __import__("custom_components.heatpump_optimizer.assistant_flow", fromlist=["x"])
    one = af.assistant_source({a.ANSWER_FIELD: "x", a.AI_TASK_FIELD: "ai_task.b"}, "ai_task.a")[2]
    s = src(af.async_answer_from_ai_task)
    ok = a.ANSWER_FORMAT_VERSION == "hpo-suggest/1" and a._MAX_SUGGESTIONS == 12 and one == "assistant_one_source" \
        and '"instructions": instructions' in s and '"entity_id": entity_id' in s
    src2 = src(af.OptionsAssistantMixin.async_step_assistant) if hasattr(af, "OptionsAssistantMixin") else src(af)
    return ok and "tuple(catalog.items)" in src2, f"max={a._MAX_SUGGESTIONS} both={one}"


def assistant_brief_only():
    a = __import__("custom_components.heatpump_optimizer.assistant", fromlist=["x"])
    af = __import__("custom_components.heatpump_optimizer.assistant_flow", fromlist=["x"])
    s = src(af.build_entry_brief)
    ok = "redacted_published_sections" in s and "render_tuning_prompt(brief, lang)" in s and "entity_id" not in str(
        [e.key for e in a._BRIEF_PATH_TABLE])
    return ok, "prompt rendered from allow-listed brief over redacted sections"


# -- form errors -----------------------------------------------------------------
def err_freq():
    s = src(cf.HeatPumpOptimizerOptionsFlow._metering_errors)
    return "not submit.get(CONF_COMPRESSOR_FREQ_ENTITY)" in s and '"freq_control_needs_number"' in s, "control needs the number entity"


def err_flow_meters():
    a = flow_meter.needs_probes({flow_meter.FLOW_HEAT_KEYS[0]: "sensor.f"}, {})
    one = flow_meter.needs_probes({flow_meter.FLOW_HEAT_KEYS[0]: "s.f", flow_meter.FLOW_HEAT_KEYS[1]: "s.a"}, {})
    ok = a == {"base": "flow_meter_needs_probes"} and one == a
    h = flow_meter.house_meter_refusal({flow_meter.HOUSE_HEAT_KEYS[0]: "s.f"}, {})
    page = {r.step for r in cf._OPTION_FIELDS if r.key == const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY}
    return ok and h == {"base": "house_flow_meter_needs_probes"} and page == {"entities_pump"}, f"{a} {h} {page}"


def err_house_slab():
    s = src(flow_meter.house_meter_refusal)
    return 'params.two_zone_enabled and params.slab_fed_direct' in s, "refused on two-zone slab fed direct"


def err_cop():
    k = const.CONF_COP_ENTITY
    r = flow_meter.cop_entity_needs_power({k: "s.c"}, {})
    ok1 = flow_meter.cop_entity_needs_power({k: "s.c", const.CONF_HEAT_ENERGY_ENTITY: "s.h"}, {})
    ok2 = flow_meter.cop_entity_needs_power({k: "s.c", const.CONF_POWER_ENTITY: "s.p"}, {})
    return bool(r) and not ok1 and not ok2, f"{r}"


def err_disinfection():
    s = src(cf.HeatPumpOptimizerOptionsFlow._disinfection_errors)
    rows = [r.key for r in cf._OPTION_FIELDS if r.step == "hot_water_tank"]
    above = rows.index(const.CONF_DHW_DISINFECTION_SWITCH_ENTITY) < rows.index(const.CONF_DHW_DISINFECTION_MODE)
    return "disinfection_control_needs_entity" in s and above, f"switch above mode={above}"


def _map(text):
    try:
        cop_law.parse_map(text)
    except cop_law.CopMapError as e:
        return e.key
    return "ok"


def err_cop_map():
    g = "-7 7\n35 3 4\n55 2 3"
    cases = {"ok": _map(g), "seps": _map("-7;7\n35\t3 4\n55 2 3"), "inv": _map("a b\n1 2 3"),
             "rag": _map("-7 7\n35 3"), "pts": _map("-7\n35 3\n55 2"), "p17": _map(" ".join(map(str, range(17))) + "\n35 " + "3 " * 17 + "\n55 " + "2 " * 17),
             "ord": _map("7 -7\n35 3 4\n55 2 3"), "out": _map("-41 7\n35 3 4\n55 2 3"), "sup": _map("-7 7\n19 3 4\n55 2 3"),
             "cop": _map("-7 7\n35 0.9 4\n55 2 3"), "cop2": _map("-7 7\n35 3 10.1\n55 2 3"),
             "edge": _map("-40 40\n20 1.0 10.0\n80 1 2")}
    want = {"ok": "ok", "seps": "ok", "inv": "cop_map_invalid", "rag": "cop_map_ragged", "pts": "cop_map_points",
            "p17": "cop_map_points", "ord": "cop_map_axis_order", "out": "cop_map_outdoor_range",
            "sup": "cop_map_supply_range", "cop": "cop_map_cop_range", "cop2": "cop_map_cop_range", "edge": "ok"}
    return cases == want, str({k: v for k, v in cases.items() if v != want[k]} or "all as stated")


def err_grid_rules():
    p = grid_fee.spec_problem
    v = (p("garbage"), p("= -1"), p("= 25"), p("= 0"), p("Nov-Mar Mon-Fri 06:00-22:00 = 0.25"))
    ok = v == ("invalid_grid_fee_rules", "grid_fee_rules_negative", "grid_fee_rules_implausible", None, None)
    ph = cf._fee_placeholders
    s = src(ph)
    return ok and "fee_bound" in s and grid_fee.fee_bound("SEK") == 10.0 and p("= 10") is None, str(v)


def err_peak_specs():
    v = grid_fee.valid_months_spec
    hrs = src(cf.HeatPumpOptimizerOptionsFlow._peak_tariff_errors)
    ok = v("Nov-Mar") and v("Jul") and not v("13") and dhw_schedule.parse_windows("07:00-19:00") and "invalid_peak_hours" in hrs
    return bool(ok), "months ranges/single accepted"


def err_partload():
    f = thermal_model.partload_derate_limit
    a, b = f(1, 5), f(4, 5)
    return abs(a - 4 / 9) < 1e-9 and abs(b - 1 / 6) < 1e-9 and "derate >= limit" in src(cf._partload_errors), f"limit 1-5={a:.3f} 4-5={b:.3f}"


def err_flow_curve():
    s = src(cf.HeatPumpOptimizerOptionsFlow._plumbing_errors)
    thr = [m for m in mixing_valve.SELECTABLE_MODES if mixing_valve.is_throttling(m)]
    return "mixing_valve.is_throttling(merged.get(CONF_MIXING_VALVE_MODE))" in s and thr == ["manual", "smart_read", "smart_write"] \
        and FI["selector"]["mixing_valve_mode"]["options"]["none"] == "Ei sekoitusventtiiliä", f"throttling={thr}"


def err_day_selector():
    v = (dhw_schedule.day_spec_problem("weekdays 06:00-08:30"), dhw_schedule.day_spec_problem("06:00-08:30"))
    return v == ("dhw_windows_day_selector", None) and dhw_schedule.spec_problem("weekdays 06:00-08:30") is None, str(v)


def err_combi():
    get = thermal_model.ThermalParameters.combi_tank_active.fget
    def act(**kw):
        base = dict(dhw_combi_tank_enabled=True, dhw_enabled=True, buffer_is_store=True, dhw_coil_active=False)
        base.update(kw)
        return bool(get(NS(**base)))
    store = thermal_model.ThermalParameters.buffer_is_store.fget
    v = (act(), act(dhw_enabled=False), act(dhw_coil_active=True),
         store(NS(mixing_valve_mode="manual", buffer_tank_volume=100.0)),
         store(NS(mixing_valve_mode="none", buffer_tank_volume=100.0)),
         store(NS(mixing_valve_mode="manual", buffer_tank_volume=99.0)))
    return v == (True, False, False, True, False, False), str(v)


def err_heat_curve():
    s = src(cf._heat_curve_errors)
    ok = all(k in s for k in ('"heat_curve_unreadable"', '"heat_curve_out_of_range"', '"heat_curve_not_offset"')) \
        and "range_excludes_zero(reading)" in s
    h = __import__("custom_components.heatpump_optimizer.heat_curve", fromlist=["x"])
    a = h.range_excludes_zero(NS(lo=20.0, hi=60.0, value=30.0))
    b = h.range_excludes_zero(NS(lo=-5.0, hi=5.0, value=0.0))
    return ok and a and not b, f"excl(20..60)={a} excl(-5..5)={b}"


def err_caps():
    ok = const.FAULT_TEXT_ENTITIES_MAX == 4 and __import__("custom_components.heatpump_optimizer.rooms", fromlist=["x"]).ROOMS_MAX == 32 \
        and pv_forecast.MAX_PV_FORECAST_ENTITIES == 8 and "> rooms.ROOMS_MAX" in src(cf._room_list_errors)
    return ok, "rooms 32, fault texts 4, pv 8"


def err_hybrid():
    m = hybrid_source._LAYOUT_REFUSALS
    s = src(hybrid_source.refusal)
    ok = sorted(m.values()) == ["hybrid_direct_slab", "hybrid_needs_valve", "hybrid_slab_shunt", "hybrid_two_tank"] \
        and hybrid_source.REFUSED_WITH_WOOD == "hybrid_with_wood" and "wood_furnace_on" in s
    return ok, str(list(m.values()))


def err_room_source():
    s = src(room_source.refusal)
    ok = 'has_probe = bool(spec.surface_entity if spec.stored else spec.power_entity)' in s \
        and "if not has_probe and not spec.flag_entity:" in s and '"room_source_entity_shared"' in s
    return ok, "needs a sensor or switch; duplicate entity refused"


def err_no_setting():
    si = __import__("custom_components.heatpump_optimizer.settings_index", fromlist=["x"])
    return si._NO_MATCH == "no_setting_found" and "_NO_MATCH" in src(si).split("_NO_MATCH: Final", 1)[1], "set"


def err_pv():
    rows = [{"period_start": "2026-01-01T00:00:00+00:00", "pv_estimate": 1}, {"period_start": "2026-01-01T01:00:00+00:00", "pv_estimate": 1}]
    fc = [{"start": "2026-01-01T00:00:00+00:00", "value": 1}, {"start": "2026-01-01T01:00:00+00:00", "value": 1}]
    p = replay_doc.parse_pv_forecast_attributes
    names = [n for n, _ in replay_doc.PV_FORECAST_SPELLING]
    ok = names == ["forecast", "detailedForecast", "detailedHourly", "watts"] and p({})[3] == "no_forecast_attribute" \
        and p({"forecast": fc})[3] == "no_unit" and p({"forecast": fc, "forecast_unit": "kW"})[3] is None \
        and p({"forecast": fc, "unit_of_measurement": "kW"})[3] is None and p({"detailedForecast": rows})[3] is None
    units = set(const.POWER_UNIT_TO_KW) | set(const.ENERGY_UNIT_TO_KWH)
    return ok and units == {"W", "kW", "MW", "mW", "Wh", "kWh", "MWh"}, f"{names} {sorted(units)}"


def err_assistant_source():
    af = __import__("custom_components.heatpump_optimizer.assistant_flow", fromlist=["x"])
    return af.assistant_source({}, None)[2] == "assistant_no_source", "empty -> assistant_no_source"


# -- selectors -----------------------------------------------------------------
def selector_options():
    sel = FI["selector"]
    pools = {
        "building_structure": presets.STRUCTURES, "building_era": presets.ERAS, "building_foundation": presets.FOUNDATIONS,
        "emitter": presets.EMITTERS, "peak_window": grid_fee.PEAK_WINDOW_OPTIONS,
        "mixing_valve_mode": mixing_valve.SELECTABLE_MODES, "mixing_valve_write_target_kind": mixing_valve.WRITE_TARGET_KINDS,
        "compressor_modulation": const.COMPRESSOR_MODULATIONS, "two_zone_mode": const.TWO_ZONE_MODES,
        "grid_fee_mode": grid_fee.MODES, "price_source": const.PRICE_SOURCES, "dso_product": grid_fee.catalog_choices(),
        "dhw_disinfection_mode": ["observe", "control"], "meter_source": cf._METER_SOURCES,
        "freq_control_mode": ["observe", "control"], "after_save": [cf.AFTER_SAVE_MENU, cf.AFTER_SAVE_CLOSE],
        "wood_type": const.WOOD_TYPES, "room_source_kind": const.ROOM_SOURCE_KINDS, "room_source_zone": const.ROOM_SOURCE_ZONES,
        "wood_packing": const.WOOD_PACKINGS, "space_setpoint_unit": const.SPACE_SETPOINT_UNITS,
        "pump_duty_mode": const.PUMP_DUTY_MODES, "factory_reset_scope": const.FACTORY_RESET_SCOPES,
        "dhw_combi_tank_type": [*const.COMBI_TANK_PRESETS, const.COMBI_TANK_CUSTOM],
        "heat_curve_target_kind": const.HEAT_CURVE_TARGET_KINDS, "scenario_source": const.SCENARIO_SOURCES,
        "scenario_template": const.SCENARIO_TEMPLATES, "solar_forecast_source": cf.SOLAR_SOURCES,
    }
    bad = {k: sorted(set(map(str, v)) ^ set(sel[k]["options"])) for k, v in pools.items() if set(map(str, v)) != set(sel[k]["options"])}
    offer = sel.get("scenario_offer_action", {}).get("options", {})
    return not bad and set(offer) == {"connect", "decline"}, f"mismatch={bad} offer={sorted(offer)}"


def dso_labels():
    c = grid_fee.SWEDEN_CATALOG
    v = [c[k]["dated"] for k in c]
    return "2026-05-31" in v[0] and v[1] == "2026" and grid_fee.apply_catalog("none") is None, str(v)


def era_bounds():
    return presets.ERA_POST_2005 == "post_2005" and presets.ERA_PRE_1960 == "pre_1960", "ids"


def meter_auto():
    f = thermal_model._estimated
    return f("auto", "sensor.estimated_power") and not f("auto", "sensor.power") and f("estimate", "s.p") and not f("meter", "s.estimated"), "auto reads 'estimat' ids as estimate"


def duty_observe():
    s = src(pump_arbiter)
    return 'return inp.mode != MODE_OFF and duty_mode(inp.config) == DUTY_CONTROL' in s \
        and "if mode != DUTY_CONTROL or _pump_off(inp, held)" in s, "writes gated on control"


def disinfection_observe():
    d = __import__("custom_components.heatpump_optimizer.disinfection", fromlist=["x"])
    return "if entity_id is None or self.mode != FREQ_MODE_CONTROL:\n            return False" in src(d) and 'self._write(owned, "turn_off")' in src(d), "turn_on refuses outside control; owned switch turned off"


def room_kind_masses():
    p = room_source._PRESETS
    tau = [p[k].tau_h for k in ("masonry", "stove", "fireplace")]
    return tau[0] > tau[1] > tau[2], f"tau masonry/stove/fireplace={tau}"


def stove_label_fi():
    o = FI["selector"]["room_source_kind"]["options"]
    return "takka" not in o["stove"], f"stove={o['stove']!r} fireplace={o['fireplace']!r}"


# -- issues ----------------------------------------------------------------------
def price_classes():
    pf = price_model
    async def run():
        a = await pf.pull_prices(None, {"price_source": "entity"})
        b = await pf.pull_prices(None, {"price_source": "tibber"})
        return a, b
    import asyncio
    a, b = asyncio.run(run())
    kinds = (a[1].kind, b[1].kind, pf.prices_from_tibber_payload(None).kind,
             pf.prices_from_tibber_payload({"data": {"viewer": {"homes": []}}}).kind,
             pf.fetch_error(TimeoutError(), "x").kind)
    no_rows = pf.prices_from_tibber_payload({"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {}}}]}}})
    series = pf.prices_from_entity_attributes({"x": 1})
    ok = kinds == ("entity_empty", "no_token", "no_prices", "no_homes", "network") and no_rows.kind == "no_prices" \
        and getattr(series, "kind", None) == "entity_no_series" \
        and "HTTP_STATUS, status" in src(pf.pull_prices)
    return ok, f"{kinds} series={getattr(series, 'kind', None)}"


def price_bridge():
    s = src(__import__("custom_components.heatpump_optimizer.issues", fromlist=["x"]).note_price_outage)
    c = src(co.HeatPumpOptimizerCoordinator._tibber_fetch_recovered)
    ok = "bridged = bool(covering)" in s and "if bridged:" in s and 'issues.clear_issue(self.hass, "price_feed_stale")' in c \
        and "_raise_price_failed(reason, auth)" in src(co.HeatPumpOptimizerCoordinator._tibber_fetch_failed)
    return ok, "raised while old prices cover now; update fails after; cleared on success"


def cop_issue():
    s = src(co.HeatPumpOptimizerCoordinator._raise_cop_issue) if hasattr(co.HeatPumpOptimizerCoordinator, "_raise_cop_issue") else ""
    o = src(co.HeatPumpOptimizerCoordinator._observe_cop_health)
    ok = "cost_month = monthly_kwh * mean_price * shortfall" in s and '"shortfall_percent"' in s \
        and 'ir.async_delete_issue(self.hass, DOMAIN, "cop_degradation")' in o
    return ok, "monthly kWh x mean price x shortfall; cleared when the CUSUM releases"


def drift_issue():
    s = src(co)
    ok = snapshots.BIAS_TRIP_DAYS > 1 and accuracy.REFIT_SETTLED_DAYS == 3.0 and accuracy.REFIT_BAND_PERCENT == 10 \
        and '"accuracy_drift_rolled_back" if rolled_back else "accuracy_drift"' in s \
        and "self._snapshot_ring.auto_rollback_justified" in s and "snap = self._snapshot_ring.best_restore()" in s \
        and "if ring is None or not ring.alarmed:" in src(co.restart_advice)
    return ok, f"trip={snapshots.BIAS_TRIP_DAYS}d refit={accuracy.REFIT_SETTLED_DAYS}d band={accuracy.REFIT_BAND_PERCENT}%"


def drift_restore_names():
    card = (ROOT / "www/heatpump-optimizer-card.js").read_text()
    ok = FI["services"]["restore_learned_snapshot"]["name"] == "Palauta opittu tilannekuva" \
        and FI["entity"]["sensor"]["model_restart_advisor"]["name"] == "Mallin uudelleenaloituksen neuvoja" \
        and '"header.tab_advisor": "Neuvoja"' in card and 'row("adopt_refit"' in card and "restore_snapshot" in card
    return ok, "service, sensor, card rows exist"


def freq_entity_named():
    r = __import__("custom_components.heatpump_optimizer.freq_control", fromlist=["x"]).resolve_reading
    st = {"number.set": NS(state="50", attributes={}), "sensor.actual": NS(state="30", attributes={})}
    hz = r("number.set", "sensor.actual", st.get, 20, 90)[0]
    s = src(co.HeatPumpOptimizerCoordinator._observe_frequency)
    named_number = "ctx._config.compressor_freq_entity or" in s and '{"entity": entity_id}' in s
    return not (hz == 30.0 and named_number), f"reported Hz={hz} comes from sensor.actual, {{entity}} is the number entity ({named_number})"


def freq_watchdog_flow():
    w = __import__("custom_components.heatpump_optimizer.freq_control", fromlist=["x"]).FrequencyWatchdog()
    s = src(co.HeatPumpOptimizerCoordinator._observe_frequency)
    m = src(co.HeatPumpOptimizerCoordinator._freq_mode)
    ok = "and not self._freq_fallback" in m and "self._freq_fallback = False" in s and "ctx._config.freq_control_mode != FREQ_MODE_CONTROL" in s
    return ok, "latched to observe; switching mode to observe re-arms"


def solve_failures_let_go():
    limit = co.plan_stale_limit_minutes(NS(optimization_interval=10))
    age = co.SOLVE_FAILURE_ISSUE_COUNT * 10
    return age > limit, f"interval 10 min: notice at {age} min plan age, plan stale only after {limit} min (still acted on)"


def solve_failures_handback():
    ok = co.PLAN_STALE_INTERVALS == 3 and co.SOLVE_FAILURE_ISSUE_COUNT == 3 and "stale = _plan_let_go(self)" in src(co.HeatPumpOptimizerCoordinator._apply_action)
    s = src(co)
    return ok and 'ir.async_delete_issue(self.hass, DOMAIN, "solve_failures")' in s, "stale after max(3 intervals, 90 min); cleared on success"


def worker_fallback():
    s = src(co)
    ok = "solving in this process instead" in src(co._note_worker_fallback) and "_clear_worker_fallback(hass, entry_id)\n    log_held" in s \
        and '"cause": cause' in src(co._note_worker_fallback) and "async_add_executor_job(\n            optimize_in_process" in s
    return ok, f"in-process fallback, cap={co.WORKER_FALLBACK_CAP}, cleared by next process solve"


def floor_silent():
    n = __import__("custom_components.heatpump_optimizer.notifier", fromlist=["x"])
    p = [{"input": const.CONF_FLOOR_RETURN_TEMP_ENTITY, "entity_id": "sensor.fr"}]
    a = n.floor_return_silence(p, T0, T0 + timedelta(minutes=61))[1]
    b = n.floor_return_silence([], T0, T0 + timedelta(minutes=61))[1]
    s = src(co)
    ok = a == {"entity_id": "sensor.fr", "minutes": "60"} and b is None and "slab_unsensed=not slab_sensed" in s \
        and "state.slab_temperature = seed" in s
    return ok, f"{a}; cleared when readable={b is None}"


def pump_mode_expired():
    s = src(pump_signals)
    ok = const.MODE_LAST_GOOD_MAX_AGE_MINUTES == 180.0 and "capability = FULL_CAPABILITY\n        source = MODE_SOURCE_EXPIRED" in s \
        and 'translation_key=f"pump_mode_unreadable_' in src(co.HeatPumpOptimizerCoordinator._check_pump_mode_expired)
    return ok, f"{const.MODE_LAST_GOOD_MAX_AGE_MINUTES / 60:.0f} h then full capability"


def freq_write_gate():
    s = src(co.HeatPumpOptimizerCoordinator._command_frequency)
    return "self._freq_mode() != FREQ_MODE_CONTROL" in s, "frequency written only in control"


def heat_curve_kinds():
    h = __import__("custom_components.heatpump_optimizer.heat_curve", fromlist=["x"])
    a = h._restorer(NS(heat_curve_displace_entity="number.x", heat_curve_target_kind="offset"))
    b = h._restorer(NS(heat_curve_displace_entity="number.x", heat_curve_target_kind="persistent"))
    ok = a.neutral == 0.0 and b.baseline_of is h._baseline_reading
    return ok, f"offset neutral={a.neutral}; persistent restores captured baseline"


def modulation_auto():
    f = thermal_model.declared_modulation
    v = (f({"compressor_modulation": "auto"}), f({"compressor_modulation": "on_off"}), f({"compressor_modulation": "modulating"}))
    return v == (None, False, True) and "not {\"switch\", \"setpoint\"} <= self.writes" in src(thermal_model), f"{v}; auto defers to the mapped surface"


PROBES = {
    f"c6_{f.__name__}": f
    for f in (
        fee_fixed_modes, fee_rules_grammar, fee_entity_every_step, contract_fixed, lf_fields, open_window_detector_free,
        open_window_relax_amount, open_window_default_off, outage_why, outage_first_kw, precip_snow, snow_roof,
        capacity_curve, curve_rate, curve_only_cools, gains_tether, gains_dark, aperture_range, immersion_margin,
        immersion_late, zones_page, two_zone_modes, prefill_values, prefill_no_house, prefill_clear_left,
        prefill_fields, prefill_slots, offer_heatpump_only, offer_default_off, reset_kept_learned, reset_settings_all,
        reset_kept_wiring, reset_snapshot_week, reset_form, reset_aborts, assistant_no_comfort_temps,
        assistant_review_first, assistant_limits, assistant_brief_only, err_freq, err_flow_meters, err_house_slab,
        err_cop, err_disinfection, err_cop_map, err_grid_rules, err_peak_specs, err_partload, err_flow_curve,
        err_day_selector, err_combi, err_heat_curve, err_caps, err_hybrid, err_room_source, err_no_setting, err_pv,
        err_assistant_source, selector_options, dso_labels, meter_auto, duty_observe, disinfection_observe,
        room_kind_masses, stove_label_fi, price_classes, price_bridge, cop_issue, drift_issue, drift_restore_names,
        freq_entity_named, freq_watchdog_flow, freq_write_gate, heat_curve_kinds, modulation_auto, solve_failures_let_go, solve_failures_handback, worker_fallback,
        floor_silent, pump_mode_expired,
    )
}
