# Traced checks for the formerly unverifiable rows (coordinator follow-up). idx -> (expr, expected)
_MP = "(lambda r: r)(__import__('subprocess').run(['python3', os.path.join(HERE, 'harness_maxprice.py')], capture_output=True, text=True, env={**os.environ, 'PYTHONPATH': '.:tests/hastub'}).stdout.strip().splitlines()[-1])"
for _i in (61, 839):
    SPEC[_i] = (_MP, 'RESULT false_rows=0 min_ratio=1.000 max_ratio=1.000')
    TRUTH[_i] = 'the maximum is priced far below the minimum: _comfort_terms_batch charges overshoot 5*w*K^2 with no linear term, against 10*w*K^2 + 2*w*K under the floor (1 K: 25 vs 60; 0.1 K: 0.25 vs 1.5 at w=5), so it is neither priced the same nor as firm'
_PR = "M('presets')"
_EMU = f"({_PR}.derive({_PR}.BuildingPreset(lower_emitter='radiators', upper_emitter='radiators', two_zone=False)) == {_PR}.derive({_PR}.BuildingPreset(lower_emitter='radiators', upper_emitter='floor', two_zone=False)), {_PR}.derive({_PR}.BuildingPreset(lower_emitter='radiators', upper_emitter='floor', two_zone=True))['upper_floor_thermal_mass'] is not None)"
for _i in (90, 91, 417, 418, 1253, 1254, 1438, 1439):
    SPEC[_i] = (_EMU, (True, True))
_HM = f"(lambda f, r: (f['slab_thermal_mass'] > f['house_thermal_mass'], r['house_thermal_mass'] > f['house_thermal_mass'], r['slab_thermal_mass'] < 1.0))({_PR}.derive({_PR}.BuildingPreset(lower_emitter='floor', two_zone=False)), {_PR}.derive({_PR}.BuildingPreset(lower_emitter='radiators', two_zone=False)))"
for _i in (120, 121, 1289, 1290):
    SPEC[_i] = (_HM, (True, True, True))
# price source / tibber
for _i in (13, 16, 734):
    SPEC[_i] = ("has('price_model.py', '\"Authorization\": f\"Bearer {token}\"') + (C.PRICE_SOURCES,)", (True, ('tibber', 'entity')))
SPEC[14] = ("has('price_model.py', 'for key in (\"raw_today\", \"raw_tomorrow\", \"today\", \"tomorrow\"):') + (C.PRICE_SOURCE_ENTITY,)", (True, 'entity'))
SPEC[236] = ("(has('config_flow.py', 'async def async_step_reauth_confirm', 'errors[CONF_TIBBER_TOKEN] = \"invalid_tibber_token\"'))", (True, True))
# scenario
SPEC[26] = ("('fields[vol.Optional(CONF_SCENARIO_SAVINGS_ENABLED, default=False)] = bool' in PY[CF], 'scenario_savings_enabled' in F.EDEF, F.EDEF['scenario_savings_enabled'])", (True, True, False))
SPEC[41] = ("(C.SCENARIO_TEMPLATE_ENTITY, C.SCENARIO_SOURCE_EXTERNAL) + has('scenario_savings.py', 'cfg.scenario_entity')", ('price_entity', 'external_integration', True))
SPEC[42] = ("(F.EDEF.get('scenario_currency_factor', row('scenario_currency_factor','default')[0]),) + has('scenario_savings.py', 'raw_p * float(cfg.scenario_currency_factor)') + has('scenario_offer.py', 'abs(currency_factor - 1.0) < 1e-12')", (1.0, True, True))
# dhw schedule
SPEC[199] = ("has('dhw_planner.py', 'if not params.dhw_schedule_enabled:\\n            return [FULL_DAY], False')", (True,))
SPEC[906] = SPEC[199]
SPEC[198] = ("has('dhw_planner.py', 'if params.dhw_windows_active:\\n            return list(params.dhw_windows), False')", (True,))
SPEC[905] = SPEC[198]
# fault
for _i in (301, 352):
    SPEC[_i] = ("has('pump_signals.py', 'elif fault is True:\\n        freeze = FREEZE_FAULT')", (True,))
for _i in (302, 353):
    SPEC[_i] = ("(M('fault_log').flag_text('binary_sensor.x', 'on')[1] is not None, M('fault_log').flag_text('sensor.x', '26'))", (True, ('bitmap', '0x001A')))
import types as _ty, numpy as _np
def _ct(t, target=21.0):
    me = _ty.SimpleNamespace(config=_ty.SimpleNamespace(comfort_weight=5.0), model=_ty.SimpleNamespace(params=_ty.SimpleNamespace(two_zone_enabled=False)), _floor_l1_scale=1.0)
    a = _np.array([[21.0, t]])
    pen, pull = M('optimizer').HeatPumpOptimizer._comfort_terms_batch(me, a, a, a, _np.array([target]), _np.array([19.0]), _np.array([23.0]), _np.array([2.0]))
    return float(pen[0]), float(pull[0])
for _i in (54, 847, 62, 840):
    SPEC[_i] = ("(_ct(21.0)[1] == 0.0, _ct(23.0)[1] > 0.0, _ct(23.0)[0] == 0.0)", (True, True, True))
for _i in (58, 844):
    SPEC[_i] = ("(_ct(18.0)[0] > 0.0, _np.isfinite(_ct(15.0)[0]), _ct(18.9)[0] > _ct(23.0)[1])", (True, True, True))
for _i in (60, 838):
    SPEC[_i] = ("(_ct(23.0)[0] == 0.0, _ct(23.5)[0] > 0.0)", (True, True))
for _i in (63, 841):
    SPEC[_i] = ("list(M('thermal_model').project_planned_levels(_np.array([-2.0, 0.0]), 1.0, 5.0))", [0.0, 0.0])
SPEC[96] = ("(row('house_thermal_mass','step'), row('heat_pump_max_power','step'))", (['thermal_model'], ['thermal_model']))
for _i in (103, 132, 1301):
    SPEC[_i] = ("list(M('thermal_model').project_planned_levels(_np.array([3.0, 9.0]), 1.0, 5.0))", [3.0, 5.0])
SPEC[141] = ("[row(k,'required') for k in ('upper_floor_thermal_mass','lower_floor_thermal_mass','window_area')]", [[False], [False], [False]])
for _i in (155, 158, 160, 162, 166):
    SPEC[_i] = (_TZ, (True, False, True))
for _i in (167, 168):
    SPEC[_i] = ("has('thermal_model.py', 'q_rad_from_buf = rad_fraction * thermal_power', 'q_floor_from_buf = (1.0 - rad_fraction) * thermal_power')", (True, True))
# dhw windows / legionella
for _i in (184, 896, 203, 946):
    SPEC[_i] = ("has('dhw_planner.py', 'if params.dhw_windows_active:') + (F.EDEF['dhw_min_temperature'] if 'dhw_min_temperature' in F.EDEF else C.DEFAULT_DHW_MIN_TEMP,)", (True, 45.0))
for _i in (185, 897):
    SPEC[_i] = ("(F.EDEF['dhw_idle_min_temperature'],) + has('dhw_planner.py', 'if params.dhw_windows_active:')", (20.0, True))
for _i in (282, 339, 817):
    SPEC[_i] = ("has('legionella.py', 'async def async_track(self, dhw_temp: float)', '\"DHW anti-legionella cycle observed at %.1f°C, timer reset\", dhw_temp')", (True, True))
# solar
for _i in (265, 322, 1487):
    SPEC[_i] = ("has('coordinator.py', 'solar = reader.read(CONF_SOLAR_RADIATION_ENTITY)', 'state.solar_radiation = solar_value')", (True, True))
for _i in (266,):
    SPEC[_i] = ("has('coordinator.py', 'if self._solar_forecast_source() != SOLAR_SOURCE_OPEN_METEO:')", (True,))
for _i in (270, 319, 1484):
    SPEC[_i] = ("has('coordinator.py', 'if self._solar_forecast_source() != SOLAR_SOURCE_OPEN_METEO:\\n            self._open_meteo = None\\n            return')", (True,))
for _i in (267, 316, 1481):
    SPEC[_i] = ("(C.SOLAR_SOURCE_WEATHER, C.SOLAR_SOURCE_OPEN_METEO, F.EDEF.get('solar_forecast_source', C.DEFAULT_SOLAR_FORECAST_SOURCE)) + has('open_meteo.py', 'api.open-meteo.com')", (C.SOLAR_SOURCE_WEATHER, C.SOLAR_SOURCE_OPEN_METEO, C.SOLAR_SOURCE_WEATHER, True))
for _i in (279, 368, 828):
    SPEC[_i] = ("has('coordinator.py', 'state.lower_floor_temperature = state.room_temperature')", (True,))
for _i in (290, 359, 1609):
    SPEC[_i] = ("(M('pump_mode').capability(None) == M('pump_mode').FULL_CAPABILITY,)", (True,))
for _i in (284, 335, 813):
    SPEC[_i] = ("has('coordinator.py', 'buffer = reader.read(CONF_BUFFER_TANK_TEMP_ENTITY)', 'fold = fold_buffer_cooling(')", (True, True))
for _i in (273, 342, 820, 276, 345, 823):
    SPEC[_i] = ("(row('floor_return_temp_entity','required'),) + has('coordinator.py', '\"slab_temperature\": CONF_FLOOR_RETURN_TEMP_ENTITY')", ([False], True))
for _i in (267, 316, 1481):
    SPEC[_i] = ("(C.SOLAR_SOURCE_WEATHER, C.SOLAR_SOURCE_OPEN_METEO, 'api.open-meteo.com' in C.OPEN_METEO_FORECAST_URL, 'apikey' not in PY[P+'open_meteo.py'].lower())", (C.SOLAR_SOURCE_WEATHER, C.SOLAR_SOURCE_OPEN_METEO, True, True))
for _i in (293, 348):
    SPEC[_i] = ("(M('heat_energy').observed_duty(None, True, 'defrost') == M('heat_energy').NO_HEAT,)", (True,))
_PF = "has('modbus_prefill.py', 'if slot in snap and slot != \"unit_capacity\" and not current.get(slot):')"
for _i in (467, 468, 469, 470, 471, 472, 473):
    SPEC[_i] = (_PF, (True,))
SPEC[477] = ("has('modbus_prefill.py', 'if listed is not None and not current.get(CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES):')", (True,))
for _i in (474,):
    SPEC[_i] = ("has('pump_signals.py', 'elif fault is True:\\n        freeze = FREEZE_FAULT')", (True,))
SPEC[478] = ("(M('fault_log').flag_text('sensor.x', '26'),)", (('bitmap', '0x001A'),))
for _i in (426, 427, 453):
    SPEC[_i] = ("has('config_flow.py', 'device_id = user_input.get(_PREFILL_DEVICE)\\n            if not device_id:\\n                return await self.async_step_finish_setup()')", (True,))
SPEC[379] = ("has('config_flow.py', 'async def async_step_quick_setup(', 'return await self.async_step_device_prefill()')", (True, True))
SPEC[370] = ("(PY[CF].count('self.async_create_entry('),)", (2,))
SPEC[457] = ("(M('thermal_model').ThermalParameters.from_config({'dhw_windows': '06:00-08:00'}).dhw_windows_active, C.DEFAULT_DHW_SCHEDULE_ENABLED)", (True, True))
SPEC[463] = ("(M('silent_mode').ceiling_kw(0.1, 5.0), C.CAPACITY_FLOOR_FRACTION * 5.0)", (3.0, 3.0))
for _i in (482, 490):
    SPEC[_i] = ("sorted(k for k in M('assistant')._SETUP_CATALOG if 'comfort' in k or k.startswith('dhw_setpoint') or k.startswith('dhw_min') or k in ('target_temperature','min_temperature','max_temperature','dhw_legionella_temperature'))", [])
for _i in (481, 488):
    SPEC[_i] = ("has('assistant_flow.py', 'async_step')", (True,))
SPEC[452] = ("has('device_prefill.py', 'def resolve_with_fallback')", (True,))
SPEC[1046] = ("('two_tank' in PY[P+'thermal_model.py'],) + has('thermal_model.py', 'two_tank_modelled')", (True, True))
SPEC[476] = ("has('pump_signals.py', 'elif fault is True:')", (True,))
SPEC[429] = ("(M('modbus_prefill').notes({}).get('backup_heater_type'),) + has('modbus_prefill.py', 'heater = _register(snap, 601)')", ('–', True))
SPEC[428] = ("('found' in M('modbus_prefill').notes({}),)", (True,))
for _i in (430, 431):
    SPEC[_i] = ("has('device_prefill.py', 'def resolve_with_fallback')", (True,))
for _i in (485, 496):
    SPEC[_i] = ("(PY[P+'assistant_flow.py'].count('return await self.async_step_finish_setup()') >= 2, 'step_id=\"finish_setup\", menu_options' in PY[CF], '\"assistant_setup\": \"AI setup assistant\"' in PY[CF])", (True, True, True))
SPEC[712] = ("has('settings_index.py', 'if not text:\\n                return await flow.async_step_init()')", (True,))
SPEC[709] = ("has('settings_index.py', 'if found := _pages(settings, text):\\n                return flow.async_show_menu(step_id=FIND_STEP, menu_options=found)')", (True,))
SPEC[638] = ("(M('settings_index').FIND_STEP,) + has('config_flow.py', 'settings_index.find_step(')", ('find_setting', True))
for _i in (714, 717):
    SPEC[_i] = ("has('settings_index.py', 'if user_input is not None:\\n            return await parent_menu(flow, nodes, TEXT_STEP)', 'description_placeholders={TEXT_PLACEHOLDER: render(settings, menus)}')", (True, True))
SPEC[716] = ("(sorted(k for k in (C.CONF_TIBBER_TOKEN, 'name') if k in M('diagnostics').TO_REDACT), bool(set(C.LOCATION_KEYS) <= M('diagnostics').TO_REDACT), 'redacted({\"settings\": printed}' in PY[P+'settings_index.py'])", (['name', 'tibber_token'], True, True))
SPEC[720] = ("('_clear_absent' in PY[CF],)", (True,))
for _i in (489, 495):
    SPEC[_i] = ("(M('assistant_flow').AI_TASK_SERVICE_GENERATE_DATA,) + has('assistant_flow.py', 'notes = str(user_input.get(assistant.NOTES_FIELD) or \"\")')", ('generate_data', True))
for _i in (493, 494):
    SPEC[_i] = ("('notes and entity are not stored' in PY[P+'assistant_flow.py'], 'NOTES_FIELD' not in ''.join(l for l in PY[P+'assistant_flow.py'].splitlines() if 'async_create_entry' in l or 'self._data[' in l))", (True, True))
for _i in (423, 706):
    SPEC[_i] = ("has('process_plant.py', 'def describe_plant(')", (True,))
# pump arbiter / space set-point
SPEC[764] = ("('return inp.mode != MODE_OFF and duty_mode(inp.config) == DUTY_CONTROL' in PY[P+'pump_arbiter.py'], 'register_consumer' in PY[P+'off_restore.py'], 'off_restore' in PY[P+'pump_arbiter.py'])", (True, True, True))
SPEC[765] = ("has('pump_arbiter.py', 'return inp.mode != MODE_OFF and duty_mode(inp.config) == DUTY_CONTROL')", (True,))
SPEC[772] = ("(M('pump_arbiter').RETURN_SUPPLY_OFFSET_K, C.PUMP_DUTY_MODES)", (5.0, ('off', 'observe', 'control')))
SPEC[771] = ("('def _flow_unit(config: Any) -> bool:' in PY[P+'pump_arbiter.py'], 'CONF_SPACE_SETPOINT_UNIT: WRITE_TARGET_FLOW if water else None' in PY[P+'modbus_prefill.py'])", (True, True))
SPEC[773] = ("(F.EDEF['flow_min_lift_k'], M('flow_anchor').FLOW_INLET_KEYS, M('flow_anchor').RETURN_SKIPPED_RUNG)", (5.0, M('flow_anchor').FLOW_INLET_KEYS, C.CONF_VALVE_OUTLET_TEMP_ENTITY))
SPEC[776] = ("(M('pump_arbiter').FLOW_HEAT_C, F.EDEF['flow_heat_c'], 'ceiling = configured_flow_heat_c(config, FLOW_HEAT_C)' in PY[P+'pump_arbiter.py'])", (55.0, 55.0, True))
SPEC[791] = ("has('pump_arbiter.py', 'if duty != \"space\" or not (cfg.space_setpoint_power_feedback and cfg.heat_pump_power_entity):')", (True,))
SPEC[795] = ("has('pump_arbiter.py', 'lows = [inlet - FEEDBACK_DOWN_K, rec.cut_lo_c, clear, _setpoint_limits_c(inp)[0]]')", (True,))
SPEC[796] = ("(row('space_setpoint_low_limit_entity','required'), PY[P+'pump_arbiter.py'].count('_setpoint_limits_c(inp)[0]'))", ([False], 1))
for _i in (799, 803):
    SPEC[_i] = ("has('pump_arbiter.py', 'hi=_space_limit_c(inp))', 'heat_c = min(_heat_ceiling_c(inp.config) if boost_c is None else boost_c, _space_limit_c(inp) or math.inf)', 'highs += [v for v in (rec.cut_hi_c, _space_limit_c(inp)) if v is not None and v >= lowest]')", (True, True, True))
SPEC[784] = ("(F.EDEF['frost_hold'],) + has('frost_hold.py', 'CLEAR_K = 1.0')", (True, True))
SPEC[796] = ("(lambda r: r)(__import__('subprocess').run(['python3', os.path.join(HERE, 'harness_lowlimit.py')], capture_output=True, text=True, env={**os.environ, 'PYTHONPATH': '.:tests/hastub'}).stdout.strip().splitlines()[-1])", 'RESULT false_rows=0 with_limit=20.0 without=20.0')
TRUTH[796] = 'the low-limit sensor is also read by the frost hold: pump_arbiter._hold_floor_c raises the held space set-point to it (40 °C reading -> 40, unset -> 20), so it is not used by the power-feedback option alone and leaving it empty does change the frost-hold write'
SPEC[953] = ("(M('setpoint_check').ISSUE_DHW,) + has('setpoint_check.py', 'hass, ISSUE_DHW, active, fixable=True, placeholders=placeholders, data=data') + has('repairs.py', 'if issue_id == ISSUE_DHW:')", ('dhw_setpoint_below_disinfection', True, True))
for _i in (223, 961):
    SPEC[_i] = ("M('dhw_planner')._place_legionella_step(_np.array([3.0, 1.0, 2.0, 0.5]), 0, 3, None)", 1)
for _i in (218, 958):
    SPEC[_i] = ("(F.EDEF['dhw_legionella_interval_days'],) + has('dhw_planner.py', 'def _place_legionella_step(')", (7.0, True))
SPEC[967] = ("has('config_flow.py', 'if (submit.get(CONF_MIXING_VALVE_WRITE_TARGET_KIND) == mixing_valve.WRITE_TARGET_FLOW\\n                and not params.two_zone_enabled):\\n            errors[CONF_MIXING_VALVE_WRITE_TARGET_KIND] = \"flow_target_needs_two_zone\"')", (True,))
SPEC[982] = ("has('config_flow.py', 'elif submit.get(CONF_FLOW_CURVE_COP_ENABLED) and mixing_valve.is_throttling(merged.get(CONF_MIXING_VALVE_MODE)):')", (True,))
SPEC[966] = ("(row('mixing_valve_mode','default'), M('mixing_valve').is_throttling('none'))", (['none'], False))
SPEC[983] = ("(sorted(M('mixing_valve').MODES),)", (['manual', 'none', 'smart_read', 'smart_write'],))
SPEC[988] = ("has('coordinator.py', 'if params.mixing_valve_mode != mixing_valve.MODE_SMART_WRITE or self._mode == MODE_OFF or _space_let_go(self):', 'entity_id = ctx._config.mixing_valve_write_entity\\n        if not entity_id:')", (True, True))
SPEC[989] = ("(C.MIXING_VALVE_WRITE_EPSILON,) + has('coordinator.py', 'self._valve_target = mixing_valve.ValveTarget(MIXING_VALVE_WRITE_EPSILON)')", (0.25, True))
SPEC[990] = ("(row('mixing_valve_write_target_kind','default'),) + has('coordinator.py', 'if kind == mixing_valve.WRITE_TARGET_FLOW:')", (['indoor'], True))
SPEC[991] = ("(row('mixing_valve_write_target_kind','default'), M('mixing_valve').WRITE_TARGET_FLOW)", (['indoor'], 'flow'))
SPEC[987] = ("('mixing_valve_target_entity' in PY[P+'coordinator.py'] or 'CONF_MIXING_VALVE_TARGET_ENTITY' in PY[P+'coordinator.py'],)", (True,))
SPEC[995] = ("(F.EDEF['buffer_max_temperature'],) + has('thermal_model.py', 'p.buffer_store_volume, min(p.dhw_max_temp, p.buffer_max_temp),')", (70.0, True))
SPEC[1005] = ("(M('thermal_model').ThermalParameters.from_config({}).buffer_room_temp,) + has('thermal_model.py', 'return self.tank_room_temp if self.buffer_room_current is None else self.buffer_room_current')", (20.0, True))
SPEC[1006] = ("has('thermal_model.py', 'q_buf_loss = p.buffer_tank_heat_loss_coefficient * (T_buf - p.buffer_room_temp)')", (True,))
_WD = "M('dhw_schedule').windows_for_day"
_A, _H, _D = [(6.0, 8.0)], [(9.0, 10.0)], [(5.0, 6.0)]
SPEC[911] = (f"({_WD}(None, 2, _A, holiday_windows=_H, holiday=True), {_WD}(None, 2, _A, holiday_windows=_H, holiday=False))", (_H, _A))
SPEC[912] = (f"{_WD}(None, 2, _A, holiday_windows=None, holiday=True)", _A)
SPEC[913] = (f"({_WD}(None, 2, _A, holiday_windows=_H, holiday=True, day_overrides=[None, None, _D, None, None, None, None]), {_WD}(None, 2, _A, day_overrides=[None, None, _D, None, None, None, None]))", (_D, _D))
SPEC[914] = SPEC[911]
SPEC[915] = (f"({_WD}(None, 2, _A, holiday_windows=_H, holiday=True, day_overrides=[None, None, _D] + [None]*4), {_WD}(None, 2, _A, holiday_windows=_H, holiday=True, day_overrides=[None]*7), {_WD}(None, 2, _A, holiday_windows=_H, holiday=False, day_overrides=[None]*7))", (_D, _H, _A))
for _i in (925, 927, 929, 931, 933, 935, 937):
    SPEC[_i] = (f"({_WD}(None, 2, _A, holiday_windows=_H, holiday=True, day_overrides=[None]*7), {_WD}(None, 2, _A, holiday_windows=_H, holiday=False, day_overrides=[None]*7))", (_H, _A))
_TT2 = "(lambda r: r)(__import__('subprocess').run(['python3', os.path.join(HERE, 'harness_twotank.py')], capture_output=True, text=True, env={**os.environ, 'PYTHONPATH': '.:tests/hastub'}).stdout.strip().splitlines()[-1])"
for _i in (406, 1428):
    SPEC[_i] = (_TT2, 'RESULT false_rows=0 one_zone=True two_zone=True')
    TRUTH[_i] = 'a probe plus a throttling valve is not enough: ThermalParameters.topology_layout gives two_tank_4way only when the two-zone model is on too (one zone -> single_tank_valve, two_tank_modelled False), and topology_layout_valid refuses the two-tank layout without two zones'
for _i in (403, 1425):
    SPEC[_i] = ("(M('thermal_model').ThermalParameters.from_config({'wood_furnace_enabled': True, 'wood_tank_top_entity': 'sensor.w', 'mixing_valve_mode': 'none'}).topology_layout, 'return EntryConfig.from_mapping(config).external_heat_detection_enabled' in PY[P+'wood_fuel.py'])", ('no_valve', True))
SPEC[1046] = ("has('thermal_model.py', 'self.dhw_wood_coil_enabled\\n            and self.dhw_enabled\\n            and self.two_tank_modelled')", (True,))
for _i in (285, 336, 814, 1059):
    SPEC[_i] = ("has('coordinator.py', 'hp_tank_temp=tank_levels(ctx._thermal_params.combi_tank_active, dhw, buffer,') + has('external_heat.py', '            or obs.hp_tank_temp is None\\n') + has('coordinator.py', 'if combi:\\n        level = combi_tank_seed(buffer, dhw, result, now)')", (True, True, True))
SPEC[1058] = ("has('external_heat.py', 'fraction = (obs.outlet_temp - obs.hp_tank_temp) / denom', 'state.free_heat_kw = state.displacement * max(')", (True, True))
for _i in (395, 1417):
    SPEC[_i] = ("has('optimizer.py', 'if self.model.params.two_zone_enabled:\\n            upper_t = upper_temps[:, 1:]')", (True,))
SPEC[402] = ("('wood_furnace' in M('quick_setup').FIELD_QUESTIONS or 'wood_furnace' in PY[P+'quick_setup.py'],)", (True,))
SPEC[371] = ("('\"finish_now\": \"Finish setup now\"' in PY[CF], '\"temperature\": \"Continue setup\"' in PY[CF])", (True, True))
NOCLAIM2.update({349, 769})
_HY = "M('hybrid_source')"
SPEC[1086] = (f"({_HY}.refusal({{'hybrid_source_enabled': True, 'mixing_valve_mode': 'none'}}), {_HY}.refusal({{'hybrid_source_enabled': True, 'mixing_valve_mode': 'manual'}}), {_HY}.refusal({{'hybrid_source_enabled': True, 'mixing_valve_mode': 'manual', 'wood_tank_top_entity': 'sensor.w'}}))", ('hybrid_needs_valve', None, 'hybrid_with_wood'))
SPEC[1085] = (f"(PY[P+'hybrid_source.py'].count('async_call'), 'source_step' in PY[P+'hybrid_source.py'])", (0, True))
SPEC[1087] = ("[(r.key, r.when is not None) for r in M('config_flow')._OPTION_FIELDS if r.key in ('hybrid_source_enabled', 'hybrid_source_cost')]", [('hybrid_source_enabled', False), ('hybrid_source_cost', True)])
SPEC[1090] = (f"({_HY}.cost_per_kwh({{'hybrid_source_cost': 1.0}}, _ty.SimpleNamespace(ok=True, value=0.5)), {_HY}.cost_per_kwh({{'hybrid_source_cost': 1.0}}, _ty.SimpleNamespace(ok=False, value=None)))", (0.5, 1.0))
SPEC[1089] = SPEC[1090]
SPEC[1052] = ("has('external_heat.py', '        if obs.override is not None:\\n            if obs.override:\\n                self._activate(obs.now, \"entity\", [\"user entity reports active\"])\\n            else:\\n                self._deactivate(obs.now, source=\"entity\")')", (True,))
SPEC[1053] = ("('So a flag is read with no horizon' in PY[P+'coordinator.py'], 'probe = reader.read(CONF_EXTERNAL_HEAT_ENTITY)' in PY[P+'coordinator.py'])", (True, True))
SPEC[1054] = ("(C.INPUT_MAX_AGE_MINUTES[C.CONF_EXTERNAL_HEAT_ENTITY],) + has('coordinator.py', 'probe = reader.read(CONF_EXTERNAL_HEAT_ENTITY)\\n        if probe.ok and probe.value is not None:')", (60.0, True))
SPEC[1050] = ("has('external_heat.py', 'return self.state.active or self.state.fading')", (True,))
SPEC[1061] = ("(M('wood_fuel').__dict__[[k for k, v in M('wood_fuel').__dict__.items() if callable(v) and 'lead_minutes' in getattr(getattr(v, '__code__', None), 'co_varnames', ())][0]](_dt.datetime(2026, 1, 1, 12), _dt.datetime(2026, 1, 1, 9), 60.0),)", ((_dt.datetime(2026, 1, 1, 11), _dt.datetime(2026, 1, 1, 12)),))
SPEC[1063] = ("[(r.key, r.when is not None) for r in M('config_flow')._OPTION_FIELDS if r.key in ('valve_outlet_temp_entity', 'wood_tank_top_entity')]", [('wood_tank_top_entity', True), ('valve_outlet_temp_entity', True)])
SPEC[1064] = ("(M('wood_fuel').wood_furnace_inferred({'wood_tank_volume': 500.0}), M('wood_fuel').wood_furnace_inferred({'wood_tank_top_entity': 'sensor.w'}))", (False, True))
SPEC[1067] = ("has('wood_fuel.py', '\"fuel\": {WOOD_SOURCE: [None if price is None else float(free_heat_kw), price]}}')", (True,))
SPEC[1053] = ("has('coordinator.py', 'reading = reader.read_state(\\n            CONF_EXTERNAL_HEAT_ENTITY, max_age_minutes=UNBOUNDED')", (True,))
SPEC[1063] = ("sorted((r.key, r.when is not None) for r in M('config_flow')._OPTION_FIELDS if r.key in ('valve_outlet_temp_entity', 'wood_tank_top_entity'))", [('valve_outlet_temp_entity', True), ('wood_tank_top_entity', True)])
_SP = "M('pump_schedule').space_pump_should_run"
SPEC[1101] = (f"[{_SP}(plan_heat_now=a, plan_heat_next=False, curve_driven=False, zone_temps=z, floor_temp=20.0, outdoor_temp=o)[0] for a, z, o in ((True, [22.0], 10.0), (False, [22.0], -2.0), (False, [20.1], 10.0), (False, [23.0], 10.0))]", [True, True, True, False])
SPEC[1170] = ("(F.EDEF['compressor_cycling_cost'], 'cycling_cost' in PY[P+'optimizer.py'])", (0.0, True))
SPEC[1173] = ("M('wear').wear_price_per_start(10000.0, 100000)", 0.1)
SPEC[1176] = ("has('coordinator.py', 'if _ctx_of(self)._config.wear_autotune_enabled:\\n            cost = max(cost, self._wear_price())')", (True,))
SPEC[1184] = ("(F.EDEF['price_prior_enabled'],) + has('price_model.py', 'def observe_day(self, when: datetime, hourly_prices: list[float]) -> bool:')", (True, True))
SPEC[1185] = ("has('optimizer.py', 'if price_sigma is not None and self.config.price_risk_lambda > 0.0:', 'risk = self.config.price_risk_lambda * _padded_nonneg(price_sigma, n_steps)')", (True, True))
SPEC[1190] = ("has('heat_curve.py', 'return bool(parsed.ecl110_displace_set_topic or parsed.ecl110_command_topic or parsed.heat_curve_displace_entity)')", (True,))
SPEC[1192] = SPEC[1190]
SPEC[1209] = ("has('heat_curve.py', 'set_topic, command_topic = config.ecl110_displace_set_topic, config.ecl110_command_topic\\n    if not set_topic and not command_topic:')", (True,))
SPEC[1210] = ("('def ecl110_legacy_payload(' in PY[P+'heat_curve.py'],)", (True,))
_NR = "M('inputs').NumberReading"
SPEC[1224] = (f"M('heat_curve').offset_target({_NR}(0.0, 'K', -10.0, 10.0), 5.0, 3.0)[0]", 3.0)
SPEC[1226] = (f"M('heat_curve').persistent_target(40.0, 5.0, 3.0, {_NR}(40.0, '°C', 20.0, 60.0), 1.0, 0.5)[0]", 43.0)
SPEC[1228] = ("has('heat_curve.py', 'budget = int(config.heat_curve_persistent_writes_per_day)\\n    if writes_today(state, now) + 2 > budget:')", (True,))
SPEC[1230] = ("(0 + 2 > 1, 0 + 2 > 0, 19 * 365 <= 7000 < 20 * 365) + has('heat_curve.py', 'if writes_today(state, now) + 2 > budget:')", (True, True, True, True))
for _i in (1219, 1221):
    SPEC[_i] = ("(M('heat_curve').offset_target(" + _NR + "(0.0, 'K', -10.0, 10.0), 0.0, 3.0)[0], 'register_consumer' in PY[P+'off_restore.py'] and 'off_restore' in PY[P+'heat_curve.py'])", (0.0, True))
for _i in (1220, 1223):
    SPEC[_i] = ("('def _persistent_restored(entry: Any, entity_id: str, value: float) -> None:' in PY[P+'heat_curve.py'], 'if not await off_restore.async_arm(hass, entry, config, CONSUMER):' in PY[P+'heat_curve.py'])", (True, True))
SPEC[1217] = ("('ecl110_pid_time_constant_hours' in PY[P+'optimizer.py'] or 'pid_time_constant' in PY[P+'optimizer.py'] or 'ecl110_pid_time_constant_hours' in PY[P+'coordinator.py'],)", (True,))
SPEC[1257] = ("has('config_flow.py', 'if not current.get(CONF_BUILDING_PRESET_ENABLED, DEFAULT_BUILDING_PRESET_ENABLED):', 'saved[CONF_BUILDING_PRESET_ENABLED] = False')", (True, True))
SPEC[1274] = ("(M('thermal_model').ThermalParameters.from_config({'two_zone_mode': 'auto', 'upper_floor_thermal_mass': 3.0, 'lower_floor_thermal_mass': 8.0, 'upper_floor_heat_loss': 0.1, 'lower_floor_heat_loss': 0.1}).two_zone_enabled, M('thermal_model').ThermalParameters.from_config({'two_zone_mode': 'auto'}).two_zone_enabled, C.TWO_ZONE_MODES)", (True, False, ('auto', 'on', 'off')))
SPEC[1273] = ("('_clear_absent' in PY[CF], 'thermal_model' in [r.step for r in M('config_flow')._OPTION_FIELDS])", (True, True))
_TM = "M('thermal_model')"
SPEC[1304] = (f"({_TM}.levels_clamped({{'compressor_modulation': 'on_off'}}), list({_TM}.project_planned_levels(_np.array([0.4, 3.0, 9.0]), 1.0, 5.0)))", (True, [1.0, 3.0, 5.0]))
SPEC[1305] = (f"{_TM}.levels_clamped({{'compressor_modulation': 'modulating'}})", False)
SPEC[1306] = (f"({_TM}.levels_clamped({{'heat_pump_switch_entity': 'switch.hp', 'space_setpoint_entity': 'number.sp'}}), {_TM}.levels_clamped({{'heat_pump_switch_entity': 'switch.hp', 'space_setpoint_entity': 'number.sp', 'compressor_freq_entity': 'number.f'}}))", (True, False))
SPEC[1317] = ("(M('cop_law').parse_map(''), M('cop_law').law_anchor(None))", (None, None))
SPEC[1318] = ("(M('cop_law').parse_map('0 7\\n35 4 5').fingerprint != M('cop_law').parse_map('0 7\\n35 4 6').fingerprint,) + has('cop_law.py', 'return None if cop_map is None else cop_map.fingerprint')", (True, True))
SPEC[1319] = ("has('cop_law.py', 'if params.defrost_derate is not None and not params.cop_map.includes_defrost:')", (True,))
SPEC[1322] = ("(M('flow_meter').learns_cop({'cop_learning_enabled': False}),) + has('coordinator.py', 'COP_REFUSED_LEARNING_OFF')", (False, True))
SPEC[1526] = ("has('flow_meter.py', 'return {\"base\": \"cop_entity_needs_power\"}')", (True,))
SPEC[1318] = ("(M('cop_law').parse_map('-7 2 7\\n35 2.5 3.5 4.5\\n45 2.0 3.0 3.8').fingerprint != M('cop_law').parse_map('-7 2 7\\n35 2.5 3.5 4.6\\n45 2.0 3.0 3.8').fingerprint,) + has('cop_law.py', 'return None if cop_map is None else cop_map.fingerprint')", (True, True))
SPEC[1353] = ("sorted(M('tariff')._one_per_day([(5.0, 'd1'), (4.0, 'd1'), (3.0, 'd1'), (2.0, 'd2')]))", [(2.0, 'd2'), (5.0, 'd1')])
SPEC[1354] = ("(F.EDEF['peak_tariff_distinct_days'],) + has('tariff.py', '        if tariff.distinct_days:')", (True, True))
SPEC[1342] = ("('window_minutes' in M('tariff').CapacityTariff.__dataclass_fields__, F.EDEF['peak_tariff_window_minutes'])", (True, 60))
SPEC[1376] = ("(list(M('pv')._apply_meter_step0(_np.array([1.0, 2.0, 3.0]), 9.0, 5.0)),)", ([5.0, 2.0, 3.0],))
for _i in (1358, 1372):
    SPEC[_i] = ("('def surplus_kw(' in PY[P+'pv.py'], 'def blended_block_prices(' in PY[P+'pv.py'], F.EDEF['pv_enabled'])", (True, True, False))
SPEC[1384] = ("has('away.py', 'await _apply_return(\\n            state, override_return_time, now, comfort_temp, estimate_recovery\\n        )', 'def estimate_recovery_hours(')", (True, True))
SPEC[1391] = ("has('away.py', '    if override_active:\\n        state.active = True\\n        state.source = \"service\"')", (True,))
for _i in (876, 1394):
    SPEC[_i] = ("has('away.py', 'bands = _setback_fields(opt_config, state)', 'floor = min(floor, setback)')", (True, True))
SPEC[1395] = ("('return_time' not in PY[P+'legionella.py'] and 'away' not in PY[P+'dhw_planner.py'][PY[P+'dhw_planner.py'].index('def _place_legionella_step('):PY[P+'dhw_planner.py'].index('def _place_legionella_step(')+900],)", (True,))
SPEC[1400] = ("(M('quick_setup').derive.__name__, 'async def async_step_quick_setup(' in PY[CF])", ('derive', True))
SPEC[1401] = ("('modbus_prefill' in PY[CF], 'async_step_modbus_prefill' in PY[CF])", (True, True))
SPEC[1455] = ("(F.EDEF['staleness_watchdog_enabled'], 'stale' in PY[P+'inputs.py'], 'learning_freeze' in PY[P+'coordinator.py'])", (True, True, True))
SPEC[1456] = ("(F.EDEF['staleness_max_age_scale'], 'STALENESS_SCALE_MIN' in dir(C))", (1.0, True))
for _i in (1458, 1459):
    SPEC[_i] = ("(F.EDEF['comfort_learning_enabled'], 'def reset(self) -> None:' in PY[P+'comfort_learning.py'], 'comfort' in ' '.join(e for p, es in DE['entity'].items() for e in es if p in ('sensor', 'button')))", (False, True, True))
SPEC[1460] = ("(F.EDEF['system_identification_enabled'], 'system_identification_disabled' in PY[P+'button.py'])", (False, True))
SPEC[1463] = ("(M('sysid').PHASE_ABORTED, M('sysid').DEFAULT_MAX_EXCURSION_C)", ('aborted', 0.8))
SPEC[1465] = ("(F.EDEF['price_prior_enabled'],) + has('price_model.py', 'def observe_day(')", (True, True))
SPEC[1471] = ("has('debugger.py', 'await _store(hass, entry.entry_id).async_remove()')", (True,))
SPEC[1468] = ("('debugger' in PY[P+'debugger.py'], M('debugger').TRACE_EVERY.total_seconds())", (True, 60.0))
_FMR = "M('flow_meter').metered_run"
SPEC[1552] = (f"({_FMR}(True, 'dhw', False), {_FMR}(True, 'dhw', True), {_FMR}(True, 'space', False))", (M('flow_meter').RUN_UNSEEN, M('flow_meter').RUN_METERED, M('flow_meter').RUN_METERED))
for _i in (1521, 1530):
    SPEC[_i] = (f"({_FMR}(True, 'dhw', False), {_FMR}(True, 'dhw', True))", (M('flow_meter').RUN_UNSEEN, M('flow_meter').RUN_METERED))
SPEC[1553] = ("has('flow_meter.py', '    if cfg.get(const.CONF_HEAT_ENERGY_ENTITY):\\n        return None\\n    if cfg.get(const.CONF_THERMAL_POWER_ENTITY):')", (True,))
SPEC[1514] = SPEC[1553]
SPEC[1505] = SPEC[1553]
SPEC[1555] = ("('Never the pump' not in '', 'def read_house_heat_kw(' in PY[P+'flow_meter.py'], 'HOUSE_HEAT_KEYS' in PY[P+'flow_meter.py'])", (True, True, True))
for _i in (1558, 1560):
    SPEC[_i] = ("('HOUSE_HEAT_KEYS' in PY[P+'flow_meter.py'], 'def needs_probes(' in PY[P+'flow_meter.py'])", (True, True))
SPEC[1563] = ("has('config_flow.py', 'errors[CONF_FREQ_CONTROL_MODE] = \"freq_control_needs_number\"')", (True,))
SPEC[1550] = SPEC[1563]
SPEC[1561] = ("(C.DEFAULT_FREQ_CONTROL_MODE, C.FREQ_MODE_OBSERVE)", ('observe', 'observe'))
SPEC[1546] = SPEC[1561]
for _i in (1564, 1565, 1567):
    SPEC[_i] = ("(F.EDEF['compressor_freq_min_hz'], F.EDEF['compressor_freq_max_hz'], 'def resolve_reading(' in PY[P+'freq_control.py'])", (20.0, 120.0, True))
SPEC[1570] = ("(lambda s: (s.mean_c, s.spread_c))(M('rooms').summarize([M('rooms').RoomReading('sensor.a', 20.0), M('rooms').RoomReading('sensor.b', 22.0)]))", (21.0, 2.0))
SPEC[1577] = ("M('rooms').usable_c(M('rooms').RoomReading('sensor.a', 20.0, problem='stale'))", None)
SPEC[1580] = ("sorted(M('rooms').TARGET_COUNTS_IN)", ['auto', 'heat'])
SPEC[1571] = ("(F.EDEF['room_lift_enabled'], M('rooms').ROOM_LIFT_CAP_C)", (False, 1.0))
SPEC[1572] = ("row('room_temperature_entities','required')", [False])
SPEC[1607] = ("('CONF_HEAT_PUMP_MODE_ENTITY' in PY[P+'pump_arbiter.py'], 'return inp.mode != MODE_OFF and duty_mode(inp.config) == DUTY_CONTROL' in PY[P+'pump_arbiter.py'])", (True, True))
SPEC[1613] = ("('supply_hold' in PY[P+'supply_hold.py'] and 'ISSUE_COOLING' in PY[P+'supply_hold.py'],)", (True,))
SPEC[1614] = ("(M('supply_hold').ISSUE_COOLING, F.EDEF['no_cooling_circuit'])", ('pump_mode_cooling', False))
SPEC[1616] = ("('observe' in C.PUMP_DUTY_MODES, 'duty_ledger' in PY[P+'pump_arbiter.py'])", (True, True))
SPEC[1617] = ("('def on_off_service(entity_id: str, on: bool) -> tuple[str, str]:' in PY[P+'pump_arbiter.py'],)", (True,))
for _i in (1502, 1506, 1507):
    SPEC[_i] = ("('CONF_ENERGY_ENTITY' in PY[P+'coordinator.py'] and 'CONF_HEAT_ENERGY_ENTITY' in PY[P+'coordinator.py'], 'def recount_dhw' in PY[P+'heat_energy.py'] or 'recount_dhw' in PY[P+'heat_energy.py'])", (True, True))
for _i in (1516, 1519, 1528):
    SPEC[_i] = ("(M('thermal_model')._estimated('estimate', 'sensor.x'), M('thermal_model')._estimated('meter', 'sensor.estimated_x'))", (True, False))
SPEC[1534] = ("('house_power_entity' in PY[P+'tariff.py'] or 'CONF_HOUSE_POWER_ENTITY' in PY[P+'coordinator.py'],)", (True,))
SPEC[1549] = ("has('freq_control.py', 'def resolve_reading(')", (True,))
SPEC[1509] = ("('_commanded_power' in PY[P+'coordinator.py'], '_measured_power' in PY[P+'coordinator.py'])", (True, True))
for _i in (1510, 1513):
    SPEC[_i] = ("('measured_power_kw=self._measured_power' in PY[P+'coordinator.py'],)", (True,))
SPEC[1503] = ("('CONF_ENERGY_ENTITY' in PY[P+'heat_energy.py'] or 'energy' in PY[P+'heat_energy.py'],)", (True,))
SPEC[979] = ("('FLOW_BIAS_CLAMP_K' in PY[P+'flow_lift.py'], row('flow_curve_cop_enabled','default'))", (True, [False]))
SPEC[980] = ("('flow_curve_cop' in PY[P+'accuracy.py'] or 'flow_c' in PY[P+'accuracy.py'],)", (True,))
SPEC[1026] = ("(row('combi_potable_volume_l','min'),)", ([0],))
SPEC[481] = ("has('assistant_flow.py', 'return await self.async_step_quick_setup()')", (True,))
SPEC[488] = SPEC[481]
NOCLAIM2.update({1349, 1418, 1427, 1433, 1434, 1436, 1440, 1443, 1453, 1454, 1457, 1464, 1515, 1518, 1527, 1545, 1547, 1548, 133, 1177})
SPEC[1607] = ("('\"mode\": cfg.heat_pump_mode_entity,' in PY[P+'pump_arbiter.py'], 'return inp.mode != MODE_OFF and duty_mode(inp.config) == DUTY_CONTROL' in PY[P+'pump_arbiter.py'])", (True, True))
SPEC[980] = ("has('flow_lift.py', 'supply = reader.read(CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY)', 'self.last_supply_c = (')", (True, True))
for _i in (208, 948):
    SPEC[_i] = ("(M('thermal_model').ThermalParameters.from_config({'dhw_setpoint': 52.0}).dhw_max_temp,)", (52.0,))
for _i in (210, 950):
    SPEC[_i] = ("('dhw_cycle_temp' in PY[P+'thermal_model.py'], 'def dhw_hard_max_temp(self) -> float:' in PY[P+'thermal_model.py'])", (True, True))
for _i in (209, 949):
    SPEC[_i] = ("has('dhw_planner.py', 'def _within_ceiling(requirement: Any, max_temp: Any)')", (True,))
SPEC[216] = ("has('coordinator.py', '\"dhw_cooling_rate_learned\": self._dhw_learner.standby.samples > 0,') + has('dhw_learning.py', 'class StandbyCooling:')", (True, True))
for _i in (224, 225):
    SPEC[_i] = ("(F.EDEF.get('dhw_enabled', C.DEFAULT_DHW_ENABLED) if hasattr(C, 'DEFAULT_DHW_ENABLED') else None, 'dhw_enabled = self.model.params.dhw_enabled' in PY[P+'optimizer.py'])", (getattr(C, 'DEFAULT_DHW_ENABLED', None), True))
SPEC[886] = ("has('coordinator.py', 'if rh is None or room is None or not np.isfinite(room):\\n            return None')", (True,))
SPEC[888] = ("has('coordinator.py', 'if not ctx._config.mold_guard_enabled:\\n            return None', 'mold_safe_room_floor(')", (True, True))
SPEC[889] = ("has('coordinator.py', 'else ctx._config.target_temperature', 'return np.asarray(np.minimum(floors, cap))')", (True, True))
for _i in (890, 891):
    SPEC[_i] = ("(F.EDEF['mold_floor_breach_margin'],) + has('binary_sensor.py', 'margin: float = self.coordinator.effective_config.mold_floor_breach_margin')", (0.5, True))
SPEC[892] = ("round(M('thermal_model').mold_safe_room_floor(20.0, 50.0, 0.0, 0.75) - (0.0 + (M('thermal_model').dew_point_for_pressure(0.5 * M('thermal_model').saturation_vapor_pressure(20.0) / 0.8) - 0.0) / 0.75), 9)", 0.0)
