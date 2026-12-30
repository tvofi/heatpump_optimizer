# RESULT: ciproxy-brc-820242c6-gate3

head=820242c65bb0f6e8631a0d9b985768e3d2442776
target=820242c65bb0f6e8631a0d9b985768e3d2442776
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=541474eda5339147295584fd79615d2a54bb2380

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py rc=1 (280 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py rc=1 (32 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_duration.py rc=0 (0 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/wood_advisor.py rc=0 (0 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/cycle_lane.py rc=0 (143 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/ha_contract.py rc=0 (0 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/solar_alignment.py rc=0 (0 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/deployment_shape.py rc=0 (3 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/validate.py rc=0 (30 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_drift_replay.py: NOT RUN to its end yet: running for 6 min, last line: heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-10T06:00:00+00:00 is ahead of the clock; bounded to 2026-01-05T00:00:00+00:00
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/plan_view.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/setup_qa_render.mjs: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/closure.py selftest: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/finite_boundary.py: NOT RUN

    FAIL a colder room ends every buffer colder (the unvalved one-zone idle tank cools in the zone engine)  [{'one zone, no valve': 0.0, 'one zone, valve': 0.0258390349401445, 'two zones, no valve': 0.0, 'two zones, valve': 0.05505700384555112, 'two zones, valve, wood tank': 0.1844497004172112, 'two zon
    ok   a colder room ends every hot-water store colder, combi's shared one included
    ok   a colder room ends the wood tank colder
    ok   a tank's coast between two temperatures depends only on their height above its room
    FAIL every one of the 144 D12 rows: the probe moves the buffer and a combi store its air's way, battery view included, the rest never; no probe or an unusable one is the number, bit for bit  [{('absent', 'live', None, 'none', 'none', 'heating'): ['unvalved buffer/rooms -0.0, -0.0'], ('absent', 'live
    ok   the curve learner runs, keeps a stored bias and is offered only where a displace sink exists (R11-D12-curve-learner-surface)
    
    -- the diagnosis's finite, no-op and threshold guards (R11-MUTPIN-diagnosis)
    FAIL first-law energy balance closes across 2-day seasonal trajectories on all 9 layouts  [bad=[('2z_no_valve', 0.014384300265714245, 2.76178565101083)]]
    ok   DHW store_step conserves energy across cap refusals and floor injections
    ok   stiff 10 L tank triggers subdivision and stays finite inside physical bounds
    ok   combi tank trajectory keeps both zones finite and decoupled under layered two-tank model
    FAIL physics metamorphic oracles subprocess passed (B3.3)  [thout gaps or phantoms
    ok   utc_elapsed_seconds reads true 7200 s across autumn fold and spring gap
    ok   ExternalHeatDetector and HeatEnergyMeter keep true 2 h rates across DST
    ok   window_factors matches PeakTracker across autumn fold and spring gap
    FAIL a lone step takes the ceiling's limits once however it subdivides (two_zone=False)  [[0, 0]]
    FAIL a lone step takes the ceiling's limits once however it subdivides (two_zone=True)  [[0, 0]]
    ok   direct_excess_kw: nothing under the bound, all of it at the ceiling, and never past it in one step
    ok   power_for_heat_kw inverts delivered_heat_kw over cop 0.9-4, the resistive floor included; at derate 0 it is heat / cop
    FAIL a lone step takes the ceiling's limits once however it subdivides (two_zone=True)  [[0, 0]]
    ok   direct_excess_kw: nothing under the bound, all of it at the ceiling, and never past it in one step
    ok   power_for_heat_kw inverts delivered_heat_kw over cop 0.9-4, the resistive floor included; at derate 0 it is heat / cop
    ok   part-load derate floors delivered COP at 1.0, derates two-leg steps at space+dhw, and bounds carnot_cop
    FAIL no derate takes no factor, no flux asks no bound, a step takes one COP, and a light unvalved slab reads alike in the batch  [([], ['partload_factor'], [(1, 0), (1, 0)], np.float64(31.675950854413504), np.float64(31.675950854413504))]
    ok   a space-off step publishes its bare COP whatever hot water draws
    ok   a wood tank's batch track is the scalar walk's
    ok   flow_setpoint_for_level: idle, a missing or non-finite figure and a thin band hold the ceiling; between them it slides; a floor above the ceiling never lifts it
    FAIL radiators above floor heating, or an answer missing: 120 random houses step as they did, to the bit, scalar and batch  [11 [(15, 'batch_euler', 'buffer'), (39, 'batch_euler', 'buffer'), (42, 'batch_euler', 'buffer'), (42, 'batch_euler', 'buffer'), (45, 'batch_euler', 'buffer'), (51, 'batch_eule
    ok   null: a house of zone groups keeps its groups' own kinds, whatever the two floors were answered
    ok   a small upper slab gets the sub-steps it needs, and never swings past the water that heats it
    ok   a factor fitted on the stored slab scales the upper one alike
    FAIL no valve, radiators above and radiators below: the state sysid starts from stands still  [0.0123 K]
    ok   no valve, radiators above and floor below: the state sysid starts from stands still
    ok   no valve, floor above and radiators below: the state sysid starts from stands still
    ok   no valve, floor above and floor below: the state sysid starts from stands still
    FAIL no valve, radiators and radiators: the reference thermostat holds like floors at the target, each slab steady  [{'upper_floor_temperature': -0.032499720870582394, 'lower_floor_temperature': 0.04494527162573547}]
    ok   no valve, radiators and floor: the reference thermostat holds like floors at the target, each slab steady
    ok   no valve, floor and radiators: the reference thermostat holds like floors at the target, each slab steady
    ok   no valve, floor and floor: the reference thermostat holds like floors at the target, each slab steady
    FAIL no function outside the named few reads the one slab a house may not have, or not alone: a reader loops over emitters.slabs  [{'zone_physics.py': ['_pack_unvalved_state', '_state_tuples', '_step_unvalved_1z']}]
    
    -- R12-OWNER-EMITTER-CONDUCTANCE part 2: kinds as a list, and the law of each
    ok   a store raised from 35 to 50 degC moves over 2.5 times the radiators' heat at position 1, (29 / 14) to the power 1.3, and 2.07 times a straight circuit's
    FAIL radiators beside floor heating, one zone: the reference thermostat holds the air at the target, each slab steady  [{'room_temperature': 0.07948746516353467, 'slab_temperature': -0.9729578136731192}]
    ok   the way back from an absence is the model's own walk with both slabs, and either warm slab shortens it alike
    ok   a diagnosed interval predicts the upper floor over its own warm slab, and books the pump's heat that came through it
    
    FAIL #4929, #4930 through the coordinator: a radiator answer seeds the slab from 38 C with no notice, a floor answer refuses it and raises one, a hot-water run at 48 C raises none, and radiators answered with the derive switch off refuse and raise as a floor does  [{(38.0, 'radiators'): (22.0, False
    
    -- #4926: an edit of a setting a learner owns counts; an unchanged one keeps what was learned
    
    FAIL options-edit census: every numeric options-page setting matches its repair rule on reload and action across 1-zone and 2-zone houses  [summary=[('one zone', 39, 10, [], []), ('two zones', 39, 10, [], [])] details=['one zone: reached=39 learned=10 red=[] action_diff=[]', 'two zones: reached=39 l
    ok   #4927: house_heat_loss_coefficient matches #86 re-anchor across page and action at 0, 10, 25, 300 samples
    Error fetching heatpump_optimizer data: Unexpected error fetching prices: no HTTP session available in the test stub
    ok   #4927: a sub-5% heat-loss edit keeps the scale, samples and anchor on both page and action
    FAIL every dhw_setpoint read in production is on the tap-number allowlist (design §3, F11)  [['legionella_notices.py:ceiling:120', 'published_plan.py:dhw_plan_info:204']]
    FAIL tank_levels covers all 4 combi answers x 5 probe shapes (F1, Option 1B)
    ok   one_store puts both halves of the shell in buffer_room_temp; separate tanks stay on tank_room_temp (F5)
    Traceback (most recent call last):
    FAIL tank_levels covers all 4 combi answers x 5 probe shapes (F1, Option 1B)
    ok   one_store puts both halves of the shell in buffer_room_temp; separate tanks stay on tank_room_temp (F5)
    Traceback (most recent call last):
    File "./tests/features_model.py", line 15852, in <module>
    the last lines:
    |   ok   observe_valve_shift is a no-op on nzone_active=True
    |   ok   nzone zone_conductances holds nameplate when second_source, combi, or mixing_valve_mode=none
    |   ok   m8: _cop_reference returns the DHW curve COP and tank temperature on a DHW span
    |   ok   m8: fold_flow_lift folds at exact COP_CURVE_SHARE and skips above it
    |   ok   m8: _space_interval returns None when opening is missing
    |   ok   m8: _async_earn_basis ignores None heat_kw and earns on a reading
    |   ok   m8: _watch_lift bypasses lift normalisation for DHW, disabled option, and unconfigured supply
    | 
    | -- R12-OWNER-LEARNED-EDITS: #4927, #4928, nominal COP, #4926 follow-ups, and P2 options-edit census
    |   FAIL options-edit census: every numeric options-page setting matches its repair rule on reload and action across 1-zone and 2-zone houses  [summary=[('one zone', 39, 10, [], []), ('two zones', 39, 10, [], [])] details=['one zone: reached=39 learned=10 red=[] action_diff=[]', 'two zones: reached=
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
    |   ok   active combi migrates to unasked planned as layered (share 0), volumes sum to store + potable, idempotent (Option 1B)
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
    |   FAIL every dhw_setpoint read in production is on the tap-number allowlist (design §3, F11)  [['legionella_notices.py:ceiling:120', 'published_plan.py:dhw_plan_info:204']]
    |   FAIL tank_levels covers all 4 combi answers x 5 probe shapes (F1, Option 1B)
    |   ok   one_store puts both halves of the shell in buffer_room_temp; separate tanks stay on tank_room_temp (F5)
    | Traceback (most recent call last):
    |   File "./tests/features_model.py", line 15852, in <module>
    |     _cl_rep0 = _cl_coord._replay_step(_cl_tm.ThermalModel(_cl_p0), _cl_rs0, 1.5, 0.0, (0.0, 0.0), 0.25, 12.0, None)
    |                ^^^^^^^^^^^^^^^^^^^^^^
    | AttributeError: module 'heatpump_optimizer.coordinator' has no attribute '_replay_step'
    the last lines:
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   a lost disinfection switch that reads on again takes its repair down (observe, None configured, restarted=True): on is turned off, off is left alone; null: while it has no state the repair stands and nothing is saved or written (#4464)
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   a lost disinfection switch that reads off again takes its repair down (control, switch.al_old configured, restarted=False): on is turned off, off is left alone; null: while it has no state the repair stands and nothing is saved or written (#4464)
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   a lost disinfection switch that reads off again takes its repair down (control, switch.al_old configured, restarted=True): on is turned off, off is left alone; null: while it has no state the repair stands and nothing is saved or written (#4464)
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   a lost disinfection switch that reads on again takes its repair down (control, switch.al_old configured, restarted=False): on is turned off, off is left alone; null: while it has no state the repair stands and nothing is saved or written (#4464)
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   a lost disinfection switch that reads on again takes its repair down (control, switch.al_old configured, restarted=True): on is turned off, off is left alone; null: while it has no state the repair stands and nothing is saved or written (#4464)
    |   ok   a stored lost record keeps its entity ids and drops the rest; a malformed one reads as none
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   a switch lost twice is one record and one repair
    |   ok   a guard whose record was never read saves nothing while it owns no switch
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:40:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   every field of the document that keeps a lost switch is declared
    |   ok   recover owns again only a switch that reads on, and that once; one still unread stays lost
    |   ok   the greedy hot-water planner buys on the walked tank, not on the one it started from, and a tank at the tolerance itself is served
    | 
    | -- R12-SURVIVORS-B1: dhw_planner boundary and guard checks
    |   ok   _apply_dhw_min_run clips non-weak plans, caps run_power at p_dhw_max, and keeps both weak-range bounds strict
    |   ok   _dhw_legionella_due skips zero horizons and non-positive intervals, and shops up to deadline_step
    |   ok   _dhw_legionella_ceilings floors zero decay in run-up walk and skips zero-capacity or empty horizons
    |   ok   external heat suppresses covered DHW slots inside the 2 h horizon only, and never the legionella step
    |   ok   _repair_dhw_floor enforces exact room_c, min_run_power - 1e-9, and runnable headroom boundaries
    | Disinfection switch switch.old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   a non-configured owned switch that stays unavailable ages out and is recorded as lost
    | Traceback (most recent call last):
    |   File "./tests/features_dhw.py", line 3113, in <module>
    |     _r12c_p = ThermalParameters.from_config(_r12c__r12c_tm.store_as_two_tanks({
    |                                             ^^^^^^^^^^^^^^
    | NameError: name '_r12c__r12c_tm' is not defined
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py rc=1: FAIL a colder room ends every buffer colder (the unvalved one-zone idle tank cools in the zone engine)  [{'one zone, no valve': 0.0, 'one zone, valve': 0.0258390349401445, 'two zones, no valve': 0.0, 'two zones, valve': 0.0
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py rc=1: NameError: name '_r12c__r12c_tm' is not defined
VERDICT: INCOMPLETE
