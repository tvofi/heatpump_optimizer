# RESULT: ciproxy-brc-f24cf262-open

head=f24cf262ab6f829b5e3bc269699020f3df1e315d
target=f24cf262ab6f829b5e3bc269699020f3df1e315d
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=6b593a66ddcf76282674b7194561f1929688190c

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py rc=1 (9 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py rc=1 (407 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py rc=0 (143 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/config_flow_steps.py rc=1 (87 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/guard_pins.py rc=1 (30 s, logs/004.log)

    the last lines:
    | heatpump_optimizer_test_entry_pump_duty: stored instant 2026-01-11T04:45:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | heatpump_optimizer_test_entry_pump_duty: stored instant 2026-01-11T05:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | heatpump_optimizer_test_entry_pump_duty: stored instant 2026-01-11T05:15:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | heatpump_optimizer_test_entry_pump_duty: stored instant 2026-01-11T05:30:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    |   ok   frost hold replay: over 24 h no turn_off lands while the latch is set, where main writes some; the latch was set for the cold and the stale stretches and not at a warm 00:00; null control: opted out, the switch calls are main's
    |   figure: frost hold replay: turn_off while latched 0 (main 34), latched minutes 1020 of 1440, turn_off in all 14 (main 48); opted out == main: True
    | Traceback (most recent call last):
    |   File "./tests/features_surface.py", line 3692, in <module>
    |     _fh_tuya = _fh_pass()
    |   File "./tests/features_surface.py", line 3687, in _fh_pass
    |     _pa_run(coord, 0)
    |     ~~~~~~~^^^^^^^^^^
    |   File "./tests/plants.py", line 310, in _pa_run
    |     _pa_aio.run(_pa.apply(coord, _PA_T0 + timedelta(minutes=minutes)))
    |     ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 205, in run
    |     return runner.run(main)
    |            ~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 128, in run
    |     return self._loop.run_until_complete(task)
    |            ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 720, in run_until_complete
    |     return future.result()
    |            ~~~~~~~~~~~~~^^
    |   File "./custom_components/heatpump_optimizer/pump_arbiter.py", line 1728, in apply
    |     await _arbitrate(coord, held, inp, mode, now, faulted)
    |   File "./custom_components/heatpump_optimizer/pump_arbiter.py", line 1763, in _arbitrate
    |     _note_pass(held, inp, served, boosted, now, rec)
    |     ~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "./custom_components/heatpump_optimizer/pump_arbiter.py", line 1248, in _note_pass
    |     held.last_pass = _pass_record(held, inp, "idle" if held.frost_holding else duty, boosted, now, rec)
    |                      ~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "./custom_components/heatpump_optimizer/pump_arbiter.py", line 1259, in _pass_record
    |     m = _map_inputs(inp, now, boosted, held.sweep_floor_c, _settle(held, inp), rec)
    |   File "./custom_components/heatpump_optimizer/pump_arbiter.py", line 840, in _map_inputs
    |     stop_c = _combi_heat_stop_c(inp)
    |   File "./custom_components/heatpump_optimizer/pump_arbiter.py", line 813, in _combi_heat_stop_c
    |     return None if inp.params is None or (stop := inp.params.combi_heat_stop_c) is None else _as_target(inp.config, stop)
    |                                                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'combi_heat_stop_c'
    FAIL active combi migrates to unasked planned as layered (share 0), volumes sum to store + potable, idempotent (Option 1B)  [mig=unasked share=0.0 sum=530.0]
    ok   tank_in_tank migrates to tank_in_tank with share 0 and lower probe unread
    ok   inactive combi migration drops old flag and keeps equal ThermalParameters
    ok   a space charge leaves the combi upper hot-water temperature unchanged
    FAIL every dhw_setpoint read in production is on the tap-number allowlist (design §3, F11)  [['comfort_band.py:combi_store_needs:163']]
    ok   tank_levels covers all 4 combi answers x 5 probe shapes (F1, Option 1B)
    ok   one_store puts both halves of the shell in buffer_room_temp; separate tanks stay on tank_room_temp (F5)
    ok   replay_step and _valve_drive ignore combi dhw_charge_below=0.7 (F10)
    the last lines:
    | -- R12-OWNER-LEARNED-EDITS: #4927, #4928, nominal COP, #4926 follow-ups, and P2 options-edit census
    |   ok   options-edit census: every numeric options-page setting matches its repair rule on reload and action across 1-zone and 2-zone houses
    |   ok   #4927: house_heat_loss_coefficient matches #86 re-anchor across page and action at 0, 10, 25, 300 samples
    | Error fetching heatpump_optimizer data: Unexpected error fetching prices: no HTTP session available in the test stub
    |   ok   #4927: a sub-5% heat-loss edit keeps the scale, samples and anchor on both page and action
    |   ok   #4928: solar_aperture resets on aperture edit, action edit, pre-fix zero-sample store, and stale snapshot; keeps on unchanged product
    |   ok   heat_pump_cop_nominal: cop_scale resets on nominal COP edit (page, action, rollback, pre-fix), unchanged under COP map
    |   ok   #4926 follow-up: editing dhw_tank_volume resets the learned tank cooling rate to its configured rate
    |   ok   #4926 learned_note review cases: solar on thermal_model_zones gated by solar_aperture_learning_enabled, and hl hidden on thermal_model in two_zone mode
    |   ok   #4926 follow-up: options pages display live learned values when samples exist and empty string otherwise
    |   ok   slab_heat_transfer=0.0 uses slab_heat_transfer_floored across 1z/2z equilibrium, settled_floors, and flow_target_for_indoor; direct k_slab=0 stays finite
    | 
    | -- R12-OWNER-COMBI-LAYERED: two-tank combi store, buffer_charged, Option 1B
    |   FAIL active combi migrates to unasked planned as layered (share 0), volumes sum to store + potable, idempotent (Option 1B)  [mig=unasked share=0.0 sum=530.0]
    |   ok   tank_in_tank migrates to tank_in_tank with share 0 and lower probe unread
    |   ok   inactive combi migration drops old flag and keeps equal ThermalParameters
    |   ok   a space charge leaves the combi upper hot-water temperature unchanged
    |   ok   from_config guards one_store, clamps share < 1.0, and defaults unset effectiveness to 0.85 (F4)
    |   ok   share 0.7 with wood tank modelled warms buffer and never wood tank across joint, scalar and batch walks
    |   ok   share 0.7 warms buffer in 2- and 3-group joint and batch walks
    |   ok   buffer_charged refuses heat at buffer_max_temp and pump_max_outlet_c, never drags hotter tank down, guards dt=0 (F2b)
    |   ok   store_below_kw refusal is booked separately and does not inflate space buffer_refused (F2a, F2c)
    |   ok   _with_dhw_power reads at tank minimum (F3) and stays > 0 on a pump limited to the set-point
    |   ok   dhw_tank_setpoint holds tap margin, caps at store/pump limits, and cycle never drops below everyday tank temp
    |   FAIL every dhw_setpoint read in production is on the tap-number allowlist (design §3, F11)  [['comfort_band.py:combi_store_needs:163']]
    |   ok   tank_levels covers all 4 combi answers x 5 probe shapes (F1, Option 1B)
    |   ok   one_store puts both halves of the shell in buffer_room_temp; separate tanks stay on tank_room_temp (F5)
    |   ok   replay_step and _valve_drive ignore combi dhw_charge_below=0.7 (F10)
    |   ok   _dhw_setpoint_sweep returns empty dict on one_store (F6)
    |   ok   F5 matrix: hybrid, disinfection switch, VVC pump and cooling mode keep one_store and buffer_room_temp ambient
    |   ok   simulate_trajectory_with_dhw clips charge via outlet_bounded_kw before buffer_charged so upper/lower share stays 0.7
    |   ok   objective_batch matches objective and 2-group simulate_nzone matches scalar under cop_partload_derate=0.25 and dhw_charge_below=0.7
    |   ok   coordinator skips DHW dynamics learning on uniform, tank_in_tank, and direct dhw_charge_below > 0 while learning separate/layered/unasked
    | 
    | -- R12-OWNER-COMBI-LAYERED: combi store runs as two ordinary tanks with no recount
    |   ok   R12-OWNER-COMBI-LAYERED: heat_energy, OptimizationResult and current action drop combi_dhw_fraction/recount_dhw
    |   ok   the current action's predictive factors: absent from the solve's insight they read 1.0, 1.0 and 0.0, and the combi day's action carries all three
    |   ok   settled ledger books the duty split directly on planned, dwell and unplanned intervals
    | 
    | 2 of 1186 FEATURE CHECKS (MODEL SEAM) FAILED
    FAIL an install from the full initial walk: no untouched page reloads  [reloaded ['building']]
    ok   a v6.5.1 install upgraded to 6.6.0 (six new keys absent): no untouched page reloads
    FAIL null control: one changed value on one page reloads exactly that page  [reloaded ['tuning', 'building']]
    ok   after its zone_group error the same flow finishes
    FAIL null control: one changed value on one page reloads exactly that page  [reloaded ['tuning', 'building']]
    ok   after its zone_group error the same flow finishes
    ok   after its comfort error the same flow finishes
    ok   after its comfort error the same flow finishes
    the last lines:
    | RESULT step_building_extras happy=4/4 error_branches=1/1
    | RESULT step_thermal happy=8/8 error_branches=1/1
    | RESULT step_zones happy=6/6 error_branches=0/0
    | RESULT step_dhw happy=6/6 error_branches=5/5
    | RESULT step_weather_sensitivity happy=5/5 error_branches=0/0
    | RESULT step_setup_overview happy=7/7 error_branches=0/0
    | RESULT step_reauth_confirm happy=3/3 error_branches=2/2
    | RESULT step_opt_init happy=26/26 error_branches=31/31
    | RESULT step_opt_advanced happy=2/2 error_branches=0/0
    | RESULT step_opt_setup_overview happy=12/12 error_branches=0/0
    | RESULT step_opt_entities happy=57/57 error_branches=10/10
    | RESULT step_opt_entities_metering happy=54/54 error_branches=12/12
    | RESULT step_opt_entities_pump happy=43/43 error_branches=0/0
    | RESULT step_opt_comfort happy=12/12 error_branches=9/9
    | RESULT step_opt_hot_water happy=27/27 error_branches=11/11
    | RESULT step_opt_hot_water_tank happy=16/16 error_branches=5/5
    | RESULT step_opt_hot_water_pumps happy=6/6 error_branches=0/0
    | RESULT step_opt_building happy=96/96 error_branches=29/29
    | RESULT step_opt_thermal_model happy=23/23 error_branches=5/5
    | RESULT step_opt_thermal_model_zones happy=11/11 error_branches=1/1
    | RESULT step_opt_tuning happy=6/6 error_branches=0/0
    | RESULT step_opt_heat_curve happy=15/15 error_branches=9/9
    | RESULT step_opt_building_preset happy=9/9 error_branches=3/3
    | RESULT step_opt_grid happy=9/9 error_branches=5/5
    | RESULT step_opt_grid_connection happy=8/8 error_branches=6/6
    | RESULT step_opt_grid_fees happy=13/13 error_branches=9/9
    | RESULT step_opt_solar_pv happy=17/17 error_branches=4/4
    | RESULT step_opt_away happy=12/12 error_branches=0/0
    | RESULT step_opt_learning happy=3/3 error_branches=0/0
    | RESULT step_opt_learning_features happy=1/1 error_branches=0/0
    | RESULT step_opt_modbus_prefill happy=29/29 error_branches=13/13
    | RESULT step_opt_quick_setup happy=62/62 error_branches=0/0
    | RESULT options_steps_covered=25/25 pages
    | RESULT step_reconfigure happy=7/7 error_branches=3/3
    | RESULT reauth_round_trips=1
    | RESULT reconfigure_round_trips=1
    | RESULT options_close_round_trips=1
    | RESULT duplicate_aborts=1
    | 
    | 2 of 1445 checks FAILED
    the last lines:
    |   ok   BRC-FINAL zone_physics.house_tracks shape1
    |   ok   BRC-FINAL zone_solver.thermostat_demand_kw radiator
    |   ok   BRC-FINAL zone_solver.comfort_terms negative width
    |   ok   BRC-FINAL optimizer._deferred_energy_cost include_dhw=False
    |   ok   BRC-FINAL coordinator._dhw_setpoint_sweep one_store
    |   ok   BRC-S30 issues.sync_combi_store_issue
    |   ok   BRC-S30 init.async_migrate_entry minor<4
    |   ok   BRC-S30 valve_store.direct_limits clamps
    |   ok   BRC-S30 zone_solver.comfort_terms half clamp
    |   ok   BRC-Z22 optimizer._with_dhw_power nonzero charge_below
    |   ok   BRC-Z22 optimizer._deferred_energy_cost include_dhw=True
    |   ok   BRC-Z22 thermal_model apart sentinel
    |   ok   BRC-Z22 thermal_model pump_max_outlet_c bounded
    | Traceback (most recent call last):
    |   File "./tests/guard_pins.py", line 17155, in <module>
    |     raise SystemExit(main())
    |                      ~~~~^^
    |   File "./tests/guard_pins.py", line 9017, in main
    |     for name, ok in _brc_zero19_pins().items():
    |                     ~~~~~~~~~~~~~~~~^^
    |   File "./tests/guard_pins.py", line 14581, in _brc_zero19_pins
    |     m_cb0.simulate_trajectory_with_dhw(st0, np.zeros(1), np.zeros(1), tm.WeatherSeries(outdoor_temps=[0.0]), dt_hours=1.0, dhw_draw_rates=np.zeros(1))
    |     ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "./custom_components/heatpump_optimizer/thermal_model.py", line 3584, in simulate_trajectory_with_dhw
    |     apart = uncoupled_dhw_tracks(
    |         self, initial_state, (space_power_schedule, dhw_power_schedule), replace(
    |             weather, wind_speeds=wind_speeds, precipitation=precipitation, solar_radiation=solar_radiation),
    |         DhwWalk(hours, dt_hours, dhw_draw_rates, valve_targets, trail), (coupled_below, coil), dhw_charge_kw)
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/unittest/mock.py", line 1176, in __call__
    |     return self._mock_call(*args, **kwargs)
    |            ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/unittest/mock.py", line 1180, in _mock_call
    |     return self._execute_mock_call(*args, **kwargs)
    |            ~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/unittest/mock.py", line 1247, in _execute_mock_call
    |     result = effect(*args, **kwargs)
    |   File "./tests/guard_pins.py", line 14580, in <lambda>
    |     with mock.patch.object(tm, "uncoupled_dhw_tracks", side_effect=lambda *a: (seen_cb.append(a[9][0]) or ("s",))):
    |                                                                                               ~^^^
    | IndexError: tuple index out of range
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py rc=1: AttributeError: 'types.SimpleNamespace' object has no attribute 'combi_heat_stop_c'
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py rc=1: FAIL active combi migrates to unasked planned as layered (share 0), volumes sum to store + potable, idempotent (Option 1B)  [mig=unasked share=0.0 sum=530.0]
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/config_flow_steps.py rc=1: FAIL an install from the full initial walk: no untouched page reloads  [reloaded ['building']]
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/guard_pins.py rc=1: IndexError: tuple index out of range
VERDICT: INCOMPLETE
