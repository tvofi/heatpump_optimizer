"""Chunk 8 probes: entity labels, service labels and service descriptions."""
import ast
import inspect
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import voluptuous as vol

from custom_components.heatpump_optimizer import (
    accuracy, assistant, assistant_flow, away, boost, button, config_flow, const, coordinator,
    debugger, dhw_planner, diagnosis, entry_config, hybrid_source, manual_plan, mixing_valve,
    optimizer, presets, process_plant, quiet_windows, services, setup_slots, snapshots,
    thermal_model, topology, whatif, wood_fuel,
)

ROOT = Path(services.__file__).parent
NOW = datetime(2026, 12, 23, 12, 0, tzinfo=timezone.utc)
TP = thermal_model.ThermalParameters


def src(obj):
    return inspect.getsource(obj)


def has(obj, *needles):
    text = src(obj) if not isinstance(obj, str) else obj
    missing = [n for n in needles if n not in text]
    return not missing, f"missing={missing}" if missing else f"found {list(needles)}"


def refused(schema, data):
    try:
        schema(data)
        return False
    except vol.Invalid:
        return True


def _registry():
    seen = {}

    def reg(domain, name, handler, schema=None, supports_response=None):
        seen[name] = (schema, False)

    def admin(hass, domain, name, handler, schema=None, supports_response=None):
        seen[name] = (schema, True)

    old = services.async_register_admin_service
    services.async_register_admin_service = admin
    try:
        services.async_register_services(NS(services=NS(async_register=reg)))
    finally:
        services.async_register_admin_service = old
    return seen


def _fields(schema):
    while not hasattr(schema, "schema") or not isinstance(schema.schema, dict):
        schema = next(v for v in schema.validators if isinstance(v, vol.Schema))
    return {str(k) for k in schema.schema}


FIELDS = {
    "set_away": {"active", "return_time"},
    "set_boost": {"channel", "entry_id", "active", "duration", "extend", "block"},
    "set_mode": {"mode"},
    "set_thermal_parameters": {
        "house_thermal_mass", "house_heat_loss_coefficient", "slab_thermal_mass", "slab_heat_transfer",
        "heat_pump_cop_nominal", "upper_floor_thermal_mass", "lower_floor_thermal_mass",
        "inter_zone_heat_transfer", "radiator_power_fraction", "window_area", "solar_heat_gain_coefficient",
        "dhw_tank_volume", "dhw_setpoint", "dhw_min_temperature", "dhw_daily_consumption", "dhw_cooling_rate",
        "buffer_cooling_rate", "dhw_schedule_enabled", "dhw_windows", "dhw_idle_min_temperature",
        "dhw_legionella_enabled", "dhw_legionella_temperature", "dhw_legionella_interval_days",
        "wind_sensitivity_factor", "rain_heat_loss_multiplier", "ecl110_pid_time_constant_hours",
        "ecl110_displace_min", "ecl110_displace_max", "quiet_silent_windows", "quiet_off_windows",
        "silent_mode_power_fraction", "entry_id"},
    "simulate_plan": {
        "target_temp", "min_temp", "max_temp", "comfort_weight", "comfort_temp_day", "comfort_temp_night",
        "dhw_setpoint", "dhw_min_temperature", "day_start_hour", "day_end_hour", "dhw_windows", "wood_slots",
        "wood_type", "wood_packing", "wood_price_sek_m3", "wood_furnace_efficiency", "silent_mode_power_fraction"},
    "assign_entity": {"key", "entity_id", "entry_id", "manual_setpoint"},
    "apply_topology": {"layout", "positions", "dhw", "wood", "tank_coupling", "pump_inlet", "dhw_exchanger", "entry_id"},
    "apply_schedule": {"dhw_windows", "comfort_temp_day", "dhw_min_temperature", "dhw_setpoint",
                       "target_temperature", "silent_mode_power_fraction", "entry_id"},
    "apply_manual_plan": {"space_slots", "dhw_slots", "expires_at", "entry_id"},
    "reset_heat_loss_learners": {"learners", "entry_id"},
    "restore_learned_snapshot": {"source", "entry_id"},
    "factory_reset": {"scope", "entry_id"},
    "debug_collect": {"action", "entry_id"},
    "suggest_settings": {"entry_id", "answer", "ai_task_entity", "stage"},
    "run_optimization": set(), "clear_manual_plan": {"entry_id"}, "diagnose_interval": {"entry_id"},
    "export_tuning_brief": {"entry_id"},
}


def c8_service_labels():
    reg = _registry()
    bad = [n for n, want in FIELDS.items() if n not in reg or not want <= _fields(reg[n][0])]
    return not bad, f"registered={len(reg)} bad={bad}"


def c8_entity_labels():
    want = {
        "binary_sensor": {"away_mode", "external_heat_source", "input_problem", "open_window_detected",
                          "mold_floor_breach", "wood_cheaper"},
        "button": {"diagnose_last_interval", "learning_finalize_debug", "learning_measure_power_response",
                   "learning_reset_comfort_weight", "learning_reset_heat_loss", "learning_run_system_identification",
                   "optimize_now"},
        "switch": {"away", "dhw_boost", "boost_space", "block_dhw", "block_space", "external_heat_ignore_block",
                   "hybrid_manual", "optimizer_active"},
        "datetime": {"away_return"},
    }
    missing = {}
    for plat, keys in want.items():
        tree = ast.parse((ROOT / f"{plat}.py").read_text())
        got = {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
        if keys - got:
            missing[plat] = keys - got
    return not missing, f"missing={missing}"


def c8_freeze_reasons():
    f = hybrid_source._freeze_reason
    got = (f(True, None, None, (1.0, 0.0)), f(True, None, "manual", None), f(True, None, "unknown", None),
           f(True, None, "stale", None), f(True, None, None, None), f(True, "layout", None, None))
    flags = hybrid_source.HybridFlags(enabled=True, manual=True)
    manual = hybrid_source.availability_reason(flags, cooling=False, mapped=True, state=True, stale=False)
    on = hybrid_source.HybridFlags(enabled=True, manual=False)
    unk = hybrid_source.availability_reason(on, cooling=False, mapped=True, state=None, stale=False)
    ok = got == ("delivering", "manual", "unknown", "stale", "unreplayed", "refused_unmodelled") \
        and (manual, unk) == ("manual", "unknown") and f(False, None, None, None) is None
    return ok, f"{got} manual={manual} unknown={unk}"


def c8_run_optimization():
    ok, r = has(services.handle_run_optimization, "async_optimize_now(coord)", '"no_prices"', "raise HomeAssistantError")
    ok2, r2 = has(button.ForceOptimizationButton, "async_optimize_now")
    h = optimizer.OptimizationConfig().horizon_hours
    ok3, r3 = has(coordinator.HeatPumpOptimizerCoordinator.async_simulate, "len(horizon.prices) < 4")
    return ok and ok2 and ok3 and h == 24.0, f"horizon={h} {r} {r2}"


def c8_set_away():
    sch = services.SERVICE_SCHEMA_SET_AWAY
    need = refused(sch, {}) and not refused(sch, {"active": True}) and not refused(sch, {"return_time": ""})
    on, ret = away.expire_override(False, NOW + timedelta(days=1), NOW)
    keep_off = on is False and ret is not None
    ok, r = has(coordinator.HeatPumpOptimizerCoordinator.async_set_away,
                "iso = None if active is False", "if active is not False and return_time is not away_mode.OMIT",
                "else self._away_state.override_active")
    clears = away.clears_return_time("")
    return need and keep_off and ok and clears, f"need_field={need} off_keeps_time={keep_off} clears={clears} {r}"


def c8_boost():
    sch = services.SERVICE_SCHEMA_SET_BOOST
    d = sch({"channel": "dhw"})
    lo, hi = boost.BOOST_MIN.total_seconds() / 60, boost.BOOST_MAX.total_seconds() / 60
    held = boost.held_for(_C())
    held.set("space", True, NOW, duration=timedelta(hours=2))
    held.set("space", True, NOW + timedelta(hours=1), duration=timedelta(hours=2))
    restarted = held.until["space"] == NOW + timedelta(hours=3)
    held.extend("space", NOW + timedelta(hours=1), timedelta(hours=8))
    cap = (held.until["space"] - held.started("space")).total_seconds() / 3600
    held.set("space", False, NOW + timedelta(hours=2))
    stopped = "space" not in held.until
    held.extend("space", NOW, timedelta(minutes=45))
    fresh = held.until["space"] - NOW == timedelta(minutes=45)
    both = refused(sch, {"channel": "space", "duration": 30, "extend": 30})
    ok, r = has(services.handle_set_boost, "timedelta(hours=boost.BOOST_HOURS)", 'call.data.get("entry_id")')
    ok = ok and d["active"] is True and d["block"] is False and (lo, hi, boost.BOOST_HOURS) == (15, 480, 2) \
        and restarted and cap == 8 and stopped and fresh and both and boost.CHANNELS == ("dhw", "space")
    return ok, f"min/max={lo}/{hi} default_h={boost.BOOST_HOURS} restart={restarted} cap_h={cap} stop={stopped} {r}"


class _C:
    pass


def c8_block():
    held = boost.held_for(_C())
    held.set("space", True, NOW, block=True, duration=timedelta(hours=boost.BLOCK_HOURS))
    on = held.block_active("space", NOW)
    held.set("space", False, NOW, block=True)
    off = not held.block_active("space", NOW)

    def refuse(channel, block, data):
        try:
            services._refuse_block_shape(NS(data=data), channel, block)
            return False
        except Exception:
            return True

    ok = on and off and boost.BLOCK_HOURS == 2 and refuse("dhw", True, {"duration": 60}) \
        and not refuse("dhw", True, {}) and refuse("all", False, {})
    ok2, r = has(boost.set_block, "entry = CHANNELS if has_hot_water(coord)", "_block_targets")
    ok3, r3 = has(boost, "cool_off")
    return ok and ok2 and ok3, f"BLOCK_HOURS={boost.BLOCK_HOURS} on={on} cleared={off}"


def c8_boost_scope():
    """Claim: the action acts on the boost of ONE heat pump."""
    body = src(services._loaded_entries)
    opt = not refused(services.SERVICE_SCHEMA_SET_BOOST, {"channel": "dhw"})
    loops = "for entry in targets" in src(services.handle_set_boost) and "async_entries(DOMAIN)" in body
    return not (opt and loops), f"entry_id optional={opt}; omitted -> every loaded entry={loops}"


def c8_set_mode():
    modes = set(const.OPERATION_MODES)
    cfg = NS(min_temp=20.0)
    ok, r = has(away.solve_bands, 'max(ECONOMY_ABSOLUTE_FLOOR, config["min_temp"] - by)')
    fixed = src(coordinator.HeatPumpOptimizerCoordinator._fixed_mode_action)
    ok = ok and modes == {"auto", "comfort", "economy", "off", "boost"} \
        and const.ECONOMY_MIN_TEMP_WIDENING == 1.5 and const.ECONOMY_ABSOLUTE_FLOOR == 15.0 \
        and '"power_normalized": 1.0' in fixed and "ctx._opt_config.target_temp" in fixed \
        and "if self._mode == MODE_OFF" in src(coordinator)
    return ok, f"modes={sorted(modes)} widen={const.ECONOMY_MIN_TEMP_WIDENING} floor={const.ECONOMY_ABSOLUTE_FLOOR}"


def c8_thermal_service():
    reg = _registry()
    admin = reg["set_thermal_parameters"][1]
    f = _fields(reg["set_thermal_parameters"][0])
    groups = {"house_thermal_mass", "upper_floor_thermal_mass", "dhw_tank_volume", "wind_sensitivity_factor"} <= f
    ok, r = has(services.handle_set_thermal_params, "async_update_thermal_params", "parse_windows(raw_windows)", "_windows_refused")
    bad = False
    try:
        services.parse_windows("99:99-xx")
    except services.DHWWindowError:
        bad = True
    return admin and groups and ok and bad, f"admin={admin} groups={groups} {r}"


def c8_zone_rules():
    one = NS(effective_config={"two_zone_mode": "off"})
    two = NS(effective_config={"two_zone_mode": "on"})

    def r(fn, *a):
        try:
            fn(*a)
            return False
        except Exception:
            return True

    ok = r(services._refuse_house_fields_on_two_zones, [("a", two)], {"house_thermal_mass": 5}) \
        and not r(services._refuse_house_fields_on_two_zones, [("a", one)], {"house_thermal_mass": 5}) \
        and r(services._refuse_house_fields_on_two_zones, [("a", two)], {"house_heat_loss_coefficient": 0.2}) \
        and not r(services._refuse_house_fields_on_two_zones, [("a", two)], {"upper_floor_thermal_mass": 5})
    return ok, "house mass/loss refused on two zones only"


def c8_house_mass_radiator():
    """Claim: heavy floors are counted under slab_thermal_mass instead of house mass."""
    a = presets.derive(presets.BuildingPreset(structure="concrete_slab", lower_emitter="radiators", heated_area_m2=100))
    fast = presets._STRUCTURE_MASS["concrete_slab"]["fast"] * 100
    slow = presets._STRUCTURE_MASS["concrete_slab"]["slow"] * 100
    ok = a["house_thermal_mass"] < fast + slow / 2 and a["slab_thermal_mass"] >= slow
    return ok, (f"one-zone radiator house, 100 m2 concrete: house_thermal_mass={a['house_thermal_mass']} "
                f"(air part {fast}, heavy floor {slow}), slab_thermal_mass={a['slab_thermal_mass']}")


def c8_presets():
    r = presets._EMITTER_RADIATOR_TRANSFER_PER_M2 / presets._EMITTER_SLAB_TRANSFER_PER_M2
    m = presets._STRUCTURE_MASS["timber_crawlspace"]["fast"]
    a = presets.derive(presets.BuildingPreset(lower_emitter="radiators"))
    b = presets.derive(presets.BuildingPreset(lower_emitter="floor"))
    return abs(r - 0.2) < 1e-9 and m == 0.02 and a["slab_thermal_mass"] < b["slab_thermal_mass"] / 5, \
        f"transfer ratio={r} timber fast={m} rad slab={a['slab_thermal_mass']} floor slab={b['slab_thermal_mass']}"


def _step(**kw):
    p = TP(two_zone_enabled=True, **kw)
    m = thermal_model.ThermalModel(p)
    s = thermal_model.ThermalState()
    return m.simulate_step(s, 3.0, -5.0)


def c8_zone_physics():
    rad, floor = _step(radiator_power_fraction=1.0), _step(radiator_power_fraction=0.0)
    ok = rad.upper_floor_temperature > floor.upper_floor_temperature \
        and floor.slab_temperature > rad.slab_temperature
    cop = TP().cop_reference_temp
    return ok and cop == 7.0, f"upper {rad.upper_floor_temperature:.3f}>{floor.upper_floor_temperature:.3f} cop_ref={cop}"


def c8_dhw_rates():
    d = const.DHW_COOLING_REFERENCE_DELTA
    ok = (const.DHW_COOLING_REFERENCE_TANK_TEMP, const.DHW_COOLING_REFERENCE_AMBIENT_TEMP, d) == (45, 20, 25)
    ok2, r = has(TP.buffer_tank_heat_loss_coefficient.fget, "rate * self.buffer_tank_thermal_mass / DHW_COOLING_REFERENCE_DELTA")
    ok3, r3 = has(coordinator.HeatPumpOptimizerCoordinator.async_update_thermal_params,
                  "self._buffer_cooling_samples = 0", "standby.reset")
    return ok and ok2 and ok3, f"ref tank/ambient/delta=45/20/{d}"


def c8_dhw_windows_rules():
    fn = next(v for c in vars(dhw_planner).values() if inspect.isclass(c)
              for n, v in vars(c).items() if n == "_effective_dhw_windows")

    def eff(**kw):
        return fn(NS(model=NS(params=TP(**kw))))

    off = eff(dhw_schedule_enabled=False, dhw_windows=[(6.0, 8.0)])
    on = eff(dhw_schedule_enabled=True, dhw_windows=[(6.0, 8.0)])
    empty = eff(dhw_schedule_enabled=True, dhw_windows=[])
    stored = TP.from_config({"dhw_windows": ""}).dhw_windows
    scratch = whatif.scratch_copies(NS(), TP(dhw_windows=[(6.0, 8.0)]), {"dhw_windows": ""})[1].dhw_windows
    ok = off == ([dhw_planner.FULL_DAY], False) and on == ([(6.0, 8.0)], False) and empty[1] is True \
        and stored == [] and scratch == []
    return ok, f"off={off} on={on} empty_learned={empty[1]} stored={stored}"


def c8_dhw_floor():
    ok, r = has(dhw_planner, "np.where(in_window, dhw_min_temp, idle_min_temp)", "params.dhw_idle_min_temp")
    return ok, r


def c8_legionella():
    sch = services.SERVICE_SCHEMA_SET_THERMAL_PARAMS
    rng = refused(sch, {"dhw_legionella_temperature": 54}) and refused(sch, {"dhw_legionella_temperature": 71}) \
        and not refused(sch, {"dhw_legionella_temperature": 70})
    hard = TP(dhw_setpoint=75.0, dhw_legionella_enabled=True, dhw_legionella_temp=80.0).dhw_hard_max_temp
    everyday = TP(dhw_setpoint=75.0).dhw_max_temp
    ok2, r2 = has(dhw_planner, "dhw_legionella_interval_days")
    ok3, r3 = has(dhw_planner, "legionella")
    return rng and hard == 70.0 and everyday == 70.0 and ok2, f"range55-70={rng} hard={hard} everyday={everyday}"


def c8_weather():
    m = thermal_model.ThermalModel(TP(wind_sensitivity=0.15, rain_heat_loss_multiplier=1.15))
    fn = next(getattr(m, n) for n in dir(m) if "Rain effect" in (getattr(getattr(m, n), "__doc__", "") or "")
              and callable(getattr(m, n)))
    base = fn(1.0, 0.0, 0.0)
    w = fn(1.0, 2.0, 0.0) / base
    r = [fn(1.0, 0.0, p) / base for p in (0.1, 1.0, 2.0, 5.0)]
    ok = abs(w - 1.30) < 1e-9 and np.allclose(r, [1.0, 1.075, 1.15, 1.15])
    return ok, f"wind2={w:.3f} rain(0.1,1,2,5)={[round(x,4) for x in r]}"


def c8_displace():
    f = _fields(services.SERVICE_SCHEMA_SET_THERMAL_PARAMS)
    ok, r = has(thermal_model, "np.clip(displace_command, p.ecl110_displace_min, p.ecl110_displace_max)")
    lag, r2 = has(thermal_model, "max(0.1, self.ecl110_pid_time_constant_hours)")
    return ok and lag and {"ecl110_displace_min", "ecl110_displace_max"} <= f, r + " " + r2


def c8_quiet():
    cap = quiet_windows.silent_cap_kw({"silent_mode_power_fraction": 0.3}, None, 10.0)
    none = quiet_windows.silent_cap_kw({"silent_mode_power_fraction": 1.0}, None, 10.0)
    cap8 = quiet_windows.silent_cap_kw({"silent_mode_power_fraction": 0.8}, None, 10.0)
    empty = quiet_windows.overridden_config({"quiet_off_windows": "22:00-23:00"}, {"quiet_off_windows": ""})["quiet_off_windows"]
    w = quiet_windows.parse_windows("22:00-06:00")
    ov = quiet_windows.overlap_problem("", "06:00-09:00", "07:00-08:00")
    ov_s = quiet_windows.overlap_problem("06:00-09:00", "", "07:00-08:00")
    ok = cap == 6.0 and none is None and cap8 == 8.0 and empty == "" and w and ov and ov.kind == "hot_water" and ov_s is None
    ok2, r = has(quiet_windows.silent_cap_kw, "measured_ceiling_kw", "max(measured, CAPACITY_FLOOR_FRACTION")
    return bool(ok and ok2), f"cap(0.3)={cap} cap(1.0)={none} cap(0.8)={cap8}"


def c8_quiet_issue():
    no = quiet_windows.silent_unenforceable({"quiet_silent_windows": "22:00-06:00"})
    sw = quiet_windows.silent_unenforceable({"quiet_silent_windows": "22:00-06:00",
                                             const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.x"})
    from custom_components.heatpump_optimizer import setpoint_check
    ok, r = has(setpoint_check, "silent_unenforceable(config, hass.states.get)")
    return no and not sw and ok, f"no control={no} switch={sw}"


def _solve(off=None, **params):
    cfg = optimizer.OptimizationConfig()
    opt = optimizer.HeatPumpOptimizer(thermal_model.ThermalModel(TP(**params)), cfg)
    n = int(round(cfg.horizon_hours / cfg.dt_hours))
    limits = optimizer.SolveLimits(off_steps=off)
    return opt.optimize(inputs=optimizer.SolveInputs(
        state=thermal_model.ThermalState(), start_time=NOW, limits=limits,
        forecast=optimizer.ForecastSeries(prices=np.ones(n), outdoor_temps=np.full(n, -5.0))))


def c8_off_preheat():
    off = np.zeros(96, dtype=bool)
    off[40:64] = True
    a, b = _solve(), _solve(off)
    pa, pb = np.asarray(a.power_schedule), np.asarray(b.power_schedule)
    before, base_before, inside = pb[16:40].sum(), pa[16:40].sum(), pb[40:64].sum()
    ok = inside < 1e-6 and before > base_before + 0.5
    return ok, f"inside={inside:.3f} before={before:.2f} vs baseline {base_before:.2f}"


def c8_off_hot_water():
    off = np.zeros(96, dtype=bool)
    off[40:64] = True
    res = _solve(off, dhw_tank_volume=200.0, dhw_enabled=True)
    total, inside = float(np.sum(res.dhw_power_schedule)), float(np.sum(np.asarray(res.dhw_power_schedule)[40:64]))
    space = float(np.sum(np.asarray(res.power_schedule)[40:64]))
    return total > 0 and inside < 1e-6 and space < 1e-6, f"dhw total={total:.2f} inside={inside:.3f} space inside={space:.3f}"


def c8_simulate():
    sch = services.SERVICE_SCHEMA_SIMULATE_PLAN
    ok, r = has(coordinator.HeatPumpOptimizerCoordinator.async_simulate, "whatif.limited_answer",
                '"cost_delta"', '"error": "no_plan"', '"error": "no_prices"')
    ok2, r2 = has(services.handle_simulate_plan, "raise _simulate_refused")
    held = NS(last_at=NOW, answer={"x": 1})
    lim = whatif.limited_answer(held, NOW + timedelta(seconds=1))
    ok3, r3 = has(coordinator.HeatPumpOptimizerCoordinator.async_simulate, "async_update_entry")
    return ok and ok2 and lim == {"x": 1, "rate_limited": True} and not ok3, f"limited={lim} writes_entry={ok3}"


def c8_simulate_fields():
    cfg = optimizer.OptimizationConfig(comfort_temp_day=22.0, comfort_temp_night=18.0, day_start_hour=7, day_end_hour=22)
    o = optimizer.HeatPumpOptimizer(thermal_model.ThermalModel(TP()), cfg)
    t = [o.config.get_comfort_temp(h) for h in (6, 7, 21, 22)] if hasattr(o.config, "get_comfort_temp") else \
        [cfg.get_comfort_temp(h) for h in (6, 7, 21, 22)]
    keys = dict(whatif.OVERRIDE_CONFIG_CASTS)
    params = dict(whatif.OVERRIDE_PARAM_FIELDS)
    ok = t == [18.0, 22.0, 22.0, 18.0] and {"target_temp", "min_temp", "max_temp", "comfort_weight",
        "comfort_temp_day", "comfort_temp_night", "day_start_hour", "day_end_hour"} <= set(keys) \
        and {"dhw_setpoint", "dhw_min_temperature"} <= set(params)
    return ok, f"comfort by hour 6/7/21/22={t}"


def c8_wood():
    err = wood_fuel._wood_slots_error([{"start": NOW.isoformat(), "end": (NOW + timedelta(hours=1)).isoformat(), "liters": 20}], [NOW])
    nol = wood_fuel._wood_slots_error([{"start": NOW.isoformat(), "end": (NOW + timedelta(hours=1)).isoformat()}], [NOW])
    ok = err is None and nol is not None and const.WOOD_TYPES == ("birch", "pine", "mixed") \
        and const.WOOD_PACKINGS == ("packed", "loose")
    ok2, r = has(wood_fuel.simulate_wood_slots, '"wood_slots"')
    ok3, r3 = has(coordinator.HeatPumpOptimizerCoordinator._whatif_solve, "simulate_wood_slots")
    ok4, _ = has(coordinator.HeatPumpOptimizerCoordinator.async_simulate, "async_update_entry")
    ok5, _ = has(wood_fuel._wood_override_fuel, "CONF_WOOD_FURNACE_EFFICIENCY")
    eff = const.DEFAULT_WOOD_FURNACE_EFFICIENCY > 1
    return ok and ok2 and ok3 and not ok4 and ok5 and eff, f"types={const.WOOD_TYPES} packing={const.WOOD_PACKINGS} percent={eff}"


def c8_wood_currency():
    """Claim: the what-if wood price is in SEK."""
    hass = NS(config=NS(currency="EUR"), states=NS(get=lambda e: None))
    sel = config_flow._money(10000, 10, hass, {}, "/m³")
    cfg = getattr(sel, "config", sel)
    unit = cfg["unit_of_measurement"] if isinstance(cfg, dict) else str(cfg)
    return "SEK" in str(unit), f"configured wood price unit on a EUR instance={unit}"


def c8_assign():
    reg = _registry()
    buf = "buffer_tank_temp_entity" in setup_slots.ASSIGNABLE_KEYS
    ok, r = has(services.handle_assign_entity, "hass.states.get(raw) is None", "domain not in domains",
                "value = raw or None", "key == CONF_MIXING_VALVE_TARGET_ENTITY", "async_update_entry")
    card = (ROOT / "www/heatpump-optimizer-card.js").read_text()
    ok2 = '"assign_entity"' in card
    ok3 = "add_update_listener" in (ROOT / "__init__.py").read_text()
    return buf and ok and ok2 and ok3 and reg["assign_entity"][1], f"{r} card_calls={ok2} listener={ok3}"


def c8_valve_zero():
    from custom_components.heatpump_optimizer import valve_store
    ok, r = has(optimizer, "params.mixing_valve_target or params.comfort_ceiling")
    ok2, r2 = has(coordinator, "params.mixing_valve_target or params.comfort_ceiling")
    ok3, r3 = has(valve_store, "(p.mixing_valve_target or p.comfort_ceiling) if valve_target is None")
    return ok and ok2 and ok3, f"target 0 falls through to comfort_ceiling: {ok},{ok2},{ok3}"


def c8_topology():
    v = const.topology_layout_valid
    ok = not v("two_tank_4way", two_zone=True, throttling=True, wood_probe=False) \
        and v("two_tank_4way", two_zone=True, throttling=True, wood_probe=True) \
        and not v("valve_upper_direct_slab", two_zone=True, throttling=False, wood_probe=False) \
        and {"two_tank_4way", "valve_upper_direct_slab"} <= set(topology.LAYOUTS)
    bad = refused(services.SERVICE_SCHEMA_APPLY_TOPOLOGY, {"layout": "slab_shunt"})
    same = TP.from_config({"topology_positions": {"outside": [1, 2]}}) == TP.from_config({})
    okp = not refused(services.SERVICE_SCHEMA_APPLY_TOPOLOGY, {"layout": "no_valve", "positions": {next(iter(topology.POSITION_PLACES)): [1, 2]}})
    return ok and bad and same and okp, f"catalog ok={ok} slab_shunt refused={bad} positions ignored by model={same}"


def c8_topology_toggles():
    ok, r = has(services.handle_apply_topology, 'if "dhw" in call.data:', "DEFAULT_DHW_TANK_VOLUME",
                'if "wood" in call.data:', "options.get(CONF_DHW_TANK_VOLUME) is None")
    off = TP.from_config({const.CONF_DHW_ENABLED: False, const.CONF_DHW_TANK_VOLUME: 200}).dhw_enabled
    ok2, r2 = has(coordinator, "enabled=wood_furnace_on(ctx._config) and ctx._config.external_heat_detection_enabled")
    ok3, r3 = has(topology, "wood = wood_furnace_on(config)")
    return ok and not off and ok2 and ok3, f"{r} dhw_off_enabled={off}"


def c8_plumbing():
    ok = const.TANK_COUPLINGS and const.PUMP_INLETS and process_plant.DHW_ANSWERS["dhw_exchanger"]
    r = process_plant.dhw_answers_refused({"dhw_exchanger": "coil"}, {const.CONF_DHW_ENABLED: False}, None)
    e = process_plant.DHW_ANSWERS["dhw_exchanger"]
    omit = has(services.handle_apply_topology, "{k: call.data[k] for k in _PLUMBING_ANSWERS if k in call.data}")[0]
    return bool(ok) and r and omit and set(e) == {"coil", "jacket"}, \
        f"couplings={const.TANK_COUPLINGS} inlets={const.PUMP_INLETS} exchangers={e}"


def c8_schedule():
    reg = _registry()
    ok, r = has(services.handle_apply_schedule, "async_update_entry", "format_windows(parse_windows(raw))",
                "CONF_DHW_MIN_TEMP, CONF_DHW_SETPOINT, CONF_TARGET_TEMP", "for entry in targets")
    margin = const.DHW_MIN_TEMP_SETPOINT_MARGIN
    from custom_components.heatpump_optimizer import comfort_band
    w, s, c = comfort_band.dhw_deadband({"dhw_min_temperature": 52, "dhw_setpoint": 55}, {})
    frac = services._quiet_schedule_fields({"silent_mode_power_fraction": 1.0})
    return ok and reg["apply_schedule"][1] and margin == 5 and w > c and frac == {"silent_mode_power_fraction": 1.0} \
        and services._quiet_schedule_fields({}) == {}, f"margin={margin} ceiling={c} frac={frac}"


def c8_manual():
    o = manual_plan.build_override(dhw_slots=[], space_slots=None, expires_at=NOW + timedelta(hours=40), now=NOW)
    cap = (o.expires_at - NOW).total_seconds() / 3600
    steps = [NOW + timedelta(minutes=15 * i) for i in range(96)]
    pins = o.channel_pins("dhw", steps)
    auto = o.channel_pins("space", steps)
    ok = cap == 20 and const.MANUAL_PLAN_WINDOW_HOURS == 20 and pins[0] == 0.0 and pins[-1] != pins[-1] and auto is None
    ok2, r = has(services.handle_apply_manual_plan, "timedelta(hours=MANUAL_PLAN_WINDOW_HOURS)")
    return ok and ok2 and optimizer.OptimizationConfig().horizon_hours == 24, f"expiry cap={cap}h empty->off, omitted->auto"


def c8_safety():
    opt = optimizer.HeatPumpOptimizer(thermal_model.ThermalModel(TP()), optimizer.OptimizationConfig())
    opt._dhw_requirement = np.full(4, 45.0)
    res = NS(sensor_trajectory=lambda tz: [21, 21, 19, 19, 19], power_schedule=[0] * 4,
             dhw_power_schedule=[0] * 4, dhw_temp_trajectory=[50, 50, 30, 30, 30])
    pins = np.zeros(4)
    s, d = opt._safety_release_steps(res, np.full(4, 20.0), pins, pins.copy())
    ok2, r = has(dhw_planner, "legionella")
    return bool(s) and bool(d) and ok2, f"released space={s} dhw={d}"


def c8_clear():
    ok, r = has(services.handle_clear_manual_plan, "async_clear_manual_plan", "_manual_targets")
    return ok, r


def c8_entry_id_omit():
    """Omitted entry_id means every loaded entry."""
    entries = [NS(entry_id=i, state=services.ConfigEntryState.LOADED) for i in "ab"]
    hass = NS(config_entries=NS(async_entries=lambda d: entries,
                                async_get_entry=lambda i: next((NS(entry_id=e.entry_id, domain=const.DOMAIN, state=e.state) for e in entries if e.entry_id == i), None)))
    every = [e.entry_id for e in services._loaded_entries(hass)]
    one = [e.entry_id for e in services._loaded_entries(hass, "b")]
    return every == ["a", "b"] and one == ["b"], f"omitted={every} b={one}"


def c8_restore():
    ring = snapshots.SnapshotRing()
    good = {"temperature_bias": 0.0}
    ring.take(NOW, {}, good, True)
    ring.take(NOW + timedelta(days=7), {}, good, False)
    best = ring.best_restore()["taken_at"] == NOW.isoformat()
    ring.take(NOW + timedelta(days=8), {}, good, True, {"scope": "both"})
    undo = "before_reset" in ring.undo_target()
    ring.take(NOW + timedelta(days=15), {}, good, True)
    after = "before_reset" not in ring.undo_target()
    ok, r = has(coordinator.HeatPumpOptimizerCoordinator.async_restore_learned_snapshot, "_async_undo_factory_reset", "return False")
    ok2, r2 = has(services.handle_restore_snapshot, "restore_learned_snapshot_no_snapshot", "async_adopt_heat_loss_refit")
    ok3, r3 = has(coordinator, "self._snapshot_ring.best_restore()", "_rollback_done_for_alarm = True")
    ok4 = "auto_rollback_justified" in src(coordinator)
    return best and undo and after and ok and ok2 and ok3 and ok4 and snapshots.SNAPSHOT_INTERVAL_DAYS == 7, \
        f"healthy-only={best} undo={undo} after_next_weekly={after} auto={ok4}"


def c8_refit():
    ok, r = has(coordinator.restart_advice, "if ring is None or not ring.alarmed:")
    return ok and accuracy.REFIT_SETTLED_DAYS == 3, f"REFIT_SETTLED_DAYS={accuracy.REFIT_SETTLED_DAYS}"


def c8_reset_learners():
    ok, r = has(coordinator.HeatPumpOptimizerCoordinator._void_heat_loss_learners,
                "DEFAULT_HOUSE_HEAT_LOSS_SCALE", "DEFAULT_LOWER_FLOOR_LOSS_RATIO")
    body = src(coordinator.HeatPumpOptimizerCoordinator._void_heat_loss_learners)
    others = [n for n in ("comfort", "_dhw_learner", "defrost", "cop") if n in body]
    ok2, r2 = has(services.handle_reset_heat_loss, "or HEAT_LOSS_LEARNERS", "async_request_refresh")
    return ok and ok2 and not others and const.DEFAULT_HOUSE_HEAT_LOSS_SCALE == 1.0 \
        and const.DEFAULT_LOWER_FLOOR_LOSS_RATIO == 1.0 and len(const.HEAT_LOSS_LEARNERS) == 2, \
        f"learners={const.HEAT_LOSS_LEARNERS} other learners touched={others}"


def c8_diagnose():
    keys = src(diagnosis)
    ok = all(k in keys for k in ('"electrical_power"', '"outdoor_temp"', '"solar_radiation"', '"unexplained"'))
    ok2, r = has(services.handle_diagnose_interval, "async_diagnose_interval", 'return {"diagnosis": reports}')
    ok3 = "last_diagnosis" in src(__import__("custom_components.heatpump_optimizer.sensor", fromlist=["x"]).PredictionAccuracySensor)
    return ok and ok2 and ok3, f"swaps={diagnosis.SWAPPABLE if hasattr(diagnosis, 'SWAPPABLE') else 'see source'} on sensor={ok3}"


def c8_debug():
    ok = debugger.COLLECT_SPAN == timedelta(days=7) and debugger.DEBUG_ACTIONS == ("start", "stop", "status")
    ok2, r = has(debugger.async_command, "CONF_DEBUG_COLLECT: True", "collector.finalize", "collector.final")
    keys = set(debugger._IDLE)
    dl = "debug" in (ROOT / "diagnostics.py").read_text()
    ok3, r3 = has(services.handle_debug_collect, "return {\"debug\"")
    return ok and ok2 and ok3 and dl and {"rows", "bytes"} <= keys, f"span={debugger.COLLECT_SPAN.days}d status keys={sorted(keys)}"


def c8_factory():
    data = {"name": "x"}
    options = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.a", const.CONF_PRICE_SOURCE: "p", const.CONF_MAIN_FUSE_A: 25,
               const.CONF_TOPOLOGY_LAYOUT: "l", const.CONF_MIXING_VALVE_MODE: "m", const.CONF_LOWER_EMITTER: "floor",
               "comfort_weight": 3, "target_temperature": 22}
    d, o = entry_config.factory_settings(data, options, two_zone=True, dhw=True, wood=False)
    kept = {const.CONF_INDOOR_TEMP_ENTITY, const.CONF_PRICE_SOURCE, const.CONF_MAIN_FUSE_A,
            const.CONF_TOPOLOGY_LAYOUT, const.CONF_MIXING_VALVE_MODE, const.CONF_LOWER_EMITTER, "two_zone_mode", "dhw_enabled", "wood_furnace_enabled"} <= set(o)
    dropped = "comfort_weight" not in o and "target_temperature" not in o
    ok, r = has(coordinator.async_factory_reset, "coord._snapshot_ring.take", "_async_rewrite_entry")
    ok2, r2 = has(coordinator._async_rewrite_entry, "async_setup(entry.entry_id)")
    sch = services.SERVICE_SCHEMA_FACTORY_RESET
    return kept and dropped and ok and ok2 and refused(sch, {"scope": "both"}) \
        and const.FACTORY_RESET_SCOPES == ("settings", "learners", "both"), f"kept={kept} dropped={dropped}"


def c8_export():
    body = src(services.handle_export_tuning_brief) + src(services._entry_brief) + src(assistant_flow.build_entry_brief)
    writes = [w for w in ("async_update_entry", "async_save", "async_set(") if w in body]
    reg = _registry()
    many = False
    try:
        services._assistant_target_entry(NS(config_entries=NS(async_entries=lambda d: [NS(state=services.ConfigEntryState.LOADED)] * 2)), None)
    except Exception:
        many = True
    one = services._assistant_target_entry(NS(config_entries=NS(async_entries=lambda d: [NS(state=services.ConfigEntryState.LOADED)])), None)
    redact = 'brief["roles"] = {key: bool(stored.get(key))' in src(assistant)
    return not writes and redact and reg["export_tuning_brief"][1] and many and one is not None, f"writes={writes} admin={reg['export_tuning_brief'][1]}"


def c8_suggest():
    body = src(services.handle_suggest_settings)
    writes = [w for w in ("async_update_entry", "async_save") if w in body]
    ok, r = has(body, "bool(answer) == bool(entity)", 'data.get("stage") and parsed.accepted', "shape_tuple", "async_answer_from_ai_task")
    pop, _ = has(config_flow, "if user_input is None and (staged := self._pop_staged()) is not None:")
    return not writes and ok and pop and assistant.STAGING_TTL_SECONDS == 300 and assistant._MAX_SUGGESTIONS == 12, \
        f"ttl={assistant.STAGING_TTL_SECONDS} max={assistant._MAX_SUGGESTIONS} writes={writes}"


def c8_fi_omits():
    """Claim (translation): the Finnish keeps every fact of the English."""
    out = []
    lang = {l: json.loads((ROOT / f"translations/{l}.json").read_text())["services"]["apply_topology"]["fields"] for l in ("en", "fi")}
    for k in ("tank_coupling", "pump_inlet"):
        en, fi = lang["en"][k]["description"], lang["fi"][k]["description"]
        out.append((k, "Omit" in en and "Jätä" not in fi, "two_tank_4way" in en and "two_tank_4way" not in fi))
    return not any(a or b for _, a, b in out), f"(field, omit-sentence lost, layout name lost)={out}"


def c8_solar():
    g = lambda **k: thermal_model.ThermalModel(TP(**k)).compute_solar_gain(500.0)
    a, b = g(window_area=10.0), g(window_area=20.0)
    h = g(window_area=10.0, solar_heat_gain_coefficient=0.3) / g(window_area=10.0, solar_heat_gain_coefficient=0.6)
    return a > 0 and abs(b / a - 2) < 1e-9 and abs(h - 0.5) < 1e-9, f"gain(10)={a:.3f} gain(20)={b:.3f} shgc half={h:.2f}"


def c8_ecl_lag():
    def eff(tau):
        m = thermal_model.ThermalModel(TP(ecl110_pid_time_constant_hours=tau))
        return m.update_ecl110_displace_state(thermal_model.ThermalState(), 10.0).ecl110_effective_displace
    fast, slow = eff(0.5), eff(4.0)
    return fast > slow > 0, f"effective after one step: tau0.5={fast:.2f} tau4={slow:.2f}"


def c8_dhw_grammar():
    two = services.parse_windows("06:00-08:00, 17:00-22:00")
    wrap = services.parse_windows("22:00-02:00")
    empty = services.parse_windows("")
    return two == [(6.0, 8.0), (17.0, 22.0)] and wrap == [(0.0, 2.0), (22.0, 24.0)] and empty == [], f"two={two} wrap={wrap}"


PROBES = {k: v for k, v in sorted(globals().items()) if k.startswith("c8_") and callable(v)}
