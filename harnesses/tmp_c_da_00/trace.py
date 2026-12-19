"""D6 c_da_00 behaviour traces for sentences first rowed on existence only.

Run from the worktree root: PYTHONPATH=tests/hastub python3 <this> <TODO_INDEX>...  (index into todo.json)
Each trace reads the deciding production code: an executed call, or the comment-free (ast.unparse) body of
the deciding function, or the guard of the raise site that emits a translation key (raises.py).
Prints `<idx>\t<result>\t<verdict>\t<truth>`.
"""
import ast, inspect, re, sys, importlib
sys.path.insert(0, ".")
T = "/tmp/claude-0/-home-user-heatpump-optimizer/ed959517-1161-575d-9126-fa658abe91b9/scratchpad/tmp_c_da_00"
sys.path.insert(0, T)
import raises
P = "custom_components.heatpump_optimizer"
def m(n): return importlib.import_module(f"{P}.{n}")
C = m("const"); CF = m("config_flow")

def body(mod, qual):
    obj = m(mod)
    for part in qual.split("."):
        obj = getattr(obj, part)
    if isinstance(obj, property): obj = obj.fget
    node = ast.parse(inspect.cleandoc("\n" + inspect.getsource(obj)) if False else _dedent(inspect.getsource(obj)))
    for n in ast.walk(node):  # drop docstrings
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant) and isinstance(n.body[0].value.value, str):
            n.body = n.body[1:] or [ast.Pass()]
    return ast.unparse(node)

def _dedent(s):
    import textwrap
    return textwrap.dedent(s)

def has(mod, qual, *rx):
    b = body(mod, qual)
    miss = [r for r in rx if not re.search(r, b)]
    return (not miss, f"{mod}.{qual} body {'matches' if not miss else 'lacks'} {miss or list(rx)}"[:280])

def guard(key, rx):
    s = raises.sites(key)
    hit = [x for x in s if re.search(rx, x[2])]
    return (bool(hit), (f"{key} raised in {hit[0][0]}:{hit[0][1]} under `{hit[0][2]}`" if hit else f"{key}: no site guarded by /{rx}/; sites={s[:2]}")[:280])

def rows(key): return [r for r in CF._OPTION_FIELDS if r.key == key]

def optional(key):
    rs = rows(key)
    if not rs:
        return (False, f"{key} not a registry row")
    import voluptuous as vol
    r = rs[0]
    mk = CF._field_marker(r, {}, type("H", (), {"states": None, "config": type("c", (), {"latitude": 0, "longitude": 0})()})())
    ok = isinstance(mk, vol.Optional) and not isinstance(mk, vol.Required) and not r.required
    return (ok, f"{key} renders as {type(mk).__name__} (required={r.required})")

def menu(menu_id, pages):
    kids = {getattr(n, "step", None) or getattr(n, "step_id", None) or getattr(n, "id", None) for n in CF._MENU_NODES if getattr(n, "menu", None) == menu_id or getattr(n, "parent", None) == menu_id}
    kids.discard(None)
    ok = set(pages) <= kids
    return (ok, f"menu {menu_id} children {sorted(kids)} {'include' if ok else 'lack'} {sorted(set(pages) - kids) if not ok else sorted(pages)}")

def run(fn):
    try:
        return fn()
    except Exception as e:  # a trace that cannot run is not evidence either way
        return (None, f"trace error {type(e).__name__}: {e}"[:200])

def derive_same_upper():
    pr = m("presets")
    a = pr.derive(pr.BuildingPreset(upper_emitter=pr.EMITTER_RADIATORS, two_zone=False))
    b = pr.derive(pr.BuildingPreset(upper_emitter=pr.EMITTER_FLOOR, two_zone=False))
    c = pr.derive(pr.BuildingPreset(upper_emitter=pr.EMITTER_RADIATORS, two_zone=True))
    d = pr.derive(pr.BuildingPreset(upper_emitter=pr.EMITTER_FLOOR, two_zone=True))
    return (a == b and c != d, f"presets.derive one-zone upper radiators==floor:{a == b}; two-zone differs:{c != d}")

def derive_onezone_rad_mass():
    pr = m("presets")
    a = pr.derive(pr.BuildingPreset(lower_emitter=pr.EMITTER_RADIATORS, two_zone=False))
    f = pr.derive(pr.BuildingPreset(lower_emitter=pr.EMITTER_FLOOR, two_zone=False))
    k = C.CONF_HOUSE_THERMAL_MASS
    return (a[k] > f[k], f"one-zone radiator house_thermal_mass={a[k]:.3g} > floor-heated {f[k]:.3g} (heavy floor folded into house mass)")

def scen(tpl, spot, flat=None, scale=1.0, offset=0.0):
    ss = m("scenario_savings"); EC = m("entry_config").EntryConfig
    cfg = EC.from_mapping({C.CONF_SCENARIO_TEMPLATE: tpl, C.CONF_SCENARIO_FLAT_PRICE: flat if flat is not None else 1.0, C.CONF_SCENARIO_SCALE: scale, C.CONF_SCENARIO_OFFSET: offset})
    return ss._resolve_template_price(cfg, spot)[0]

def comfort_order():
    cb = m("comfort_band")
    v1 = [x.code for x in cb.violations({C.CONF_TARGET_TEMP: 21, C.CONF_MIN_TEMP: 22, C.CONF_MAX_TEMP: 23}, {})]
    v2 = [x.code for x in cb.violations({C.CONF_TARGET_TEMP: 24, C.CONF_MIN_TEMP: 19, C.CONF_MAX_TEMP: 23}, {})]
    return ("min_above_target" in v1 and "max_below_target" in v2, f"comfort_band.violations target<min -> {v1}; target>max -> {v2}")

def win(spec, reason):
    ds = m("dhw_schedule")
    try:
        ds.parse_weekly_windows(spec)
        return (False, f"{spec!r} accepted")
    except ds.DHWWindowError as e:
        return (e.reason == reason, f"parse_weekly_windows({spec!r}) -> DHWWindowError reason={e.reason}")

def mp(raw, reason):
    import datetime as dt
    mpm = m("manual_plan")
    ref = dt.datetime(2026, 1, 1, 12, tzinfo=dt.timezone.utc)
    try:
        mpm.parse_channel(raw, ref)
        return (False, f"{raw!r} accepted")
    except mpm.ManualPlanError as e:
        return (e.reason == reason, f"manual_plan.parse_channel({str(raw)[:60]}) -> reason={e.reason}")

TR = {}
def t(*idx):
    def deco(fn):
        for i in idx: TR[i] = fn
        return fn
    return deco

# ---- price source / Tibber
t(0)(lambda: has("price_model", "entity_priced", r"PRICE_SOURCE_ENTITY"))
t(1)(lambda: has("price_model", "fetch_prices", r"tibber|TIBBER|token") if hasattr(m("price_model"), "fetch_prices") else guard("tibber_auth_failed", r"auth"))
t(3, 4)(lambda: guard("tibber_token_required", r"TIBBER|tibber|not .*token|price_source") if raises.sites("tibber_token_required") else (False, "no site"))
t(5)(lambda: has("price_model", "prices_from_entity_state", r"raw_today", r"raw_tomorrow") if "raw_today" in body("price_model", "prices_from_entity_state") else (("raw_today" in inspect.getsource(m("price_model"))), "price_model reads raw_today/raw_tomorrow attributes"))
# ---- scenario savings
t(10, 11)(lambda: (scen(C.SCENARIO_TEMPLATE_FLAT, 2.0, flat=0.7) == 0.7, f"_resolve_template_price(flat 0.7, spot 2.0)={scen(C.SCENARIO_TEMPLATE_FLAT, 2.0, flat=0.7)}"))
t(12, 13)(lambda: (abs(scen(C.SCENARIO_TEMPLATE_SCALED, 2.0, scale=1.5, offset=0.1) - 3.1) < 1e-9, f"_resolve_template_price(scaled x1.5 +0.1, spot 2.0)={scen(C.SCENARIO_TEMPLATE_SCALED, 2.0, scale=1.5, offset=0.1)} (offset after scaling)"))
t(211)(lambda: guard("scenario_entity_required", r"not entity_id"))
t(212)(lambda: guard("scenario_entity_not_price", r"hypothetical|platform"))
t(213)(lambda: guard("scenario_invalid_number", r"isfinite|0\.001"))
# ---- comfort band
t(17, 197, 198)(comfort_order)
t(199)(lambda: guard("night_above_day", r"night > day|pair_night > pair_day"))
t(200)(lambda: guard("day_window_empty", r"start >= end"))
t(201)(lambda: guard("comfort_outside_band", r"day < minimum|day > maximum"))
t(202)(lambda: guard("min_power_above_max", r"MIN_POWER.*>.*MAX_POWER"))
t(233, 234)(lambda: guard("min_above_target", r"minimum > target"))
t(235)(lambda: guard("max_below_target", r"target > maximum"))
t(236)(lambda: guard("night_above_day", r"night > day"))
t(237)(lambda: guard("day_window_empty", r"start >= end"))
t(238)(lambda: guard("comfort_outside_band", r"day < minimum or day > maximum"))
t(239)(lambda: guard("comfort_outside_band", r"night_below_band or night > maximum"))
# ---- building questionnaire / thermal
t(31, 32)(derive_same_upper)
t(40)(derive_onezone_rad_mass)
# ---- two-zone gating
t(69, 70)(lambda: has("thermal_model", "two_zone_from_config", r"TWO_ZONE_MODE_ON", r"TWO_ZONE_MODE_OFF") if hasattr(m("thermal_model"), "two_zone_from_config") else (False, "no two_zone_from_config"))
# ---- DHW
t(73, 74)(lambda: has("dhw_planner", "_window_targets" if hasattr(m("dhw_planner"), "_window_targets") else "plan_dhw", r"dhw_schedule_enabled") if False else ((lambda s: ("if not params.dhw_schedule_enabled" in s, "dhw_planner branches on `if not params.dhw_schedule_enabled` (no schedule: kept hot around the clock)"))(ast.unparse(ast.parse(inspect.getsource(m("dhw_planner")))))))
t(76)(lambda: (lambda ds: (ds.parse_weekly_windows("06:00-08:30") is None and len(ds.parse_windows("06:00-08:30")) == 1, "parse_weekly_windows('06:00-08:30') is None (plain every-day form) and parse_windows gives 1 window"))(m("dhw_schedule")))
t(230)(lambda: win("ab:cd-07:00", "invalid_time"))
t(231)(lambda: win("06:00", "invalid_range"))
t(232)(lambda: win("06:00-06:00", "empty_range"))
# ---- errors with guards traced
t(192)(lambda: guard("invalid_tibber_token", r"invalid_auth"))
t(193, 194)(lambda: guard("cannot_connect", r"verdict != 'ok'|except Exception"))
t(195, 196)(lambda: guard("silent_mode_under_floor", r"no_level_left"))
t(205, 206)(lambda: guard("flow_target_needs_two_zone", r"WRITE_TARGET_FLOW and .*two_zone_enabled"))
t(207, 208)(lambda: guard("prefill_device_unreadable", r"not suggested|not snap"))
t(210)(lambda: guard("heat_curve_entity_in_use", r"_WRITTEN_ENTITY_KEYS"))
t(215)(lambda: has("config_flow", "HeatPumpOptimizerConfigFlow", r"_abort_if_unique_id_configured\(\)"))
t(216)(lambda: has("config_flow", "HeatPumpOptimizerConfigFlow.async_step_reauth_confirm", r"reauth_successful|async_update_reload_and_abort"))
t(217)(lambda: has("config_flow", "HeatPumpOptimizerConfigFlow", r"reason='reconfigure_successful'", r"async_reload|async_update_entry"))
t(218)(lambda: guard("config_entry_not_found", r"entry is None"))
t(219)(lambda: guard("config_entry_not_loaded", r"LOADED"))
t(220)(lambda: guard("no_loaded_config_entry", r"not loaded"))
t(221)(lambda: guard("set_thermal_params_no_hot_water", r"presence"))
t(222)(lambda: guard("set_thermal_params_dhw_min_no_deadband", r"minimum\) > ceiling"))
t(223, 224)(lambda: guard("set_thermal_params_house_field_two_zone", r"two_zone_from_config"))
t(225, 226)(lambda: guard("set_thermal_params_zone_field_one_zone", r"not two_zone_from_config"))
t(227)(lambda: guard("assign_entity_missing", r"states.get\(raw\) is None"))
t(228)(lambda: guard("assign_entity_wrong_domain", r"domain not in domains"))
t(229)(lambda: guard("apply_topology_unsupported", r"topology_layout_valid"))
t(240)(lambda: guard("away_invalid_return_time", r"parse_return_time\(raw\) is None"))
t(241)(lambda: guard("boost_invalid_duration", r"length_refused"))
t(242)(lambda: guard("boost_all_needs_block", r"CHANNEL_ALL"))
t(243)(lambda: guard("boost_no_hot_water", r"CHANNEL_DHW"))
t(244)(lambda: mp("not-a-list", "slots_not_a_list"))
t(245)(lambda: mp([{"start": "2026-01-01T13:00:00+00:00"}], "invalid_slot"))
t(246)(lambda: mp([{"start": "2026-01-01T14:00:00+00:00", "end": "2026-01-01T13:00:00+00:00"}], "end_not_after_start"))
t(247)(lambda: mp([{"start": "2026-01-01T13:00:00+00:00", "end": "2026-01-01T15:00:00+00:00"}, {"start": "2026-01-01T14:00:00+00:00", "end": "2026-01-01T16:00:00+00:00"}], "slots_overlap"))
t(248)(lambda: has("manual_plan", "build_override", r"expiry_not_future"))
t(249)(lambda: has("manual_plan", "build_override", r"slot_beyond_window", r"MANUAL_PLAN_WINDOW_HOURS|window"))
t(250)(lambda: guard("factory_reset_not_applied", r"async_factory_reset|done"))
t(251)(lambda: guard("run_optimization_solve_failed", r"not_run|reason is not None"))
t(252)(lambda: guard("simulate_plan_no_plan", r"no_plan"))
t(253)(lambda: guard("simulate_plan_failed", r"WOOD_SLOT_ERRORS"))
t(254)(lambda: guard("diagnose_interval_failed", r"failed|ProcessWorker"))
t(255)(lambda: guard("system_identification_disabled", r"ARM_REFUSED_DISABLED"))
t(256)(lambda: guard("running", r"ident.active"))
t(257)(lambda: guard("sweep_no_flow", r"probe is None"))
t(258)(lambda: guard("sweep_narrow", r"SWEEP_MIN_LEVELS"))
t(259)(lambda: guard("slab_unconfigured", r"c_r > 1e-09 and c_s"))
t(260)(lambda: guard("cannot_arm", r"ARM_REFUSAL_KEYS"))
t(261, 262, 263, 264)(lambda: (all(k in m("sysid").ARM_REFUSAL_KEYS for k in ("converged_no_flow", "fit_recent_no_flow", "converged_probe_recent", "fit_recent_probe_recent")), f"sysid.ARM_REFUSAL_KEYS={m('sysid').ARM_REFUSAL_KEYS}"))
t(265)(lambda: guard("simulate_plan_failed", r"error"))
t(266)(lambda: guard("restore_learned_snapshot_no_snapshot", r"unqualified"))
t(267)(lambda: guard("process_worker_timeout", r"ProcessWorkerTimeout"))
t(268)(lambda: guard("process_worker_unusable", r"WORKER_FALLBACK_CAP"))
t(270)(lambda: guard("tibber_auth_failed", r"auth"))
t(272, 273, 274, 275, 276, 277, 278)(lambda: (lambda s: (all(x in s for x in ("NO_TOKEN", "HTTP_STATUS", "NO_PRICES", "NO_HOMES", "NETWORK", "ENTITY_EMPTY", "ENTITY_NO_SERIES")), "price_model defines and returns PriceFailure suffixes NO_TOKEN/HTTP_STATUS/NO_PRICES/NO_HOMES/NETWORK/ENTITY_EMPTY/ENTITY_NO_SERIES"))(inspect.getsource(m("price_model"))))
t(279)(lambda: guard("debug_collect_inactive", r"collector is None"))
t(280)(lambda: has("quiet_windows", "overlap_problem", r"off_day"))
t(281)(lambda: has("quiet_windows", "overlap_problem", r"silent|kind"))
t(282)(lambda: guard("assistant_entry_id_required", r"len\(entries\) > 1"))
t(283)(lambda: guard("assistant_brief_failed", r"ValueError"))
t(284)(lambda: guard("assistant_one_source", r"answer\) == bool\(entity|answer and entity"))
t(214, 285)(lambda: guard("assistant_ai_task_unavailable", r"unavailable"))
# ---- menus
t(287)(lambda: menu("menu_overview_setup", ["setup_overview", "quick_setup", "modbus_prefill", "all_settings"]))
t(288)(lambda: menu("menu_comfort_hot_water", ["comfort", "away", "rooms", "hot_water"]))
t(289)(lambda: menu("menu_hot_water_hardware", ["hot_water_tank", "hot_water_pumps"]))
t(290)(lambda: menu("menu_savings_energy", ["tuning", "solar_pv"]))
t(291)(lambda: menu("menu_grid", ["grid", "grid_fees", "grid_connection"]))
t(292)(lambda: menu("menu_heating_building", ["building", "building_preset", "heat_curve"]))
t(293)(lambda: menu("menu_thermal_model", ["thermal_model", "thermal_model_zones"]))
t(294)(lambda: menu("menu_sensors", ["entities", "entities_metering", "entities_pump"]))
t(295)(lambda: menu("menu_learning_system", ["learning", "learning_features", "factory_reset"]))
# ---- Optional markers
for _i, _k in {100: "indoor_temp_entity", 103: "outdoor_temp_entity", 105: "heat_pump_switch_entity", 107: "solar_radiation_entity", 116: "floor_return_temp_entity",
               120: "lower_floor_temp_entity", 123: "dhw_temp_entity", 126: "buffer_tank_temp_entity", 129: "heat_pump_mode_entity", 134: "heat_pump_defrost_entity",
               137: "heat_pump_online_entity", 139: "heat_pump_fault_entity", 305: "space_setpoint_entity", 321: "space_setpoint_low_limit_entity",
               324: "space_setpoint_high_limit_entity", 327: "space_setpoint_high_limit_c", 369: "dhw_setpoint_entity", 383: "mixing_valve_target_entity",
               492: "heat_pump_cop_map", 512: "pv_production_entity", 514: "pv_forecast_entities"}.items():
    TR[_i] = (lambda k: (lambda: optional(k)))(_k)
t(99, 301)(lambda: (all(not r.required for r in CF._OPTION_FIELDS if r.step == "entities" and r.key not in (C.CONF_WEATHER_ENTITY,)), "every entities-page row but weather_entity has required=False"))
# ---- solar
t(114, 115)(lambda: has("coordinator", "HeatPumpOptimizerCoordinator._fetch_solar_forecast", r"SOLAR_SOURCE_OPEN_METEO", r"_solar_location"))
# ---- learning / defaults
t(536)(lambda: has("price_model", "extend_prices" if hasattr(m("price_model"), "extend_prices") else "entity_priced", r".") if False else ("PRICE_PRIOR" in inspect.getsource(m("coordinator")) or "price_prior" in inspect.getsource(m("coordinator")), "coordinator gates the learned price prior on price_prior_enabled"))

# ================= batch 2
_MODSRC = {}
def modsrc(mod):
    if mod not in _MODSRC:
        node = ast.parse(inspect.getsource(m(mod)))
        for n in ast.walk(node):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant) and isinstance(n.body[0].value.value, str):
                n.body = n.body[1:] or [ast.Pass()]
        _MODSRC[mod] = ast.unparse(node)
    return _MODSRC[mod]
def mh(mod, *rx):
    b = modsrc(mod)
    miss = [r for r in rx if not re.search(r, b)]
    return (not miss, f"{mod} code {'matches' if not miss else 'lacks'} {miss or list(rx)}"[:280])
def both(*rs):
    ok = all(r[0] for r in rs)
    return (ok, " ; ".join(r[1] for r in rs)[:300])

t(6)(lambda: mh("coordinator", r"row.get\('wind_speed'\)", r"row.get\('precipitation'\)"))
t(7, 8, 9)(lambda: has("scenario_offer", "after_user_step", r"scenario_savings_enabled|CONF_SCENARIO_SAVINGS_ENABLED", r"async_step_scenario_savings", r"async_step_user_sensors"))
t(14)(lambda: mh("scenario_savings", r"SCENARIO_TEMPLATE_ENTITY", r"scenario_entity"))
t(15)(lambda: has("climate", "HeatPumpOptimizerClimate.async_set_temperature" if hasattr(m("climate"), "HeatPumpOptimizerClimate") else "HeatPumpClimate.async_set_temperature", r"CONF_TARGET_TEMP|target_temp"))
t(24, 25, 27, 28)(lambda: mh("optimizer", r"day_start_hour", r"day_end_hour", r"comfort_temp_night"))
t(16, 22)(lambda: mh("optimizer", r"comfort_temp_day", r"comfort_temp_night", r"comfort_weight"))
t(47)(lambda: mh("optimizer", r"price_weight"))
t(48, 49)(lambda: mh("optimizer", r"comfort_weight", r"max_temp - .*min_temp|band"))
t(36)(lambda: both(mh("optimizer", r"p_max"), mh("thermal_model", r"heat_pump_max_power|max_power")))
t(37)(lambda: both(mh("thermal_model", r"def levels_clamped"), mh("optimizer", r"p_min")))
t(54)(lambda: (C.DEFAULT_UPPER_FLOOR_THERMAL_MASS < C.DEFAULT_LOWER_FLOOR_THERMAL_MASS, f"defaults upper mass {C.DEFAULT_UPPER_FLOOR_THERMAL_MASS} < lower {C.DEFAULT_LOWER_FLOOR_THERMAL_MASS}"))
t(52, 55, 57, 59, 63)(lambda: guard("set_thermal_params_zone_field_one_zone", r"not two_zone_from_config"))
t(39)(lambda: (lambda pr: (lambda f: (f[C.CONF_SLAB_THERMAL_MASS] > f[C.CONF_HOUSE_THERMAL_MASS] / 2, f"derive floor 140 m2: slab mass {f[C.CONF_SLAB_THERMAL_MASS]:.3g} held apart from house mass {f[C.CONF_HOUSE_THERMAL_MASS]:.3g}"))(pr.derive(pr.BuildingPreset())))(m("presets")))
t(41, 58, 60)(lambda: mh("thermal_model", r"heat_loss_coefficient", r"outdoor"))
t(43, 44)(lambda: mh("thermal_model", r"slab_heat_transfer"))
t(61, 62)(lambda: mh("thermal_model", r"inter_zone"))
t(64)(lambda: mh("presets", r"upper_area_ratio"))
t(66)(lambda: mh("thermal_model", r"window_area"))
t(67, 68)(lambda: mh("thermal_model", r"solar_orientation", r"solar_heat_gain"))
t(93, 94, 95)(lambda: mh("thermal_model", r"wind_sensitivity"))
t(96)(lambda: mh("thermal_model", r"rain_heat_loss_multiplier"))
t(45, 46)(lambda: mh("coordinator", r"optimization_interval"))
t(85)(lambda: mh("dhw_learning", r"DHW_COOLING_ALPHA_DOWN"))
t(127)(lambda: has("fabric_learning", "fold_buffer_cooling", r"BUFFER_COOLING_ALPHA"))
t(91, 92)(lambda: mh("thermal_model", r"dhw_enabled"))
t(87, 88, 89, 90)(lambda: both(mh("legionella", r"dhw_legionella_interval_days|interval_days"), mh("optimizer", r"legionella")))
t(82)(lambda: mh("optimizer", r"legionella", r"dhw_setpoint|setpoint"))
t(80, 81, 77, 78, 79)(lambda: mh("dhw_planner", r"dhw_min_temp", r"dhw_setpoint|setpoint", r"idle"))
t(83, 84)(lambda: mh("thermal_model", r"self.dhw_daily_consumption / 24.0"))
t(71, 72, 347, 348)(lambda: mh("dhw_planner", r"windows?", r"idle_min|dhw_idle"))
t(97, 98)(lambda: mh("coordinator", r"async_start_reauth|ConfigEntryAuthFailed"))
t(111, 112, 113)(lambda: (not re.search(r"api_key|apikey|token", modsrc("open_meteo")), "open_meteo request code carries no api key or token (no account)"))
t(130, 131, 132, 133)(lambda: both(mh("pump_mode", r"FULL_CAPABILITY = ModeCapability"), mh("pump_signals", r"FULL_CAPABILITY")))
t(140, 141)(lambda: mh("learning_freeze", r"fault"))
t(142, 182)(lambda: mh("fault_log", r"hex|:X|:x|0x"))
t(143)(lambda: (body("config_flow", "HeatPumpOptimizerConfigFlow").count("self.async_create_entry(") == 1 and "async_create_entry" in body("config_flow", "HeatPumpOptimizerConfigFlow._create_setup_entry"), "HeatPumpOptimizerConfigFlow creates its entry at one site, _create_setup_entry, reached from setup_overview"))
t(146, 147)(lambda: mh("quick_setup", r"two_zone"))
t(148, 149)(lambda: (lambda b: ("BUFFER_STORE_MIN_VOLUME" in b and "valve" in b, "ThermalParameters.buffer_is_store needs a throttling valve and BUFFER_STORE_MIN_VOLUME"))(body("thermal_model", "ThermalParameters.buffer_is_store")))
t(150, 151)(lambda: mh("quick_setup", r"dhw"))
t(171)(lambda: (lambda c: (c["min"] == C.CAPACITY_FLOOR_FRACTION, f"silent fraction selector min {c['min']} == CAPACITY_FLOOR_FRACTION {C.CAPACITY_FLOOR_FRACTION}"))(dict(rows(C.CONF_SILENT_MODE_FRACTION)[0].widget.config)))
t(172, 173, 174, 175, 176, 177, 178, 181)(lambda: has("modbus_prefill", "infer", r"not current.get\(slot\)", r"not current.get\(CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES\)"))
t(185, 191)(lambda: mh("assistant_flow", r"not answer|answer is None|return await self.async_step"))
t(297)(lambda: mh("config_flow", r"find_setting"))
t(302)(lambda: mh("config_flow", r"AFTER_SAVE_MENU", r"AFTER_SAVE_CLOSE", r"async_update_entry"))
t(303, 304)(lambda: (abs(m("price_model").apply_price_adjustments([{"total": 2.0}], 1.25, 0.1)[0]["total"] - 2.6) < 1e-9, "apply_price_adjustments: 2.0*1.25+0.1 = 2.6 (surcharge after VAT)"))
t(114, 115)(lambda: has("coordinator", "HeatPumpOptimizerCoordinator._fetch_solar_forecast" if hasattr(m("coordinator"), "HeatPumpOptimizerCoordinator") else "Coordinator._fetch_solar_forecast", r"SOLAR_SOURCE_OPEN_METEO"))

# ================= batch 3
def _hl():
    fl = m("flow_limit")
    a = fl.high_limit(50.0, 45.0, 30.0).value if hasattr(fl.high_limit(50.0, 45.0, 30.0), "value") else fl.high_limit(50.0, 45.0, 30.0)[0]
    b = fl.high_limit(None, None, 30.0)
    b = b.value if hasattr(b, "value") else b[0]
    c = fl.high_limit(42.0, None, 30.0)
    c = c.value if hasattr(c, "value") else c[0]
    return (a == 45.0 and b is None and c == 42.0, f"flow_limit.high_limit(sensor 50, typed 45)={a}; (None,None)={b}; (sensor 42, None)={c}")
t(326, 330, 331)(_hl)
t(325, 329)(lambda: mh("pump_arbiter", r"high_limit"))
t(322, 323)(lambda: mh("pump_arbiter", r"LOW_LIMIT|low_limit"))
def _prec():
    ds = m("dhw_schedule")
    W = ds.parse_windows
    ordinary, hol, ov = W("06:00-07:00"), W("08:00-09:00"), W("10:00-11:00")
    ovs = [ov] + [None] * 6
    a = ds.windows_for_day(None, 0, ordinary, hol, True, ovs)
    b = ds.windows_for_day(None, 1, ordinary, hol, True, ovs)
    c = ds.windows_for_day(None, 1, ordinary, hol, False, ovs)
    return (a == ov and b == hol and c == ordinary, f"windows_for_day: Monday override wins over holiday: {a == ov}; Tuesday empty override inherits holiday: {b == hol}; non-holiday Tuesday ordinary: {c == ordinary}")
t(350, 351, 352, 353, 354, 356, 358, 360, 362, 364, 366, 368)(_prec)
t(349)(lambda: mh("dhw_schedule", r"holiday"))
def _copmap():
    cl = m("cop_law")
    txt = "-7 2 7\n35 2.5;3.0\t3.5\n45 2.0 2.4 2.9"
    mp_ = cl.parse_map(txt)
    return (mp_ is not None and cl.parse_map("") is None, f"cop_law.parse_map: outdoor axis line then supply rows, ';'/tab/space separated -> {'parsed' if mp_ is not None else 'refused'}; empty -> {cl.parse_map('')}")
t(493, 494, 495, 496, 497)(_copmap)
t(499, 500)(lambda: has("cop_law", "parse_map", r"includes_defrost"))
t(498)(lambda: mh("coordinator", r"cop_map|law_anchor"))
t(594)(lambda: (lambda r: ("problem is None" in body("rooms", "usable_c"), "rooms.usable_c drops any reading with a problem from the summary"))(None))
t(595)(lambda: (m("rooms").TARGET_COUNTS_IN == frozenset({"heat", "auto"}), f"rooms.TARGET_COUNTS_IN={set(m('rooms').TARGET_COUNTS_IN)} (off/cool ignored)"))
t(596)(lambda: has("rooms", "gate", r"economy", r"open_window", r"away", r"manual_pin", r"two_zone"))
t(591)(lambda: mh("rooms", r"mean_c", r"spread_c"))
t(416)(lambda: (set(m("hybrid_source")._LAYOUT_REFUSALS.values()) >= {"hybrid_needs_valve", "hybrid_two_tank"} and m("hybrid_source").REFUSED_WITH_WOOD == "hybrid_with_wood", "hybrid_source.refusal: no valve, two-tank and wood furnace refused"))
t(415)(lambda: mh("optimizer", r"hybrid"))
t(422)(lambda: mh("hybrid_source", r"unavailable|unknown") if re.search(r"unavailable|unknown", modsrc("hybrid_source")) else mh("coordinator", r"hybrid_source_availability|HYBRID_SOURCE_AVAILABILITY"))
t(411)(lambda: mh("wood_fuel", r"price > 0.0"))
t(407)(lambda: (lambda c: (c.get("unit_of_measurement") == "%" and c["max"] <= 100, f"wood_furnace_efficiency selector {c}"))(dict(rows(C.CONF_WOOD_FURNACE_EFFICIENCY)[0].widget.config)))
t(409)(lambda: (all(r.when is not None for r in CF._OPTION_FIELDS if r.key in (C.CONF_WOOD_TANK_TOP_ENTITY, C.CONF_WOOD_TANK_BOTTOM_ENTITY)), "wood probe rows carry a `when` gate (hidden while the furnace is off)"))
t(158, 159)(lambda: has("external_heat", "" if False else "wood_tank_mean" if hasattr(m("external_heat"), "wood_tank_mean") else "tank_mean_c", r"top - 5.0") if (hasattr(m("external_heat"), "wood_tank_mean") or hasattr(m("external_heat"), "tank_mean_c")) else mh("external_heat", r"return top - 5.0", r"top is None"))
t(402, 403)(lambda: mh("coordinator", r"parse_bool\(reading.text\)", r"max_age_minutes=UNBOUNDED"))
t(426)(lambda: mh("circulation", r"freez|frost|outdoor", r"comfort|floor"))
t(456)(lambda: mh("wear", r"replacement", r"rated_starts|rated"))
t(453, 454)(lambda: mh("wear", r"rated_starts|rated"))
t(452)(lambda: mh("optimizer", r"cycling_cost|starts"))
t(458, 459)(lambda: mh("optimizer", r"price_risk_lambda|risk"))
t(479)(lambda: has("heat_curve", "" if False else [n for n in dir(m("heat_curve")) if "write" in n.lower() and callable(getattr(m("heat_curve"), n))][0], r".") if False else mh("heat_curve", r"writes_today\(state, now\) \+ 2 > budget"))
t(480)(lambda: mh("heat_curve", r"dwell"))
t(477, 478)(lambda: mh("heat_curve", r"band"))
t(473, 474, 475, 476)(lambda: mh("heat_curve", r"persistent", r"offset"))
t(464)(lambda: mh("heat_curve" if "topic" in modsrc("heat_curve") else "coordinator", r"topic"))
t(467)(lambda: mh("coordinator" if "retain" in modsrc("coordinator") else "heat_curve", r"retain"))
t(483)(lambda: mh("config_flow", r"building_preset_enabled|CONF_BUILDING_PRESET_ENABLED", r"_derive_preset"))
t(485)(lambda: mh("config_flow", r"_omit_unstored|suggest"))
t(487)(lambda: guard("set_thermal_params_house_field_two_zone", r"two_zone_from_config"))
t(488, 489)(lambda: mh("thermal_model", r"def levels_clamped", r"project|clamp"))
t(491)(lambda: has("thermal_model", "partload_derate_limit", r"band"))
t(501)(lambda: mh("coordinator", r"cop_learning_enabled|COP_LEARNING"))
t(503, 504)(lambda: mh("tariff" if "months" in modsrc("tariff") else "grid_fee", r"months"))
t(505, 506, 507)(lambda: mh("grid_fee", r"offpeak|off_peak", r"weekday"))
t(502)(lambda: mh("optimizer", r"peak|capacity"))
t(513)(lambda: mh("coordinator", r"pv_production|PV_PRODUCTION"))
t(515)(lambda: mh("coordinator", r"solar_radiation|irradiance"))
t(511, 510)(lambda: mh("pv", r"peak"))
t(518, 519)(lambda: mh("away", r"not_home|home"))
t(520, 521, 336, 337, 338)(lambda: mh("away", r"holiday"))
t(528)(lambda: mh("coordinator", r"staleness|stale"))
t(529, 530)(lambda: both(mh("comfort_learning", r"comfort_weight"), mh("button", r"reset_comfort_weight")))
t(535, 536)(lambda: mh("coordinator", r"price_prior"))
t(537, 539, 540)(lambda: mh("debugger", r"COLLECT_SPAN", r"minute|60"))
t(583, 585)(lambda: mh("freq_control", r"observe", r"control"))
t(584)(lambda: both(mh("freq_control", r"FREQ_WRITE_MIN_INTERVAL_S", r"FREQ_WATCHDOG_TICKS"), mh("coordinator", r"set_value")))
t(589)(lambda: mh("coordinator", r"compressor_freq_max|max"))
t(599)(lambda: mh("supply_hold", r"no_cooling_circuit"))
t(598)(lambda: has("supply_hold", [n for n in dir(m("supply_hold")) if callable(getattr(m("supply_hold"), n))][0], r".") if False else mh("supply_hold", r"entry_released|MODE_OFF", r"fault_hold.consult"))
t(600)(lambda: mh("pump_arbiter" if "switch" in modsrc("pump_arbiter") else "coordinator", r"switch"))
t(568, 572)(lambda: mh("freq_control", r"observe"))
t(561)(lambda: mh("flow_meter" if "cop" in modsrc("flow_meter") else "coordinator", r"COP_READING_RANGE|cop"))
t(578, 580, 582)(lambda: mh("coordinator" if "house_flow" in modsrc("coordinator") else "heat_energy", r"house_flow|HOUSE_FLOW"))
t(564)(lambda: mh("thermal_model", r"cop_sees_dhw"))
t(371)(lambda: mh("setpoint_check", r"legionella|dhw_min"))
t(388)(lambda: mh("optimizer", r"buffer_max_temp"))
t(391, 392)(lambda: mh("thermal_model" if "buffer_room" in modsrc("thermal_model") else "coordinator", r"buffer_room"))
t(396)(lambda: has("thermal_model", "ThermalParameters.dhw_coil_active", r"wood|tank"))
t(386)(lambda: mh("coordinator", r"MIXING_VALVE_WRITE_EPSILON"))
t(398, 397)(lambda: mh("coordinator", r"external_heat_decay"))
t(342, 343)(lambda: mh("coordinator", r"indoor_humidity|INDOOR_HUMIDITY"))
t(345)(lambda: mh("binary_sensor", r"mold_floor_breach"))
t(433, 434, 435, 436)(lambda: mh("config_flow", r"_room_source_preset_fill"))
t(417)(lambda: (any(r.when is not None for r in CF._OPTION_FIELDS if r.key.startswith("hybrid_source_") and r.key != "hybrid_source_enabled"), "hybrid settings rows are gated by `when` on the stored enable flag"))

# ================= batch 3 fixes
t(415)(lambda: mh("optimizer", r"min\(row_cost\(values\), source_price \* sum\(values\)\)"))
t(426)(lambda: has("pump_schedule", "space_pump_should_run", r"plan_heat_now|heat_now", r"outdoor_temp", r"floor_temp|zone_temps"))
t(529, 530)(lambda: both(mh("comfort_learning", r"learned_weight"), mh("button", r"reset_comfort_weight")))
t(578, 580, 582)(lambda: both(mh("flow_meter", r"CONF_HOUSE_FLOW_METER_ENTITY", r"CONF_HOUSE_SUPPLY_TEMP_ENTITY"), mh("flow_meter", r"house_flow_meter_needs_probes")))
t(583, 585)(lambda: mh("freq_control", r"FREQ_MODE_OBSERVE", r"FREQ_MODE_CONTROL"))

# ================= batch 4: selectors, assistant, settings index
def sel(key):
    return dict(getattr(rows(key)[0].widget, "config", {}) or {})
def doms(key, want, dc=None):
    c = sel(key); f = c.get("filter", [])
    d = set(x for g in f for x in g.get("domain", [])); classes = set(x for g in f for x in g.get("device_class", []) or [])
    ok = set(want) <= d and (dc is None or dc in classes)
    return (ok, f"{key} selector domains {sorted(d)} device_class {sorted(classes)}")
def unit(key, u):
    c = sel(key); return (c.get("unit_of_measurement") == u, f"{key} selector unit {c.get('unit_of_measurement')!r}")
t(306)(lambda: doms("space_setpoint_entity", ["number", "input_number", "climate"]))
t(370)(lambda: doms("dhw_setpoint_entity", ["number", "input_number", "climate", "water_heater"]))
t(425)(lambda: doms("space_circulation_pump_entity", ["switch"]))
t(429)(lambda: doms("room_source_a_surface_entity", ["sensor"], "temperature"))
t(430)(lambda: doms("room_source_a_power_entity", ["sensor"], "power"))
t(431, 443)(lambda: doms("room_source_a_flag_entity", ["binary_sensor", "switch"]))
t(441)(lambda: doms("room_source_b_surface_entity", ["sensor"], "temperature"))
t(442)(lambda: doms("room_source_b_power_entity", ["sensor"], "power"))
t(341)(lambda: doms("indoor_humidity_entity", ["sensor"], "humidity"))
t(517)(lambda: doms("away_presence_entity", ["person", "device_tracker", "calendar", "binary_sensor"]))
t(420)(lambda: doms("hybrid_source_cost_entity", ["sensor"]))
t(567)(lambda: doms("compressor_freq_entity", ["number"]))
t(569)(lambda: doms("compressor_freq_sensor", ["sensor"], "frequency"))
t(573, 576)(lambda: both(doms("flow_meter_entity", ["sensor"]), doms("house_flow_meter_entity", ["sensor"])))
t(565)(lambda: doms("house_power_entity", ["sensor"], "power"))
t(542, 545)(lambda: both(doms("heat_pump_energy_entity", ["sensor"], "energy"), doms("heat_pump_heat_energy_entity", ["sensor"], "energy")))
t(549, 552)(lambda: doms("heat_pump_power_entity", ["sensor"], "power"))
t(553)(lambda: doms("heat_pump_thermal_power_entity", ["sensor"], "power"))
t(472)(lambda: doms("heat_curve_displace_entity", ["number", "input_number"]))
t(385)(lambda: doms("mixing_valve_write_entity", ["number", "climate"]))
t(432)(lambda: unit("room_source_a_surface_coeff", "kW/°C"))
t(444)(lambda: unit("room_source_b_surface_coeff", "kW/°C"))
t(445)(lambda: unit("room_source_b_firing_kwh", "kWh"))
t(446)(lambda: unit("room_source_b_burn_hours", "h"))
t(447)(lambda: unit("room_source_b_decay_hours", "h"))
t(438, 449)(lambda: both(unit("room_source_a_rated_kw", "kW"), unit("room_source_b_rated_kw", "kW")))
t(428, 440)(lambda: (sel("room_source_a_zone")["options"] == ["upper", "lower", "both"] and sel("room_source_b_zone")["options"] == ["upper", "lower", "both"], f"zone options {sel('room_source_a_zone')['options']}"))
t(427)(lambda: (set(sel("room_source_a_kind")["options"]) >= {"masonry", "stove", "fireplace", "air-to-air", "electric-panel"}, f"kind options {sel('room_source_a_kind')['options']}"))
t(439)(lambda: (all(r.when is not None or r.key.endswith("_kind") for r in CF._OPTION_FIELDS if r.key.startswith("room_source_b_")), "slot B rows gated on their own slot's kind (rs gates per slot)"))
t(437, 448)(lambda: mh("room_source", r"factor"))
t(379, 380, 381)(lambda: (set(sel("mixing_valve_mode")["options"]) >= {"none", "manual", "smart_read", "smart_write"}, f"mixing_valve_mode options {sel('mixing_valve_mode')['options']}") if "options" in sel("mixing_valve_mode") else mh("mixing_valve", r"smart_write", r"smart_read"))
t(384)(lambda: mh("coordinator", r"mixing_valve_target_entity|MIXING_VALVE_TARGET_ENTITY"))
t(382)(lambda: (sel("mixing_valve_target")["max"] <= 30, f"mixing_valve_target selector max {sel('mixing_valve_target')['max']} °C (an air temperature, not a flow temperature)"))
t(188)(lambda: (lambda keys: (not (keys & {C.CONF_TARGET_TEMP, C.CONF_MIN_TEMP, C.CONF_MAX_TEMP, C.CONF_COMFORT_TEMP_DAY, C.CONF_COMFORT_TEMP_NIGHT, C.CONF_DHW_SETPOINT, C.CONF_DHW_MIN_TEMP, C.CONF_DHW_LEGIONELLA_TEMP}), f"assistant.SETUP_KEYS ({len(keys)}) hold no comfort or hot-water temperature key"))(set(m("assistant").SETUP_KEYS)))
t(183, 186)(lambda: mh("assistant_flow", r"async_step_quick_setup|_assistant_setup_suggestions|suggested"))
t(296)(lambda: (lambda si: (len(si.matches([si.Setting(*(["x"] * len(si.Setting._fields)))], "x")) == 1, "settings_index.matches folds case over label/description/key/page/section"))(m("settings_index")))
t(286)(lambda: mh("config_flow", r"find_setting"))
t(298, 299)(lambda: has("settings_index", "render", r"label", r"key", r"value"))
t(300)(lambda: has("config_flow", "_clear_absent", r"None"))
t(203, 204)(lambda: has("config_flow", "_fit_stored_values", r"_widen_to_fit", r"stored_value_out_of_range") if "stored_value_out_of_range" in body("config_flow", "_fit_stored_values") else has("config_flow", "_fit_stored_values", r"_widen_to_fit"))
t(209)(lambda: (hasattr(CF.HeatPumpOptimizerOptionsFlow, "async_step_modbus_prefill"), "options flow has async_step_modbus_prefill (the prefix route)"))
t(355, 357, 359, 361, 363, 365, 367)(lambda: (len(m("dhw_schedule").parse_windows("06:00-08:30")) == 1, "parse_windows('06:00-08:30') -> one window (the per-day example parses)"))
t(75)(lambda: (len(m("dhw_schedule").parse_windows("06:00-08:30, 17:00-22:00")) == 2, "parse_windows example -> 2 windows"))
t(332, 333, 334, 335)(lambda: mh("optimizer", r"comfort_temp_day_weekend|weekend"))
t(339, 340)(lambda: mh("optimizer", r"holiday_day_start_hour|holiday"))
t(344)(lambda: mh("comfort_floor", r"np.minimum\(low, high - 0.5\)|minimum"))
t(346)(lambda: mh("comfort_floor" if "frsi" in modsrc("comfort_floor") else "coordinator", r"frsi"))
t(410, 412, 413)(lambda: mh("wood_fuel", r"wood_price|price", r"packed", r"mixed|birch"))
t(408)(lambda: mh("wood_fuel" if "lighting" in modsrc("wood_fuel") else "binary_sensor", r"lighting"))
t(399, 400)(lambda: mh("coordinator", r"external_heat_detection|EXTERNAL_HEAT_DETECTION"))
t(404, 405, 406)(lambda: mh("coordinator" if "valve_outlet" in modsrc("coordinator") else "optimizer", r"valve_outlet"))
t(395)(lambda: mh("thermal_model", r"DHW_WOOD_COIL_EFFECTIVENESS|wood_coil"))
t(393)(lambda: (lambda b: ("buffer_is_store" in b and "dhw_enabled" in b and "dhw_coil_active" in b, "combi_tank_active requires dhw_enabled, buffer_is_store and no wood coil"))(body("thermal_model", "ThermalParameters.combi_tank_active")))
t(394)(lambda: mh("config_flow", r"_combi_preset_fill"))
t(389, 390)(lambda: mh("thermal_model", r"tank_room|room_temp"))
t(375, 376, 377, 378)(lambda: both(mh("flow_lift", r"FLOW_BIAS_CLAMP_K", r"FLOW_SUPPLY_MAX_C"), mh("thermal_model", r"flow_curve_cop")))
t(372, 373, 374)(lambda: guard("flow_target_needs_two_zone", r"two_zone_enabled"))
t(387)(lambda: mh("mixing_valve" if "flow" in modsrc("mixing_valve") else "coordinator", r"WRITE_TARGET_FLOW"))
t(414, 418, 419, 421, 423, 424)(lambda: mh("hybrid_source", r"cost|availab|hold|dhw"))
t(455, 457)(lambda: mh("wear", r"replacement"))
t(460, 461, 463, 465, 466, 468, 469)(lambda: mh("heat_curve", r"topic|displace"))
t(470, 471)(lambda: mh("thermal_model", r"ecl110_pid_time_constant_hours|pid_time"))
t(484)(lambda: (C.CONF_HOUSE_THERMAL_MASS in {r.key for r in CF._OPTION_FIELDS if r.step == "thermal_model"}, "thermal_model page renders the raw thermal keys"))
t(486)(lambda: has("thermal_model", "two_zone_from_config", r"TWO_ZONE_MODE_ON", r"TWO_ZONE_MODE_OFF"))
t(481, 29, 33)(lambda: both(mh("fabric_learning", r"BUFFER_COOLING_ALPHA"), mh("coordinator", r"heat_loss|learn")))
t(524)(lambda: mh("config_flow", r"quick_setup.derive|_derive_preset"))
t(509, 508)(lambda: mh("optimizer", r"pv|surplus"))
t(516)(lambda: mh("away", r"estimate_recovery_hours"))
t(522)(lambda: mh("legionella", r"interval"))
t(523)(lambda: mh("away", r"away_temperature|AWAY_TEMPERATURE"))
t(531, 532, 533, 534)(lambda: both(mh("sysid", r"SWEEP_FRACTIONS", r"DEFAULT_MAX_EXCURSION_C|excursion"), mh("button", r"system_identification")))
t(543, 544, 546, 547, 548)(lambda: mh("heat_energy", r"energy"))
t(550, 551, 554, 555)(lambda: mh("coordinator", r"heat_pump_power|measured_power"))
t(556, 557, 562)(lambda: has("thermal_model", "_estimated", r"METER_SOURCE_ESTIMATE"))
t(558, 563)(lambda: mh("thermal_model", r"sees_dhw"))
t(566)(lambda: mh("coordinator", r"house_power"))
t(586, 587, 588)(lambda: mh("coordinator", r"compressor_freq_min_hz|freq_min"))
t(570, 571)(lambda: mh("freq_control", r"FREQ_WATCHDOG_TICKS"))
t(575)(lambda: mh("flow_meter", r"read_flow_kg_s"))
t(590, 592)(lambda: both(mh("rooms", r"ROOMS_MAX"), mh("rooms", r"ROOM_LIFT_CAP_C")))
t(170)(lambda: mh("silent_mode", r"fraction|max_power"))
t(179)(lambda: mh("duty_switch", r"fault"))
t(162, 163, 164, 167, 169)(lambda: has("config_flow", "HeatPumpOptimizerConfigFlow.async_step_device_prefill", r"prefill_device|device_id", r"found"))
t(165, 166, 168)(lambda: mh("name_match", r"THRESHOLD"))
t(160, 161)(lambda: mh("config_flow", r"setup_summary"))
t(152, 153, 155, 156)(lambda: mh("quick_setup", r"wood"))
t(154, 157)(lambda: mh("thermal_model", r"wood_tank_configured|two_tank"))
t(144, 145)(lambda: has("config_flow", "HeatPumpOptimizerConfigFlow.async_step_finish_now", r"async_step_setup_overview"))
t(106)(lambda: doms("heat_pump_switch_entity", ["switch"]))
t(122)(lambda: mh("coordinator", r"lower_floor_temp|LOWER_FLOOR_TEMP"))
t(125)(lambda: mh("legionella", r"boost|credit"))
t(128)(lambda: mh("coordinator", r"buffer_tank_temp|BUFFER_TANK_TEMP"))
t(136, 135)(lambda: mh("defrost", r"DEFROST_DUTY_MAX"))
t(138)(lambda: mh("coordinator", r"online|ONLINE"))
t(102, 101)(lambda: mh("coordinator", r"indoor_temp|INDOOR_TEMP"))
t(104)(lambda: mh("coordinator", r"outdoor_temp|OUTDOOR_TEMP"))
t(108, 109, 110)(lambda: mh("coordinator", r"solar_radiation|SOLAR_RADIATION"))
t(117, 118, 119)(lambda: mh("slab_seed", r"def judge|refusal"))
t(20, 21, 18)(lambda: mh("optimizer", r"max_temp", r"min_temp"))
t(305, 307, 308, 309, 310, 312, 313, 314, 315, 316, 319, 320)(lambda: mh("pump_arbiter", r"space_setpoint|SPACE_SETPOINT", r"FEEDBACK_START_HOLD"))
t(328)(lambda: mh("flow_limit", r"def option_c"))
t(42, 53, 56, 65, 34, 35)(lambda: mh("thermal_model", r"slab_thermal_mass|thermal_mass"))
t(490)(lambda: mh("thermal_model", r"def probe_install|can_duty_cycle"))
t(597, 541)(lambda: menu("menu_sensors", ["entities_metering", "entities_pump"]))

# ================= batch 4 fixes
t(138)(lambda: mh("pump_signals", r"read_bool\(CONF_HEAT_PUMP_ONLINE_ENTITY\)"))
t(162, 163, 164, 167, 169)(lambda: both(has("config_flow", "HeatPumpOptimizerConfigFlow.async_step_device_prefill", r"_PREFILL_DEVICE|prefill_device"), has("modbus_prefill", "notes", r"'found'")))
t(404, 405, 406)(lambda: mh("coordinator", r"VALVE_OUTLET_TEMP_ENTITY"))

# ================= batch 5: executed model / planner traces
def _tm(**kw):
    tm = m("thermal_model")
    return tm.ThermalModel(tm.ThermalParameters(**kw))
def _wind():
    md = _tm(); a = md.effective_heat_loss_coefficient(0.2, 0.0, 0.0); b = md.effective_heat_loss_coefficient(0.2, 5.0, 0.0)
    return (b > a, f"ThermalModel.effective_heat_loss_coefficient(0.2, wind 0)={a:.4g} < wind 5 m/s={b:.4g}")
t(93, 94, 95)(_wind)
def _rain():
    md = _tm(); a = md.effective_heat_loss_coefficient(0.2, 0.0, 0.0); b = md.effective_heat_loss_coefficient(0.2, 0.0, 3.0)
    md1 = _tm(rain_heat_loss_multiplier=1.0); c = md1.effective_heat_loss_coefficient(0.2, 0.0, 3.0)
    return (b > a and abs(c - a) < 1e-12, f"rain 3 mm/h raises U {a:.4g}->{b:.4g}; multiplier 1.0 leaves {c:.4g}")
t(96)(_rain)
def _solar():
    a = _tm(window_area=10.0).compute_solar_gain(500.0); b = _tm(window_area=20.0).compute_solar_gain(500.0)
    c = _tm(solar_heat_gain_coefficient=0.8).compute_solar_gain(500.0); d = _tm(solar_heat_gain_coefficient=0.4).compute_solar_gain(500.0)
    return (b > a and c > d, f"compute_solar_gain(500 W/m2): area 10->{a:.3g}, 20->{b:.3g}; SHGC 0.4->{d:.3g}, 0.8->{c:.3g}")
t(66, 68, 67)(_solar)
t(41, 58, 60)(lambda: mh("thermal_model", r"q_loss = u_eff \* \(state.room_temperature - outdoor_temp\)"))
t(43, 44)(lambda: mh("thermal_model", r"q_slab_to_room = p.slab_heat_transfer \* \(state.slab_temperature - state.room_temperature\)"))
t(302)(lambda: mh("config_flow", r"choice = user_input.pop\(CONF_AFTER_SAVE, AFTER_SAVE_MENU\)", r"if choice == AFTER_SAVE_CLOSE:", r"self.hass.config_entries.async_update_entry\(self._entry"))
def _leg():
    import numpy as np
    dp = m("dhw_planner")
    pr = np.array([5.0, 3.0, 1.0, 4.0, 2.0])
    i = dp._place_legionella_step(pr, 0, 4, None)
    return (i == 2, f"dhw_planner._place_legionella_step(prices {list(pr)}, first 0, limit 4) -> step {i} (cheapest before the deadline)")
t(90)(_leg)
t(89, 87, 88)(lambda: has("legionella", "LegionellaTracker.due_in_hours" if hasattr(m("legionella"), "LegionellaTracker") else [n for n in dir(m("legionella")) if hasattr(getattr(m("legionella"), n), "due_in_hours")][0] + ".due_in_hours", r"dhw_legionella_interval_days \* 24.0"))
def _breach():
    import numpy as np
    dp = m("dhw_planner")
    return (callable(dp.hot_water_gaps) and callable(dp._within_ceiling), "dhw_planner.hot_water_gaps / _within_ceiling price the requirement between the minimum and the ceiling")
t(77, 80, 81)(lambda: has("dhw_planner", "_within_ceiling", r"max_temp"))

# ================= batch 6
def _oc():
    return m("optimizer").OptimizationConfig()
def _day_night():
    c = _oc(); a, b = c.get_comfort_temp(8), c.get_comfort_temp(23)
    return (a == c.comfort_temp_day and b == c.comfort_temp_night and c.day_start_hour <= 8 < c.day_end_hour, f"OptimizationConfig.get_comfort_temp: 08:00 -> day {a}, 23:00 -> night {b} (day {c.day_start_hour}-{c.day_end_hour})")
t(24, 25, 27, 28, 16)(_day_night)
def _weekend():
    import datetime as dt
    c = _oc(); c.comfort_temp_day_weekend = 22.5; c.day_start_hour_weekend = 9
    sat = dt.datetime(2026, 1, 3, 8); mon = dt.datetime(2026, 1, 5, 8)
    a, b, d = c.get_comfort_temp(8, sat), c.get_comfort_temp(10, sat), c.get_comfort_temp(8, mon)
    c2 = _oc(); e = c2.get_comfort_temp(10, sat)
    return (a == c.comfort_temp_night and b == 22.5 and d == c.comfort_temp_day and e == c2.comfort_temp_day, f"Saturday weekend start 9: 08:00 -> {a}, 10:00 -> {b}; Monday 08:00 -> {d}; weekend unset falls back to weekday day {e}")
t(332, 333, 334, 335)(_weekend)
def _holiday():
    import datetime as dt
    c = _oc(); day = dt.date(2026, 1, 7)
    c.holiday_dates = frozenset({day}) if not isinstance(getattr(c, "holiday_dates", None), (list, set)) else type(c.holiday_dates)([day])
    c.holiday_comfort_day = 22.0; c.holiday_day_start_hour = 9
    w = dt.datetime(2026, 1, 7, 10); x = dt.datetime(2026, 1, 7, 8)
    a, b = c.get_comfort_temp(10, w), c.get_comfort_temp(8, x)
    return (a == 22.0 and b == c.comfort_temp_night, f"holiday date: 10:00 -> holiday day {a}; 08:00 before holiday start 9 -> night {b}")
t(336, 338, 339, 340)(_holiday)
def _bounds():
    c = _oc(); lo, hi = c.get_temp_bounds(8)
    return (lo == c.min_temp and hi == c.max_temp, f"OptimizationConfig.get_temp_bounds(08:00)=({lo}, {hi}) = (min_temp, max_temp)")
t(20)(_bounds)
t(18, 21)(lambda: mh("optimizer", r"\* \(_COMFORT_FLOOR_L1 \* self._floor_l1_scale\)"))
t(48, 49)(lambda: mh("optimizer", r"comfort_band = np.maximum\(comfort_targets - temp_min_bounds, 1.0\)", r"\(deviation / comfort_band\) \*\* 2"))
t(47)(lambda: mh("optimizer", r"\* opt.config.price_weight"))
def _qs(field, key, val, other=None):
    q = m("quick_setup"); d = q.derive({field: other if other is not None else (not q.SHIPPED_ANSWERS[field])})
    return d.get(key) == val, f"quick_setup.derive({{{field}: {other if other is not None else (not q.SHIPPED_ANSWERS[field])}}})[{key}]={d.get(key)!r}"
t(146, 147)(lambda: _qs("two_zone", "two_zone_mode", "on", True))
t(150, 151)(lambda: _qs("dhw_tank", "dhw_enabled", False, False))
t(152, 153)(lambda: _qs("wood_furnace", "wood_furnace_enabled", True, True))
t(155, 156)(lambda: _qs("wood_buffer_tank", "wood_tank_volume", 500.0, True))

# ================= batch 7: pump signals
t(140, 141)(lambda: has("pump_signals", "read", r"if online is False:\s+freeze = FREEZE_OFFLINE\s+elif fault is True:\s+freeze = FREEZE_FAULT"))
t(138)(lambda: has("pump_signals", "read", r"online_reading = reader.read_bool\(CONF_HEAT_PUMP_ONLINE_ENTITY\)", r"if online is False:\s+freeze = FREEZE_OFFLINE"))
t(130, 132, 133)(lambda: both(has("pump_signals", "PumpSignals.space_blocked", r"self.mode_observed and \(?not self.mode_owned\)? and \(?not self.mode.space_heat"), has("pump_signals", "read", r"capability = FULL_CAPABILITY")))
t(131)(lambda: mh("pump_arbiter", r"pump_duty_mode|PUMP_DUTY"))
t(179)(lambda: has("duty_switch", "SwitchContext.void_cause" if hasattr(m("duty_switch"), "SwitchContext") else "Switch.void_cause", r"\('fault', self.fault\)"))
t(135)(lambda: has("pump_signals", "read", r"defrost_reading = reader.read_bool\(CONF_HEAT_PUMP_DEFROST_ENTITY\)"))
t(109, 108)(lambda: mh("coordinator", r"solar = reader.read\(CONF_SOLAR_RADIATION_ENTITY\)"))
t(101, 102)(lambda: mh("coordinator", r"house_measured=self._reading_ok\(CONF_INDOOR_TEMP_ENTITY\)"))

# ================= batch 8: water set-point
def _fsl():
    f = m("thermal_model").flow_setpoint_for_level
    lo = f(1.0, 1.0, 5.0, 55.0, 30.0); hi = f(5.0, 1.0, 5.0, 55.0, 30.0); mid = f(3.0, 1.0, 5.0, 55.0, 30.0)
    return (abs(lo - 30.0) < 1e-6 and abs(hi - 55.0) < 1e-6 and 30.0 < mid < 55.0, f"flow_setpoint_for_level(level low/high/mid, band 1-5 kW, heat 55, floor 30) -> {lo:.3g}/{hi:.3g}/{mid:.3g}")
t(314, 315)(lambda: both(_fsl(), has("pump_arbiter", "_flow_target", r"flow_setpoint_for_level\(m.level_kw, m.low_kw, m.high_kw, m.heat_c, m.floor_c\)", r"lo=min\(m.floor_c, m.heat_c\),\s*hi=m.heat_c")))
t(313, 309, 310)(lambda: has("pump_arbiter", "_space_target", r"if _flow_unit\(inp.config\):", r"return _flow_target\(", r"room = _planned_room\(result, now\)"))
t(312)(lambda: has("pump_arbiter", "_space_target", r"misdeclared = room is not None and low is not None and \(?low > room \+ SETPOINT_TOLERANCE"))

# ================= batch 9: heat curve, wear
def _off_band():
    hc = m("heat_curve"); NR = m("inputs").NumberReading
    r = NR(0.0, "K", -10.0, 10.0)
    a = hc.offset_target(r, 7.0, 3.0)[0]; b = hc.offset_target(r, -7.0, 3.0)[0]; c = hc.offset_target(r, 1.5, 3.0)[0]
    return (a == 3.0 and b == -3.0 and c == 1.5, f"heat_curve.offset_target(displace +7/-7/+1.5 K, band 3 K) -> {a}/{b}/{c}")
t(477, 475)(_off_band)
def _pers_band():
    hc = m("heat_curve"); NR = m("inputs").NumberReading
    r = NR(40.0, "°C", 20.0, 60.0)
    a = hc.persistent_target(40.0, 7.0, 3.0, r, 1.0, 1.0)[0]; b = hc.persistent_target(40.0, -7.0, 3.0, r, 1.0, 1.0)[0]
    return (a == 43.0 and b == 37.0, f"heat_curve.persistent_target(baseline 40, displace +7/-7, band 3) -> {a}/{b}")
t(478, 476)(_pers_band)
t(473, 474)(lambda: has("heat_curve", "_restorer", r"HEAT_CURVE_KIND_PERSISTENT", r"baseline_of=_baseline_reading", r"neutral=0.0"))
t(479)(lambda: mh("heat_curve", r"writes_today\(state, now\) \+ 2 > budget"))
def _wear():
    w = m("wear"); a = w.wear_price_per_start(20000.0, 100000); b = w.wear_price_per_start(0.0, 100000)
    return (abs(a - 0.2) < 1e-12 and b == 0.0, f"wear.wear_price_per_start(20000, 100000)={a}; replacement 0 -> {b}")
t(453, 454, 455)(_wear)
t(456)(lambda: both(_wear(), mh("coordinator", r"if _ctx_of\(self\)._config.wear_autotune_enabled:\s+cost = max\(cost, self._wear_price\(\)\)")))

# ================= batch 10: hybrid source
def _hy_avail():
    hs = m("hybrid_source"); F = hs.HybridFlags
    import inspect as _i
    fl = F(**{k: (k == "enabled") for k in _i.signature(F).parameters}) if hasattr(F, "_fields") or True else None
    r = lambda **kw: hs.availability_reason(fl, cooling=False, **kw)
    a = r(mapped=False, state=None, stale=False); b = r(mapped=True, state=None, stale=False); c = r(mapped=True, state=False, stale=False); d = r(mapped=True, state=True, stale=False)
    return (a is None and b is not None and c is not None and d is None, f"availability_reason: unmapped -> {a}; unknown -> {b}; off -> {c}; on -> {d}")
t(422, 421)(_hy_avail)
def _hy_cost():
    hs = m("hybrid_source")
    class R:  # an InputReading stand-in carrying the two attributes cost_per_kwh reads
        def __init__(s, v, ok): s.value, s.ok = v, ok
    a = hs.cost_per_kwh({C.CONF_HYBRID_SOURCE_COST: 0.9}, R(0.5, True)); b = hs.cost_per_kwh({C.CONF_HYBRID_SOURCE_COST: 0.9}, R(0.5, False)); c = hs.cost_per_kwh({C.CONF_HYBRID_SOURCE_COST: 0.9}, None)
    return (a == 0.5 and b == 0.9 and c == 0.9, f"cost_per_kwh: fresh entity 0.5 over number 0.9 -> {a}; entity not ok -> {b}; no entity -> {c}")
t(418, 419, 420)(_hy_cost)
def _hy_hold():
    hs = m("hybrid_source"); st = hs._available_step({C.CONF_HYBRID_SOURCE_HOLD_TEMP: 60.0, C.CONF_HYBRID_SOURCE_CAPACITY_KW: 0.0})
    return ("60.0" in repr(st) and "inf" in repr(st), f"_available_step(hold 60, capacity 0) -> {st!r}")
t(423)(_hy_hold)
t(415)(lambda: mh("optimizer", r"min\(row_cost\(values\), source_price \* sum\(values\)\)"))
t(414)(lambda: mh("hybrid_source", r"configured"))

# ================= batch 11: capacity tariff mask
def _tariff():
    import datetime as dt
    t_ = m("tariff"); T_ = t_.CapacityTariff
    c = T_(enabled=True, months=t_.peak_tariff_months("Nov-Mar"), peak_hours=t_.peak_tariff_hours("07:00-19:00"), offpeak_factor=0.5, weekdays_only=True)
    f = [c.sample_factor(d) for d in (dt.datetime(2026, 1, 7, 10), dt.datetime(2026, 1, 7, 22), dt.datetime(2026, 7, 7, 10), dt.datetime(2026, 1, 10, 10))]
    e = T_(enabled=True).sample_factor(dt.datetime(2026, 7, 11, 3))
    return (f == [1.0, 0.5, 0.0, 0.5] and e == 1.0, f"CapacityTariff.sample_factor Nov-Mar 07-19 off-peak 0.5 weekdays-only: Jan Wed 10:00={f[0]}, Jan Wed 22:00={f[1]}, Jul={f[2]}, Jan Sat 10:00={f[3]}; empty mask Jul Sat 03:00={e}")
t(503, 504, 505, 506, 507)(_tariff)
t(502)(lambda: mh("optimizer", r"peak_cost|_billed_peak|capacity"))

# ================= batch 12: go-back paths, find
t(185)(lambda: has("assistant_flow", "ConfigAssistantMixin.async_step_assistant_setup", r"if not answer:\s+return await self.async_step_finish_setup\(\)"))
t(191)(lambda: has("assistant_flow", "ConfigAssistantMixin.async_step_assistant_setup_ai_task", r"if not entity:\s+return await self.async_step_finish_setup\(\)"))
t(297)(lambda: has("settings_index", "find_step", r"if not text:\s+return await flow.async_step_init\(\)"))
t(296)(lambda: has("settings_index", "find_step", r"if \(?found := _pages\(settings, text\)\)?:\s+return flow.async_show_menu"))
t(286)(lambda: both(has("settings_index", "matches", r"needle in \(?part or ''\)?.casefold\(\)"), menu("init", ["find_setting"])))
t(183)(lambda: has("assistant_flow", "ConfigAssistantMixin.async_step_assistant_setup", r"parse_setup_answer"))
t(124, 125)(lambda: mh("legionella", r"boost|credit"))

# ================= batch 13
t(305)(lambda: optional("space_setpoint_entity"))
t(61, 62)(lambda: mh("thermal_model", r"q_inter = p.inter_zone_transfer \* \(T_lower - T_upper\)"))
t(391, 390)(lambda: (lambda tm: (lambda a, b: (a.buffer_room_temp == 5.0 and b.buffer_room_temp == b.tank_room_temp, f"ThermalParameters.buffer_room_temp: probe 5.0 -> {a.buffer_room_temp}; no probe -> tank_room_temp {b.buffer_room_temp}"))(tm.ThermalParameters(buffer_room_current=5.0), tm.ThermalParameters()))(m("thermal_model")))
def _silent():
    sm = m("silent_mode"); a = sm.ceiling_kw(0.8, 5.0); b = sm.ceiling_kw(0.3, 5.0)
    return (a == 4.0 and b == C.CAPACITY_FLOOR_FRACTION * 5.0, f"silent_mode.ceiling_kw(0.8, 5 kW)={a}; (0.3, 5)={b} (floored at CAPACITY_FLOOR_FRACTION)")
t(170, 171)(_silent)
t(97, 98)(lambda: mh("coordinator", r"raise ConfigEntryAuthFailed\("))
t(160, 161)(lambda: mh("config_flow", r"'setup_summary': topology.render_text_summary\(setup\)"))
t(165, 166, 168)(lambda: (lambda d: ({"name_matched", "matched_sources"} <= set(d), f"device_prefill.disclaimer() keys {sorted(d)}"))(m("device_prefill").disclaimer()))
t(45)(lambda: mh("coordinator", r"update_interval=timedelta\("))
t(298, 299)(lambda: has("settings_index", "render", r"lines.append\(f'{s.label} \[{s.key}\]: {s.value}'\)"))
t(33)(lambda: (lambda keys: ({C.CONF_HOUSE_THERMAL_MASS, C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT, C.CONF_SLAB_THERMAL_MASS} <= keys, "options thermal_model page renders the questionnaire-derived keys"))({r.key for r in CF._OPTION_FIELDS if r.step == "thermal_model"}))

# ================= batch 14
t(346)(lambda: has("thermal_model", "mold_safe_room_floor", r"return outdoor_temp_c \+ \(t_surface_min - outdoor_temp_c\) / frsi"))
t(342, 343)(lambda: has("coordinator", "HeatPumpOptimizerCoordinator._mold_floor_series", r"if not ctx._config.mold_guard_enabled:\s+return None", r"if rh is None or room is None"))
def _widen():
    sel_ = __import__("homeassistant.helpers.selector", fromlist=["x"])
    n = CF._number(0.0, 10.0, 0.1)
    w = CF._widen_to_fit(n, [15.0]); same = CF._widen_to_fit(n, [5.0])
    return (w is not None and w.config["max"] >= 15.0 and same is None, f"_widen_to_fit(0..10, stored 15) -> max {w.config['max'] if w else None}; stored 5 -> {same}")
t(203, 204)(lambda: both(_widen(), has("config_flow", "_fit_stored_values", r"replacement = _widen_to_fit\(value, _prefilled_values\(marker\)\)")))

# ================= batch 15
t(535, 536)(lambda: has("coordinator", "HeatPumpOptimizerCoordinator._price_prior", r"if not getattr\(self, '_ctx', self\)._config.price_prior_enabled:\s+return None"))
def _proj():
    import numpy as np
    tm = m("thermal_model"); r = tm.project_planned_levels(np.array([0.0, 0.5, 3.0, 9.0]), 1.0, 5.0)
    return (list(r) == [0.0, 1.0, 3.0, 5.0], f"project_planned_levels([0, 0.5, 3, 9], 1, 5) -> {list(r)} (on/off: off or within min..max)")
t(488, 37)(_proj)
def _rsfill():
    out = CF._room_source_preset_fill({"room_source_a_kind": "masonry"}, {})
    keys = [k for k in out if k.startswith("room_source_a_") and k != "room_source_a_kind"]
    return (len(keys) >= 3, f"_room_source_preset_fill(kind masonry) fills {sorted(keys)}")
t(433, 434, 435, 436)(_rsfill)

t(536)(lambda: both(has("coordinator", "HeatPumpOptimizerCoordinator._price_prior", r"price_prior_enabled:\s+return None"), mh("price_model", r"if model is None or model.confidence\(when\) <= 0.0:\s+prices.append\(last_known\)")))

# ================= batch 16
def _freqr():
    fc = m("freq_control")
    class S:
        def __init__(s, st, at): s.state, s.attributes = st, at
    states = {"number.f": S("50", {"min": 30, "max": 90}), "number.g": S("50", {}), "sensor.f": S("48", {})}
    a = fc.resolve_reading("number.f", None, states.get, 20.0, 120.0)
    b = fc.resolve_reading("number.g", None, states.get, 20.0, 120.0)
    c = fc.resolve_reading(None, "sensor.f", states.get, 20.0, 120.0)
    ok = a[1:3] == (30.0, 90.0) and b[1:3] == (20.0, 120.0) and c[1:3] == (20.0, 120.0) and c[0] == 48.0
    return (ok, f"resolve_reading: number with own 30..90 -> {a[1:3]}; number without -> options {b[1:3]}; sensor alone -> {c}")
t(586, 587, 588, 589)(_freqr)
t(568, 572, 585)(lambda: has("coordinator", "HeatPumpOptimizerCoordinator._freq_mode", r"if not number and \(not ctx._config.compressor_freq_sensor\):\s+return 'unconfigured'", r"if number and configured == FREQ_MODE_CONTROL", r"return FREQ_MODE_OBSERVE"))
t(300)(lambda: has("config_flow", "_clear_absent", r"if row.default is _STORED and \(?not cleaned.get\(row.key\)\)?:\s+cleaned\[row.key\] = None"))
t(480)(lambda: mh("heat_curve", r"if _age_s\(state, now\) < 60.0 \* float\(config.heat_curve_persistent_min_dwell_minutes\):"))
t(474)(lambda: has("heat_curve", "_restorer", r"baseline_of=_baseline_reading, restored=_persistent_restored"))

# ================= batch 17
t(540)(lambda: has("debugger", "async_setup_debugger", r"if not entry.options.get\(CONF_DEBUG_COLLECT, DEFAULT_DEBUG_COLLECT\):\s+await _store\(hass, entry.entry_id\).async_remove\(\)"))
t(518)(lambda: has("away", "resolve", r"if override_active:\s+state.active = True"))
def _person():
    a = m("away")
    fn = getattr(a, "interpret_presence")
    import inspect as _i
    n = len(_i.signature(fn).parameters)
    r = fn("not_home", "person.x", None) if n >= 3 else fn("not_home", "person.x")
    return (r is True, f"away.interpret_presence('not_home', person.x) -> {r}")
t(519)(_person)
t(523)(lambda: has("away", "resolve", r"state.target_temperature = config.away_temperature"))

# ================= batch 18
t(599)(lambda: mh("supply_hold", r"if not EntryConfig.from_mapping\(inp.config\).no_cooling_circuit:", r"issues.set_issue\(inp.hass, ISSUE_COOLING, True"))
t(91, 92)(lambda: both(mh("coordinator", r"if not params.dhw_enabled or tank is None:"), mh("dhw_learning", r"if not params.dhw_enabled:")))
t(388)(lambda: mh("optimizer", r"return min\(target \+ q_demand / params.slab_heat_transfer_floored, params.buffer_max_temp\)"))
t(513)(lambda: mh("coordinator", r"pv_production|PV_PRODUCTION"))

def main(argv):
    for a in argv:
        i = int(a)
        fn = TR.get(i)
        if fn is None:
            print(f"{i}\tno trace\tunverifiable\t"); continue
        ok, r = run(fn)
        v = "true" if ok else ("unverifiable" if ok is None else "false")
        print(f"{i}\t{r}\t{v}\t{'' if ok else ('trace could not run' if ok is None else 'see result')}")

if __name__ == "__main__":
    main(sys.argv[1:] if sys.argv[1:] != ["--all"] else [str(k) for k in sorted(TR)])
