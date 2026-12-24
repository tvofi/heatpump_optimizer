head=a9eca8bb69fcea22e4d3f1f6fced4df83a1069cc
target=a9eca8bb69fcea22e4d3f1f6fced4df83a1069cc
merge=f1b9581570094223a67de8298de216f4787ea097
main=9e8d9ab5f87b0ee0675a2e0323313b6158453bba
tree=d6a40015fb5173a9330b42771ab5f9bae95aa91f
## commands and rc
run rc=1
stress rc=0
structure rc=0
class_ratchet rc=0
policy_lint rc=0
brief_lint rc=0
no_copies rc=0
mutation_table rc=0
finite_boundary rc=0
## FAIL lines
[run] 41:  [01:35:47] FAILED python3 tests/case_select.py run tests/features.py --sample (1738s)
[run] 2878:  ok   an unresolvable recorded_at FAILS the ratchet, it is not merely noted (#361)
[run] 4345:  ok   the ratchet FAILS on an improvement instead of printing a note (#350)
[run] 4955:  FAIL _bootstrap drops the package directory so datetime is stdlib  [here=/home/user/heatpump_optimizer/custom_components/heatpump_optimizer path0='/tmp/g511-_41zg15a']
[run] 5288:  ok   a pump command that FAILED is not remembered as done
[run] 8228:1 of 6487 FEATURE CHECKS FAILED
[run] 8229:>>> FAILED: python3 tests/case_select.py run tests/features.py --sample
[run] 10640:  XFAIL (known defect) flat-price 1z valved (carnot=True): deferred_energy_cost credits cap COP, creating phantom savings  [sav=1.6533 def=-4.6834 buf=26.60->48.23]
[run] 10643:  XFAIL (known defect) flat-price 2z unvalved: equilibrium savings delta exceeds tolerance  [sav=-2.3952 sav%=-14.49% def=4.7357]
[run] 13082:  ok   R11-HOTFIX-10416: scenario-savings entry first load: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
[run] 13084:  ok   R11-HOTFIX-10416: scenario-savings entry reload: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
[run] 13085:  ok   R11-HOTFIX-10416 harness fidelity: a truthy non-coroutine on_unload return raises TypeError, skips the earlier-registered callback and ends FAILED_UNLOAD
[run] 13285:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
[run] 13289:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
[run] 13293:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
[run] 13297:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
[run] 13301:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
[run] 13302:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
[run] 13303:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
[run] 13304:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
[class_ratchet] 412:CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
## ran: run stress structure class_ratchet policy_lint brief_lint no_copies mutation_table finite_boundary 
## did not run: none
VERDICT: FAIL
