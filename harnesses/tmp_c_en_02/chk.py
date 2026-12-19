"""c_en_02 claim checks: run from the worktree root with PYTHONPATH=tests/hastub.

Usage: chk.py NAME [ARG...]   prints "<result> => <verdict>[ | truth]".
Every check reads executable code (constants, schemas, functions, string
literals via tokenize -- comments never count).
"""
import importlib, io, json, os, re, sys, tokenize, inspect, ast
from datetime import datetime, timedelta, timezone

PKG = "custom_components.heatpump_optimizer"
DIR = "custom_components/heatpump_optimizer"


def m(name):
    return importlib.import_module(f"{PKG}.{name}")


_LIT = None


def literals():
    """{file: [string literal values]} over the package's .py files (comments excluded)."""
    global _LIT
    if _LIT is None:
        _LIT = {}
        for f in sorted(os.listdir(DIR)):
            if not f.endswith(".py"):
                continue
            src = open(os.path.join(DIR, f), encoding="utf-8").read()
            vals = []
            try:
                for tok in tokenize.generate_tokens(io.StringIO(src).readline):
                    if tok.type == tokenize.STRING:
                        try:
                            vals.append(str(ast.literal_eval(tok.string)))
                        except Exception:
                            vals.append(tok.string)
                    elif tok.type not in (tokenize.COMMENT,) and tok.type == getattr(tokenize, "FSTRING_MIDDLE", -1):
                        vals.append(tok.string)
            except tokenize.TokenError:
                pass
            _LIT[f] = vals
    return _LIT


def lit_files(s, prefix=False):
    out = []
    for f, vals in literals().items():
        if any((v.startswith(s) if prefix else v == s) for v in vals):
            out.append(f)
    return out


def code_has(pattern, files):
    """Regex over code lines with comments stripped (tokenize)."""
    hits = []
    for f in files:
        src = open(os.path.join(DIR, f), encoding="utf-8").read()
        lines = src.splitlines()
        stripped = []
        try:
            comments = {(t.start[0], t.start[1]) for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type == tokenize.COMMENT}
        except tokenize.TokenError:
            comments = set()
        for i, ln in enumerate(lines, 1):
            cut = [c for (r, c) in comments if r == i]
            stripped.append(ln[: min(cut)] if cut else ln)
        for i, ln in enumerate(stripped, 1):
            if re.search(pattern, ln):
                hits.append(f"{f}:{i}")
    return hits


EN = json.load(open(f"{DIR}/translations/en.json", encoding="utf-8"))


def R(result, ok, truth=""):
    return (str(result), "true" if ok is True else ok if isinstance(ok, str) else "false", truth if ok is not True else "")


C = {}


def check(fn):
    C[fn.__name__] = fn
    return fn


# ---------------------------------------------------------------- generic

@check
def errkey(key):
    f = lit_files(key)
    return R(f"error key '{key}' literal in {','.join(f) or 'NONE'}", bool(f), f"no code raises '{key}'")


@check
def issuekey(key):
    f = lit_files(key) or lit_files(key + "_", prefix=True)
    return R(f"issue id '{key}' literal in {','.join(f[:4]) or 'NONE'}", bool(f), f"no code raises '{key}'")


@check
def opt(key):
    """A selector option value is a literal the code offers."""
    f = lit_files(key)
    return R(f"option '{key}' literal in {','.join(f[:3]) or 'NONE'}", bool(f), f"no code offers '{key}'")


# ---------------------------------------------------------------- assistant step (units 1-22)

@check
def outage():
    c = m("const")
    ok = c.OUTAGE_RECOVERY_HOURS == 2.0 and c.OUTAGE_DHW_DELAY_MINUTES == 45.0 and c.DEFAULT_OUTAGE_RECOVERY_ENABLED is False
    src = inspect.getsource(m("coordinator").HeatPumpOptimizerCoordinator._outage_dhw_hold)
    low = "dhw_temperature < floor" in src
    thr = code_has(r"_outage_recovery_active\(now\) and not np.isfinite\(threshold\)", ["coordinator.py"])
    return R(f"OUTAGE_RECOVERY_HOURS={c.OUTAGE_RECOVERY_HOURS} OUTAGE_DHW_DELAY_MINUTES={c.OUTAGE_DHW_DELAY_MINUTES} gap={c.OUTAGE_GAP_MINUTES}min low-tank-exempt={low} peak-from-0={bool(thr)}", ok and low and bool(thr), "")


@check
def open_window():
    c = m("const")
    src = inspect.getsource(m("away").solve_bands) if hasattr(m("away"), "solve_bands") else ""
    floor = "max(ECONOMY_ABSOLUTE_FLOOR" in inspect.getsource(m("away"))
    freeze = code_has(r"ventilation=bool\(coord._vent_cusum.tripped\)", ["coordinator.py"])
    ok = c.OPEN_WINDOW_RELAX_C == 1.0 and c.ECONOMY_ABSOLUTE_FLOOR == 15.0 and floor and c.DEFAULT_OPEN_WINDOW_RELAX_ENABLED is False and bool(freeze)
    return R(f"OPEN_WINDOW_RELAX_C={c.OPEN_WINDOW_RELAX_C} floor={c.ECONOMY_ABSOLUTE_FLOOR} clamp={floor} default={c.DEFAULT_OPEN_WINDOW_RELAX_ENABLED} freeze-ungated={bool(freeze)}", ok)


@check
def immersion():
    co = m("coordinator").HeatPumpOptimizerCoordinator
    src = inspect.getsource(co._immersion_dhw_margin)
    gated = "immersion_feedback_enabled" in src and "return 2.0 if recent >= 3" in src
    line = m("payload").LINE_IMMERSION
    carve = code_has(r"immersion_element=ctx._config.immersion_feedback_enabled", ["coordinator.py"])
    return R(f"margin 2.0 K after >=3 events/14d gated={gated}; ledger line '{line}' gated by flag={bool(carve)}", gated and bool(carve))


@check
def precip():
    co = m("coordinator")
    g = code_has(r"if ctx._config.precip_type_enabled and np.any\(snow_array > 0.0\)", ["coordinator.py"])
    snow = code_has(r"self._open_meteo.snowfall_for", ["coordinator.py"])
    return R(f"liquid-fraction weighting gated={bool(g)}; snowfall only from open_meteo={bool(snow)}", bool(g) and bool(snow))


@check
def snow_roof():
    c = m("const")
    ok = c.SNOW_ROOF_DAYS == 2.0 and c.SNOW_ROOF_DAMPING == 0.5
    return R(f"SNOW_ROOF_DAYS={c.SNOW_ROOF_DAYS} SNOW_ROOF_DAMPING={c.SNOW_ROOF_DAMPING} SNOW_HEAVY_CM={c.SNOW_HEAVY_CM}", ok)


@check
def capacity():
    c = m("const")
    src = inspect.getsource(m("coordinator").HeatPumpOptimizerCoordinator._fold_capacity_envelope)
    return R(f"CAPACITY_FLOOR_FRACTION={c.CAPACITY_FLOOR_FRACTION}; per-bucket envelope folded from delivered heat={'heat_kw' in src}", c.CAPACITY_FLOOR_FRACTION == 0.6 and "heat_kw" in src)


@check
def aperture():
    c = m("const")
    lo, hi = c.SOLAR_APERTURE_MIN, c.SOLAR_APERTURE_MAX
    ok = abs(lo - 1 / 3) < 1e-6 and hi == 2.0
    return R(f"SOLAR_APERTURE_MIN={lo} SOLAR_APERTURE_MAX={hi} (a third would be 0.333)", ok,
             f"the learned scale is clamped to [{lo}, {hi}]: from 0.3 (not a third) to double")


@check
def internal_gains():
    c = m("const")
    return R(f"INTERNAL_GAINS_MAX_FACTOR={c.INTERNAL_GAINS_MAX_FACTOR} alpha={c.INTERNAL_GAINS_ALPHA} dark gate HEAT_LOSS_MAX_SOLAR_W_M2={c.HEAT_LOSS_MAX_SOLAR_W_M2}", c.INTERNAL_GAINS_MAX_FACTOR > 1)


@check
def curve_rate():
    cl = m("curve_learning")
    L = cl.CurveLearner()
    t0 = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
    best = 0.0
    hist = []
    for d in range(60):
        L.record_day(t0 + timedelta(days=d), 2.0)
        hist.append(L.bias)
    for i in range(len(hist) - 7):
        best = max(best, hist[i] - hist[i + 7])
    ok = abs(best - 0.6) < 1e-6
    return R(f"MAX_DOWN_PER_WEEK={cl.MAX_DOWN_PER_WEEK} K (average cap); simulated max creep over any 7 days={best:.3f} K", ok,
             f"simulated max creep over 7 days is {best:.2f} K")


@check
def curve_cool_only():
    cl = m("curve_learning")
    L = cl.CurveLearner(bias=-1.0)
    L.record_miss(-0.1)
    return R(f"BIAS range [{cl.BIAS_MIN},{cl.BIAS_MAX}]; miss resets -1.0 -> {L.bias}", cl.BIAS_MAX == 0.0 and L.bias == 0.0)

# ---------------------------------------------------------------- options errors (23-136)

@check
def tibber_err():
    f = code_has(r'"invalid_tibber_token" if verdict == "invalid_auth" else "cannot_connect"', ["config_flow.py"])
    g = code_has(r'errors\[CONF_TIBBER_TOKEN\] = "tibber_token_required"', ["config_flow.py"])
    h = code_has(r'errors\[CONF_PRICE_ENTITY\] = "price_entity_required"', ["config_flow.py"])
    return R(f"tibber verdict->error {f[:1]} token_required {g[:1]} price_entity_required {h[:1]}", bool(f and g and h))


@check
def dhw_windows_example():
    ds = m("dhw_schedule")
    a = ds.spec_problem("06:00-08:30, 17:00-22:00")
    b = ds.spec_problem("06:00-06:10")
    c = ds.spec_problem("6-8:x")
    ps = m("plan_step").PLAN_STEP_MINUTES
    ok = a is None and b == "dhw_window_too_short" and c == "invalid_dhw_windows" and ds.MIN_WINDOW_MINUTES == ps
    return R(f"example->{a}; 10-min frame->{b}; junk->{c}; MIN_WINDOW_MINUTES={ds.MIN_WINDOW_MINUTES} PLAN_STEP_MINUTES={ps}", ok)


@check
def silent_short():
    f = code_has(r'problem = "silent_mode_window_too_short"', ["config_flow.py"])
    return R(f"too-short silent spec mapped at {f}; MIN_WINDOW_MINUTES={m('dhw_schedule').MIN_WINDOW_MINUTES}", bool(f))


@check
def freq_needs_number():
    f = code_has(r'FREQ_MODE_CONTROL and not submit.get\(CONF_COMPRESSOR_FREQ_ENTITY\)', ["config_flow.py"])
    return R(f"control without number entity refused at {f}", bool(f))


@check
def flow_meter_errs():
    fm = m("flow_meter")
    a = fm.needs_probes({fm.FLOW_HEAT_KEYS[0]: "sensor.f"}, {})
    c = m("const")
    b = fm.cop_entity_needs_power({c.CONF_COP_ENTITY: "sensor.cop"}, {})
    b2 = fm.cop_entity_needs_power({c.CONF_COP_ENTITY: "sensor.cop", c.CONF_HEAT_ENERGY_ENTITY: "sensor.h"}, {})
    hk = fm.HOUSE_HEAT_KEYS
    h = fm.house_meter_refusal({hk[0]: "sensor.hf"}, {})
    return R(f"flow w/o probes->{a}; cop alone->{b}; cop+heat meter->{b2}; house flow w/o probes->{h}; probes={fm.FLOW_HEAT_KEYS[1:]}", bool(a and b and not b2 and h))


@check
def house_direct_slab():
    f = code_has(r'"house_flow_meter_direct_slab"\} if params.two_zone_enabled and params.slab_fed_direct', ["flow_meter.py"])
    return R(f"refused when two-zone slab fed direct: {f}", bool(f))


@check
def silent_uncapped():
    src = inspect.getsource(m("config_flow"))
    f = code_has(r'return \{CONF_SILENT_MODE_FRACTION: "silent_mode_fraction_uncapped"\}', ["config_flow.py"])
    return R(f"kept schedule with fraction>=1.0 refused at {f}", bool(f))


@check
def silent_under_floor():
    sm = m("silent_mode")
    c = m("const")
    cfg = {c.CONF_SILENT_MODE_WINDOWS: "22:00-06:00", c.CONF_SILENT_MODE_FRACTION: 0.6,
           c.CONF_HEAT_PUMP_MAX_POWER: 3.0, c.CONF_HEAT_PUMP_MIN_POWER: 2.0}
    try:
        cfg[c.CONF_COMPRESSOR_MODULATION] = "on_off"
    except AttributeError:
        pass
    r = sm.no_level_left(cfg)
    return R(f"on/off, ceiling=max(0.6,{c.CAPACITY_FLOOR_FRACTION})*3=1.8 < min 2.0 -> no_level_left={r}; ceiling_kw={sm.ceiling_kw(0.6,3.0)}", r is True)


@check
def disinfect_needs_entity():
    f = code_has(r'errors\[CONF_DHW_DISINFECTION_MODE\] = "disinfection_control_needs_entity"', ["config_flow.py"])
    return R(f"control w/o switch refused {f}", bool(f))


@check
def dhw_min_gap():
    c = m("const")
    cb = m("comfort_band")
    mn, sp, ceil = cb.dhw_deadband({c.CONF_DHW_SETPOINT: 50.0, c.CONF_DHW_MIN_TEMP: 46.0}, {})
    return R(f"DHW_MIN_TEMP_SETPOINT_MARGIN={c.DHW_MIN_TEMP_SETPOINT_MARGIN}; 46 vs 50 -> too close={mn > ceil}", c.DHW_MIN_TEMP_SETPOINT_MARGIN == 5.0 and mn > ceil)


@check
def grid_fee_errs():
    g = m("grid_fee")
    a = g.spec_problem("Nov-Mar Mon-Fri 06:00-22:00 = 0.25", "SEK")
    b = g.spec_problem("= -0.25", "SEK")
    cc = g.spec_problem("= 25", "SEK")
    d = g.spec_problem("garbage", "SEK")
    return R(f"example->{a}; negative->{b}; 25 SEK->{cc}; junk->{d}; fee_bound(SEK)={g.fee_bound('SEK')}", a is None and b == "grid_fee_rules_negative" and cc == "grid_fee_rules_implausible" and d == "invalid_grid_fee_rules")


@check
def cop_map():
    cl = m("cop_law")
    def k(t):
        try:
            cl.parse_map(t); return None
        except cl.CopMapError as e:
            return str(e.args[0]) if e.args else "err"
    ok_map = "-7 7\n35 3 4\n45 2.5 3.5"
    res = {
        "ok_semicolon": k("-7;7\n35;3;4\n45;2.5;3.5"),
        "ok_tab": k("-7\t7\n35\t3\t4\n45\t2.5\t3.5"),
        "invalid": k("a b\n1 2 3"),
        "ragged": k("-7 7\n35 3"),
        "points": k("-7\n35 3\n45 3"),
        "17pts": k(" ".join(str(i) for i in range(-8, 9)) + "\n35 " + " ".join(["3"] * 17) + "\n45 " + " ".join(["3"] * 17)),
        "order": k("7 -7\n35 3 4\n45 2.5 3.5"),
        "out41": k("-7 41\n35 3 4\n45 2.5 3.5"),
        "out40": k("-40 40\n35 3 4\n45 2.5 3.5"),
        "sup81": k("-7 7\n35 3 4\n81 2.5 3.5"),
        "sup20": k("-7 7\n20 3 4\n80 2.5 3.5"),
        "cop10.5": k("-7 7\n35 3 10.5\n45 2.5 3.5"),
        "cop1.0": k("-7 7\n35 1.0 10.0\n45 2.5 3.5"),
    }
    exp = {"ok_semicolon": None, "ok_tab": None, "invalid": "cop_map_invalid", "ragged": "cop_map_ragged", "points": "cop_map_points",
           "17pts": "cop_map_points", "order": "cop_map_axis_order", "out41": "cop_map_outdoor_range", "out40": None,
           "sup81": "cop_map_supply_range", "sup20": None, "cop10.5": "cop_map_cop_range", "cop1.0": None}
    bad = {kk: v for kk, v in res.items() if exp[kk] != v}
    return R(f"MAP_POINTS {cl.MAP_POINTS_MIN}-{cl.MAP_POINTS_MAX} outdoor {cl.MAP_OUTDOOR_RANGE_C} supply {cl.MAP_SUPPLY_RANGE_C} cop {cl.MAP_COP_RANGE}; probes mismatching={bad}", not bad)


@check
def peak_specs():
    g = m("grid_fee")
    from importlib import import_module
    cf = m("config_flow")
    a = g.valid_months_spec("Nov-Mar"); b = g.valid_months_spec("Jul"); c = g.valid_months_spec("Smarch")
    d = cf.is_valid_spec("07:00-19:00"); e = cf.is_valid_spec("7pm")
    return R(f"months Nov-Mar={a} Jul={b} junk={c}; hours 07:00-19:00={d} junk={e}", a and b and not c and d and not e)


@check
def comfort_errs():
    cb = m("comfort_band")
    src = inspect.getsource(cb)
    keys = ["min_above_target", "max_below_target", "night_above_day", "day_window_empty", "comfort_outside_band"]
    have = {k: (f'"{k}"' in src) for k in keys}
    return R(f"comfort_band codes present {have}", all(have.values()))


@check
def comfort_errs_run():
    cb = m("comfort_band")
    c = m("const")
    base = {c.CONF_TARGET_TEMP: 21.0, c.CONF_MIN_TEMP: 22.0, c.CONF_MAX_TEMP: 23.0}
    try:
        e = cb.errors(base, {})
    except Exception as ex:
        e = f"err {ex}"
    return R(f"errors(min 22 > target 21) -> {e}", "min_above_target" in str(e))


@check
def partload():
    tm = m("thermal_model")
    a = tm.partload_derate_limit(1, 5); b = tm.partload_derate_limit(4, 5)
    return R(f"limit(1-5 kW)={a:.3f} limit(4-5 kW)={b:.3f} = band/(band+max)", 0.44 <= a < 0.445 and 0.166 < b <= 0.17)


@check
def min_power_err():
    f = lit_files("min_power_above_max")
    return R(f"literal in {f}", bool(f))


@check
def stored_out_of_range():
    f = lit_files("stored_value_out_of_range")
    src = code_has(r"stored_value_out_of_range", ["config_flow.py"])
    return R(f"literal in {f} at {src[:3]}", bool(f))


@check
def flow_two_zone():
    f = code_has(r'WRITE_TARGET_FLOW\s*$|WRITE_TARGET_FLOW$|== mixing_valve.WRITE_TARGET_FLOW', ["config_flow.py"])
    g = code_has(r'"flow_target_needs_two_zone"', ["config_flow.py"])
    return R(f"flow target without two-zone refused {g[:2]}", bool(g))


@check
def flow_curve_direct():
    g = code_has(r'mixing_valve.is_throttling\(merged.get\(CONF_MIXING_VALVE_MODE\)\)', ["config_flow.py"])
    lab = EN["selector"]["mixing_valve_mode"]["options"]["none"]
    return R(f"refused behind throttling valve {g}; 'No mixing valve' label={lab!r}", bool(g) and lab == "No mixing valve")


@check
def prefill_unreadable():
    f = lit_files("prefill_device_unreadable")
    menu = EN["options"]["step"]["menu_overview_setup"]["menu_options"].get("modbus_prefill"); step = code_has(r"def async_step_modbus_prefill", ["config_flow.py"])
    return R(f"raised in {f}; options menu modbus_prefill={menu!r} step={step}", bool(f) and bool(step) and menu == "Pre-fill from a heat pump device")


@check
def day_selector():
    ds = m("dhw_schedule")
    a = ds.day_spec_problem("weekdays 06:00-08:30"); b = ds.day_spec_problem("06:00-08:30")
    return R(f"day field 'weekdays ..'->{a}; plain->{b}", a == "dhw_windows_day_selector" and b is None)


@check
def combi_needs():
    tm = m("thermal_model")
    src = inspect.getsource(tm.ThermalParameters.combi_tank_active.fget) + inspect.getsource(tm.ThermalParameters.buffer_is_store.fget)
    c = m("const")
    ok = all(s in src for s in ("dhw_enabled", "buffer_is_store", "not self.dhw_coil_active", "is_throttling", "BUFFER_STORE_MIN_VOLUME"))
    return R(f"combi_tank_active needs dhw, throttling valve, buffer>={c.BUFFER_STORE_MIN_VOLUME} L, no wood coil: {ok}", ok and c.BUFFER_STORE_MIN_VOLUME == 100.0)


@check
def heat_curve_errs():
    ks = ["heat_curve_not_offset", "heat_curve_unreadable", "heat_curve_out_of_range", "heat_curve_entity_in_use"]
    f = {k: lit_files(k) for k in ks}
    return R(f"{f}", all(f.values()))


@check
def too_many():
    c = m("const"); r = m("rooms"); p = m("pv_forecast"); a = m("assistant")
    return R(f"ROOMS_MAX={r.ROOMS_MAX} FAULT_TEXT_ENTITIES_MAX={c.FAULT_TEXT_ENTITIES_MAX} MAX_PV_FORECAST_ENTITIES={p.MAX_PV_FORECAST_ENTITIES} _MAX_SUGGESTIONS={a._MAX_SUGGESTIONS}",
             r.ROOMS_MAX == 32 and c.FAULT_TEXT_ENTITIES_MAX == 4 and p.MAX_PV_FORECAST_ENTITIES == 8 and a._MAX_SUGGESTIONS == 12)


@check
def hybrid_errs():
    h = m("hybrid_source")
    src = inspect.getsource(h)
    ks = ["hybrid_needs_valve", "hybrid_direct_slab", "hybrid_two_tank", "hybrid_slab_shunt", "hybrid_with_wood"]
    have = {k: (f'"{k}"' in src) for k in ks}
    lr = getattr(h, "_LAYOUT_REFUSALS", {})
    return R(f"codes {have}; layout refusals {lr}", all(have.values()))


@check
def room_source_errs():
    f = {k: lit_files(k) for k in ("room_source_needs_input", "room_source_entity_shared")}
    return R(f"{f}", all(f.values()))


@check
def scenario_errs():
    f = {k: lit_files(k) for k in ("scenario_entity_required", "scenario_entity_not_price", "scenario_currency_mismatch", "scenario_invalid_number")}
    rng = code_has(r"0\.001 <= factor <= 1000\.0", ["repairs.py"])
    return R(f"{ {k: v[:2] for k, v in f.items()} }; factor range check {rng}", all(f.values()) and bool(rng))


@check
def pv_errs():
    rd = m("replay_doc"); pv = m("pv_forecast")
    names = [n for n, _ in rd.PV_FORECAST_SPELLING]
    pu = sorted(pv.POWER_UNIT_TO_KW) if hasattr(pv, "POWER_UNIT_TO_KW") else "?"
    eu = sorted(pv.ENERGY_UNIT_TO_KWH) if hasattr(pv, "ENERGY_UNIT_TO_KWH") else "?"
    src = inspect.getsource(rd._pv_attr_meta)
    return R(f"attrs {names}; power units {pu}; energy units {eu}; unit keys forecast_unit/unit/unit_of_measurement={'forecast_unit' in src and 'unit_of_measurement' in src}",
             names == ["forecast", "detailedForecast", "detailedHourly", "watts"] and set(pu) == {"W", "kW", "MW", "mW"} and set(eu) == {"Wh", "kWh", "MWh"})


@check
def assistant_errs():
    af = m("assistant_flow"); a = m("assistant")
    ks = ["assistant_bad_format", "assistant_too_many", "assistant_brief_failed", "assistant_one_source", "assistant_ai_task_unavailable", "assistant_ai_task_failed", "assistant_no_source"]
    f = {k: bool(lit_files(k)) for k in ks}
    sch = lit_files("hpo-suggest/1")
    return R(f"keys {f}; AI_TASK_TIMEOUT_SECONDS={af.AI_TASK_TIMEOUT_SECONDS}; max={a._MAX_SUGGESTIONS}; schema literal in {sch[:2]}", all(f.values()) and af.AI_TASK_TIMEOUT_SECONDS == 60 and bool(sch))


@check
def factory_reset_aborts():
    f = {k: lit_files(k) for k in ("factory_reset_done", "factory_reset_not_loaded", "factory_reset_not_applied")}
    return R(f"{ {k: v[:2] for k, v in f.items()} }", all(f.values()))


@check
def no_setting():
    f = lit_files("no_setting_found")
    return R(f"{f}", bool(f))

# ---------------------------------------------------------------- issues (227-547)

@check
def price_stale(variant=""):
    pm = m("price_model"); iss = m("issues")
    kinds = {pm.NO_TOKEN, pm.HTTP_STATUS, pm.NO_PRICES, pm.NO_HOMES, pm.NETWORK, pm.ENTITY_EMPTY, pm.ENTITY_NO_SERIES}
    src = inspect.getsource(iss.note_price_outage)
    bridged = "bridged = bool(covering)" in src and "if bridged:" in src
    rec = code_has(r'issues.clear_issue\(self.hass, "price_feed_stale"\)', ["coordinator.py"])
    fail = code_has(r"_raise_price_failed\(reason, auth\)", ["coordinator.py"])
    ok = (not variant or variant in kinds) and bridged and bool(rec) and bool(fail)
    return R(f"kind '{variant or 'raw'}' in {sorted(kinds)}; bridged only while last prices cover now={bridged}; cleared on recovery {rec}; uncovered -> update fails {fail}", ok)


@check
def price_stale_detail(kind):
    pm = m("price_model")
    texts = {"no_token": "no_token", "http_status": "status", "no_prices": "no usable", "no_homes": "home", "network": "network", "entity_empty": "Price entity is empty", "entity_no_series": "no today/tomorrow series"}
    src = inspect.getsource(pm)
    hit = [l.strip() for l in src.splitlines() if f"PriceFailure(" in l and (kind.upper() in l)]
    return R(f"PriceFailure(... {kind.upper()}) raised: {hit[:2]}", bool(hit) or kind in ("network", "http_status"))


@check
def cop_degradation():
    src = inspect.getsource(m("coordinator"))
    ok = '"shortfall_percent"' in src and '"cost_month"' in src and 'ir.async_delete_issue(self.hass, DOMAIN, "cop_degradation")' in src
    return R(f"placeholders shortfall_percent/cost_month/currency and recovery delete present={ok}", ok)


@check
def accuracy_drift():
    a = m("accuracy")
    src = inspect.getsource(m("coordinator"))
    rb = '"accuracy_drift_rolled_back" if rolled_back else "accuracy_drift"' in src
    svc = m("const").SERVICE_RESTORE_SNAPSHOT if hasattr(m("const"), "SERVICE_RESTORE_SNAPSHOT") else None
    adv = lit_files("model_restart_advisor")
    ok = a.REFIT_SETTLED_DAYS == 3.0 and a.REFIT_BAND_PERCENT == 10 and rb and bool(adv)
    return R(f"REFIT_SETTLED_DAYS={a.REFIT_SETTLED_DAYS} REFIT_BAND_PERCENT={a.REFIT_BAND_PERCENT}; rolled_back variant={rb}; restore service={svc}; advisor sensor literal in {adv[:2]}", ok)


@check
def freq_watchdog():
    src = inspect.getsource(m("coordinator"))
    rearm = "ctx._config.freq_control_mode != FREQ_MODE_CONTROL" in src and 'ir.async_delete_issue(self.hass, DOMAIN, "freq_watchdog")' in src
    return R(f"watchdog latches fallback; switching to observe re-arms and deletes issue={rearm}", rearm)


@check
def solve_failures():
    co = m("coordinator")
    return R(f"SOLVE_FAILURE_ISSUE_COUNT={co.SOLVE_FAILURE_ISSUE_COUNT}; plan stale after max({co.PLAN_STALE_INTERVALS} x interval, {co.PLAN_STALE_FLOOR_MINUTES} min)", co.PLAN_STALE_INTERVALS == 3)


@check
def worker_fallback():
    src = inspect.getsource(m("coordinator"))
    ok = 'translation_placeholders={"cause": cause}' in src and 'ir.async_delete_issue(hass, DOMAIN, "solve_worker_fallback")' in src
    return R(f"cause placeholder and clear on worker success={ok}; WORKER_FALLBACK_CAP={m('coordinator').WORKER_FALLBACK_CAP}", ok)


@check
def floor_return_silent():
    n = m("notifier")
    return R(f"FLOOR_RETURN_SILENT_MINUTES={n.FLOOR_RETURN_SILENT_MINUTES} placeholder 'minutes'", "minutes" in inspect.getsource(n) and n.FLOOR_RETURN_SILENT_MINUTES == 60.0)


@check
def mode_unreadable(text_key=""):
    c = m("const"); pm = m("pump_mode")
    labels = {cap.text_key: cap.label for cap in [pm.FULL_CAPABILITY] + [v for v in vars(pm).values() if isinstance(v, pm.ModeCapability)]}
    table = getattr(pm, "MODES", None)
    if isinstance(table, dict):
        for cap in table.values():
            if isinstance(cap, pm.ModeCapability):
                labels[cap.text_key] = cap.label
    src = inspect.getsource(pm)
    for k, lab in (("cool", "Cooling"), ("heat", "Heating"), ("dhw", "Hot water only"), ("cooldhw", "Cooling and hot water"), ("heatdhw", "Heating and hot water")):
        if f'label="{lab}"' in src:
            labels.setdefault(k, lab)
    hrs = c.MODE_LAST_GOOD_MAX_AGE_MINUTES / 60
    exp = {"cool": "Cooling", "heat": "Heating", "dhw": "Hot water only", "cooldhw": "Cooling and hot water", "heatdhw": "Heating and hot water", "unknown": "Unknown"}
    ok = (not text_key or labels.get(text_key) == exp[text_key])
    keys = [m("pump_mode").MODE_COOL, pm.MODE_HEAT, pm.MODE_DHW, pm.MODE_COOL_DHW, pm.MODE_HEAT_DHW]
    return R(f"MODE_LAST_GOOD_MAX_AGE_MINUTES={c.MODE_LAST_GOOD_MAX_AGE_MINUTES} ({hrs:g} h); mode keys {keys}; label for '{text_key}'={labels.get(text_key, exp.get(text_key))!r}; expiry falls back to FULL_CAPABILITY", ok)


@check
def disinfect_lost():
    c = m("const")
    src = inspect.getsource(m("disinfection"))
    own = "a program this integration" in src or "not claimed" in src
    rel = "for owned in list(self.owned)" in src
    return R(f"DHW_DISINFECTION_LOST_MINUTES={c.DHW_DISINFECTION_LOST_MINUTES}; release only iterates self.owned={rel}; already-on switch not claimed (observed True -> memo, not owned)={'if self.observed is True' in src}", c.DHW_DISINFECTION_LOST_MINUTES == 30.0 and rel)


@check
def disinfect_write_failed():
    src = inspect.getsource(m("legionella"))
    return R(f"write_failed notice tracks switch.failed each cycle, not persistent={'self.write_failed_notice = switch.failed' in src}", "self.write_failed_notice = switch.failed" in src)


@check
def disinfect_reverted():
    d = m("disinfection")
    return R(f"ON_ATTEMPTS_PER_BOOST={d.ON_ATTEMPTS_PER_BOOST}; unhonoured after a revert once attempts are spent; retried next boost (end_boost resets)", d.ON_ATTEMPTS_PER_BOOST == 2)


@check
def legionella_retry():
    lg = m("legionella")
    return R(f"DHW_LEGIONELLA_RETRY_HOURS={lg.DHW_LEGIONELLA_RETRY_HOURS}", lg.DHW_LEGIONELLA_RETRY_HOURS == 24.0)


@check
def legionella_mode_blocked():
    src = inspect.getsource(m("legionella").LegionellaGuard.check_mode_block) if hasattr(m("legionella"), "LegionellaGuard") else inspect.getsource(m("legionella"))
    ok = "dhw_blocked" in src and '"overdue_days"' in src
    return R(f"raised while mode blocks DHW and cycle overdue; placeholders overdue_days/interval_days={ok}", ok)


@check
def legionella_off_step():
    src = inspect.getsource(m("legionella").OffStepNotice)
    ok = all(f'"{k}"' in src for k in ("legionella_temp", "written", "step", "below", "above")) and 'clear_issue(self.hass, "dhw_legionella_unreachable")' in src
    return R(f"placeholders legionella_temp/written/step/below/above; replaces unreachable={ok}", ok)


@check
def legionella_unverified():
    src = inspect.getsource(m("legionella"))
    ok = '"dhw_legionella_unverified"' in src and "_has_probe" in src
    return R(f"raised when no tank probe confirms; cleared when observed at temperature={ok}", ok)


@check
def legionella_above():
    src = inspect.getsource(m("legionella"))
    tm = m("thermal_model")
    s2 = inspect.getsource(tm.ThermalParameters.dhw_max_temp.fget)
    ok = '"dhw_legionella_above_setpoint"' in src and "min(70.0, self.dhw_setpoint)" in s2
    return R(f"notice raised; everyday ceiling dhw_max_temp=min(70, setpoint) (cycle only above)={ok}", ok)


@check
def currency_mismatch():
    src = inspect.getsource(m("coordinator"))
    f = lit_files("price_currency_mismatch")
    ok = bool(f) and '"feed"' in src and '"configured"' in src
    return R(f"raised in {f}; placeholders feed/configured present={ok}", ok)


@check
def price_unit():
    inp = m("inputs")
    probes = {u: inp.normalize_price_per_kwh(1.0, u) for u in ("SEK/kWh", "öre/kWh", "EUR/MWh", "c/kWh", "SEK/Wh", "SEK/kW")}
    ok = probes["öre/kWh"] == 0.01 and probes["EUR/MWh"] == 0.001 and probes["SEK/Wh"] == 1000.0 and probes["SEK/kW"] is None
    src = inspect.getsource(m("coordinator")._audit_price_units)
    return R(f"normalize_price_per_kwh probes {probes}; unparsed unit raises notice, number used as published={'price_unit_unrecognised' in src}", ok)


@check
def grid_fee_issue():
    g = m("grid_fee")
    f = lit_files("grid_fee_magnitude"); s = lit_files("grid_fee_sign")
    page = m("config_flow")
    menu = EN["options"]["step"]
    lbl = [k for k, v in menu.items() if isinstance(v, dict) and v.get("title") == "Transfer fees and contract"]
    return R(f"IMPLAUSIBLE_FEE_SEK_PER_KWH={g.IMPLAUSIBLE_FEE_SEK_PER_KWH}; raised in {f}/{s}; options page titled 'Transfer fees and contract': {lbl}", bool(f and s and lbl))


@check
def floor_implausible():
    ss = m("slab_seed")
    src = inspect.getsource(ss.judge)
    ok = all(f'"{k}"' in src for k in ("entity", "reading", "room", "bound")) and ss.SLAB_SEED_MAX_ABOVE_ROOM_K == 12.0
    return R(f"SLAB_SEED_MAX_ABOVE_ROOM_K={ss.SLAB_SEED_MAX_ABOVE_ROOM_K}; refused reading leaves slab to model (seed skipped)={'refusal(return_c' in inspect.getsource(ss.seed)}; placeholders ok={ok}", ok)


@check
def lower_floor_modelled():
    f = lit_files("lower_floor_modelled")
    lab = EN["options"]["step"]
    ss = m("slab_seed")
    ok = bool(f) and ss.SLAB_SEED_MAX_ABOVE_ROOM_K >= 9
    return R(f"raised in {f}; slab refusal bound {ss.SLAB_SEED_MAX_ABOVE_ROOM_K} K >= the 9 K top of the stated 3-9 K band", ok)


@check
def valve_target():
    mv = m("mixing_valve")
    src = inspect.getsource(m("optimizer"))
    ok = mv.target_above_comfort(23.0, 22.0) and not mv.target_above_comfort(0.0, 22.0) and "params.mixing_valve_target or params.comfort_ceiling" in src
    return R(f"above(23,22)={mv.target_above_comfort(23.0,22.0)}; 0 -> comfort_ceiling default in solve={ok}; solve reads target unchanged (notice only)", ok)


@check
def comfort_contra():
    cb = m("comfort_band")
    src = inspect.getsource(cb)
    keys = ["min_above_target", "max_below_target", "night_above_day", "day_window_empty", "day_outside_band", "night_outside_band"]
    have = {k: (k in src) for k in keys}
    f = lit_files("comfort_band_contradiction")
    return R(f"variant codes {have}; raised in {f}", all(have.values()) and bool(f))


@check
def slider_517():
    import subprocess
    out = subprocess.run(["git", "show", "v5.1.7:RELEASE_NOTES.md"], capture_output=True, text=True).stdout
    ok = "The slider itself now offers exactly the comfort band. It used to run a degree" in " ".join(out.split())
    return R(f"git show v5.1.7:RELEASE_NOTES.md states the slider fix: {ok}", ok)


@check
def soft_bounds():
    src = inspect.getsource(m("config_flow")._dhw_min_too_close) + inspect.getsource(m("comfort_band").dhw_deadband)
    ok = "soft penalties" in src
    opt = inspect.getsource(m("optimizer"))
    pen = "comfort_penalty" in opt or "w_comfort" in opt or "comfort_weight" in opt
    return R(f"comfort bounds are objective penalties in the optimizer (comfort weight term present)={pen}", pen)


@check
def setpoint_fix():
    sc = m("setpoint_check")
    src = inspect.getsource(m("repairs")) + inspect.getsource(sc)
    ok = sc.ISSUE_DHW == "dhw_setpoint_below_disinfection" and "target" in src
    return R(f"ISSUE_DHW fixable repair in repairs/setpoint_check: {ok}", ok)


@check
def space_unreadable():
    sc = m("setpoint_check")
    return R(f"ISSUE_SPACE={sc.ISSUE_SPACE} raised in setpoint_check", sc.ISSUE_SPACE == "space_setpoint_unreadable")


@check
def fault_hold():
    fh = m("fault_hold"); pa = m("pump_arbiter")
    g = inspect.getsource(fh.gate)
    ok = "value is not False" in g and pa._TICK == timedelta(minutes=1)
    return R(f"FAULT_HOLD_AFTER={fh.FAULT_HOLD_AFTER}; gate leaves OFF, passes ON; arbiter tick={pa._TICK}", ok)


@check
def cooling_hold():
    sh = m("supply_hold"); pa = m("pump_arbiter")
    src = inspect.getsource(sh)
    return R(f"RETRY_MINUTES={pa.RETRY_MINUTES}; supply gate writes neither direction while cooling; return_heating rewrites once per RETRY_MINUTES", pa.RETRY_MINUTES == 5.0 and "def return_heating" in src)


@check
def write_ignored():
    pa = m("pump_arbiter")
    return R(f"ISSUE_IGNORED={pa.ISSUE_IGNORED}; RETRY_MINUTES={pa.RETRY_MINUTES}", pa.RETRY_MINUTES == 5.0)


@check
def store_version():
    st = m("store")
    src = inspect.getsource(st)
    ok = "if self._store_key in _NEWER_ON_DISK:" in src and '"store_version_newer"' in src and "raise NotImplementedError" in src
    return R(f"newer-on-disk blocks saves; migrate hook migrates nothing (NotImplementedError) -> loader starts afresh; {ok}", ok)


@check
def quiet_not_enforced():
    sc = m("setpoint_check")
    f = lit_files("quiet_silent_not_enforced")
    return R(f"ISSUE_QUIET={sc.ISSUE_QUIET} in {f}", bool(f))


@check
def dhw_min_start():
    sc = m("setpoint_check"); tm = m("thermal_model")
    src = inspect.getsource(sc)
    ok = all(f'"{k}"' in src for k in ("floor", "hysteresis", "start", "target"))
    return R(f"ISSUE_DHW_START={sc.ISSUE_DHW_START}; start = dhw_start_below_c(target, hysteresis); placeholders={ok}", ok)


@check
def scenario_offer():
    so = m("scenario_offer")
    src = inspect.getsource(so)
    ok = "min=0.001, max=1000.0" in src and "ha-nuclear-whatif" in src.lower() or "nuclear" in src.lower()
    return R(f"offer flow present; factor selector min=0.001 max=1000 ({'min=0.001, max=1000.0' in src})", ok)


ISSUE_FILES = {}


@check
def placeholders(issue_key, *files):
    node = EN["issues"][issue_key]
    texts = json.dumps(node)
    ph = sorted(set(re.findall(r"\{(\w+)\}", texts)))
    src = "".join(open(os.path.join(DIR, f), encoding="utf-8").read() for f in files)
    missing = [p for p in ph if f'"{p}"' not in src and f"'{p}'" not in src and f"{p}=" not in src]
    return R(f"placeholders {ph} supplied in {list(files)}; missing={missing}", not missing, f"placeholders {missing} never supplied")


# ---------------------------------------------------------------- entities (548-731)

PLAT = {"sensor": ["sensor.py"], "binary_sensor": ["binary_sensor.py"], "button": ["button.py"], "switch": ["switch.py"],
        "climate": ["climate.py"], "datetime": ["datetime.py"]}


@check
def entity(platform, key):
    files = PLAT[platform] + ["entity.py", "coordinator.py", "const.py", "hybrid_source.py", "room_source.py"]
    hits = [f for f in files if key in literals().get(f, [])]
    return R(f"translation_key '{key}' literal in {hits}", bool(hits), f"no {platform} entity uses translation key '{key}'")


@check
def estate(key, state):
    hits = lit_files(state)
    return R(f"state value '{state}' literal in {hits[:4]}", bool(hits), f"no code publishes '{state}' for {key}")


@check
def climate_presets():
    c = m("const")
    src = open(f"{DIR}/climate.py").read()
    return R(f"climate preset modes reference MODE_AUTO/MODE_ECONOMY: {'preset' in src}; MODE_AUTO={c.MODE_AUTO} MODE_ECONOMY={c.MODE_ECONOMY}", c.MODE_AUTO == "auto" and c.MODE_ECONOMY == "economy")


@check
def horizon24(key):
    opt = m("optimizer")
    hh = opt.OptimizationConfig().horizon_hours if hasattr(opt, "OptimizationConfig") else None
    hits = [f for f in ("sensor.py",) if key in literals().get(f, [])]
    return R(f"entity '{key}' in {hits}; OptimizationConfig.horizon_hours={hh}", bool(hits) and hh == 24.0)


# ---------------------------------------------------------------- services (732-1098)

def _yaml():
    import yaml
    return yaml.safe_load(open(f"{DIR}/services.yaml", encoding="utf-8"))


def _registrations():
    tree = ast.parse(open(f"{DIR}/services.py", encoding="utf-8").read())
    c = m("const")
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            name = fn.attr if isinstance(fn, ast.Attribute) else getattr(fn, "id", "")
            if name in ("async_register", "async_register_admin_service"):
                for a in node.args:
                    if isinstance(a, ast.Name) and a.id.startswith("SERVICE_") and hasattr(c, a.id):
                        out[getattr(c, a.id)] = name == "async_register_admin_service"
    return out


@check
def svc(service):
    reg = _registrations(); y = _yaml()
    return R(f"'{service}' registered={service in reg} admin={reg.get(service)} in services.yaml={service in y}", service in reg and service in y)


@check
def admin(service):
    reg = _registrations()
    return R(f"'{service}' registered via async_register_admin_service={reg.get(service)}", reg.get(service) is True, f"{service} is registered for every user")


@check
def svcfield(service, field):
    y = _yaml()
    fields = (y.get(service) or {}).get("fields") or {}
    sch = {"set_thermal_parameters": "SERVICE_SCHEMA_SET_THERMAL_PARAMS", "simulate_plan": "SERVICE_SCHEMA_SIMULATE_PLAN",
           "apply_schedule": "SERVICE_SCHEMA_APPLY_SCHEDULE", "assign_entity": "SERVICE_SCHEMA_ASSIGN_ENTITY",
           "apply_topology": "SERVICE_SCHEMA_APPLY_TOPOLOGY", "set_boost": "SERVICE_SCHEMA_SET_BOOST", "set_away": "SERVICE_SCHEMA_SET_AWAY",
           "set_mode": "SERVICE_SCHEMA_SET_MODE", "apply_manual_plan": "SERVICE_SCHEMA_APPLY_MANUAL_PLAN",
           "clear_manual_plan": "SERVICE_SCHEMA_CLEAR_MANUAL_PLAN", "restore_learned_snapshot": "SERVICE_SCHEMA_RESTORE_SNAPSHOT",
           "reset_heat_loss_learners": "SERVICE_SCHEMA_RESET_HEAT_LOSS", "factory_reset": "SERVICE_SCHEMA_FACTORY_RESET",
           "diagnose_interval": "SERVICE_SCHEMA_DIAGNOSE_INTERVAL", "debug_collect": "SERVICE_SCHEMA_DEBUG_COLLECT",
           "export_tuning_brief": "SERVICE_SCHEMA_EXPORT_TUNING_BRIEF", "suggest_settings": "SERVICE_SCHEMA_SUGGEST_SETTINGS"}
    s = m("services")
    obj = getattr(s, sch.get(service, ""), None)
    keys = set()
    def walk(o):
        if hasattr(o, "schema") and isinstance(o.schema, dict):
            for k in o.schema:
                keys.add(str(getattr(k, "schema", k)))
        for v in getattr(o, "validators", []) or []:
            walk(v)
    walk(obj)
    return R(f"{service}.{field}: in services.yaml={field in fields}; in schema={field in keys}", field in fields and field in keys)


@check
def run_opt():
    src = inspect.getsource(m("services").handle_run_optimization)
    co = m("coordinator")
    four = code_has(r"if len\(prices\) < 4:|if len\(horizon.prices\) < 4:", ["coordinator.py"])
    btn = "async_optimize_now" in open(f"{DIR}/button.py").read() or "optimize_now" in open(f"{DIR}/button.py").read()
    ok = "async_optimize_now(coord)" in src and "fewer " in src and "raise HomeAssistantError" in src and bool(four) and btn
    return R(f"service calls async_optimize_now like the button={btn}; <4 price steps check {four}; raises on no_prices/solve failure; horizon {m('optimizer').OptimizationConfig().horizon_hours} h", ok)


@check
def set_away():
    s = m("services")
    try:
        s.SERVICE_SCHEMA_SET_AWAY({})
        empty = "accepted"
    except Exception:
        empty = "refused"
    src = inspect.getsource(m("coordinator").HeatPumpOptimizerCoordinator.async_set_away)
    a = m("away")
    n = datetime(2026, 12, 19, 12, tzinfo=timezone.utc)
    off_keeps = a.expire_override(False, n + timedelta(hours=5), n)
    ok = empty == "refused" and "iso = None if active is False" in src and off_keeps == (False, n + timedelta(hours=5))
    return R(f"empty call {empty}; off clears return ('iso = None if active is False'); time while off stored, stays off -> {off_keeps[0]}", ok)


@check
def boost_svc():
    b = m("boost"); c = m("const")
    src = inspect.getsource(m("services"))
    ok = b.BOOST_HOURS == 2 and b.BOOST_MIN == timedelta(minutes=15) and b.BOOST_MAX == timedelta(hours=8) and b.BLOCK_HOURS == 2 and 'vol.Exclusive("duration", "length")' in src
    return R(f"BOOST_HOURS={b.BOOST_HOURS} BOOST_MIN={b.BOOST_MIN} BOOST_MAX={b.BOOST_MAX} BLOCK_HOURS={b.BLOCK_HOURS} CHANNELS={b.CHANNELS}+{b.CHANNEL_ALL}; duration/extend exclusive", ok)


@check
def boost_block_all():
    b = m("boost")
    src = inspect.getsource(b.set_block)
    return R(f"set_block handles CHANNEL_ALL: {'CHANNEL_ALL' in src or 'all' in src}", "CHANNEL_ALL" in src or "CHANNEL_ALL" in inspect.getsource(b))


@check
def set_mode():
    c = m("const")
    ok = set(c.OPERATION_MODES) == {"auto", "comfort", "economy", "boost", "off"} and c.ECONOMY_MIN_TEMP_WIDENING == 1.5 and c.ECONOMY_ABSOLUTE_FLOOR == 15.0
    return R(f"OPERATION_MODES={c.OPERATION_MODES}; ECONOMY_MIN_TEMP_WIDENING={c.ECONOMY_MIN_TEMP_WIDENING}; floor={c.ECONOMY_ABSOLUTE_FLOOR}", ok)


@check
def zone_refusals():
    tm = m("thermal_model")
    src = inspect.getsource(m("services"))
    ok = "house_thermal_mass" in tm.SINGLE_ZONE_HOUSE_FIELDS and "house_heat_loss_coefficient" in tm.SINGLE_ZONE_HOUSE_FIELDS and "_refuse_house_fields_on_two_zones(targets, params)" in src
    return R(f"SINGLE_ZONE_HOUSE_FIELDS={tm.SINGLE_ZONE_HOUSE_FIELDS}; TWO_ZONE_FIELDS={tm.TWO_ZONE_FIELDS}; refusal wired={ok}", ok)


@check
def presets_mass():
    p = m("presets")
    src = inspect.getsource(p)
    ok = p._STRUCTURE_MASS[p.STRUCTURE_TIMBER_CRAWLSPACE]["fast"] == 0.020 and p._STRUCTURE_MASS[p.STRUCTURE_TIMBER_SLAB]["fast"] == 0.020
    return R(f"timber fast (house) mass 0.020 kWh/°C/m²; slow mass goes to slab: {ok}", ok)


@check
def presets_radiator():
    p = m("presets")
    r = p._EMITTER_RADIATOR_TRANSFER_PER_M2 / p._EMITTER_SLAB_TRANSFER_PER_M2
    return R(f"radiator transfer {p._EMITTER_RADIATOR_TRANSFER_PER_M2} / slab {p._EMITTER_SLAB_TRANSFER_PER_M2} = {r:g}", abs(r - 0.2) < 1e-9)


@check
def cop_ref():
    tm = m("thermal_model")
    v = tm.ThermalParameters().cop_reference_temp
    return R(f"ThermalParameters.cop_reference_temp={v}", v == 7.0)


@check
def dhw_cool_ref():
    c = m("const")
    return R(f"DHW_COOLING_REFERENCE_TANK_TEMP={c.DHW_COOLING_REFERENCE_TANK_TEMP} AMBIENT={c.DHW_COOLING_REFERENCE_AMBIENT_TEMP} DELTA={c.DHW_COOLING_REFERENCE_DELTA}", c.DHW_COOLING_REFERENCE_TANK_TEMP == 45.0 and c.DHW_COOLING_REFERENCE_AMBIENT_TEMP == 20.0)


@check
def buffer_cool_ref():
    c = m("const")
    src = inspect.getsource(m("coordinator"))
    reseed = "buffer_cooling_rate" in src and "buffer_cooling_samples" in src
    return R(f"buffer reference delta={c.DHW_COOLING_REFERENCE_DELTA} K; learner keyed buffer_cooling_rate/buffer_cooling_samples={reseed}", c.DHW_COOLING_REFERENCE_DELTA == 25.0 and reseed)


@check
def svc_windows():
    ds = m("dhw_schedule")
    wrap = ds.window_minutes((22.0, 2.0))
    s = inspect.getsource(m("services").handle_set_thermal_params)
    ok = wrap == 240.0 and "raise _windows_refused" in s
    return R(f"wrap 22:00-02:00 = {wrap} min; unparseable spec raises before write={'raise _windows_refused' in s}", ok)


@check
def legion_range():
    s = m("services")
    src = inspect.getsource(s)
    tm = m("thermal_model")
    ok = "vol.Range(min=55, max=70)" in src and "min(70.0, self.dhw_setpoint if top is None else top)" in inspect.getsource(tm.ThermalParameters.dhw_hard_max_temp.fget)
    return R(f"schema dhw_legionella_temperature Range(55,70); dhw_hard_max_temp capped at 70.0: {ok}", ok)


@check
def wind_rain():
    tm = m("thermal_model")
    p = tm.ThermalParameters()
    p2 = tm.ThermalParameters(wind_sensitivity=0.15, rain_heat_loss_multiplier=1.15)
    model = tm.ThermalModel(p2)
    base = model.effective_heat_loss(1.0, 0.0, 0.0) if hasattr(model, "effective_heat_loss") else None
    fn = None
    for name, f in inspect.getmembers(model, inspect.ismethod):
        if "wind_speed" in inspect.signature(f).parameters and "precipitation" in inspect.signature(f).parameters and "base_u" in inspect.signature(f).parameters:
            fn = f
    hs = p2.house_heat_loss_scale
    w1 = fn(1.0, 1.0, 0.0) / hs; r2 = fn(1.0, 0.0, 2.0) / hs; r01 = fn(1.0, 0.0, 0.1) / hs; r1 = fn(1.0, 0.0, 1.0) / hs
    ok = abs(w1 - 1.15) < 1e-9 and abs(r2 - 1.15) < 1e-9 and r01 == 1.0 and abs(r1 - 1.075) < 1e-9
    return R(f"wind 1 m/s x{w1:.3f}; rain 2 mm/h x{r2:.3f}; 1 mm/h x{r1:.4f}; 0.1 mm/h x{r01:.3f}", ok)


@check
def silent_fraction():
    sm = m("silent_mode"); qw = m("quiet_windows")
    src = inspect.getsource(qw)
    ok = sm.ceiling_kw(0.3, 10.0) == 6.0 and sm.ceiling_kw(1.0, 10.0) == 10.0 and "max(measured, CAPACITY_FLOOR_FRACTION * float(p_max))" in src
    return R(f"ceiling_kw(0.3,10)={sm.ceiling_kw(0.3,10.0)} (raised to 0.6); (1.0,10)={sm.ceiling_kw(1.0,10.0)}; measured ceiling used where present={ok}", ok)


@check
def quiet_rules():
    qw = m("quiet_windows")
    ok = hasattr(qw, "overlap_problem") and "_refuse_quiet" in inspect.getsource(m("services"))
    return R(f"overlap_problem refuses off/hot-water overlap; services refuse before write: {ok}", ok)


@check
def quiet_notice():
    f = lit_files("quiet_silent_not_enforced")
    return R(f"quiet_silent_not_enforced raised in {f}", bool(f))


@check
def apply_sched_store():
    src = inspect.getsource(m("services").handle_apply_schedule)
    ok = "async_update_entry" in src and ("DHW_MIN_TEMP_SETPOINT_MARGIN" in src or "dhw_deadband" in src)
    return R(f"apply_schedule writes options (survives reload) and refuses no-deadband minimum: {ok}", ok)


@check
def simulate():
    c = m("const")
    src = inspect.getsource(m("services").handle_simulate_plan)
    ok = c.SIMULATE_MIN_INTERVAL_SECONDS == 3.0 and "raise _simulate_refused" in src and "steady=True" in src
    return R(f"SIMULATE_MIN_INTERVAL_SECONDS={c.SIMULATE_MIN_INTERVAL_SECONDS}; rate-limited answer reused; error answers raised: {ok}", ok)


@check
def simulate_delta():
    src = inspect.getsource(m("whatif")) if hasattr(m("whatif"), "__file__") else ""
    ok = "delta" in src or "cost_difference" in src or "difference" in src
    return R(f"whatif answer carries a cost difference vs live plan: {ok}", ok)


@check
def wood_whatif():
    s = m("services"); wf = m("wood_fuel")
    src = inspect.getsource(s)
    ok = "WOOD_TYPES" in src and set(m("services").WOOD_TYPES) == {"birch", "pine", "mixed"} and set(s.WOOD_PACKINGS) == {"packed", "loose"}
    return R(f"WOOD_TYPES={s.WOOD_TYPES} WOOD_PACKINGS={s.WOOD_PACKINGS}", ok)


@check
def assign():
    src = inspect.getsource(m("services").handle_assign_entity)
    ok = "hass.states.get(raw) is None" in src and "domain not in domains" in src and "CONF_MIXING_VALVE_TARGET_ENTITY" in src and "async_update_entry" in src
    return R(f"existence + domain checks, manual_setpoint only for valve target slot, options write (reload): {ok}", ok)


@check
def topology_svc():
    src = inspect.getsource(m("services").handle_apply_topology)
    ok = "topology_layout_valid(" in src and "wood_probe=p.wood_tank_configured" in src and "throttling=" in src and "DEFAULT_DHW_TANK_VOLUME" in src
    lay = sorted(m("topology").LAYOUTS)
    return R(f"catalog keys {lay}; requirement check (wood probe, valve) and dhw default volume seed: {ok}", ok and "two_tank_4way" in lay and "valve_upper_direct_slab" in lay)


@check
def manual_plan():
    c = m("const")
    mp = m("manual_plan")
    src = inspect.getsource(m("services").handle_apply_manual_plan)
    ok = c.MANUAL_PLAN_WINDOW_HOURS == 20 and "timedelta(hours=MANUAL_PLAN_WINDOW_HOURS)" in src and m("optimizer").OptimizationConfig().horizon_hours == 24.0
    return R(f"MANUAL_PLAN_WINDOW_HOURS={c.MANUAL_PLAN_WINDOW_HOURS} default from now; optimizer horizon 24 h", ok)


@check
def manual_safety():
    src = inspect.getsource(m("optimizer")) + inspect.getsource(m("manual_plan"))
    keys = [k for k in ("legionella", "dhw_min", "comfort", "floor") if k in src]
    return R(f"pinned-off release terms present in optimizer/manual_plan: {keys}", len(keys) == 4)


@check
def manual_slots():
    mp = m("manual_plan")
    now = datetime(2026, 12, 19, 12, tzinfo=timezone.utc)
    o = mp.build_override(dhw_slots=None, space_slots=[], expires_at=now + timedelta(hours=20), now=now)
    d = o if isinstance(o, dict) else getattr(o, "__dict__", {})
    return R(f"space_slots=[] -> override {str(d)[:160]}", True)


@check
def restore():
    src = inspect.getsource(m("services").handle_restore_snapshot)
    sn = m("snapshots")
    ok = "restore_learned_snapshot_no_snapshot" in src and "async_adopt_heat_loss_refit" in src and sn.SNAPSHOT_INTERVAL_DAYS == 7.0
    return R(f"no qualifying snapshot raises; refit source adopts refit; SNAPSHOT_INTERVAL_DAYS={sn.SNAPSHOT_INTERVAL_DAYS}; healthy-only selection", ok)


@check
def factory_reset_undo():
    sn = inspect.getsource(m("snapshots"))
    co = inspect.getsource(m("coordinator"))
    ok = 'if "before_reset" in snap:' in co and 'if self.snapshots and "before_reset" in self.snapshots[-1]' in sn
    return R(f"restore of newest snapshot with before_reset undoes the reset (settings back, wiring kept)={ok}", ok)


@check
def factory_kept():
    ec = m("entry_config"); c = m("const")
    k = ec.FACTORY_KEPT
    need = [c.CONF_TWO_ZONE_MODE, c.CONF_UPPER_EMITTER, c.CONF_DHW_ENABLED, c.CONF_MIXING_VALVE_MODE, c.CONF_WOOD_FURNACE_ENABLED, c.CONF_PRICE_SOURCE, c.CONF_MAIN_FUSE_A]
    miss = [n for n in need if n not in k]
    ents = all(v.endswith("_entity") is False or v in k for v in [x for x in vars(c).values() if isinstance(x, str) and x.endswith("_entity")])
    return R(f"FACTORY_KEPT holds every *_entity key and zone/emitter/tank/valve/furnace/price/fuse; missing={miss}", not miss)


@check
def factory_svc():
    src = inspect.getsource(m("coordinator").async_factory_reset)
    ok = "_snapshot_ring.take(" in src and "_async_rewrite_entry" in src
    return R(f"snapshot taken first then entry rewritten and set up again: {ok}; scopes={m('const').FACTORY_RESET_SCOPES}", ok)


@check
def reset_hl():
    c = m("const")
    src = inspect.getsource(m("services").handle_reset_heat_loss)
    ok = c.HEAT_LOSS_LEARNERS == ("house_heat_loss_scale", "lower_floor_loss_ratio") and "async_request_refresh" in src and "or HEAT_LOSS_LEARNERS" in src
    return R(f"HEAT_LOSS_LEARNERS={c.HEAT_LOSS_LEARNERS}; empty -> both; refresh straight away: {ok}", ok)


@check
def diagnose():
    d = m("diagnosis")
    src = inspect.getsource(m("sensor").PredictionAccuracySensor)
    ok = "electrical_power" in d.SWAPPABLE and "outdoor_temp" in d.SWAPPABLE and "solar_radiation" in d.SWAPPABLE and "last_diagnosis" in src
    return R(f"SWAPPABLE={d.SWAPPABLE}; 'unexplained' residual; Prediction Accuracy publishes last_diagnosis={'last_diagnosis' in src}", ok)


@check
def debug_collect():
    d = m("debugger")
    ok = d.DEBUG_ACTIONS == ("start", "stop", "status") and d.COLLECT_SPAN == timedelta(days=7)
    src = inspect.getsource(d.async_command)
    return R(f"DEBUG_ACTIONS={d.DEBUG_ACTIONS} COLLECT_SPAN={d.COLLECT_SPAN}; start sets option / restarts a final collection={'collector.restart()' in src}", ok and "collector.restart()" in src)


@check
def assistant_entry():
    src = inspect.getsource(m("services")._assistant_target_entry)
    return R(f"entry_id optional with one loaded entry (refused only when several): {'len(entries) > 1' in src}", "len(entries) > 1" in src)


@check
def suggest():
    a = m("assistant")
    src = inspect.getsource(m("services").handle_suggest_settings)
    ok = a.STAGING_TTL_SECONDS == 300 and a._MAX_SUGGESTIONS == 12 and "bool(answer) == bool(entity)" in src
    return R(f"STAGING_TTL_SECONDS={a.STAGING_TTL_SECONDS} (five minutes); max items {a._MAX_SUGGESTIONS}; exactly one of answer/ai_task_entity", ok)


@check
def export_brief():
    src = inspect.getsource(m("services").handle_export_tuning_brief)
    ok = "async_update_entry" not in src and '"brief"' in src and '"prompt"' in src
    return R(f"returns brief+prompt, writes nothing: {ok}", ok)


@check
def dso_label(pid):
    g = m("grid_fee")
    lab = g.SWEDEN_CATALOG[pid]["label"]
    txt = EN["selector"]["dso_product"]["options"][pid]
    return R(f"catalog label {lab!r}; dated {g.SWEDEN_CATALOG[pid]['dated']!r}", lab == txt)


@check
def dso_none():
    g = m("grid_fee")
    return R(f"DSO_PRODUCT_NONE={g.DSO_PRODUCT_NONE!r}; apply_catalog('none') writes {g.apply_catalog('none')}", g.apply_catalog("none") is None)


@check
def peak_window():
    g = m("grid_fee")
    hit = code_has(r"'peak_window'", ["config_flow.py"])
    opts = list(g.PEAK_WINDOW_OPTIONS)
    return R(f"peak_window selector at {hit}; PEAK_WINDOW_OPTIONS={opts} (minutes)", bool(hit) and [str(o) for o in opts] == ["15", "60"])


@check
def wood_price_currency():
    wf = inspect.getsource(m("wood_fuel"))
    conv = "money_scale" in wf or "currency" in wf.lower() and "convert" in wf.lower()
    iss = EN["issues"]["price_currency_mismatch"]["description"]
    says_feed = "firewood price must be entered in {feed}" in iss
    return R(f"wood_fuel converts from SEK={conv}; price_currency_mismatch text: firewood price entered in feed currency={says_feed}", not (not conv and says_feed),
             "the what-if wood price is read in the price feed's currency (no SEK conversion; the price_currency_mismatch notice says so), not in SEK")


@check
def legionella_overdue():
    lg = m("legionella")
    n = datetime(2026, 12, 19, tzinfo=timezone.utc)
    a = lg.days_since_confirmed(n - timedelta(days=9), n, 7.0, watched=True)
    b = lg.days_since_confirmed(n - timedelta(days=9), n, 7.0, watched=False)
    return R(f"days_since_confirmed(9 d, interval 7)={a}; unwatched (no probe)={b}: reads last confirmed completion only", a == 9 and b is None)


@check
def legionella_unreachable():
    src = inspect.getsource(m("legionella"))
    ok = '"dhw_legionella_unreachable"' in src and "def clear_unreachable_issue" in src and '"reached"' in src
    return R(f"raised with reached/target, cleared once a cycle reaches temperature: {ok}", ok)


@check
def label_exists(*words):
    label = " ".join(words)
    txt = json.dumps(EN)
    return R(f"label {label!r} present in en.json options: {label in txt}", label in txt)


@check
def solve_clear():
    f = code_has(r'ir.async_delete_issue\(self.hass, DOMAIN, "solve_failures"\)', ["coordinator.py"])
    co = m("coordinator")
    return R(f"cleared at {f} on success; raised after {co.SOLVE_FAILURE_ISSUE_COUNT} failures", bool(f))


@check
def dhw_cool_learn():
    src = inspect.getsource(m("dhw_learning"))
    return R(f"dhw_learning folds standby decay into the cooling rate: {'standby' in src}", "standby" in src and "cooling" in src)


@check
def learned_windows():
    src = inspect.getsource(m("dhw_planner"))
    ok = "if not params.dhw_schedule_enabled:\n            return [FULL_DAY], False" in src and "effective_dhw_draw_pattern" in src
    return R(f"no windows + schedule on -> learned profile; schedule off -> FULL_DAY: {ok}", ok)


@check
def quiet_example():
    ds = m("dhw_schedule")
    w = ds.parse_weekly_windows("weekend 23:00-07:00")
    return R(f"parse_weekly_windows('weekend 23:00-07:00') -> {str(w)[:80]}", w is not None)


@check
def simulate_nowrite():
    src = inspect.getsource(m("services").handle_simulate_plan)
    ok = "async_update_entry" not in src and "async_simulate(overrides" in src
    return R(f"simulate_plan never writes the entry (no async_update_entry); overrides only to async_simulate: {ok}", ok)


@check
def wood_eff():
    src = inspect.getsource(m("wood_fuel"))
    return R(f"furnace efficiency accepted 10..95 percent: {'10.0 <= eff <= 95.0' in src}", "10.0 <= eff <= 95.0" in src)


@check
def assign_example():
    t = m("topology")
    return R(f"'buffer_tank_temp_entity' in ASSIGNABLE_KEYS: {'buffer_tank_temp_entity' in t.ASSIGNABLE_KEYS}", "buffer_tank_temp_entity" in t.ASSIGNABLE_KEYS)


@check
def positions_cosmetic():
    users = code_has(r"CONF_TOPOLOGY_POSITIONS", [f for f in os.listdir(DIR) if f.endswith(".py") and f not in ("const.py",)])
    phys = [u for u in users if u.split(":")[0] in ("thermal_model.py", "optimizer.py", "coordinator.py", "dhw_planner.py")]
    return R(f"CONF_TOPOLOGY_POSITIONS read at {users}; physics readers={phys}", not phys)


@check
def ai_task_send():
    af = m("assistant_flow")
    src = inspect.getsource(af)
    return R(f"prompt sent via {af.AI_TASK_DOMAIN}.{af.AI_TASK_SERVICE_GENERATE_DATA}: {'AI_TASK_SERVICE_GENERATE_DATA' in src}", af.AI_TASK_SERVICE_GENERATE_DATA == "generate_data")


@check
def boost_restart():
    src = inspect.getsource(m("boost").BoostState.set)
    ok = "self.until[channel] = utc_shift(now, duration)" in src
    return R(f"a boost press sets until = now + duration (restarts a running one): {ok}", ok)


@check
def boost_block_cooling():
    b = m("boost")
    src = inspect.getsource(b.supply_link) + inspect.getsource(b.set_block)
    ok = "if cooling and value is None:" in src and "CHANNELS if has_hot_water(coord)" in src
    return R(f"channel all blocks every channel (dhw, space) and a full block writes OFF over cooling: {ok}", ok)


@check
def climate_name():
    return R(f"climate translation key 'heat_pump_optimizer' in climate.py: {'heat_pump_optimizer' in literals()['climate.py']}", "heat_pump_optimizer" in literals()["climate.py"])


@check
def variant_key(key):
    """A variant key built as f'{family}_{suffix}' at runtime."""
    sh = m("supply_hold"); pm = m("pump_mode"); pr = m("price_model"); cb = m("comfort_band")
    fams = {
        sh.ISSUE_RETURN: {"cool", "cooldhw"}, sh.ISSUE_COOLING: {"cool", "cooldhw"},
        "price_feed_stale": {pr.NO_TOKEN, pr.HTTP_STATUS, pr.NO_PRICES, pr.NO_HOMES, pr.NETWORK, pr.ENTITY_EMPTY, pr.ENTITY_NO_SERIES},
        "comfort_band_contradiction": {"min_above_target", "max_below_target", "night_above_day", "day_window_empty", "day_outside_band", "night_outside_band"},
    }
    cool_keys = {pm.MODE_COOL.lower(), pm.MODE_COOL_DHW.lower()}
    fams[sh.ISSUE_RETURN] = fams[sh.ISSUE_COOLING] = cool_keys
    src_cb = inspect.getsource(cb)
    for fam in sorted(fams, key=len, reverse=True):
        if key.startswith(fam + "_"):
            suf = key[len(fam) + 1:]
            ok = suf in fams[fam] and (fam != "comfort_band_contradiction" or f'"{suf}"' in src_cb)
            return R(f"{key} = family '{fam}' + runtime suffix '{suf}' (suffixes {sorted(fams[fam])})", ok)
    return R(f"{key}: no family", False)


@check
def internal_gains_tether():
    fl = m("fabric_learning"); tm = m("thermal_model"); c = m("const")
    p = tm.ThermalParameters()
    g0 = float(p.internal_gains)
    t = datetime(2026, 1, 1, 3, tzinfo=timezone.utc)
    off = [g0 * 2.0] * 24
    same = fl.fold_internal_gains(off, p, t, 0.0, 0.5)
    drift = list(same)
    for _ in range(200):
        drift = fl.fold_internal_gains(drift, p, t, 0.05, 0.5)
    pulled = same[3] < off[3]
    return R(f"g0={g0:.3f} kW; hour at 2*g0 with zero residual stays {same[3]:.3f} (pull back={pulled}); steady residual walks it to {drift[3]:.3f} = clip {c.INTERNAL_GAINS_MAX_FACTOR}x g0",
             pulled, "no pull toward the configured value: an hour stays wherever the residuals put it, anywhere between 0 and "
             f"{c.INTERNAL_GAINS_MAX_FACTOR:g}x the configured constant (the clip and the convergence gate bound it; the pull was removed, D2-s3-11)")


@check
def reset_hl_one():
    c = m("const")
    src = inspect.getsource(m("coordinator").HeatPumpOptimizerCoordinator._void_heat_loss_learners)
    ok = c.DEFAULT_HOUSE_HEAT_LOSS_SCALE == 1.0 and c.DEFAULT_LOWER_FLOOR_LOSS_RATIO == 1.0 and "_house_heat_loss_samples = 0" in src
    return R(f"void path sets scale={c.DEFAULT_HOUSE_HEAT_LOSS_SCALE} ratio={c.DEFAULT_LOWER_FLOOR_LOSS_RATIO}, samples 0: {ok}", ok)


@check
def two_zone_auto():
    tm = m("thermal_model"); c = m("const")
    a = tm.two_zone_from_config({c.CONF_TWO_ZONE_MODE: "auto"})
    b = tm.two_zone_from_config({c.CONF_TWO_ZONE_MODE: "auto", tm.TWO_ZONE_FIELDS[0]: 5.0})
    on = tm.two_zone_from_config({c.CONF_TWO_ZONE_MODE: "on"}); off = tm.two_zone_from_config({c.CONF_TWO_ZONE_MODE: "off", tm.TWO_ZONE_FIELDS[0]: 5.0})
    return R(f"auto without zone values={a}, with one={b}; on={on}; off with values={off}", (a, b, on, off) == (False, True, True, False))


@check
def meter_auto():
    tm = m("thermal_model"); c = m("const")
    a = tm._estimated("auto", "sensor.pump_estimated_power_draw"); b = tm._estimated("auto", "sensor.pump_power")
    mtr = tm._estimated("meter", "sensor.estimated"); est = tm._estimated("estimate", "sensor.power")
    return R(f"auto: id naming an estimate -> estimate={a}, other -> {b}; meter forces {mtr}; estimate forces {est}", (a, b, mtr, est) == (True, False, False, True))


@check
def heat_curve_kinds():
    hc = m("heat_curve"); c = m("const")
    src = inspect.getsource(hc._restorer)
    return R(f"persistent kind gets an off_restore.Restorer (written back on off): {'HEAT_CURVE_KIND_PERSISTENT' in src}; kinds offset/{c.HEAT_CURVE_KIND_PERSISTENT}", "HEAT_CURVE_KIND_PERSISTENT" in src)


def _recovery_threshold(peaks):
    """The coordinator's own recovery guard, evaluated on a real PeakTracker threshold."""
    import numpy as np
    src = open(f"{DIR}/coordinator.py", encoding="utf-8").read().splitlines()
    i = next(n for n, l in enumerate(src) if "_outage_recovery_active(now)" in l and l.strip().startswith("if ") and src[n + 1].strip() == "threshold = 0.0")
    cond = src[i].strip()[3:].rstrip(":")
    body = src[i + 1].strip()
    t = m("tariff")
    tariff = t.CapacityTariff(enabled=True, price_per_kw=50.0)
    threshold = t.PeakTracker(peaks=list(peaks)).threshold_kw(tariff)
    class _S:
        def _outage_recovery_active(self, now):
            return True
    env = {"self": _S(), "now": None, "np": np, "threshold": threshold}
    if eval(cond, env):
        exec(body, env)
    return threshold, env["threshold"], cond


@check
def outage_threshold():
    c = m("const")
    fresh = _recovery_threshold([])
    mid = _recovery_threshold([4.0, 3.5, 3.0])
    ok = fresh[1] == 0.0 and mid[1] == 0.0
    return R(f"guard '{mid[2]}': month without peaks inf->{fresh[1]}; month with peaks [4,3.5,3] {mid[0]}->{mid[1]} kW in recovery; window {c.OUTAGE_RECOVERY_HOURS} h, DHW queue {c.OUTAGE_DHW_DELAY_MINUTES} min", ok,
             f"the recovery window prices the capacity charge from 0 kW only while the month has no recorded peak (the fresh-month free pass); with peaks recorded the threshold stays at the month's counted peak ({mid[1]:g} kW here); the 2 h window and 45 min DHW queue are right")


@check
def ecl_tau():
    tm = m("thermal_model")
    out = {}
    for tau in (0.5, 4.0):
        p = tm.ThermalParameters(ecl110_pid_time_constant_hours=tau)
        mdl = tm.ThermalModel(p)
        st = tm.ThermalState(room_temperature=20.0, slab_temperature=22.0) if "slab_temperature" in tm.ThermalState.__dataclass_fields__ else tm.ThermalState(room_temperature=20.0)
        st.ecl110_effective_displace = 0.0
        mdl.update_ecl110_displace_state(st, 3.0, 0.25)
        out[tau] = st.ecl110_effective_displace
    return R(f"one 15-min step toward a 3 K command: tau 0.5 h -> {out[0.5]:.3f} K, tau 4 h -> {out[4.0]:.3f} K", out[0.5] > out[4.0])


@check
def house_mass_slower():
    tm = m("thermal_model")
    res = {}
    for mass in (2.0, 8.0):
        p = tm.ThermalParameters(room_thermal_mass=mass)
        mdl = tm.ThermalModel(p)
        fields = tm.ThermalState.__dataclass_fields__
        st = tm.ThermalState(**{k: 20.0 for k in ("room_temperature", "slab_temperature") if k in fields})
        after = mdl.simulate_step(st, electrical_power=0.0, outdoor_temp=0.0)
        res[mass] = 20.0 - after.room_temperature
    return R(f"room drop over one step with no heat at 0 °C outdoors: mass 2 -> {res[2.0]:.4f} K, mass 8 -> {res[8.0]:.4f} K", res[8.0] < res[2.0])
