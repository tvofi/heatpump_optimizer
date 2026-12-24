VERDICT: INCOMPLETE

head=0339d2253b5a914cba7cd4d3d9b01b2c43db0a04
target=37b1d71b55b40c929bc026e57fbfbebca4f203ed
main=dc1c212439
tree=c173fad1cf561fe7cda7771486b63a3cc7113258

## Planned commands
- dst_checks rc=1
- layout rc=1
- entities rc=1
- derive_closures NOT RUN

## Steps
### dst_checks.base
    |   FAIL 12:07:33 floors to 12:00:00 with tz and date intact  [got 2026-08-26T10:00:00+00:00]
    |   ok   a boundary instant is its own anchor
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    |   ok   optimize() receives the snapped anchor, not the raw 12:07 instant
    |
    |   FAIL the fold-night outage stamped its last-good at the pre-fold instant  [stamped 2026-10-24 22:30:00+00:00]
    |   ok   a mode unreadable for a TRUE 3 h 20 min is expired, not held good
    |   ok   NULL CONTROL: the plain night expires the same-age mode identically
    |   ok   a defrost running the fold's true 2 h books 7200 s of duty
    |
    |   FAIL a naive last tick past the gap floor opens the outage window  [recovery until None]
    |   FAIL NULL CONTROL: a naive last tick 10 min ago opens nothing  [recovery until datetime.datetime(2026, 8, 26, 12, 0, tzinfo=datetime.timezone.utc)]
    |   ok   three naive immersion events inside 14 days ask for the readiness margin
    |   ok   a naive stamp is UTC to utc_elapsed_seconds under a non-UTC process zone
    |
    |   FAIL NULL CONTROL: a naive last tick 10 min ago opens nothing  [recovery until datetime.datetime(2026, 8, 26, 12, 0, tzinfo=datetime.timezone.utc)]
    |   ok   three naive immersion events inside 14 days ask for the readiness margin
    |   ok   a naive stamp is UTC to utc_elapsed_seconds under a non-UTC process zone
    | 
    |
    |   FAIL the replay lane's price walk labels every true quarter of the day in the zone  [(quarters, steps, labels in zone) {'spring': (104, {900.0}, False), 'autumn': (108, {900.0}, False), 'plain': (108, {900.0}, False)}]
    |   ok   no production seam does wall-clock arithmetic across either transition
    |   FAIL NULL CONTROL: the plain day reads no seam, and the tracer did run  [plain [], exempt label hits 0]
    | 
    |
    |   FAIL NULL CONTROL: the plain day reads no seam, and the tracer did run  [plain [], exempt label hits 0]
    | 
    | -- the manual override lasts its stated length in true time (#1756, D9)
    |   ok   a default override applied the evening before either transition lasts 20 true hours
    |
    |   FAIL away: hours until a presence end time typed across the fold are the true 4, not the wall 3  [5.0]
    |   ok   sysid identify: samples straddling the fold fit as the same instants labelled in UTC
    |   ok   sysid slab series: the interval lengths across the fold are the true quarters
    |   ok   sysid adoption gate: the settle interval across the fold is the true hour, as in UTC
    |
    |   FAIL spring forward: a 7-minute true run (67 on the wall) is held by MIN_ON, not cut  [(turn_off, held) (0, 'min_on')]
    |   ok   fall back: 2 true minutes to the cycle end are held by MIN_OFF, not cut
    |   ok   NULL CONTROL: past both minimums on the transition day the warm room is cut
    |   ok   R10-CLONE-2238 P2: the house and lower-floor loss learners both gate the residual through loss_residual_rejected
    |
    | 8 of 162 DST / QUARTER-GRID CHECKS FAILED
    |
  last 40 lines:
    |   ok   and every Home Assistant module those import is one of the loader's stubs (stdlib and numpy aside)
    | 
    | -- early cut-off: the minimum run and stop are true time across a DST change
    |   FAIL spring forward: a 7-minute true run (67 on the wall) is held by MIN_ON, not cut  [(turn_off, held) (0, 'min_on')]
    |   ok   fall back: 2 true minutes to the cycle end are held by MIN_OFF, not cut
    |   ok   NULL CONTROL: past both minimums on the transition day the warm room is cut
    |   ok   R10-CLONE-2238 P2: the house and lower-floor loss learners both gate the residual through loss_residual_rejected
    |   ok   R10-CLONE-2238 P2: loss_residual_rejected keeps a residual at the bound (either sign) and refuses one just past it
    |   ok   R10-CLONE-2238 P9: window_factors and plan_window_days both walk the windows through _window_starts
    | 
    | -- a hot-water window binds from the quarter hour it opens in (#4242)
    |   ok   an off-grid window requires what its twin started on the quarter hour at or before it does, every D12 row
    |   ok   a schedule whose windows all start on the quarter hour binds as typed (the null control)
    |   ok   a learned window's label is the one typed, entered from the step it opens in, wrapping or not, and left at its end
    |   ok   the plan counts down to the step a window binds from; unbound readers keep the minutes typed
    |   ok   the in-window flag, the next-window hours and boost read the window from the step it binds from
    | 
    | -- R12-SEAM-kernel-time: drift owns instants, DST arithmetic and overflow bounds
    |   ok   dhw_approach: passed_minutes and source_stamp use true elapsed time across DST
    |   ok   pump_arbiter._leased: 90 min lease measures true elapsed minutes across DST
    |   ok   price_tiles.take: steady tile clock uses true elapsed time across spring DST
    |   ok   draw_range._segment_row: settle gate counts true elapsed minutes across spring DST
    |   ok   plan_slots: final slot end advances in UTC across the autumn fold
    |   ok   wood_fuel.simulate_wood_slots: steps across autumn fold and spring gap match UTC step grid
    |   ok   wood_fuel.wood_slots_to_kw: autumn fold hour [4, 5, 6, 7] activates steps [5, 6] only
    |   ok   wood_fuel.detected_wood_slots: true UTC step width across autumn fold and spring gap
    |   ok   wood_fuel.cheaper_windows: contiguous runs stay merged with true UTC endpoints across DST
    |   ok   wood_fuel._scan_wood_night: autumn fold compares instants, skipping past fold=0 step
    |   ok   plan_step.covering_index: UTC bisect and span across autumn fold and spring gap
    |   ok   plan_step.covering_index: a lookup in 1024 datetimes converts at most a bisection's worth
    |   ok   coordinator._current_humidity: the nearest row is nearest in UTC across the autumn fold
    |   ok   debugger: replay_window, fit_download, and trace gap math use true UTC instants across DST
    |   ok   coordinator._fabricated_forecast: hourly rows walk in UTC across spring DST
    |   ok   drift.stored_instant and comparable_ts bound overflow edge instants and preserve naive_zone
    |   ok   external instant and number parsers reject unrepresentable edge values without OverflowError
    |   ok   remaining P7 elapsed/shift sites measure true time across spring DST
    |   ok   null control: plain non-DST dhw_approach and in-range stored_instant agree
    |   ok   a state's age is 60 real minutes over both 2026 clock changes (D1-s2-79); null: over a January hour, and a naive stamp has no age
    | 
    | 8 of 162 DST / QUARTER-GRID CHECKS FAILED
### dst_checks
    |   FAIL 12:07:33 floors to 12:00:00 with tz and date intact  [got 2026-08-26T10:00:00+00:00]
    |   ok   a boundary instant is its own anchor
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    |   ok   optimize() receives the snapped anchor, not the raw 12:07 instant
    |
    |   FAIL the fold-night outage stamped its last-good at the pre-fold instant  [stamped 2026-10-24 22:30:00+00:00]
    |   ok   a mode unreadable for a TRUE 3 h 20 min is expired, not held good
    |   ok   NULL CONTROL: the plain night expires the same-age mode identically
    |   ok   a defrost running the fold's true 2 h books 7200 s of duty
    |
    |   FAIL a naive last tick past the gap floor opens the outage window  [recovery until None]
    |   FAIL NULL CONTROL: a naive last tick 10 min ago opens nothing  [recovery until datetime.datetime(2026, 8, 26, 12, 0, tzinfo=datetime.timezone.utc)]
    |   ok   three naive immersion events inside 14 days ask for the readiness margin
    |   ok   a naive stamp is UTC to utc_elapsed_seconds under a non-UTC process zone
    |
    |   FAIL NULL CONTROL: a naive last tick 10 min ago opens nothing  [recovery until datetime.datetime(2026, 8, 26, 12, 0, tzinfo=datetime.timezone.utc)]
    |   ok   three naive immersion events inside 14 days ask for the readiness margin
    |   ok   a naive stamp is UTC to utc_elapsed_seconds under a non-UTC process zone
    | 
    |
    |   FAIL the replay lane's price walk labels every true quarter of the day in the zone  [(quarters, steps, labels in zone) {'spring': (104, {900.0}, False), 'autumn': (108, {900.0}, False), 'plain': (108, {900.0}, False)}]
    |   ok   no production seam does wall-clock arithmetic across either transition
    |   FAIL NULL CONTROL: the plain day reads no seam, and the tracer did run  [plain [], exempt label hits 0]
    | 
    |
    |   FAIL NULL CONTROL: the plain day reads no seam, and the tracer did run  [plain [], exempt label hits 0]
    | 
    | -- the manual override lasts its stated length in true time (#1756, D9)
    |   ok   a default override applied the evening before either transition lasts 20 true hours
    |
    |   FAIL away: hours until a presence end time typed across the fold are the true 4, not the wall 3  [5.0]
    |   ok   sysid identify: samples straddling the fold fit as the same instants labelled in UTC
    |   ok   sysid slab series: the interval lengths across the fold are the true quarters
    |   ok   sysid adoption gate: the settle interval across the fold is the true hour, as in UTC
    |
    |   FAIL spring forward: a 7-minute true run (67 on the wall) is held by MIN_ON, not cut  [(turn_off, held) (0, 'min_on')]
    |   ok   fall back: 2 true minutes to the cycle end are held by MIN_OFF, not cut
    |   ok   NULL CONTROL: past both minimums on the transition day the warm room is cut
    |   ok   R10-CLONE-2238 P2: the house and lower-floor loss learners both gate the residual through loss_residual_rejected
    |
    | 8 of 162 DST / QUARTER-GRID CHECKS FAILED
    |
  last 40 lines:
    |   ok   and every Home Assistant module those import is one of the loader's stubs (stdlib and numpy aside)
    | 
    | -- early cut-off: the minimum run and stop are true time across a DST change
    |   FAIL spring forward: a 7-minute true run (67 on the wall) is held by MIN_ON, not cut  [(turn_off, held) (0, 'min_on')]
    |   ok   fall back: 2 true minutes to the cycle end are held by MIN_OFF, not cut
    |   ok   NULL CONTROL: past both minimums on the transition day the warm room is cut
    |   ok   R10-CLONE-2238 P2: the house and lower-floor loss learners both gate the residual through loss_residual_rejected
    |   ok   R10-CLONE-2238 P2: loss_residual_rejected keeps a residual at the bound (either sign) and refuses one just past it
    |   ok   R10-CLONE-2238 P9: window_factors and plan_window_days both walk the windows through _window_starts
    | 
    | -- a hot-water window binds from the quarter hour it opens in (#4242)
    |   ok   an off-grid window requires what its twin started on the quarter hour at or before it does, every D12 row
    |   ok   a schedule whose windows all start on the quarter hour binds as typed (the null control)
    |   ok   a learned window's label is the one typed, entered from the step it opens in, wrapping or not, and left at its end
    |   ok   the plan counts down to the step a window binds from; unbound readers keep the minutes typed
    |   ok   the in-window flag, the next-window hours and boost read the window from the step it binds from
    | 
    | -- R12-SEAM-kernel-time: drift owns instants, DST arithmetic and overflow bounds
    |   ok   dhw_approach: passed_minutes and source_stamp use true elapsed time across DST
    |   ok   pump_arbiter._leased: 90 min lease measures true elapsed minutes across DST
    |   ok   price_tiles.take: steady tile clock uses true elapsed time across spring DST
    |   ok   draw_range._segment_row: settle gate counts true elapsed minutes across spring DST
    |   ok   plan_slots: final slot end advances in UTC across the autumn fold
    |   ok   wood_fuel.simulate_wood_slots: steps across autumn fold and spring gap match UTC step grid
    |   ok   wood_fuel.wood_slots_to_kw: autumn fold hour [4, 5, 6, 7] activates steps [5, 6] only
    |   ok   wood_fuel.detected_wood_slots: true UTC step width across autumn fold and spring gap
    |   ok   wood_fuel.cheaper_windows: contiguous runs stay merged with true UTC endpoints across DST
    |   ok   wood_fuel._scan_wood_night: autumn fold compares instants, skipping past fold=0 step
    |   ok   plan_step.covering_index: UTC bisect and span across autumn fold and spring gap
    |   ok   plan_step.covering_index: a lookup in 1024 datetimes converts at most a bisection's worth
    |   ok   coordinator._current_humidity: the nearest row is nearest in UTC across the autumn fold
    |   ok   debugger: replay_window, fit_download, and trace gap math use true UTC instants across DST
    |   ok   coordinator._fabricated_forecast: hourly rows walk in UTC across spring DST
    |   ok   drift.stored_instant and comparable_ts bound overflow edge instants and preserve naive_zone
    |   ok   external instant and number parsers reject unrepresentable edge values without OverflowError
    |   ok   remaining P7 elapsed/shift sites measure true time across spring DST
    |   ok   null control: plain non-DST dhw_approach and in-range stored_instant agree
    |   ok   a state's age is 60 real minutes over both 2026 clock changes (D1-s2-79); null: over a January hour, and a naive stamp has no age
    | 
    | 8 of 162 DST / QUARTER-GRID CHECKS FAILED
### entities
    |   ok   R11-HOTFIX-10416: scenario-savings entry first load: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and leaves no backfill running
    |   ok   R11-HOTFIX-10416: scenario-savings entry reload: setup schedules the backfill (precondition)
    |   ok   #4469: scenario-savings entry reload: nothing is held under the entry id in hass.data
    |   ok   R11-HOTFIX-10416: scenario-savings entry reload: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and leaves no backfill running
    |
    |   ok   R11-HOTFIX-10416: scenario-savings entry reload: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and leaves no backfill running
    |   ok   R11-HOTFIX-10416 harness fidelity: a truthy non-coroutine on_unload return raises TypeError, skips the earlier-registered callback and ends FAILED_UNLOAD
    |   ok   R11-HOTFIX-10416 harness fidelity control: a None return unloads, every callback runs
    |   ok   R11-HOTFIX-10416 harness fidelity control: a coroutine return is awaited and unloads
    |
    |   ok   R11-HOTFIX-10416 harness fidelity: a truthy non-coroutine on_unload return raises TypeError, skips the earlier-registered callback and ends FAILED_UNLOAD
    |   ok   R11-HOTFIX-10416 harness fidelity control: a None return unloads, every callback runs
    |   ok   R11-HOTFIX-10416 harness fidelity control: a coroutine return is awaited and unloads
    |   ok   R11-HOTFIX-10416 census precondition: every 'async_on_unload' string is a getattr(entry, ..) assigned to on_unload
    |
    |   FAIL every tracked file is either measured or deliberately classified  [these force the FULL suite when touched: r12-closures/RESULT.md, r12-closures/logs/dst_checks.fails, r12-closures/logs/dst_checks.log, r12-closures/logs/layout.fails, r12-closures/logs/layout.log, r12-closures/logs/python.txt, r12-closures/logs/scripts.tsv]
    |   ok   exactly one handover, with no date in its name
    |   ok   the handover names the commit it reflects
    |   ok   and that commit is reachable from HEAD
    |
    |   FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', 'button.heat_pump_optimizer_learning_finalize_debug', 'button.heat_pump_optimizer_learning_measure_power_response', 'button.heat_pump_optimizer_learning_reset_comfort_weight', 'button.heat_pump_optimizer_learning_reset_heat_loss', 'button.heat_pump_optimizer_learning_run_system_identification', 'button.heat_pump_optimizer_optimize_now', 'button.heat_pump_optimizer_prediction_diagnose_last_interval', 'climate.heat_pump_optimizer', 'datetime.heat_pump_optimizer_away_return', 'sensor.heat_pump_optimizer_buffer_tank_temperature_model', 'sensor.heat_pump_optimizer_compressor_frequency_advisor', 'sensor.heat_pump_optimizer_compressor_starts', 'sensor.heat_pump_optimizer_cost_baseline', 'sensor.heat_pump_optimizer_cost_contract_comparison', 'sensor.heat_pump_optimizer_cost_current_electricity_price', 'sensor.heat_pump_optimizer_cost_monthly_peak_power', 'sensor.heat_pump_optimizer_cost_power_headroom', 'sensor.heat_pump_optimizer_cost_predicted', 'sensor.heat_pump_optimizer_dhw_cost', 'sensor.heat_pump_optimizer_dhw_energy', 'sensor.heat_pump_optimizer_dhw_heating_cost', 'sensor.heat_pump_optimizer_dhw_heating_schedule', 'sensor.heat_pump_optimizer_dhw_heavy_day_demand', 'sensor.heat_pump_optimizer_dhw_mixed_water', 'sensor.heat_pump_optimizer_dhw_setpoint_advisor', 'sensor.heat_pump_optimizer_dhw_temperature', 'sensor.heat_pump_optimizer_ecl110_displace', 'sensor.heat_pump_optimizer_ecl110_effective_displace', 'sensor.heat_pump_optimizer_floor_heating_return_temperature', 'sensor.heat_pump_optimizer_heat_pump_action', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer', 'sensor.heat_pump_optimizer_indoor_temperature_predicted', 'sensor.heat_pump_optimizer_last_optimization', 'sensor.heat_pump_optimizer_learning_comfort_weight', 'sensor.heat_pump_optimizer_learning_estimated_cop', 'sensor.heat_pump_optimizer_learning_model_status', 'sensor.heat_pump_optimizer_learning_observed_cop', 'sensor.heat_pump_optimizer_lifetime_cost_total_heating', 'sensor.heat_pump_optimizer_lifetime_space_heating_cost', 'sensor.heat_pump_optimizer_lifetime_space_heating_energy', 'sensor.heat_pump_optimizer_lifetime_total_energy', 'sensor.heat_pump_optimizer_lower_floor_temperature', 'sensor.heat_pump_optimizer_measured_power', 'sensor.heat_pump_optimizer_model_restart_advisor', 'sensor.heat_pump_optimizer_next_optimization', 'sensor.heat_pump_optimizer_optimal_setpoint', 'sensor.heat_pump_optimizer_optimization_mode', 'sensor.heat_pump_optimizer_optimization_schedule', 'sensor.heat_pump_optimizer_optimization_schedule_steps', 'sensor.heat_pump_optimizer_optimization_status', 'sensor.heat_pump_optimizer_outdoor_temperature_optimizer', 'sensor.heat_pump_optimizer_plan_dhw_heating', 'sensor.heat_pump_optimizer_plan_monthly_savings', 'sensor.heat_pump_optimizer_plan_narrative', 'sensor.heat_pump_optimizer_plan_optimization_score', 'sensor.heat_pump_optimizer_plan_predicted_savings', 'sensor.heat_pump_optimizer_plan_savings_percentage', 'sensor.heat_pump_optimizer_plan_space_heating', 'sensor.heat_pump_optimizer_prediction_accuracy', 'sensor.heat_pump_optimizer_predictive_optimization_insight', 'sensor.heat_pump_optimizer_recommended_power', 'sensor.heat_pump_optimizer_sensor_gap_advisor', 'sensor.heat_pump_optimizer_slab_temperature_estimated', 'sensor.heat_pump_optimizer_solar_heat_gain', 'sensor.heat_pump_optimizer_solar_irradiance', 'sensor.heat_pump_optimizer_solar_surplus_forecast', 'sensor.heat_pump_optimizer_thermal_battery_charge', 'sensor.heat_pump_optimizer_thermal_battery_energy', 'sensor.heat_pump_optimizer_upper_floor_temperature', 'sensor.heat_pump_optimizer_valve_target_recommendation', 'sensor.heat_pump_optimizer_wood_burn_advisor', 'switch.heat_pump_optimizer_away', 'switch.heat_pump_optimizer_block_dhw', 'switch.heat_pump_optimizer_block_space', 'switch.heat_pump_optimizer_boost_space', 'switch.heat_pump_optimizer_dhw_boost', 'switch.heat_pump_optimizer_external_heat_ignore_block', 'switch.heat_pump_optimizer_optimizer_active']; extra=['sensor.not_ours']]
    |   ok   a3:roster fails when the registered ids are not collect()'s set
    |   ok   a3:orjson serialises through Home Assistant's json_bytes
    |   ok   a3:orjson  [0 failed HA json_bytes]
    |
    |   FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
    |   ok   a3:orjson fails a payload orjson rejects, and passes a finite one
    |   ok   a3:orjson  [0 failed HA json_bytes]
    |   ok   json_bytes_ha returning b"{}" leaves a3:orjson green on an orjson-illegal payload
    |
    |   FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
    |   ok   a3:finite  [0 non-finite]
    |   ok   a3:finite fails a non-finite attribute and passes a finite one
    |   ok   a3:device_class_state_class reads DEVICE_CLASS_STATE_CLASSES
    |
    |   FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
    |   ok   a3:device_class_state_class  [0 forbidden pair(s)]
    |   ok   a3:device_class_state_class fails a pair the HA table forbids
    |   ok   a3:no_constructor_defaults  [0 constructor default(s) published as available]
    |
    |   FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
    |   FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    |   FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    |   FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    |
    |   FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    |   FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    |   FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    |   ok   a3:no_constructor_defaults fails an empty sweep
    |
    |   FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    |   FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    |   ok   a3:no_constructor_defaults fails an empty sweep
    |   ok   a3:no_constructor_defaults passes unavailable records
    |
    |   FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    |   ok   a3:no_constructor_defaults fails an empty sweep
    |   ok   a3:no_constructor_defaults passes unavailable records
    |   ok   a3:no_constructor_defaults fails available indoor at the constructor default
    |
    |   FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
    |   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    |   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    |   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    |
    |   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    |   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    |   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    |   ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    |
    |   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    |   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    |   ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    |   ok   a4:failed  [last_update_success=False]
    |
    |   FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    |   ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    |   ok   a4:failed  [last_update_success=False]
    |   FAIL a4:failed  [last_update_success=True]
    |
    |   FAIL a4:failed  [last_update_success=True]
    |   ok   a4:failed fails when last_update_success stayed True
    |   ok   a4:unavailable  [2 unavailable]
    |   FAIL a4:unavailable  [0 still published: []]
    |
    |   FAIL a4:unavailable  [0 still published: []]
    |   FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    |   ok   a4:unavailable fails an empty sweep and a leftover available state
    |   ok   a4:buttons  [1 button(s) unavailable]
    |
    |   FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    |   ok   a4:unavailable fails an empty sweep and a leftover available state
    |   ok   a4:buttons  [1 button(s) unavailable]
    |   FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    |
    |   FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    |   FAIL a4:buttons  [no button entity in the enabled roster]
    |   ok   a4:buttons fails a clickable button and a roster with no button
    |   ok   a4:no_stale  [2 pre-break value(s) gone]
    |
    |   FAIL a4:buttons  [no button entity in the enabled roster]
    |   ok   a4:buttons fails a clickable button and a roster with no button
    |   ok   a4:no_stale  [2 pre-break value(s) gone]
    |   FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    |
    |   FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    |   FAIL a4:no_stale  [no available value before the break]
    |   ok   a4:no_stale fails a leftover pre-break value and an empty before-set
    |   ok   a4:recovered  [recovered 2 after last_update_success=True]
    |
    |   FAIL a4:no_stale  [no available value before the break]
    |   ok   a4:no_stale fails a leftover pre-break value and an empty before-set
    |   ok   a4:recovered  [recovered 2 after last_update_success=True]
    |   FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    |
    |   FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    |   FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    |   ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
    |   ok   and passing A4 checks still keep their detail
    |
    |   FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    |   ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
    |   ok   and passing A4 checks still keep their detail
    |   ok   the nightly demands A10 privacy checks by name
    |
    |   FAIL a10:no_credential  [token(s) in payload: secret-token]
    |   ok   a10:no_credential fails a payload that still carries the token
    |   FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    |   ok   a10:no_precise_location fails a coordinate beyond two decimals
    |
    |   FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    |   ok   a10:no_precise_location fails a coordinate beyond two decimals
    |   ok   and a passing A10 check still keeps its detail
    |   ok   A5/A8/A9 named escapes are unique E-identifiers
    |
    |   FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
    |   ok   a5:pages_ok  [39 step(s) save-or-menu]
    |   FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    |   ok   a5:pages_ok accepts an empty-submit refusal only on a page registered for it, with its own error
    |
    |   FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    |   ok   a5:pages_ok accepts an empty-submit refusal only on a page registered for it, with its own error
    |   ok   a5:pages_ok fails a raise or a short walk, and passes a complete save-or-menu walk
    |   ok   option_resubmit posts the sectioned shape the comfort schema validates
    |
    |   FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
    |   ok   a5:byte_unchanged fails the #542 wipe and ignores a new None optional
    |   FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    |   ok   a5:byte_unchanged names the keys that moved, in all three directions
    |
    |   FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    |   ok   a5:byte_unchanged names the keys that moved, in all three directions
    |   ok   the probe marker is emitted as a log record, not appended to the log file
    |   ok   a5:service_examples  [10 example(s) accepted]
    |
    |   FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
    |   ok   a5:service_examples fails a rejected example and passes the registered catalog
    |   ok   a5:service_bounds  [98 bound(s) accepted]
    |   FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.1 for dictionary value @ data['house_thermal_mass']"]]
    |
    |   FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.1 for dictionary value @ data['house_thermal_mass']"]]
    |   ok   a5:service_bounds fails an out-of-range bound and passes the yaml edges
    |   ok   a8:register_once  [18 registered after two entries; catalog 18; extra=[]; missing=[]]
    |   FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['assign_entity__dup', 'factory_reset__dup', 'set_thermal_parameters__dup']; missing=[]]
    |
    |   FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['assign_entity__dup', 'factory_reset__dup', 'set_thermal_parameters__dup']; missing=[]]
    |   ok   a8:register_once fails a doubled catalog and passes the yaml set
    |   ok   a8:deregister  [18 registered after unload; catalog 18; extra=[]; missing=[]]
    |   FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
    |
    |   FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan', 'suggest_settings']]
    |   FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    |   ok   a8:deregister fails an empty catalog and leftover names, and passes the yaml set
    |   ok   a8:already_configured  [duplicate setup aborted as 'already_configured']
    |
    |   FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    |   ok   a8:deregister fails an empty catalog and leftover names, and passes the yaml set
    |   ok   a8:already_configured  [duplicate setup aborted as 'already_configured']
    |   FAIL a8:already_configured  [duplicate setup aborted as None]
    |
    |   FAIL a8:already_configured  [duplicate setup aborted as None]
    |   ok   a8:already_configured fails a missing abort and passes already_configured
    |   ok   A8's ConfigEntry construction names discovery_keys and subentries_data
    |   ok   A8 surfaces InvalidData.schema_errors instead of the path-only message
    |
    |   FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
    |   ok   a9:reload_loaded fails a short or not-loaded series
    |   ok   a9:roster_unchanged  [1 id(s) unchanged]
    |   FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    |
    |   FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    |   ok   a9:roster_unchanged fails a grown roster
    |   ok   a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=1/4/1]
    |   FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    |
    |   FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    |   ok   a9:no_growth  [ceiling tasks=0 listeners=0 stop=0; max t/l/s=0/0/0]
    |   ok   a9:no_growth fails the #540 neutered series and passes the shipped dip
    |   ok   the nightly a4 check reads after the trailing refresh's solve, and a stuck entity still reds
    |
    |   FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    |   ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    |   ok   a9:roster_unchanged  [1 id(s) unchanged]
    |   FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    |
    |   FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    |   ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    |   ok   a9:roster_unchanged  [1 id(s) unchanged]
    |   FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    |
    |   FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    |   ok   a9:no_growth samples after the reload's background work settles, and a leak still grows
    |   ok   A9's growth ceiling is the first sample, not a hard zero
    |   ok   and passing A5/A8/A9 checks still keep their detail
    |
    |   FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    |   FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    |   ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    |   FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    |
    |   FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    |   ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    |   FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    |   FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    |
    |   FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    |   FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    |   ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    |   FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    |
    |   FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    |   ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    |   FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    |   ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise
    |
    |   FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    |   ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise
    |   ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    |   FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    |
    |   FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    |
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    |   ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    |
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    |   ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    |   ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    |
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    |   ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    |   ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    |   FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    |
    |   FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    |   ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    |   ..   hb:positive_control| stall >= 204 ms; loop thread:
    |
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    |   ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    |   ..   hb:positive_control| stall >= 204 ms; loop thread:
    |   ..   hb:positive_control|   File "./tests/entities.py", line 23263, in <module>
    |
    |   FAIL hb:positive_control  [a 600 ms spin read as 737.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    |   ..   hb:positive_control| stall >= 206 ms; loop thread:
    |   ..   hb:positive_control|   File "./tests/entities.py", line 23269, in <module>
    |   ..   hb:positive_control|   File "./tests/entities.py", line 23254, in _hb_spy_run
    |
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    |   ok   hb:positive_control survives one hung py-spy sample: a fresh spin answers on try 2, the hang cut at the sample's timeout with the spin held across it
    |   ok   and a try whose sample misses the spin, or names it at rc!=0, is retried, not accepted
    |   ok   the control rests between tries: two tries with a 1 s rest take at least the rest plus both spins
    |
    |   FAIL a6:list  [raised=True applied=False]
    |   FAIL a6:list  [raised=False applied=True]
    |   ok   a6:loaded  [entry loaded after corrupt stores]
    |   FAIL a6:loaded  [entry down after corrupt stores]
    |
    |   FAIL a6:list  [raised=False applied=True]
    |   ok   a6:loaded  [entry loaded after corrupt stores]
    |   FAIL a6:loaded  [entry down after corrupt stores]
    |   ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
    |
    |   FAIL a6:loaded  [entry down after corrupt stores]
    |   ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
    |   ok   A6 stages four corrupt stores, not a carried anecdote
    |   ok   a11:invalid  [service raised]
    |
    |   FAIL a11:invalid  [service no-op]
    |   ok   a11:invalid fails a silent no-op and passes a raise
    |   ok   a12:migrates  [after=7 expected=7]
    |   FAIL a12:migrates  [after=1 expected=7]
    |
    |   FAIL a12:migrates  [after=1 expected=7]
    |   ok   a12:migrates fails an unstamped older version and passes the current stamp
    |   ok   A12 seeds an older schema version than CONFIG_ENTRY_VERSION
    |   ok   a13:currency  [coordinator='EUR' instance='EUR']
    |
    |   FAIL a13:currency  [coordinator='SEK' instance='EUR']
    |   ok   a13:currency fails a hardcoded SEK on an EUR instance
    |   ok   A13's instance currency is not the SEK fallback
    |   ok   write_corrupt_stores emits one HA store file per A6 case
    |
    |   ok   a run whose OWN conclusion is not a passing one is FAILED, whatever its jobs say
    |   ok   and the same jobs under a passing run conclusion are still PASSED
    |   ok   and when no job failed the report names the run's conclusion as the evidence
    |   ok   pick_runs picks the newest concluded and newest in-flight by created_at, not by listing order
    |
    |   ok   a failed lane is superseded only by a NEWER in-flight run that concluded the same job green; every other arm stays FAILED
    |   ok   main fetches the in-flight run's jobs and grades with them: a superseded failure exits 0, a newer failed or unreadable lane stays FAILED, and a green concluded run fetches nothing
    |   ok   a run carrying no created_at is UNREADABLE, not a KeyError and not a verdict
    |   ok   a jobs page that does not carry every job of the run is UNREADABLE, not a partial answer
    |
    |   ok   main fetches the in-flight run's jobs and grades with them: a superseded failure exits 0, a newer failed or unreadable lane stays FAILED, and a green concluded run fetches nothing
    |   ok   a run carrying no created_at is UNREADABLE, not a KeyError and not a verdict
    |   ok   a jobs page that does not carry every job of the run is UNREADABLE, not a partial answer
    |   ok   a stale first listing is corroborated before the nightly is called ABSENT, and a nightly every listing agrees is old stays ABSENT
    |
    |   FAIL a mutant swapped into a worker tree within one mtime second runs as the mutant, and the baseline after its restore runs green, in both orders and through null_edit, the drive and verify_eight.py's worker swapping through it; a bare write of the same sequences reads the cached bytecode  [swapped={'eager': (0, 1, 0), 'lazy': (1, 0), 'null': (1, 0)} bare={'eager': (0, 1, 0), 'lazy': (1, 0)} drive=[(True, ['p.write_text'])] seat=[(True, [])]]
    |   ok   the reach tracer reads a clean run's row: an executed line is reached, one no process executed is never, and a SIGKILLed child's line counts
    |   ok   and every way the row can be blind refuses the skip: a source read, a non-Python child (through subprocess or a bare os.posix_spawn), a Python child without the tracer's environment or its PYTHONPATH (started, never recorded), and a red run, which returns no row at all
    |   ok   and a Popen child started through os.posix_spawn reads the same clean row
    |
    |   FAIL the unpinned total may only fall: the recorded cap holds at this head and refuses growth  [(head passes, one more site, cap raised, cap removed) -> ['1536 unpinned site(s) against max_unpinned_sites=779: pin or triage the excess', True, True, True]]
    |   ok   the drain plan deals whole anchors by their charged sweep under each shard's budget; a plan of another head or shard count is refused (the draw falls back to drain_pool)
    |   ok   mutation-ledger-push applies a drained slice once, and on a moved main only the pins whose killer still reaches the mutated module
    |   ok   mutation-ledger-push lands a drained slice on a main whose merges touched every killer's closure, and drops only the pins whose site or driver the head lost
    |
    |   ok   after a floor-FAIL re-validation each coverage ledger holds one row per script and no `reused` row
    |   ok   the coverage lanes' queue runs each script once, longest-timed unit first
    |   ok   the coverage stage's per/walls.tsv times every measured script and carries each reused script's base wall
    |   ok   a measured script's late-writing descendant is waited for, not recorded as nodata
    |
    |   ok   a red script whose output has no FAIL line still names its reason
    |   ok   the nightly scope still refuses with exit 1 on the same baseline
    |   ok   a green baseline takes no verdict at either scope; the table proceeds
    |   ok   run_script returns the stdout whose FAIL line names the red check (#1134)
    |
    |   ok   run_script returns the stdout whose FAIL line names the red check (#1134)
    |   ok   and a passing run yields no failing check name
    |   ok   off CI a mutant's stress.py run waits for the gate lease; on a CI runner it runs at once (null control)
    |   ok   the baseline drives its drivers over every worker tree at once
    |
    |   FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [seam: tests/features_surface.py holds span "R12-NZONE-CYCLE-SURFACE: a short room lifts the plan's floor for its own zone group", whose home is tests/features_cycle.py]
    |   ok   the freeze manifest is its recorder's shape: an integer `lines`, a `seam_pins` map of span-id lists, and unique span ids covering every span case_select.split yields from tests/features.py
    |   ok   null control (span ids): a section appended, inserted mid-file, or repeating an existing title is refused by name; the live text under the same manifest is not
    |   ok   null control (lines): one line added inside an existing span is refused on `lines` alone; one line removed passes, so the freeze never refuses a move down
    |
    |   FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['copy: tests/features_plan.py:11311 binds _PaCoord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it'] ['copy: tests/features_plan.py:66 binds _DsArb, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it', 'copy: tests/features_plan.py:106 binds _ds_split, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it'] ['seam: tests/features_surface.py holds span "R12-NZONE-CYCLE-SURFACE: a short room lifts the plan\'s floor for its own zone group", whose home is tests/features_cycle.py']]
    |   ok   null control (copy, the resolution rule): a same-text def is a copy when the global it reads is imported from tests/plants.py, imported as tests/features.py imports it, either under another alias, copied beside it or bound nowhere; it is the script's own when that global is bound differently, by an assignment under another name included, or the def's text differs
    |   ok   null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own
    |   ok   null control (copy, the import forms): over 32 pairs of a frozen-file and a seam spelling of one module attribute or another, a same-text def is a copy exactly when both resolve to one origin; a relative import matches at its own level only, a parameter shadowing the import is the def's own name, and a name a file also assigns is compared as written
    |
    | 5 of 3335 ENTITY CHECKS FAILED
    |
  last 40 lines:
    |   ok   mutpin: the solar irradiance sensor merges the published solar diagnostics into its attributes, and an empty block adds nothing
    |   ok   mutpin: predictive insight reads normal on exactly 0.8 solar reduction and exactly 0.5 urgency, solar_anticipation below 0.8 and pre_heating above 0.5
    |   ok   mutpin: both plan sensors read 'no plan' before the first refresh (data None), 'heating now' on an active plan, and the slot count on an inactive one
    |   ok   mutpin: the contract comparison sensor without a configured comparison waits for its configuration, not for a settled month
    |   ok   mutpin: the plan narrative reads no state from items that are not a list, skips an item that is not a mapping, and reads idle on an all-idle list
    |   ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it
    | 
    | -- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
    |   ok   R11 N-confounded-learner barrier: the census returns 332 seams (consumer arm 144, mutator arm 119, tripwire 140), its preconditions hold, and every seam is dispositioned with its guard deciding a branch
    |   ok   R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam
    |   ok   R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse
    | 
    | -- R11-OUTSIDE-SOLAR-FORECAST-SENSOR: registry, age limits and D12 population
    |   ok   pv_forecast_entities is registered in const, age maps, _FLOW_OPTIONAL_ENTITY_KEYS and FACTORY_KEPT
    |   ok   enumerate.py d12-cells lists both absent and present levels for CONF_PV_FORECAST_ENTITIES
    | 
    | -- R12-SEAM-entity-metadata: #4740 and #4768 class sweeps and dr-4 enum checks
    |   ok   HybridSourceSensor and DutyStepSensor pass enum, slug, all-language translation, and ValueError checks (dr-4)
    |   ok   hybrid_source.REASON_UNKNOWN stays 'unknown' while sensor_value maps it to 'availability_unknown'
    |   ok   no entity.*.*.state key is 'unknown' or 'unavailable' in any catalogue or icons.json; freeze_reason.unknown kept (#4740, dr-7)
    |   ok   every sensor (max-config) with °C/°F/K unit declares TEMPERATURE or TEMPERATURE_DELTA (#4740, #4471)
    |   ok   every stateful binary_sensor declares a state icon map in icons.json (#4740, #4474)
    |   ok   learning_reset/finalize buttons are categorised and DebugFinalizeButton default tracks collector (#4740, #4473, #4366)
    |   ok   no two entities share a display name in any catalogue, and device_info.name follows entry.title (#4768, #4364, #4365)
    |   ok   a chosen entry title is shown as typed, and only the default title follows the language (#4365, D8-s2-01)
    | 
    | -- R12-SEAM-dead-state (#4674): test-oracle and dead name-kept symbols absent
    |   ok   const.PLATFORMS is absent from production
    |   ok   __init__._LAZY_ATTRS is absent from production
    |   ok   __init__._lazy is absent from production
    |   ok   __init__.__getattr__ is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._MENU_LABELS is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._TOP_MENU is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._OPTIONAL_ENTITY_KEYS is absent from production
    |   ok   climate.HeatPumpOptimizerClimate._enable_turn_on_off_backwards_compat is absent from production
    |   ok   coordinator.HeatPumpOptimizerCoordinator.dhw_temperature is absent from production
    |   ok   pump_signals.PumpSignals.dhw is absent from production
    |   ok   climate entity keeps TURN_ON and TURN_OFF supported features
    | 
    | 5 of 3335 ENTITY CHECKS FAILED
### layout.base
  last 40 lines:
    |   ok   self-test: negative: the new path cited: counts (0, 0, 0, 0), want (0, 0, 0, 0); enumerated 231 of 231 listed
    |   ok   locate .claude/workflows/agreement.mjs with ['.claude/workflows/agreement.mjs', 'tools/policy/agreement.mjs']: .claude/workflows/agreement.mjs
    |   ok   locate .claude/workflows/agreement.mjs with ['tools/policy/agreement.mjs']: tools/policy/agreement.mjs
    |   ok   locate .claude/workflows/agreement.mjs with neither: .claude/workflows/agreement.mjs
    |   ok   guard self-test: null: the base tree unchanged: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a doc gains a citation of a landed path: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the same line naming the new path too: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the same line through the move map: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the same line marked as building the old tree: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a stale command whose marker names another path: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a stale command whose marker names a longer path: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the citation in a generated .claude/rules copy: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the citation in a generated .cursor/rules copy: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the citation in a generated .agents/skills copy: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a stale command with an unkeyed marker: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a stale command beside a locate of another path: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: prose naming the marker: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the old path as the move map's own argument: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the citation under a historical prefix: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: an old citation kept while the file changes: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a second copy of an old citation: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file renamed with its old citation: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a citation of a planned path: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a nested file sharing a retired top-level name: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the retired top-level name itself: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a citation of a directory the moves emptied: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file re-added in a directory the moves emptied: {'new-reference': 0, 'unswept': 0, 'placement': 1}
    |   ok   guard self-test: a file outside every category: {'new-reference': 0, 'unswept': 0, 'placement': 1}
    |   ok   guard self-test: a file in its category: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file in two categories: {'new-reference': 0, 'unswept': 0, 'placement': 1}
    |   ok   guard self-test: a file citation inside an emptied directory, counted once: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file under a planned move: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file re-added at a landed path: {'new-reference': 0, 'unswept': 0, 'placement': 1}
    |   ok   guard self-test: a move landed, a citation left: {'new-reference': 0, 'unswept': 1, 'placement': 0}
    |   ok   guard self-test: a move landed and swept: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a ref namespace's name is not a citation of its emptied parent: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a citation of the moved tree under a ref namespace is still swept: {'new-reference': 1, 'unswept': 1, 'placement': 0}
    |   ok   gitignore self-test: rule 'config/': 2 finding(s), want 2
    |   ok   gitignore self-test: rule '/config/': 0 finding(s), want 0
    | layout self-test: ok
### layout
  last 40 lines:
    |   ok   self-test: negative: the new path cited: counts (0, 0, 0, 0), want (0, 0, 0, 0); enumerated 231 of 231 listed
    |   ok   locate .claude/workflows/agreement.mjs with ['.claude/workflows/agreement.mjs', 'tools/policy/agreement.mjs']: .claude/workflows/agreement.mjs
    |   ok   locate .claude/workflows/agreement.mjs with ['tools/policy/agreement.mjs']: tools/policy/agreement.mjs
    |   ok   locate .claude/workflows/agreement.mjs with neither: .claude/workflows/agreement.mjs
    |   ok   guard self-test: null: the base tree unchanged: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a doc gains a citation of a landed path: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the same line naming the new path too: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the same line through the move map: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the same line marked as building the old tree: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a stale command whose marker names another path: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a stale command whose marker names a longer path: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the citation in a generated .claude/rules copy: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the citation in a generated .cursor/rules copy: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the citation in a generated .agents/skills copy: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a stale command with an unkeyed marker: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a stale command beside a locate of another path: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: prose naming the marker: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the old path as the move map's own argument: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the citation under a historical prefix: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: an old citation kept while the file changes: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a second copy of an old citation: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file renamed with its old citation: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a citation of a planned path: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a nested file sharing a retired top-level name: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the retired top-level name itself: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a citation of a directory the moves emptied: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file re-added in a directory the moves emptied: {'new-reference': 0, 'unswept': 0, 'placement': 1}
    |   ok   guard self-test: a file outside every category: {'new-reference': 0, 'unswept': 0, 'placement': 1}
    |   ok   guard self-test: a file in its category: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file in two categories: {'new-reference': 0, 'unswept': 0, 'placement': 1}
    |   ok   guard self-test: a file citation inside an emptied directory, counted once: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file under a planned move: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file re-added at a landed path: {'new-reference': 0, 'unswept': 0, 'placement': 1}
    |   ok   guard self-test: a move landed, a citation left: {'new-reference': 0, 'unswept': 1, 'placement': 0}
    |   ok   guard self-test: a move landed and swept: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a ref namespace's name is not a citation of its emptied parent: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a citation of the moved tree under a ref namespace is still swept: {'new-reference': 1, 'unswept': 1, 'placement': 0}
    |   ok   gitignore self-test: rule 'config/': 2 finding(s), want 2
    |   ok   gitignore self-test: rule '/config/': 0 finding(s), want 0
    | layout self-test: ok
