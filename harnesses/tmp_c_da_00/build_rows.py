"""Build rows_c_da_00.tsv: classify each da.json unit by its aligned en.json sentence and key path,
run the assigned check from checks.py in-process, and write one ledger row per unit.
Run from the worktree root: PYTHONPATH=tests/hastub python3 build_rows.py"""
import io, json, re, sys, contextlib
sys.path.insert(0, "tools/audit")
import text_ledger as tl
T = "/tmp/claude-0/-home-user-heatpump-optimizer/ed959517-1161-575d-9126-fa658abe91b9/scratchpad/tmp_c_da_00"
sys.path.insert(0, T)
import checks
CMD = f"PYTHONPATH=tests/hastub python3 {T}/checks.py "

units = [l.rstrip("\n").split("\t") for l in open(f"{T}/../ledger/c_da_00", encoding="utf-8")]
mp = json.load(open(f"{T}/map.json"))[:len(units)]
assert [u[0] for u in units] == [x["unit"] for x in mp]

PH = re.compile(r"\{[^}]*\}")
NUMERIC_KEY = {
    "weather_entity": "HORIZON24", "scenario_currency_factor": "SCEN_CURRENCY", "min_temperature": "FLOORBAND",
    "heat_pump_cop_nominal": "COP_RANGE", "house_thermal_mass": "PRESET_MASS", "house_heat_loss_coefficient": "UA_ARITH",
    "slab_thermal_mass": "PRESET_SLAB", "slab_heat_transfer": "PRESET_SLAB", "comfort_weight": "COMFORT_WEIGHT",
    "radiator_power_fraction": "ZONE_FRACTIONS", "upper_floor_area_ratio": "ZONE_FRACTIONS", "solar_orientation_factor": "ZONE_FRACTIONS",
    "solar_heat_gain_coefficient": "SHGC", "buffer_tank_volume": "BUFFER_STORE100", "dhw_windows": "DHW_GRAMMAR",
    "dhw_min_temperature": "DHW_MIN45", "dhw_cooling_rate": "DHW_COOL_REF", "rain_heat_loss_multiplier": "RAIN1",
    "floor_return_temp_entity": "FLOOR_RETURN12", "heat_pump_fault_entity": "FAULT10", "buffer_tank": "QS500",
    "wood_tank_top_entity": "WOOD_TANK", "silent_mode_power_fraction": "SILENT_UNCAPPED", "assistant_answer": "ASSIST12",
    "price_vat": "PRICE_VAT", "space_setpoint_unit": "FLOW_SETPOINT", "flow_min_lift_k": "FLOW_SETPOINT", "flow_heat_c": "FLOW_SETPOINT",
    "frost_hold": "FROST", "frost_hold_below_c": "FROST", "space_setpoint_power_feedback": "FEEDBACK",
    "mold_guard_enabled": "MOLD", "thermal_bridge_frsi": "MOLD", "flow_curve_cop_enabled": "FLOW_CURVE", "mixing_valve_target": "MIX_TARGET0",
    "mixing_valve_write_target_kind": "FLOW_SETPOINT", "tank_room_temperature": "TANK_ROOM20", "dhw_combi_tank_enabled": "COMBI_GATE",
    "dhw_combi_tank_type": "COMBI", "combi_dhw_effectiveness": "COMBI", "combi_potable_volume_l": "COMBI", "dhw_combi_legionella_force": "COMBI",
    "wood_furnace_enabled": "WOOD500", "wood_packing": "WOOD_LOOSE", "wood_type": "WOOD_LOOSE", "hybrid_source_capacity_kw": "HYBRID",
    "hybrid_source_hold_temp": "HYBRID", "hybrid_source_design_spread": "HYBRID", "compressor_cycling_cost": "WEAR",
    "compressor_replacement_cost": "WEAR", "confidence_margins_enabled": "CONF_MARGIN", "price_risk_lambda": "RISK0",
    "price_tiles_enabled": "TILES", "ecl110_mqtt_qos": "QOS", "heat_curve_offset_band_k": "HEAT_CURVE", "heat_curve_persistent_band_k": "HEAT_CURVE",
    "heat_curve_persistent_writes_per_day": "HEAT_CURVE", "heat_curve_persistent_min_dwell_minutes": "HEAT_CURVE",
    "heat_pump_cop_partload_derate": "PARTLOAD", "peak_tariff_window_minutes": "PEAK", "peak_tariff_hours": "PEAK_HOURS_EX",
    "peak_tariff_offpeak_factor": "PEAK", "pv_system_efficiency": "PV", "pv_forecast_entities": "PV", "debug_collect_enabled": "DEBUG",
    "heat_pump_cop_entity": "COP_READING", "room_temperature_entities": "ROOMS", "room_lift_enabled": "ROOMS", "no_cooling_circuit": "NOCOOL",
    "pump_duty_mode": "DUTY", "freq_control_mode": "FREQ", "system_identification_enabled": "SYSID", "dhw_idle_min_temperature": "DHW_IDLE20",
    "cop_learning_enabled": "COP_LEARNING", "solar_location": "SOLAR_LOC_DEFAULT", "comfort_temp_day_weekend": "WEEKEND_DEFAULT",
    "comfort_temp_night_weekend": "WEEKEND_DEFAULT", "after_save": "AFTER_SAVE", "heat_pump_power_source": "ESTIMAT",
    "heat_pump_thermal_power_source": "ESTIMAT", "heat_pump_cop_source": "ESTIMAT",
    # device_prefill page: registers
}
PREFILL_KEYS = {"dhw_setpoint", "dhw_min_temperature", "dhw_windows", "dhw_legionella_temperature", "dhw_legionella_interval_days",
                "silent_mode_windows", "space_setpoint_unit", "heat_pump_max_power", "mixing_valve_write_target_kind"}
ERR_KEY = {"assistant_too_many": "ASSIST12", "assistant_bad_format": "HPO_SUGGEST", "assistant_ai_task_failed": "AI60",
           "dhw_min_too_close": "DHW_GAP5", "scenario_currency_mismatch": "SCEN_CURRENCY", "windows_invalid_minute": "WINDOW_ERRORS",
           "windows_invalid_hour": "WINDOW_ERRORS", "windows_selector_without_range": "DHW_GRAMMAR", "invalid_dhw_windows": "DHW_GRAMMAR",
           "manual_plan_invalid_expires_at": "ISO8601", "manual_plan_invalid_datetime": "ISO8601", "simulate_plan_wood_fuel_not_ready": "WOOD_EFF",
           "silent_mode_fraction_uncapped": "SILENT_UNCAPPED", "dhw_window_too_short": "PLAN_STEP15", "silent_mode_window_too_short": "PLAN_STEP15",
           "run_optimization_no_prices": "FOUR_PRICES", "simulate_plan_no_prices": "FOUR_PRICES", "block_length_needs_all": "BLOCK2H",
           "restore_learned_snapshot_no_refit": "REFIT3", "tibber_token_required": "TOKEN_REQUIRED", "price_entity_required": "TOKEN_REQUIRED"}
# step descriptions: (step, en-sentence substring) -> check; others of a step description fall to STEP:<step>
DESC = [("user", "Tibber token is required", "TOKEN_REQUIRED"), ("user", "next screen", "USER_NEXT"),
        ("building_extras", "Three numbers", "NAMEPLATE3"), ("quick_setup", "next screen offers", "QS_NEXT"),
        ("device_prefill", "Backup heater type", "BACKUP7"), ("entities", "Only the weather forecast", "WEATHER_REQUIRED"),
        ("learning", "on by default", "LEARNING_DEFAULTS"), ("all_settings", "hidden", "REDACT"),
        ("user_sensors", "Every sensor here is optional", "SECTION_GROUPS")]
SENT_CHECK = [("Compressor Starts sensor", "ENTITY_NAMES"), ("Room Temperature Spread sensor", "ENTITY_NAMES"),
              ("Mold Floor Breach binary sensor", "ENTITY_NAMES"), ("Wood Cheaper Than Heat Pump sensor", "ENTITY_NAMES"),
              ("band / (band + max power)", "PARTLOAD_LIMIT"), ("trusted for an hour", "EXT_HEAT"), ('contains "estimat"', "ESTIMAT")]
NO_CLAIM_EN = re.compile(r"^(This is experimental software|Radiators respond|Heavy materials|Construction era|A crawl space|A heated slab is|"
    r"A dead battery|Every time you override|Most Swedish|Many Swedish|Hourly for most|Tomorrow's prices|A week away|If you have solar|"
    r"Costs that are not|The trade-off|Note that many pumps|A cloud integration|On a local|Larger heat flows|Missing a fire|Whether |"
    r"Everything between sunlight|What you are paid|Take this from|Take the value|Check the data sheet|Check it at|Check your invoice|"
    r"Ask the assistant|Try again|Suggestions may be wrong|Describe the building|How warm you want|The gap between|Tell the optimizer|"
    r"Pick what you want|Pick it and submit|Pick a setting|Type a word|Select the block|Choose|Raise this|Raise it|Leave as-is|"
    r"Do not use the heat pump|Prefer it wherever|Keep 20|Turn off only|Turn on only|Lower it|Configure your house|Default values work|"
    r"Adjust if needed|Questions a homeowner|The optimizer needs a thermal model|Most people should|Enter values directly|"
    r"Everything is scaled|The coldest spot|"
    r"Low enough to save|Paste the assistant|Copy the prompt|Free text|"
    r"A larger tank|"
    r"Use this instead|"
    r"Most |Some newer|For example \"Nov|To measure|Example:|Two tanks in one shell|Point the buffer|Enter the tank|A station's)")

def en_sentence(x):
    es, ds = tl.sentences(x["en_leaf"]), tl.sentences(x["da_leaf"])
    return es[x["i"]] if len(es) == len(ds) else " ".join(x["en_leaf"].split()), len(es) == len(ds)

def classify(x):
    p = x["path"].split("/")
    en, aligned = en_sentence(x)
    has_num = bool(re.search(r"\d", PH.sub("", x["sent"])))
    last = p[-1]
    if last in ("title", "name") or "menu_options" in p:
        return None
    if len(p) >= 2 and p[-2] == "data":
        u = checks.UNIT_RE.findall(en)
        unit = next((t.split(",")[0].strip() for t in u if re.match(r"^(kW|kWh|°C|K|m²|L|min|h|%|kWh/°C|kW/°C|W/m²|Hz)\b", t.strip())), None)
        return f"LBL:{last}:{unit}" if unit else None
    if p[0] == "exceptions" or p[1] in ("error", "abort"):
        key = p[1] if p[0] == "exceptions" else p[2]
        if NO_CLAIM_EN.match(en) and not has_num:
            return None
        return ERR_KEY.get(key, f"ERR:{key}")
    for needle, chk in SENT_CHECK:
        if needle in en:
            return chk
    if NO_CLAIM_EN.match(en) and not has_num and "default" not in en.lower():
        return None
    if en.startswith("Litres."):
        return f"LBL:{last}:L"
    if en.startswith("Square metres"):
        return f"LBL:{last}:m²"
    if last == "description":
        st = p[2]
        for s, needle, chk in DESC:
            if s == st and needle in en:
                return chk
        return f"STEP:{st}"
    # data_description
    if p[2] == "device_prefill" and last in PREFILL_KEYS:
        return "PREFILL_REGS"
    if (has_num or "default" in en.lower()) and last in NUMERIC_KEY:
        return NUMERIC_KEY[last]
    if has_num and last in ("space_setpoint_low_limit_entity", "space_setpoint_high_limit_entity"):
        return None  # Luxtronik input numbers: a third-party register map, nothing here decides them
    return f"FIELD:{last}"

cache = {}
def run(chk):
    if chk not in cache:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            checks.main([chk])
        line = buf.getvalue().strip().split("\n")[-1].split("\t")
        cache[chk] = (line[1], line[2], line[3] if len(line) > 3 else "")
    return cache[chk]

out = []
stats = {}
for u, x in zip(units, mp):
    chk = classify(x)
    if chk is None:
        out.append([u[0], u[1], "no-claim", "", "", "-", ""]); stats["-"] = stats.get("-", 0) + 1
        continue
    r, v, t = run(chk)
    r = r.replace("\t", " ")[:300]
    out.append([u[0], u[1], "claim", CMD + chk, r, v, t]); stats[v] = stats.get(v, 0) + 1
with open(f"{T}/../ledger/rows_c_da_00.tsv", "w", encoding="utf-8") as f:
    for row in out:
        f.write("\t".join(c.replace("\t", " ").replace("\n", " ") for c in row) + "\n")
print("rows", len(out), stats)
print("checks", len(cache), {k: v[1] for k, v in cache.items() if v[1] != "true"})
