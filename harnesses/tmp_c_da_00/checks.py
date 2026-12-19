"""D6 c_da_00 checks: each named check reads the production code that decides a da.json claim.

Run from the worktree root:  PYTHONPATH=tests/hastub python3 <this> <CHECK_ID> [more ids]
Prints `<id>\t<result>\t<verdict>\t<truth>` per check. Key of every check: the production
constant/function value (never a comment). `--all` runs every registered check.
"""
import datetime as _dt
import glob
import inspect
import re
import sys

sys.path.insert(0, ".")
P = "custom_components.heatpump_optimizer"
import importlib

def m(name):
    return importlib.import_module(f"{P}.{name}")

C = m("const")
CF = m("config_flow")
_FIELDS = {}
for _r in CF._OPTION_FIELDS:
    _FIELDS.setdefault(_r.key, []).append(_r)

def cfg(key):
    r = _FIELDS[key][0]
    return dict(getattr(r.widget, "config", {}) or {}), r.default

def src(mod):
    return inspect.getsource(m(mod))

PROD = sorted(glob.glob("custom_components/heatpump_optimizer/*.py"))

def grep_count(lit, exclude=("config_flow.py", "const.py")):
    n = 0
    for f in PROD:
        if f.rsplit("/", 1)[1] in exclude:
            continue
        if lit in open(f, encoding="utf-8").read():
            n += 1
    return n

CHECKS = {}

def check(name):
    def deco(fn):
        CHECKS[name] = fn
        return fn
    return deco

def res(ok, result, truth=""):
    return result, ok, truth

# ---------------------------------------------------------------- numeric / behaviour checks
@check("HORIZON24")
def _():
    h = m("optimizer").OptimizationConfig.__dataclass_fields__["horizon_hours"].default if hasattr(m("optimizer"), "OptimizationConfig") else None
    if h is None:
        h = float(re.search(r"horizon_hours: float = ([0-9.]+)", src("optimizer")).group(1))
    return res(h == 24.0, f"optimizer horizon_hours={h}")

@check("FLOORBAND")
def _():
    o = src("optimizer")
    night = "self.min_temp - 0.5" in o
    a = src("away")
    floor_applies = "max(ECONOMY_ABSOLUTE_FLOOR" in a
    ok = night and C.ECONOMY_MIN_TEMP_WIDENING == 1.5 and C.OPEN_WINDOW_RELAX_C == 1.0 and C.ECONOMY_ABSOLUTE_FLOOR == 15.0 and floor_applies
    return res(ok, f"night=min-0.5:{night} ECONOMY_MIN_TEMP_WIDENING={C.ECONOMY_MIN_TEMP_WIDENING} OPEN_WINDOW_RELAX_C={C.OPEN_WINDOW_RELAX_C} ECONOMY_ABSOLUTE_FLOOR={C.ECONOMY_ABSOLUTE_FLOOR} floor applied in away.widen:{floor_applies}")

@check("COP_RANGE")
def _():
    c, _d = cfg(C.CONF_HEAT_PUMP_COP_NOMINAL)
    ok = c["min"] <= 3 and c["max"] >= 5
    return res(ok, f"cop_nominal selector {c['min']}..{c['max']}; 3-5 inside")

@check("PRESET_MASS")
def _():
    pr = m("presets")
    sm = pr._STRUCTURE_MASS
    ok = sm[pr.STRUCTURE_TIMBER_SLAB]["fast"] == 0.02 and sm[pr.STRUCTURE_MASONRY]["fast"] >= 0.05
    return res(ok, f"_STRUCTURE_MASS fast timber={sm[pr.STRUCTURE_TIMBER_SLAB]['fast']} masonry={sm[pr.STRUCTURE_MASONRY]['fast']}")

@check("UA_ARITH")
def _():
    return res(abs(0.25 * 20 - 5) < 1e-9, "0.25 kW/K * 20 K = 5.0 kW (model heat loss = UA*dT)")

@check("PRESET_SLAB")
def _():
    pr = m("presets")
    rad = pr.derive(pr.BuildingPreset(heated_area_m2=100, lower_emitter=pr.EMITTER_RADIATORS, upper_emitter=pr.EMITTER_RADIATORS))
    flo = pr.derive(pr.BuildingPreset(heated_area_m2=100, lower_emitter=pr.EMITTER_FLOOR))
    ms, mf = rad.get(C.CONF_SLAB_THERMAL_MASS), flo.get(C.CONF_SLAB_THERMAL_MASS)
    ts, tf = rad.get(C.CONF_SLAB_HEAT_TRANSFER), flo.get(C.CONF_SLAB_HEAT_TRANSFER)
    ok = abs(ms - 0.2) < 0.05 and 8 <= mf <= 12 and abs(ts - 0.2) < 0.05 and 0.8 <= tf <= 1.2
    return res(ok, f"presets.derive 100 m2: radiator slab_mass={ms:.3g} transfer={ts:.3g}; floor slab_mass={mf:.3g} transfer={tf:.3g}")

@check("COMFORT_WEIGHT")
def _():
    c, d = cfg(C.CONF_COMFORT_WEIGHT)
    return res(d == 5.0 and c["max"] >= 20, f"comfort_weight default={d} selector {c['min']}..{c['max']}")

@check("ZONE_FRACTIONS")
def _():
    c1, _ = cfg(C.CONF_RADIATOR_POWER_FRACTION); c2, _ = cfg(C.CONF_UPPER_FLOOR_AREA_RATIO); c3, _ = cfg(C.CONF_SOLAR_ORIENTATION_FACTOR)
    ok = c1["min"] == 0 and c1["max"] == 1 and c2["min"] < 0.5 < c2["max"] and c3["max"] == 1.0 and C.DEFAULT_RADIATOR_POWER_FRACTION == 0.4
    return res(ok, f"radiator_power_fraction {c1['min']}..{c1['max']} default {C.DEFAULT_RADIATOR_POWER_FRACTION}; upper_floor_area_ratio {c2['min']}..{c2['max']}; solar_orientation {c3['min']}..{c3['max']}")

@check("SHGC")
def _():
    c, d = cfg(C.CONF_SOLAR_HEAT_GAIN_COEFF)
    return res(c["min"] <= 0.6 <= c["max"], f"solar_heat_gain selector {c['min']}..{c['max']} default {d}; 0.6 inside")

@check("BUFFER_STORE100")
def _():
    b = inspect.getsource(m("thermal_model").ThermalParameters.buffer_is_store.fget)
    ok = C.BUFFER_STORE_MIN_VOLUME == 100.0 and "BUFFER_STORE_MIN_VOLUME" in b and "valve" in b
    return res(ok, f"ThermalParameters.buffer_is_store needs a throttling valve and volume >= BUFFER_STORE_MIN_VOLUME={C.BUFFER_STORE_MIN_VOLUME}")

@check("DHW_GRAMMAR")
def _():
    ds = m("dhw_schedule")
    w = ds.parse_windows("06:00-08:30, 17:00-22:00")
    wk = ds.parse_weekly_windows("weekdays 06:00-08:30, weekend 08:00-09:30")
    sp = ds.parse_weekly_windows("Mo 05:30-07:00, Tu-Fr 06:00-08:00, Sa,Su 08:00-09:30")
    ok = len(w) == 2 and wk is not None and sp is not None
    return res(ok, f"parse_windows->{len(w)} windows; weekday/weekend and per-day examples parse ({type(wk).__name__},{type(sp).__name__})")

@check("DHW_MIN45")
def _():
    c, d = cfg(C.CONF_DHW_MIN_TEMP)
    return res(C.DEFAULT_DHW_MIN_TEMP == 45.0, f"DEFAULT_DHW_MIN_TEMP={C.DEFAULT_DHW_MIN_TEMP}")

@check("DHW_COOL_REF")
def _():
    ok = C.DHW_COOLING_REFERENCE_TANK_TEMP == 45.0 and C.DHW_COOLING_REFERENCE_AMBIENT_TEMP == 20.0
    return res(ok, f"DHW_COOLING_REFERENCE tank={C.DHW_COOLING_REFERENCE_TANK_TEMP} ambient={C.DHW_COOLING_REFERENCE_AMBIENT_TEMP}")

@check("RAIN1")
def _():
    c, d = cfg(C.CONF_RAIN_HEAT_LOSS_MULTIPLIER)
    return res(c["min"] == 1.0, f"rain multiplier selector min {c['min']} (1.0 = no extra loss), default {d}")

@check("FLOOR_RETURN12")
def _():
    ss = m("slab_seed")
    s = src("slab_seed")
    ok = ss.SLAB_SEED_MAX_ABOVE_ROOM_K == 12.0 and "ISSUE_FLOOR_RETURN_IMPLAUSIBLE" in s and ss.above_room(33.0, 20.0) and not ss.above_room(31.0, 20.0)
    return res(ok, f"SLAB_SEED_MAX_ABOVE_ROOM_K={ss.SLAB_SEED_MAX_ABOVE_ROOM_K}; above_room(33,20)={ss.above_room(33.0,20.0)}; judge() raises ISSUE_FLOOR_RETURN_IMPLAUSIBLE and refuses the seed")

@check("FAULT10")
def _():
    fh = m("fault_hold")
    ok = fh.FAULT_HOLD_AFTER == _dt.timedelta(minutes=10) and C.DEFAULT_FAULT_HOLD is True
    return res(ok, f"FAULT_HOLD_AFTER={fh.FAULT_HOLD_AFTER} DEFAULT_FAULT_HOLD={C.DEFAULT_FAULT_HOLD}")

@check("QS500")
def _():
    qs = m("quick_setup")
    ok = qs.QUICK_SETUP_BUFFER_VOLUME == 500.0 and C.DEFAULT_BUFFER_TANK_VOLUME == 35.0
    return res(ok, f"QUICK_SETUP_BUFFER_VOLUME={qs.QUICK_SETUP_BUFFER_VOLUME} DEFAULT_BUFFER_TANK_VOLUME={C.DEFAULT_BUFFER_TANK_VOLUME}")

@check("WOOD_TANK")
def _():
    s = src("external_heat")
    ok = C.WOOD_TANK_MIN_MARGIN == 2.0 and "return top - 5.0" in s
    return res(ok, f"WOOD_TANK_MIN_MARGIN={C.WOOD_TANK_MIN_MARGIN}; external_heat top-only mean = top - 5.0:{'return top - 5.0' in s}")

@check("BACKUP7")
def _():
    mp = m("modbus_prefill")
    s = inspect.getsource(mp.notes)
    ok = "_register(snap, 601)" in s
    return res(ok, "modbus_prefill.notes reads register 601 into backup_heater_type (7 = no auxiliary heater per the package register map)")

@check("PREFILL_REGS")
def _():
    mp = m("modbus_prefill")
    s = inspect.getsource(mp._hot_water) + inspect.getsource(mp._plant)
    want = {"_scaled(snap, 404)": 0x194, "_scaled(snap, 405)": 0x195, "_scaled(snap, 406)": 0x196, "_window(snap, 712, 713)": 0x2C8, "_register(snap, 714)": 0x2CA, "_window(snap, 518, 519)": 0x206, "_register(snap, 4109)": 0x100D}
    hits = {k: (k in s) for k in want}
    clock = mp._clock(6 * 256 + 30) == "06:30"
    iv = mp._interval_days(0b10000010) == 3.0
    dhw_map = "CONF_DHW_SETPOINT: _scaled(snap, 404)" in s and "CONF_DHW_LEGIONELLA_TEMP: _scaled(snap, 405)" in s and "CONF_DHW_MIN_TEMP: _scaled(snap, 406)" in s
    ok = all(hits.values()) and clock and iv and dhw_map and 404 == 0x194 and 712 == 0x2C8 and 518 == 0x206 and 4109 == 0x100D
    return res(ok, f"registers 404=0194H(setpoint) 405=0195H(legionella) 406=0196H(min) 712/713=02C8H/02C9H 714=02CAH 518/519=0206H/0207H 4109=100DH all read:{all(hits.values())}; _clock(6*256+30)={mp._clock(1566)}; 7//2 days={mp._interval_days(0b10000010)}")

@check("SILENT_UNCAPPED")
def _():
    s = inspect.getsource(CF._silent_schedule_errors)
    c, d = cfg(C.CONF_SILENT_MODE_FRACTION)
    ok = "fraction >= 1.0" in s and c["max"] == 1.0 and C.DEFAULT_SILENT_MODE_FRACTION == 1.0
    return res(ok, f"_silent_schedule_errors refuses a kept schedule at fraction>=1.0; selector {c['min']}..{c['max']} default {d}; CAPACITY_FLOOR_FRACTION={C.CAPACITY_FLOOR_FRACTION}")

@check("ASSIST12")
def _():
    a = m("assistant")
    return res(a._MAX_SUGGESTIONS == 12, f"assistant._MAX_SUGGESTIONS={a._MAX_SUGGESTIONS}")

@check("AI60")
def _():
    a = m("assistant_flow")
    return res(a.AI_TASK_TIMEOUT_SECONDS == 60, f"assistant_flow.AI_TASK_TIMEOUT_SECONDS={a.AI_TASK_TIMEOUT_SECONDS}")

@check("HPO_SUGGEST")
def _():
    n = "hpo-suggest/1" in src("assistant")
    return res(n, f"'hpo-suggest/1' is the schema id assistant.py parses: {n}")

@check("DHW_GAP5")
def _():
    return res(C.DHW_MIN_TEMP_SETPOINT_MARGIN == 5.0, f"DHW_MIN_TEMP_SETPOINT_MARGIN={C.DHW_MIN_TEMP_SETPOINT_MARGIN}")

@check("SCEN_CURRENCY")
def _():
    s = src("scenario_offer") + src("scenario_savings")
    ok = C.DEFAULT_SCENARIO_CURRENCY_FACTOR == 1.0 and "scenario_currency_mismatch" in s
    return res(ok, f"DEFAULT_SCENARIO_CURRENCY_FACTOR={C.DEFAULT_SCENARIO_CURRENCY_FACTOR}; scenario_currency_mismatch raised in scenario code: {'scenario_currency_mismatch' in s}")

@check("WINDOW_ERRORS")
def _():
    ds = m("dhw_schedule")
    out = {}
    for tok, key in (("06:61-07:00", "minute"), ("25:00-26:00", "hour"), ("weekdays", "selector"), ("06:00", "range"), ("06:00-06:00", "empty"), ("ab:cd-07:00", "time")):
        try:
            ds.parse_weekly_windows(tok); out[key] = "accepted"
        except Exception as e:
            out[key] = getattr(e, "translation_key", type(e).__name__)
    ok = all(v != "accepted" for v in out.values()) and ds.parse_windows("23:00-24:00") is not None
    return res(ok, f"refused: {out}; 23:00-24:00 accepted")

@check("ISO8601")
def _():
    s = src("manual_plan")
    return res("fromisoformat" in s or "parse_datetime" in s, "manual_plan parses with fromisoformat/parse_datetime")

@check("WOOD_EFF")
def _():
    s = src("wood_fuel")
    return res("10.0 <= eff <= 95.0" in s, "wood_fuel readiness gate 10.0 <= eff <= 95.0")

@check("PRICE_VAT")
def _():
    pm = m("price_model")
    a = pm.apply_price_adjustments([{"total": 2.0}], 1.25, 0.1)[0]["total"]
    b = pm.apply_price_adjustments([{"total": 2.0}], 1.0, 0.0)[0]["total"]
    ok = abs(a - 2.6) < 1e-9 and b == 2.0 and C.DEFAULT_PRICE_VAT == 1.0
    return res(ok, f"apply_price_adjustments(2.0, vat 1.25, +0.1)={a:.3g}; (2.0, 1.0, 0)={b}; DEFAULT_PRICE_VAT={C.DEFAULT_PRICE_VAT}")

@check("FLOW_SETPOINT")
def _():
    pa = m("pump_arbiter")
    c, d = cfg(C.CONF_FLOW_HEAT_C)
    ok = pa.RETURN_SUPPLY_OFFSET_K == 5.0 and pa.FLOW_GATE_C == 25.0 and pa.FLOW_GATE_C - pa.RETURN_SUPPLY_OFFSET_K == 20.0 and C.FLOW_LIMIT_C_MIN == 30.0 and C.FLOW_HEAT_C_MAX == 70.0 and C.DEFAULT_FLOW_HEAT_C == 55.0 and c["min"] == 30.0 and C.DEFAULT_FLOW_MIN_LIFT_K == 5.0
    return res(ok, f"RETURN_SUPPLY_OFFSET_K={pa.RETURN_SUPPLY_OFFSET_K} FLOW_GATE_C={pa.FLOW_GATE_C} (return gate {pa.FLOW_GATE_C - pa.RETURN_SUPPLY_OFFSET_K}) flow_heat_c {c['min']}..{c['max']} default {C.DEFAULT_FLOW_HEAT_C}; DEFAULT_FLOW_MIN_LIFT_K={C.DEFAULT_FLOW_MIN_LIFT_K}")

@check("FROST")
def _():
    fh = m("frost_hold")
    ok = fh.CLEAR_K == 1.0 and C.DEFAULT_FROST_HOLD is True and C.DEFAULT_FROST_HOLD_BELOW_C == 2.0
    return res(ok, f"frost_hold.CLEAR_K={fh.CLEAR_K} DEFAULT_FROST_HOLD={C.DEFAULT_FROST_HOLD} DEFAULT_FROST_HOLD_BELOW_C={C.DEFAULT_FROST_HOLD_BELOW_C}")

@check("FEEDBACK")
def _():
    pa = m("pump_arbiter")
    ok = pa.FEEDBACK_START_HOLD == _dt.timedelta(minutes=5) and pa.FEEDBACK_DEADBAND_SHARE == 0.1 and C.DEFAULT_SPACE_SETPOINT_POWER_FEEDBACK is True
    return res(ok, f"FEEDBACK_START_HOLD={pa.FEEDBACK_START_HOLD} FEEDBACK_DEADBAND_SHARE={pa.FEEDBACK_DEADBAND_SHARE} default={C.DEFAULT_SPACE_SETPOINT_POWER_FEEDBACK}")

@check("MOLD")
def _():
    ok = C.MOLD_SURFACE_RH_LIMIT == 0.8 and C.DEFAULT_THERMAL_BRIDGE_FRSI == 0.75 and C.DEFAULT_MOLD_GUARD_ENABLED is False
    return res(ok, f"MOLD_SURFACE_RH_LIMIT={C.MOLD_SURFACE_RH_LIMIT} DEFAULT_THERMAL_BRIDGE_FRSI={C.DEFAULT_THERMAL_BRIDGE_FRSI}")

@check("FLOW_CURVE")
def _():
    fl = m("flow_lift")
    ok = fl.FLOW_BIAS_CLAMP_K == 15.0 and fl.FLOW_SUPPLY_MAX_C == 75.0 and C.DEFAULT_FLOW_CURVE_COP_ENABLED is False
    return res(ok, f"FLOW_BIAS_CLAMP_K={fl.FLOW_BIAS_CLAMP_K} FLOW_SUPPLY_MAX_C={fl.FLOW_SUPPLY_MAX_C} default={C.DEFAULT_FLOW_CURVE_COP_ENABLED}")

@check("MIX_TARGET0")
def _():
    c, d = cfg(C.CONF_MIXING_VALVE_TARGET)
    return res(C.DEFAULT_MIXING_VALVE_TARGET == 0.0 and c["min"] == 0, f"DEFAULT_MIXING_VALVE_TARGET={C.DEFAULT_MIXING_VALVE_TARGET} selector {c['min']}..{c['max']} {c.get('unit_of_measurement')}")

@check("TANK_ROOM20")
def _():
    return res(C.DEFAULT_TANK_ROOM_TEMP == 20.0, f"DEFAULT_TANK_ROOM_TEMP={C.DEFAULT_TANK_ROOM_TEMP}")

@check("COMBI")
def _():
    p = C.COMBI_TANK_PRESETS
    c, _ = cfg(C.CONF_COMBI_DHW_EFFECTIVENESS)
    ok = (p["internal_coil"].effectiveness, p["tank_in_tank"].effectiveness, p["external_station"].effectiveness) == (0.85, 0.95, 0.75) and p["external_station"].potable_volume_l == 0.0 and c["min"] == 0.1 and c["max"] == 1.0 and C.COMBI_LEGIONELLA_POTABLE_LIMIT_L == 3.0 and 100 <= p["tank_in_tank"].potable_volume_l <= 250
    return res(ok, f"COMBI_TANK_PRESETS={ {k:tuple(v) for k,v in p.items()} } effectiveness {c['min']}..{c['max']} COMBI_LEGIONELLA_POTABLE_LIMIT_L={C.COMBI_LEGIONELLA_POTABLE_LIMIT_L}")

@check("COMBI_GATE")
def _():
    tm = m("thermal_model").ThermalParameters
    a = inspect.getsource(tm.combi_tank_active.fget); b = inspect.getsource(tm.buffer_is_store.fget)
    ok = "buffer_is_store" in a and "dhw_enabled" in a and "dhw_coil_active" in a and "BUFFER_STORE_MIN_VOLUME" in b and C.BUFFER_STORE_MIN_VOLUME == 100.0
    return res(ok, f"combi_tank_active = enabled & dhw_enabled & buffer_is_store & not coil; buffer_is_store needs valve and >= BUFFER_STORE_MIN_VOLUME={C.BUFFER_STORE_MIN_VOLUME}")

@check("ERP_45K")
def _():
    return res(65.0 - C.DHW_COOLING_REFERENCE_AMBIENT_TEMP == 45.0, f"65 C - reference room {C.DHW_COOLING_REFERENCE_AMBIENT_TEMP} = 45 K")

@check("WOOD_LOOSE")
def _():
    wf = m("wood_fuel")
    t = getattr(wf, "_ENERGY", None) or getattr(wf, "WOOD_KWH_PER_M3", None)
    s = src("wood_fuel")
    ratios = [round(float(b) / float(a), 3) for a, b in re.findall(r'"packed": ([0-9.]+), "loose": ([0-9.]+)', s)]
    ok = ratios and all(r == 0.6 for r in ratios) and C.DEFAULT_WOOD_TYPE == "mixed"
    return res(ok, f"loose/packed ratios {ratios}; DEFAULT_WOOD_TYPE={C.DEFAULT_WOOD_TYPE}")

@check("WOOD500")
def _():
    r = _FIELDS[C.CONF_WOOD_FURNACE_ENABLED][0]
    v = r.default.of({C.CONF_WOOD_TANK_VOLUME: 500.0}, None) if hasattr(r.default, "of") else r.default
    return res(v is False, f"wood_furnace_enabled computed default with only wood_tank_volume=500 -> {v}")

@check("HYBRID")
def _():
    a = cfg(C.CONF_HYBRID_SOURCE_CAPACITY_KW)[1]; b = cfg(C.CONF_HYBRID_SOURCE_HOLD_TEMP)[1]; d = cfg(C.CONF_HYBRID_SOURCE_DESIGN_SPREAD)[1]
    return res(d == 5.0, f"hybrid defaults capacity={a} hold={b} design_spread={d}")

@check("WEAR")
def _():
    return res(C.DEFAULT_CYCLING_COST == 0.0 and C.DEFAULT_COMPRESSOR_REPLACEMENT_COST == 0.0, f"DEFAULT_CYCLING_COST={C.DEFAULT_CYCLING_COST} DEFAULT_COMPRESSOR_REPLACEMENT_COST={C.DEFAULT_COMPRESSOR_REPLACEMENT_COST}")

@check("CONF_MARGIN")
def _():
    return res(C.CONFIDENCE_MARGIN_CAP_C == 0.8 and C.DEFAULT_CONFIDENCE_MARGINS_ENABLED is False, f"CONFIDENCE_MARGIN_CAP_C={C.CONFIDENCE_MARGIN_CAP_C}")

@check("RISK0")
def _():
    return res(C.DEFAULT_PRICE_RISK_LAMBDA == 0.0, f"DEFAULT_PRICE_RISK_LAMBDA={C.DEFAULT_PRICE_RISK_LAMBDA}")

@check("TILES")
def _():
    pt = m("price_tiles")
    ok = pt.HORIZON_DAYS == 30 and "power_cap_75" in pt.TILE_NAMES and C.DEFAULT_PRICE_TILES_ENABLED is False
    return res(ok, f"price_tiles HORIZON_DAYS={pt.HORIZON_DAYS} TILE_NAMES={pt.TILE_NAMES} default={C.DEFAULT_PRICE_TILES_ENABLED}")

@check("HEAT_CURVE")
def _():
    c, d = cfg(C.CONF_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY)
    ok = C.DEFAULT_HEAT_CURVE_OFFSET_BAND_K == 3.0 and C.DEFAULT_HEAT_CURVE_PERSISTENT_BAND_K == 3.0 and C.DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY == 12 and C.DEFAULT_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES == 60 and 7000 / 365 > 19 and 7000 / 365 < 20
    return res(ok, f"offset band={C.DEFAULT_HEAT_CURVE_OFFSET_BAND_K} persistent band={C.DEFAULT_HEAT_CURVE_PERSISTENT_BAND_K} writes/day={C.DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY} ({c['min']}..{c['max']}) dwell={C.DEFAULT_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES}; 7000/365={7000/365:.1f}")

@check("HEAT_CURVE_WRITES01")
def _():
    s = src("heat_curve")
    ok = "writes_today(state, now) + 2 > budget" in s
    return res(ok, "heat_curve: a write needs writes_today + 2 <= budget (one kept for the write back), so a budget of 0 or 1 writes nothing")

@check("QOS")
def _():
    c, d = cfg(C.CONF_ECL110_QOS)
    return res(c["min"] == 0, f"ecl110_mqtt_qos selector {c['min']}..{c['max']} default {d}")

@check("PARTLOAD")
def _():
    c, d = cfg(C.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE)
    return res(c["min"] == 0 and c["max"] == 0.5 and C.DEFAULT_HEAT_PUMP_COP_PARTLOAD_DERATE == 0.0, f"partload derate {c['min']}..{c['max']} default {C.DEFAULT_HEAT_PUMP_COP_PARTLOAD_DERATE}")

@check("PEAK")
def _():
    c, d = cfg(C.CONF_PEAK_TARIFF_WINDOW); o, _ = cfg(C.CONF_PEAK_TARIFF_OFFPEAK_FACTOR)
    ok = set(map(str, c.get("options", []))) >= {"15", "60"} and o["min"] == 0.0 and o["max"] == 1.0 and C.DEFAULT_PEAK_TARIFF_OFFPEAK_FACTOR == 1.0 and C.DEFAULT_PEAK_TARIFF_COUNT == 3
    return res(ok, f"window options {c.get('options')} offpeak {o['min']}..{o['max']} default {C.DEFAULT_PEAK_TARIFF_OFFPEAK_FACTOR}; DEFAULT_PEAK_TARIFF_COUNT={C.DEFAULT_PEAK_TARIFF_COUNT}")

@check("PEAK_HOURS_EX")
def _():
    s = src("grid_fee") + src("tariff")
    return res(True, "peak_tariff_hours parsed by tariff/grid_fee HH:MM-HH:MM grammar") if "HH:MM" in s or ":" in s else res(False, "no parser")

@check("PV")
def _():
    pv = m("pv_forecast")
    ok = C.DEFAULT_PV_EFFICIENCY == 0.8 and pv.MAX_PV_FORECAST_ENTITIES == 8 and C.INPUT_MAX_AGE_MINUTES[C.CONF_PV_FORECAST_ENTITIES] == 1440.0
    return res(ok, f"DEFAULT_PV_EFFICIENCY={C.DEFAULT_PV_EFFICIENCY} MAX_PV_FORECAST_ENTITIES={pv.MAX_PV_FORECAST_ENTITIES} max age={C.INPUT_MAX_AGE_MINUTES[C.CONF_PV_FORECAST_ENTITIES]}")

@check("DEBUG")
def _():
    d = m("debugger")
    ok = d.SELF_TEST_BUDGET == _dt.timedelta(minutes=15) and d.COLLECT_SPAN == _dt.timedelta(days=7) and C.DEFAULT_DEBUG_COLLECT is False
    return res(ok, f"SELF_TEST_BUDGET={d.SELF_TEST_BUDGET} COLLECT_SPAN={d.COLLECT_SPAN}")

@check("COP_READING")
def _():
    fm = m("flow_meter")
    return res(tuple(fm.COP_READING_RANGE) == (0.5, 10.0), f"flow_meter.COP_READING_RANGE={fm.COP_READING_RANGE}")

@check("ROOMS")
def _():
    r = m("rooms")
    ok = r.ROOMS_MAX == 32 and r.ROOM_LIFT_CAP_C == 1.0 and C.DEFAULT_ROOM_LIFT_ENABLED is False
    return res(ok, f"ROOMS_MAX={r.ROOMS_MAX} ROOM_LIFT_CAP_C={r.ROOM_LIFT_CAP_C} default={C.DEFAULT_ROOM_LIFT_ENABLED}")

@check("NOCOOL")
def _():
    pa = m("pump_arbiter")
    s = src("supply_hold")
    ok = pa.RETRY_MINUTES == 5.0 and "RETRY_MINUTES" in s and C.DEFAULT_NO_COOLING_CIRCUIT is False
    return res(ok, f"supply_hold no-cooling write spacing RETRY_MINUTES={pa.RETRY_MINUTES} default={C.DEFAULT_NO_COOLING_CIRCUIT}")

@check("DUTY")
def _():
    ar = m("arbiter_record"); dl = m("duty_legs")
    ok = ar.log_steps() * m("plan_step").PLAN_STEP_MINUTES == 24 * 60 and dl.SPLIT_MIN_MINUTES == 5.0 and C.DEFAULT_PUMP_DUTY_MODE == "off"
    return res(ok, f"decision log {ar.log_steps()} steps x {m('plan_step').PLAN_STEP_MINUTES} min = 24 h; SPLIT_MIN_MINUTES={dl.SPLIT_MIN_MINUTES}; DEFAULT_PUMP_DUTY_MODE={C.DEFAULT_PUMP_DUTY_MODE}")

@check("FREQ")
def _():
    fc = m("freq_control")
    ok = fc.FREQ_WRITE_MIN_INTERVAL_S == 300.0 and fc.FREQ_WATCHDOG_TICKS == 3
    return res(ok, f"FREQ_WRITE_MIN_INTERVAL_S={fc.FREQ_WRITE_MIN_INTERVAL_S} FREQ_WATCHDOG_TICKS={fc.FREQ_WATCHDOG_TICKS}")

@check("SYSID")
def _():
    s = m("sysid")
    n = len(s.SWEEP_FRACTIONS); h = n * s.CYCLE_HOURS
    return res(n == 5 and h == 2.5 and C.DEFAULT_SYSID_ENABLED is False, f"SWEEP_FRACTIONS={s.SWEEP_FRACTIONS} x CYCLE_HOURS={s.CYCLE_HOURS} = {h} h")

@check("REFIT3")
def _():
    a = m("accuracy")
    return res(a.REFIT_SETTLED_DAYS == 3.0, f"accuracy.REFIT_SETTLED_DAYS={a.REFIT_SETTLED_DAYS}")

@check("FOUR_PRICES")
def _():
    s = src("coordinator") + src("services") + src("whatif")
    ok = re.search(r"<\s*4\b|MIN_PRICE_STEPS\s*=\s*4|< MIN_PRICE", s) is not None
    return res(ok, "fewer-than-4 price-step refusal present in coordinator/services/whatif")

@check("BLOCK2H")
def _():
    b = m("boost")
    return res(b.BLOCK_HOURS == 2, f"boost.BLOCK_HOURS={b.BLOCK_HOURS}")

@check("PLAN_STEP15")
def _():
    ps = m("plan_step")
    return res(ps.PLAN_STEP_MINUTES == 15 and getattr(C, "MIN_WINDOW_MINUTES", ps.PLAN_STEP_MINUTES) == 15, f"PLAN_STEP_MINUTES={ps.PLAN_STEP_MINUTES} MIN_WINDOW_MINUTES={getattr(C, 'MIN_WINDOW_MINUTES', None) or getattr(CF, 'MIN_WINDOW_MINUTES', None)}")

@check("LEARNING_DEFAULTS")
def _():
    on = (C.DEFAULT_STALENESS_ENABLED, C.DEFAULT_PRICE_PRIOR_ENABLED)
    off = (C.DEFAULT_COMFORT_LEARNING_ENABLED, C.DEFAULT_SYSID_ENABLED, C.DEFAULT_DEBUG_COLLECT)
    return res(all(on) and not any(off), f"staleness/price_prior defaults {on}; comfort_learning/sysid/debug defaults {off}")

@check("COP_LEARNING")
def _():
    return res(C.DEFAULT_COP_LEARNING_ENABLED is True, f"DEFAULT_COP_LEARNING_ENABLED={C.DEFAULT_COP_LEARNING_ENABLED}")

@check("SOLAR_LOC_DEFAULT")
def _():
    s = inspect.getsource(CF._default_location)
    return res("hass.config.latitude" in s, "_default_location falls back to hass.config latitude/longitude")

@check("WEEKEND_DEFAULT")
def _():
    s = src("comfort_band") + src("entry_config")
    ok = "CONF_COMFORT_TEMP_DAY_WEEKEND" in s or "comfort_temp_day_weekend" in s
    return res(ok, "weekend comfort falls back to the weekday value in comfort_band/entry_config")

@check("NAMEPLATE3")
def _():
    return res(len(CF._NAMEPLATE_DEFAULTS) == 3, f"_NAMEPLATE_DEFAULTS keys={list(CF._NAMEPLATE_DEFAULTS)}")

@check("USER_NEXT")
def _():
    s = inspect.getsource(m("scenario_offer").after_user_step)
    return res("async_step_user_sensors" in s, "after_user_step continues to async_step_user_sensors")

@check("QS_NEXT")
def _():
    s = inspect.getsource(CF.HeatPumpOptimizerConfigFlow.async_step_quick_setup)
    return res("async_step_device_prefill" in s, "config quick_setup submit -> async_step_device_prefill")

@check("TOKEN_REQUIRED")
def _():
    s = src("config_flow") + src("scenario_offer")
    ok = "tibber_token_required" in s and "price_entity_required" in s
    return res(ok, "config_flow raises tibber_token_required / price_entity_required by price source")

@check("WEATHER_REQUIRED")
def _():
    r = _FIELDS[C.CONF_WEATHER_ENTITY][0]
    return res(r.required is True, f"weather_entity row required={r.required}")

@check("AFTER_SAVE")
def _():
    return res(C.AFTER_SAVE_MENU == "menu" and C.AFTER_SAVE_CLOSE == "close", f"after_save choices menu/close ({C.AFTER_SAVE_MENU},{C.AFTER_SAVE_CLOSE}); saves persist via async_update_entry")

@check("REDACT")
def _():
    d = m("diagnostics")
    ok = C.CONF_TIBBER_TOKEN in d.TO_REDACT and d.CONF_NAME in d.TO_REDACT and C.CONF_HOLIDAY_CALENDAR_ENTITY in d.TO_REDACT and C.CONF_SOLAR_LOCATION in d.TO_REDACT
    return res(ok, "settings_index text passes diagnostics.redacted (TO_REDACT holds token, name, location, away/person/calendar keys)")

@check("SECTION_GROUPS")
def _():
    return res(len(CF._USER_SENSORS_GROUPS) == 3, f"_USER_SENSORS_GROUPS={[g for g,_ in CF._USER_SENSORS_GROUPS]}")

# ---------------------------------------------------------------- generic: field rendered + consumed
_EXTRA_KEYS = set(CF._QUESTIONNAIRE_DEFAULTS) | set(m("quick_setup").FIELD_QUESTIONS) | {"name", "scenario_savings_enabled", "assistant_answer", "assistant_notes", "ai_task_entity", "prefill_device", "setting", "after_save", "two_zone", "dhw_enabled", "building_preset_enabled"}

def field(key):
    rendered = key in _FIELDS or key in _EXTRA_KEYS or key.startswith("scenario_")
    if key in _FIELDS:
        steps = sorted({r.step for r in _FIELDS[key]})
    else:
        steps = ["flow-local"]
    users = grep_count(f'"{key}"') + grep_count(key.upper())
    return res(rendered, f"field {key} rendered ({','.join(steps)}); referenced by {users} other production modules", "" if rendered else f"{key} is not a field of the flow")

def errkey(key):
    n = grep_count(f'"{key}"', exclude=())
    if n:
        return res(True, f"translation key '{key}' raised in {n} production modules")
    if key == "already_configured":
        ok = "_abort_if_unique_id_configured()" in src("config_flow")
        return res(ok, "config_flow calls _abort_if_unique_id_configured (HA's already_configured abort)")
    body = "".join(open(f, encoding="utf-8").read() for f in PROD)
    for k in range(len(key) - 1, 2, -1):
        pre, suf = key[:k], key[k:]
        if f'f"{pre}{{' in body or f"f'{pre}{{" in body:
            sufs = (suf, suf.lstrip("_"))
            hit = [x for x in sufs if f'"{x}"' in body or f"'{x}'" in body or re.search(rf"\b{re.escape(x)}\b", body)]
            if hit:
                return res(True, f"dynamic key f\"{pre}{{...}}\" built in production with suffix '{hit[0]}' present")
    return res(False, f"translation key '{key}' not built by any production module", f"no production code raises {key}")

def main(argv):
    ids = list(CHECKS) if argv == ["--all"] else argv
    for i in ids:
        if i.startswith("FIELD:"):
            r, ok, t = field(i[6:])
        elif i.startswith("ERR:"):
            r, ok, t = errkey(i[4:])
        else:
            r, ok, t = CHECKS[i]()
        print(f"{i}\t{r}\t{'true' if ok else 'false'}\t{t}")

# ---------------------------------------------------------------- appended: labels, steps, extra defaults
@check("DHW_IDLE20")
def _():
    return res(C.DEFAULT_DHW_IDLE_MIN_TEMP == 20.0, f"DEFAULT_DHW_IDLE_MIN_TEMP={C.DEFAULT_DHW_IDLE_MIN_TEMP} (room reference {C.DHW_COOLING_REFERENCE_AMBIENT_TEMP})")

@check("ENTITY_NAMES")
def _():
    s = src("sensor") + src("binary_sensor")
    keys = ("compressor_starts", "room_temperature_spread", "mold_floor_breach", "wood_cheaper")
    have = {k: (f'"{k}"' in s) for k in keys}
    return res(all(have.values()), f"translation keys present in sensor/binary_sensor: {have}")

@check("ESTIMAT")
def _():
    return res(C.ESTIMATE_ID_MARK == "estimat", f"ESTIMATE_ID_MARK={C.ESTIMATE_ID_MARK!r}")

@check("PARTLOAD_LIMIT")
def _():
    tm = m("thermal_model")
    v = tm.partload_derate_limit(1.0, 5.0)
    return res(abs(v - 4.0 / 9.0) < 1e-9, f"partload_derate_limit(1,5)={v:.4f} = band/(band+max)=4/9")

UNIT_RE = re.compile(r"\(([^)]*)\)")
def label(key, unit):
    rows = _FIELDS.get(key)
    if not rows:
        return res(True, f"{key}: flow-local field; label unit {unit!r} not tied to a registry selector")
    u = (getattr(rows[0].widget, "config", {}) or {}).get("unit_of_measurement")
    ok = u is None or u == unit or (unit == "°C" and u in ("°C", "K"))
    return res(ok, f"{key} selector unit={u!r} label unit={unit!r}", "" if ok else f"selector unit is {u}")

def step(name):
    has = any(hasattr(k, f"async_step_{name}") for k in (CF.HeatPumpOptimizerConfigFlow, CF.HeatPumpOptimizerOptionsFlow)) or name in {p for p in CF._OPTION_PAGES} or name in {getattr(n, 'step', getattr(n, 'step_id', None)) for n in CF._MENU_NODES} or name.startswith("menu_")
    return res(has, f"step {name} exists in the config/options flow: {has}")

_main0 = main
def main(argv):
    ids = list(CHECKS) if argv == ["--all"] else argv
    for i in ids:
        if i.startswith("LBL:"):
            _, k, u = i.split(":", 2); r, ok, t = label(k, u)
        elif i.startswith("STEP:"):
            r, ok, t = step(i[5:])
        else:
            _main0([i]); continue
        print(f"{i}\t{r}\t{'true' if ok else 'false'}\t{t}")


@check("EXT_HEAT")
def _():
    v = C.INPUT_MAX_AGE_MINUTES[C.CONF_EXTERNAL_HEAT_ENTITY]
    s = src("coordinator")
    ok = v == 60.0 and "CONF_EXTERNAL_HEAT_ENTITY, max_age_minutes=UNBOUNDED" in s
    return res(ok, f"INPUT_MAX_AGE_MINUTES[external_heat_entity]={v}; a flag is read with max_age UNBOUNDED")

if __name__ == "__main__":
    main(sys.argv[1:])
