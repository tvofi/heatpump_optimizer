#!/usr/bin/env python3
"""Ledger checker for chunk c_de_00 (de.json first half). Run from the worktree root:
  PYTHONPATH=.:tests/hastub:<this dir> python3 rows.py --unit N   (one unit, prints result/verdict)
  ... rows.py --all OUT.tsv                                          (every unit -> ledger rows)
Each unit is mapped to its JSON key path; checks read production code: config_flow._OPTION_FIELDS
(required/default/range/unit), EntryConfig.from_mapping({}) defaults, module constants, and the
translation keys the code raises/sets. Numbers are also compared with en.json at the same key."""
import json, re, sys, os, glob, importlib
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); S = os.path.dirname(HERE)
sys.path.insert(0, 'tools/audit'); import text_ledger as tl
import facts as F
P = 'custom_components/heatpump_optimizer/'
MAP = {r['uid']: r for r in json.load(open(HERE + '/map.json'))}
IDS = [l.split('\t')[0] for l in open(S + '/ledger/c_de_00')]
PY = {f: open(f).read() for f in glob.glob(P + '*.py')}
ALLPY = '\n'.join(PY.values())
DE = json.load(open(P + 'translations/de.json'))
def M(name): return importlib.import_module('custom_components.heatpump_optimizer.' + name)
C = M('const')
def row(key, attr): return [r[attr] for r in F.ROWS.get(key, [])]
FAMILIES = ('windows_', 'comfort_band_', 'manual_plan_', 'system_identification_not_armed_', 'tibber_fetch_failed_',
            'quiet_windows_overlap_', 'simulate_plan_', 'pump_mode_unreadable_')
def used(key):  # a translation key the code names as a quoted literal, or an f-string family + a quoted suffix literal
    n = len(re.findall(r'["\']' + re.escape(key) + r'["\']', ALLPY))
    if n: return n
    if key == 'already_configured': return ALLPY.count('_abort_if_unique_id_configured(')
    for f in FAMILIES:
        if key.startswith(f) and re.search(re.escape('f"' + f.rstrip('_')), ALLPY):
            suf = key[len(f):]
            return len(re.findall(r'["\']' + re.escape(suf) + r'["\']', ALLPY))
    return 0
def nums_de(t):
    t = re.sub(r'(?<=\d)\.(?=\d{3}\b)', '', t); t = re.sub(r'(?<=\d),(?=\d)', '.', t)
    return Counter(re.findall(r'\d+(?:\.\d+)?', t))
def nums_en(t):
    t = re.sub(r'(?<=\d),(?=\d{3}\b)', '', t); return Counter(re.findall(r'\d+(?:\.\d+)?', t))
EX = M('optimizer').OptimizationConfig
# ---- numeric / specific facts: unit index -> (expression over production code, expected value) ----
SPEC = {
 23: ("EX.horizon_hours", 24.0), 743: ("EX.horizon_hours", 24.0),
 56: ("'self.min_temp - 0.5' in PY[P+'optimizer.py']", True), 842: ("'self.min_temp - 0.5' in PY[P+'optimizer.py']", True),
 57: ("(C.ECONOMY_MIN_TEMP_WIDENING, C.OPEN_WINDOW_RELAX_C, C.ECONOMY_ABSOLUTE_FLOOR)", (1.5, 1.0, 15.0)),
 843: ("(C.ECONOMY_MIN_TEMP_WIDENING, C.OPEN_WINDOW_RELAX_C, C.ECONOMY_ABSOLUTE_FLOOR)", (1.5, 1.0, 15.0)),
 173: ("C.BUFFER_STORE_MIN_VOLUME", 100.0), 998: ("C.BUFFER_STORE_MIN_VOLUME", 100.0),
 275: ("M('slab_seed').SLAB_SEED_MAX_ABOVE_ROOM_K", 12.0), 344: ("M('slab_seed').SLAB_SEED_MAX_ABOVE_ROOM_K", 12.0),
 822: ("M('slab_seed').SLAB_SEED_MAX_ABOVE_ROOM_K", 12.0),
 303: ("(M('fault_hold').FAULT_HOLD_AFTER.total_seconds()/60, F.EDEF['fault_hold'])", (10.0, True)),
 354: ("(M('fault_hold').FAULT_HOLD_AFTER.total_seconds()/60, F.EDEF['fault_hold'])", (10.0, True)),
 475: ("(M('fault_hold').FAULT_HOLD_AFTER.total_seconds()/60, F.EDEF['fault_hold'])", (10.0, True)),
 397: ("(F.EDEF['buffer_tank_volume'], C.BUFFER_STORE_MIN_VOLUME <= 500)", (35.0, True)),
 1419: ("(F.EDEF['buffer_tank_volume'], C.BUFFER_STORE_MIN_VOLUME <= 500)", (35.0, True)),
 407: ("C.WOOD_TANK_MIN_MARGIN", 2.0), 1070: ("C.WOOD_TANK_MIN_MARGIN", 2.0), 1429: ("C.WOOD_TANK_MIN_MARGIN", 2.0),
 484: ("(M('assistant').ANSWER_FORMAT_VERSION, M('assistant')._MAX_SUGGESTIONS)", ('hpo-suggest/1', 12)),
 534: ("M('assistant').ANSWER_FORMAT_VERSION", 'hpo-suggest/1'), 627: ("M('assistant').ANSWER_FORMAT_VERSION", 'hpo-suggest/1'),
 536: ("M('assistant')._MAX_SUGGESTIONS", 12), 537: ("M('assistant')._MAX_SUGGESTIONS", 12),
 629: ("M('assistant')._MAX_SUGGESTIONS", 12), 630: ("M('assistant')._MAX_SUGGESTIONS", 12),
 540: ("M('assistant_flow').AI_TASK_TIMEOUT_SECONDS", 60), 634: ("M('assistant_flow').AI_TASK_TIMEOUT_SECONDS", 60),
 514: ("C.DHW_MIN_TEMP_SETPOINT_MARGIN", 5.0),
 595: ("'10.0 <= eff <= 95.0' in PY[P+'wood_fuel.py']", True),
 737: ("F.EDEF['price_vat']", 1.0),
 779: ("(row('flow_heat_c','min'), M('pump_arbiter').RETURN_SUPPLY_OFFSET_K)", ([30.0], 5.0)),
 780: ("(row('flow_heat_c','max'), F.EDEF['flow_heat_c'])", ([70.0], 55.0)),
 777: ("F.EDEF['flow_heat_c']", 55.0), 774: ("F.EDEF['flow_min_lift_k']", 5.0),
 768: ("M('pump_arbiter').RETURN_SUPPLY_OFFSET_K", 5.0),
 782: ("M('frost_hold').CLEAR_K", 1.0), 787: ("(F.EDEF['frost_hold_below_c'], row('frost_hold_below_c','default'))", (2.0, [2.0])),
 981: ("(M('flow_lift').FLOW_BIAS_CLAMP_K, M('flow_lift').FLOW_SUPPLY_MAX_C)", (15.0, 75.0)),
 985: ("F.EDEF['mixing_valve_target']", 0.0),
 1003: ("F.EDEF['tank_room_temperature']", 20.0),
 1014: ("C.BUFFER_STORE_MIN_VOLUME", 100.0),
 1021: ("(row('combi_dhw_effectiveness','min'), row('combi_dhw_effectiveness','max'))", ([0.1], [1.0])),
 1022: ("F.EDEF['combi_dhw_effectiveness']", 0.85),
 1027: ("row('dhw_combi_legionella_force','default')", [False]),
 1161: ("F.EDEF['comfort_weight']", 5.0), 139: ("F.EDEF['comfort_weight']", 5.0),
 1171: ("F.EDEF['compressor_cycling_cost']", 0.0), 1175: ("F.EDEF['compressor_replacement_cost']", 0.0),
 1183: ("C.CONFIDENCE_MARGIN_CAP_C", 0.8),
 1186: ("F.EDEF['price_risk_lambda']", 0.0),
 1187: ("(M('price_tiles').HORIZON_DAYS, M('price_tiles').TILE_NAMES)", (30, ('target_minus_1', 'target_plus_1', 'power_cap_75'))),
 1225: ("F.EDEF['heat_curve_offset_band_k']", 3.0), 1227: ("F.EDEF['heat_curve_persistent_band_k']", 3.0),
 1229: ("F.EDEF['heat_curve_persistent_writes_per_day']", 12.0),
 1232: ("F.EDEF['heat_curve_persistent_min_dwell_minutes']", 60.0),
 1351: ("F.EDEF['peak_tariff_offpeak_factor']", 1.0),
 1368: ("F.EDEF['pv_system_efficiency']", 0.8),
 1378: ("M('pv_forecast').MAX_PV_FORECAST_ENTITIES", 8),
 1379: ("C.INPUT_MAX_AGE_MINUTES[C.CONF_PV_FORECAST_ENTITIES]", 1440.0),
 1469: ("M('debugger').SELF_TEST_BUDGET.total_seconds()/60", 15.0),
 1576: ("M('rooms').ROOMS_MAX", 32), 1579: ("M('rooms').ROOM_LIFT_CAP_C", 1.0),
 1618: ("M('duty_legs').SPLIT_MIN_MINUTES", 5.0),
 1612: ("M('pump_arbiter').RETRY_MINUTES", 5.0),
 893: ("F.EDEF['thermal_bridge_frsi']", 0.75),
 1093: ("'hybrid_source_capacity_kw' in F.ROWS", True),
}

SPEC.update({
 454: ("(hex(404), 'CONF_DHW_SETPOINT: _scaled(snap, 404)' in PY[P+'modbus_prefill.py'], 404 in M('modbus_prefill')._TENTHS)", ('0x194', True, True)),
 455: ("(hex(406), 'CONF_DHW_MIN_TEMP: _scaled(snap, 406)' in PY[P+'modbus_prefill.py'], 406 in M('modbus_prefill')._TENTHS)", ('0x196', True, True)),
 458: ("(hex(405), 'CONF_DHW_LEGIONELLA_TEMP: _scaled(snap, 405)' in PY[P+'modbus_prefill.py'], 405 in M('modbus_prefill')._TENTHS)", ('0x195', True, True)),
 456: ("(hex(712), hex(713), 'CONF_DHW_WINDOWS: _window(snap, 712, 713) if schedule else None' in PY[P+'modbus_prefill.py'], 'divmod(raw, 256)' in PY[P+'modbus_prefill.py'])", ('0x2c8', '0x2c9', True, True)),
 459: ("(hex(714), 'float(7 // days)' in PY[P+'modbus_prefill.py'])", ('0x2ca', True)),
 460: ("(hex(518), hex(519), 'CONF_SILENT_MODE_WINDOWS: _window(snap, 518, 519)' in PY[P+'modbus_prefill.py'])", ('0x206', '0x207', True)),
 465: ("(hex(4109), 'CONF_SPACE_SETPOINT_UNIT: WRITE_TARGET_FLOW if water else None' in PY[P+'modbus_prefill.py'])", ('0x100d', True)),
 464: ("'round(capacity / cop, 1)' in PY[P+'modbus_prefill.py']", True),
 466: ("'if water and ThermalParameters.from_config(dict(current)).two_zone_enabled' in PY[P+'modbus_prefill.py']", True),
 408: ("M('external_heat').wood_mean_temperature(60.0, None)", 55.0), 1071: ("M('external_heat').wood_mean_temperature(60.0, None)", 55.0),
 1430: ("M('external_heat').wood_mean_temperature(60.0, None)", 55.0),
 410: ("M('external_heat').wood_mean_temperature(None, 40.0)", None), 1069: ("M('external_heat').wood_mean_temperature(None, 40.0)", None),
 1432: ("M('external_heat').wood_mean_temperature(None, 40.0)", None),
 1065: ("sorted({round(v['loose']/v['packed'], 2) for v in M('wood_fuel').__dict__[[k for k,v in M('wood_fuel').__dict__.items() if isinstance(v, dict) and 'birch' in v][0]].values()})", [0.6]),
 1074: ("row('wood_type','default')", ['mixed']),
 1615: ("(F.EDEF['pump_duty_mode'], row('pump_duty_mode','default'))", ('off', ['off'])),
 1321: ("C.DEFAULT_COP_LEARNING_ENABLED", True),
 977: ("row('flow_curve_cop_enabled','default')", [False]),
 1445: ("sorted((k, d) for k, d in ((r.key, r.default) for r in M('config_flow')._OPTION_FIELDS if r.step == 'learning') if isinstance(d, bool))", [('comfort_learning_enabled', False), ('debug_collect_enabled', False), ('price_prior_enabled', True), ('staleness_watchdog_enabled', True), ('system_identification_enabled', False)]),
 865: ("'cur.get(CONF_COMFORT_TEMP_DAY_WEEKEND, cur.get(CONF_COMFORT_TEMP_DAY, DEFAULT_COMFORT_TEMP_DAY))' in PY[P+'config_flow.py']", True),
 867: ("'cur.get(CONF_COMFORT_TEMP_NIGHT_WEEKEND, cur.get(CONF_COMFORT_TEMP_NIGHT, DEFAULT_COMFORT_TEMP_NIGHT))' in PY[P+'config_flow.py']", True),
 269: ("'CONF_SOLAR_LOCATION: _default_location(hass, {})' in PY[P+'config_flow.py']", True),
 318: ("'CONF_SOLAR_LOCATION: _default_location(hass, {})' in PY[P+'config_flow.py']", True),
 1483: ("'_Computed(lambda cur, hass: _default_location(hass, cur))' in PY[P+'config_flow.py']", True),
 1611: ("row('no_cooling_circuit','default')", [False]),
 1027: ("row('dhw_combi_legionella_force','default')", [False]),
})

SPEC.update({
 735: ("M('price_model').apply_price_adjustments([{'total': 1.0}], 1.25, 0.1)[0]['total']", 1.35),
 736: ("M('price_model').apply_price_adjustments([{'total': 2.0}], 1.25, 0.1)[0]['total']", 2.6),
 55: ("(M('comfort_band').errors({'target_temperature': 24.0, 'max_temperature': 23.0, 'min_temperature': 19.0}, {}), M('comfort_band').errors({'target_temperature': 18.0, 'max_temperature': 23.0, 'min_temperature': 19.0}, {}), M('comfort_band').errors({'target_temperature': 21.0, 'max_temperature': 23.0, 'min_temperature': 19.0}, {}))", ({'max_temperature': 'max_below_target'}, {'min_temperature': 'min_above_target'}, {})),
})
SPEC[848] = SPEC[55]
NOCLAIM2 = {887, 895, 943, 947, 978, 984, 1016, 1017, 1020, 1023, 1024, 1025, 1047, 1048, 1056, 1096, 1135, 1137, 1151, 1160, 1162, 1164, 1182, 1208, 1212, 1214, 1215, 1222, 1235, 1236, 1237, 1247, 1249, 1250, 1251, 1264, 1265, 1268, 1272, 1288, 1292, 1293, 1294, 1296, 1297, 1299, 1301, 1302, 1307, 1309}
FORCE_CLAIM = {12, 13, 16, 61, 63, 184, 210, 236, 266, 282, 293, 339, 348, 400, 402, 784, 802, 817, 839, 841, 890, 896, 911, 915, 982, 1006, 208, 948, 950, 720, 966}

LBL_PDC = DE['options']['step']['entities_pump']['data']['pump_duty_mode']
LBL_SPREAD = DE['entity']['sensor']['room_temperature_spread']['name']
REF = {288: LBL_PDC, 357: LBL_PDC, 783: LBL_PDC, 789: LBL_PDC, 1582: LBL_SPREAD}

CF = P + 'config_flow.py'
_REQ = "('errors[CONF_PRICE_ENTITY] = \"price_entity_required\"' in PY[CF], 'errors[CONF_TIBBER_TOKEN] = \"tibber_token_required\"' in PY[CF], row('tibber_token','required'), row('price_entity','required'))"
for _i in (2, 19, 20, 732, 741, 721):
    SPEC[_i] = (_REQ, (True, True, [False], [False]))
SPEC.update({
 3: ("'async def async_step_user_sensors' in PY[CF]", True),
 201: ("(M('dhw_schedule').parse_weekly_windows('weekdays 06:00-08:30, weekend 08:00-09:30'), M('dhw_schedule').parse_weekly_windows('Mo 05:30-07:00, Tu-Fr 06:00-08:00, Sa,Su 08:00-09:30'))", ([[(6.0, 8.5)]]*5 + [[(8.0, 9.5)]]*2, [[(5.5, 7.0)]] + [[(6.0, 8.0)]]*4 + [[(8.0, 9.5)]]*2)),
 202: ("(M('dhw_schedule').parse_weekly_windows('06:00-08:30'), [tuple(w) for w in M('dhw_schedule').parse_windows('06:00-08:30')])", (None, [(6.0, 8.5)])),
 207: ("F.EDEF['dhw_idle_min_temperature']", 20.0), 945: ("F.EDEF['dhw_idle_min_temperature']", 20.0),
 504: ("[tuple(w) for w in M('dhw_schedule').parse_windows('06:00-08:30, 17:00-22:00')]", [(6.0, 8.5), (17.0, 22.0)]),
})
SPEC[908] = SPEC[201]; SPEC[909] = SPEC[202]
NOCLAIM = {4, 44, 70, 71, 72, 77, 85, 86, 88, 92, 101, 104, 107, 119, 123, 124, 125, 127, 128, 130, 134, 136, 138, 142,
           156, 159, 170, 177, 178, 183, 204, 205, 214, 215, 217, 232, 234, 241, 258, 262, 289, 294, 297, 298, 309, 358, 362, 363,
           365, 378, 380, 396, 400, 405, 412, 413, 415, 419, 422, 668, 688, 693, 699, 705, 711, 719, 722, 759, 767, 770, 775,
           778, 785, 792, 794, 798, 802, 821, 825, 830, 838, 840, 841, 857, 858, 868, 869, 878, 879, 343, 274, 1608}

SPEC.update({
 1093: ("M('hybrid_source')._available_step({'hybrid_source_capacity_kw': 0.0, 'hybrid_source_hold_temp': 0.0}).capacity_kw", float('inf')),
 1095: ("M('hybrid_source')._available_step({'hybrid_source_capacity_kw': 0.0, 'hybrid_source_hold_temp': 0.0}).hold_temp_c", None),
 1092: ("[M('hybrid_source').availability_reason(M('hybrid_source').HybridFlags(), cooling=False, mapped=m, state=st, stale=sl) for m, st, sl in ((False, None, False), (True, None, False), (True, True, False))]", [None, 'unknown', None]),
})

PA = "M('pump_arbiter')"
SPEC.update({
 790: (f"({PA}.FEEDBACK_START_HOLD.total_seconds()/60, {PA}.FEEDBACK_DEADBAND_SHARE)", (5.0, 0.1)),
 1619: (f"({PA}.DHW_GATE_C, {PA}.FLOW_GATE_C, {PA}.FLOW_GATE_C - {PA}.RETURN_SUPPLY_OFFSET_K)", (30.0, 25.0, 20.0)),
 1618: (f"({PA}.FLOW_HEAT_C, F.EDEF['flow_min_lift_k'], {PA}.FLOW_HOLD_C, {PA}.FLOW_GATE_C, {PA}.FLOW_GATE_C - {PA}.RETURN_SUPPLY_OFFSET_K, M('duty_legs').SPLIT_MIN_MINUTES)", (55.0, 5.0, 35.0, 25.0, 20.0, 5.0)),
 779: (f"(row('flow_heat_c','min'), {PA}.FLOW_GATE_C, {PA}.FLOW_GATE_C - {PA}.RETURN_SUPPLY_OFFSET_K)", ([30.0], 25.0, 20.0)),
 768: (f"({PA}.RETURN_SUPPLY_OFFSET_K, {PA}.FLOW_GATE_C)", (5.0, 25.0)),
 1467: ("(M('debugger').TRACE_EVERY.total_seconds(), M('debugger').SNAPSHOT_EVERY.total_seconds())", (60.0, 86400.0)),
 1470: ("M('debugger').COLLECT_SPAN.days", 7),
 1562: ("M('freq_control').FREQ_WRITE_MIN_INTERVAL_S", 300.0),
 1525: ("M('flow_meter').COP_READING_RANGE", (0.5, 10.0)),
})

_TZ = "(lambda T, z: (T.from_config({**z, C.CONF_TWO_ZONE_MODE: C.TWO_ZONE_MODE_ON}).two_zone_enabled, T.from_config({**z, C.CONF_TWO_ZONE_MODE: C.TWO_ZONE_MODE_OFF}).two_zone_enabled, 'TWO_ZONE_MODE_ON' in PY[CF][PY[CF].index('if quick_setup.FIELD_TWO_ZONE in user_input'):][:300]))(M('thermal_model').ThermalParameters, {'upper_floor_thermal_mass': 3.0, 'lower_floor_thermal_mass': 8.0, 'upper_floor_heat_loss': 0.1, 'lower_floor_heat_loss': 0.1})"
for _i in (180, 181):
    SPEC[_i] = (_TZ, (True, False, True))

import datetime as _dt
_TT = "M('tariff')"
SPEC.update({
 1344: (f"{_TT}.CapacityTariff(enabled=True, months={_TT}.peak_tariff_months('')).sample_factor(_dt.datetime(2026, 7, 1, 12))", 1.0),
 1345: (f"{_TT}.CapacityTariff(enabled=True, months={_TT}.peak_tariff_months('Nov-Mar')).sample_factor(_dt.datetime(2026, 7, 1, 12))", 0.0),
 1343: (f"sorted({_TT}.peak_tariff_months('Nov-Mar'))", [1, 2, 3, 11, 12]),
 1346: (f"{_TT}.peak_tariff_hours('07:00-19:00')", ((7.0, 19.0),)),
 1347: (f"{_TT}.CapacityTariff(enabled=True, peak_hours={_TT}.peak_tariff_hours(''), offpeak_factor=0.5).sample_factor(_dt.datetime(2026, 1, 5, 23))", 1.0),
 1348: (f"{_TT}.CapacityTariff(enabled=True, peak_hours={_TT}.peak_tariff_hours('07:00-19:00'), offpeak_factor=0.5).sample_factor(_dt.datetime(2026, 1, 5, 22))", 0.5),
 1350: (f"{_TT}.CapacityTariff(enabled=True, weekdays_only=True, offpeak_factor=0.5).sample_factor(_dt.datetime(2026, 1, 3, 12))", 0.5),
 1352: (f"{_TT}.CapacityTariff(enabled=True, peak_hours={_TT}.peak_tariff_hours('07:00-19:00'), offpeak_factor=0.0).sample_factor(_dt.datetime(2026, 1, 5, 22))", 0.0),
 1517: ("(M('thermal_model')._estimated('auto', 'sensor.hp_estimated_power_draw'), M('thermal_model')._estimated('auto', 'sensor.hp_power'))", (True, False)),
 24: ("'fields[vol.Optional(CONF_SCENARIO_SAVINGS_ENABLED, default=False)] = bool' in PY[CF]", True),
 462: ("('if saved.get(CONF_SILENT_MODE_WINDOWS) and fraction >= 1.0:' in PY[CF], 'if fraction >= 1.0 or p_max <= 0.0 or n_steps <= 0:' in PY[P+'silent_mode.py'])", (True, True)),
})
SPEC[1520] = SPEC[1517]; SPEC[1529] = SPEC[1517]
for _i in (295, 360):
    SPEC[_i] = ("row('heat_pump_online_entity','required')", [False])

_BS = "[M('thermal_model').ThermalParameters.from_config({'mixing_valve_mode': mm, 'buffer_tank_volume': v}).buffer_is_store for mm, v in (('manual', 500.0), ('none', 500.0), ('manual', 99.0), ('manual', 100.0))]"
for _i in (173, 998, 398, 1420):
    SPEC[_i] = (_BS, [True, False, False, True])

_HL = "(M('flow_limit').high_limit(50.0, 45.0, 26.0).limit_c, M('flow_limit').high_limit(42.0, 45.0, 26.0).limit_c, M('flow_limit').high_limit(None, None, 26.0).limit_c)"
for _i in (800, 804, 805):
    SPEC[_i] = (_HL, (45.0, 42.0, None))

def has(f, *subs):
    t = PY[P + f]
    return tuple(x in t for x in subs)
TRUTH = {}
exec(open(os.path.join(HERE, 'spec3.py')).read())
DEFAULT_RE = re.compile(r'[Ss]tandardmäßig|\(Standard\)|Standard(wert)?\b|Voreinstellung')
CLAIMY = re.compile(r'Optimierer|Optimizer|Plan\b|Plans\b|Pläne|Integration|schreib|geschrieben|\bwird\b|\bwerden\b|\bnur\b|\bNur\b|rforderlich|rfordert|\bohne\b|\bOhne\b|Standard|\bleer\b|\bLeer\b|ignoriert|Reparatur|Warnung|\bgilt\b|\bgelten\b|lernt|Lern|pausiert|Speichern|Seite|\bEin:|\bAus:|\bAn:|\bAuto\b|\bnie\b|\bimmer\b|vorgeschlagen|überschrieben|Diagnose|Vorrang|gespeichert|gelöscht|abgebrochen|veröffentlicht|ersetzt|Benötigt|benötigt|Steuer|Wirkt|wirkt|zählt|zählen|Gelesen|gelesen|liest|Liest')
LABEL_PARTS = ('data', 'title', 'name', 'menu_options')
UNIT_LBL = re.compile(r'\((?:[^)]*?)(?<![\wäöüÄÖÜß])(kW|kWh|°C|K|%|min|h|L|Hz|m²|W)\b[^)]*\)')
def field_of(kp):
    p = kp.split('/')
    for marker in ('data_description', 'data'):
        if marker in p and p.index(marker) + 1 < len(p): return p[p.index(marker) + 1]
    return None
def judge(n):
    r = MAP[IDS[n]]; s = r['de']; kp = r['kp']; parts = kp.split('/'); key = field_of(kp)
    last = parts[-1] if parts[-2:-1] != ['data'] else 'data'
    is_label = ('data' in parts and 'data_description' not in parts) or parts[-1] in ('title', 'name') or 'menu_options' in parts
    if key == 'after_save' and 'data_description' in parts:
        got = ('vol.Optional(CONF_AFTER_SAVE, default=AFTER_SAVE_MENU)' in PY[CF], 'choice = user_input.pop(CONF_AFTER_SAVE, AFTER_SAVE_MENU)' in PY[CF])
        return 'claim', f'config_flow offers after_save (menu|close) and pops it before saving: {got}', 'true' if all(got) else 'false', '' if all(got) else 'after_save not handled'
    if (n in NOCLAIM or n in NOCLAIM2) and n not in SPEC:
        return 'no-claim', '', '-', ''
    if n in REF:
        ok = REF[n] in s
        return 'claim', f'de label of the referenced item = "{REF[n]}"; named in this sentence: {ok}', 'true' if ok else 'false', '' if ok else f'the item this sentence names is labelled "{REF[n]}" in de.json (en names it by its en label); no option/entity of the name used here exists'
    # 1. specific numeric/fact checks
    if n in SPEC:
        expr, exp = SPEC[n]; got = eval(expr)
        return 'claim', f'{expr} = {got!r}', 'true' if got == exp else 'false', '' if got == exp else TRUTH.get(n, f'code gives {got!r}')
    # 2. labels: a name only, unless it carries a unit
    if is_label:
        mu = UNIT_LBL.search(s)
        if mu and key in F.ROWS:
            u = row(key, 'unit'); ok = any(x and mu.group(1) in x for x in u)
            return 'claim', f'_OPTION_FIELDS[{key}].unit = {u}', 'true' if ok else 'false', '' if ok else f'selector unit is {u}'
        if mu:
            return 'claim', f'{key} not in _OPTION_FIELDS (config-only label); en label "{r["en"]}"', 'unverifiable', 'unit not readable from a registry row: config-flow-only field'
        return 'no-claim', '', '-', ''
    # 3. exceptions: the key must be raised by code; numbers must equal en
    if parts[0] == 'exceptions':
        k = parts[1]; u = used(k); ph_de = set(re.findall(r'\{(\w+)\}', r['deleaf'])); ph_en = set(re.findall(r'\{(\w+)\}', r['en']))
        ok = u > 0 and ph_de == ph_en and nums_de(r['deleaf']) == nums_en(r['en'])
        return 'claim', f'code names "{k}" x{u}; placeholders de={sorted(ph_de)} en={sorted(ph_en)}; numbers==en {nums_de(r["deleaf"])==nums_en(r["en"])}', 'true' if ok else ('stale' if u == 0 else 'false'), '' if ok else ('translation key raised nowhere in production code' if u == 0 else 'placeholders/numbers differ from en')
    if parts[1:2] == ['error'] or parts[1:2] == ['abort']:
        k = parts[2]; u = used(k)
        ok = u > 0 and nums_de(r['deleaf']) == nums_en(r['en'])
        return 'claim', f'code names "{k}" x{u}; numbers==en {nums_de(r["deleaf"])==nums_en(r["en"])}', 'true' if ok else ('stale' if u == 0 else 'false'), '' if ok else ('error key set nowhere in production code' if u == 0 else 'numbers differ from en')
    # 4. "Optional." -> the field is not required
    if s.strip().startswith('Optional') and key and len(s) < 60:
        if key in F.ROWS:
            req = row(key, 'required'); ok = not any(req)
            return 'claim', f'_OPTION_FIELDS[{key}].required = {req}', 'true' if ok else 'false', '' if ok else 'field is required'
        m = re.search(r'vol\.(Required|Optional)\(\s*(?:CONF_\w+|"' + re.escape(key or '') + '")', PY[P + 'config_flow.py'])
        conf = [n2 for n2 in dir(C) if n2.startswith('CONF_') and getattr(C, n2) == key]
        req = [mm for c in conf for mm in re.findall(r'vol\.(Required)\(\s*' + c + r'\b', ALLPY)]
        return 'claim', f'{key}: vol.Required({conf}) sites = {len(req)}', 'true' if not req else 'false', '' if not req else 'field is Required'
    # 5. default statements
    if DEFAULT_RE.search(s) and key and (key in F.EDEF or key in F.ROWS):
        d = F.EDEF.get(key, row(key, 'default')); low = s.lower()
        if re.search(r'standardmäßig (an|ein)\b|standardmäßig aktiv', low): exp = True
        elif re.search(r'standardmäßig aus|aus \(standard\)', low): exp = False
        else: exp = None
        if exp is not None and isinstance(d, bool):
            return 'claim', f'EntryConfig default {key} = {d!r}', 'true' if d == exp else 'false', '' if d == exp else f'default is {d!r}'
    if not CLAIMY.search(s) and nums_de(s) == Counter() and n not in FORCE_CLAIM and not s.startswith('Optional'):
        return 'no-claim', '', '-', ''
    # 6. quoted option references must exist as labels
    qs = re.findall(r'„([^“]+)“', s)
    # 7. generic: numbers equal en and the field the sentence describes exists in code
    par = nums_de(r['deleaf']) == nums_en(r['en'])
    exists = key is None or key in F.ROWS or key in F.EDEF or used(key) > 0
    if not par:
        return 'claim', f'numbers de={dict(nums_de(r["deleaf"]))} en={dict(nums_en(r["en"]))}', 'unverifiable', 'numbers differ from en.json; code value not traced'
    if not exists:
        return 'claim', f'field "{key}" in code: False', 'stale', f'field {key} not found in production code'
    return 'claim', f'field "{key}" in code: {exists}; numbers==en: {par}; behaviour not traced', 'unverifiable', 'behaviour sentence not traced to its deciding function: time'
if __name__ == '__main__':
    if sys.argv[1] == '--unit':
        print(judge(int(sys.argv[2])))
    else:
        cmd = 'PYTHONPATH=.:tests/hastub:../tmp_c_de_00 python3 ../tmp_c_de_00/rows.py --unit {}'
        out = open(sys.argv[2], 'w'); cnt = Counter()
        for n, i in enumerate(IDS):
            kind, res, ver, truth = judge(n)
            c = cmd.format(n) if kind == 'claim' else ''
            if kind == 'no-claim': res = ''
            f = [i, '0', kind, c, res, ver, truth]
            out.write('\t'.join(x.replace('\t', ' ').replace('\n', ' ') for x in f) + '\n'); cnt[(kind, ver)] += 1
        print(cnt)
