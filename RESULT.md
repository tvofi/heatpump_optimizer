# RESULT: ciproxy-g2g1-a5b49561-cov

head=a5b4956115a9a399e00bf0a157b2f22779569653
target=a5b4956115a9a399e00bf0a157b2f22779569653
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=b811721390a188de171cc045ac4ceb5e776e0a92

coverage (the coverage job's measuring step): NOT RUN to its end yet: running for 49 min, last line: ran tests/finite_boundary.py exit=0 wall=353s
coverage-ratchet: NOT RUN

tests/features_model.py exit=1 inside coverage (the coverage job's measuring step), logs/000-features-model.log
    FAIL a direct slab sums the floors' losses, with no radiator share in its curve
    ok   the valve's thermometer is offered for a throttling valve without a wood furnace, whose own block asks
    
    -- R12-OWNER-EMITTER-CONDUCTANCE: the emitters' evidence through the coordinator's own cycle
    FAIL no function outside the named few reads the one slab a house may not have, or not alone: a reader loops over emitters.slabs  [{'emitters.py': ['circuit_nodes', 'house_emitters'], 'slab_seed.py': ['above_room_limit'], 'zone_physics.py': ['step_single_direct'], 'zone_solver.py': ['zone_table']}]
    
    -- R12-OWNER-EMITTER-CONDUCTANCE part 2: kinds as a list, and the law of each
    ok   a store raised from 35 to 50 degC moves over 2.5 times the radiators' heat at position 1, (29 / 14) to the power 1.3, and 2.07 times a straight circuit's
    FAIL hybrid source: a hold under the curve lifts to the curve; a zone above the curve gets nothing from the store or the source in either valve law; a 2 l tank's draw is bounded above the colder zone (20 C, not 25 C); a wood reading behind a single-tank valve is no second store, behind the two-tank 
    FAIL hybrid source, single-zone step: with the tank at the return the slab gets the whole curve delivery from the source and the tank keeps the pump's heat less its loss  [emitters 7.683333 want 7.683333, source 6.586856, tank 1.871826 want 2.968303]
    ok   hybrid source, D12 rows: a combi store's hot-water flux travels with the source through the scalar step and the batch twin to the bit at one and two sub-steps, single- and two-zone, and takes over source heat; free heat with the source alike; a separate tank's charge leaves the space side as th
    ok   two-zone valve batch twin at the store's floor: a store just above the coldest zone with the pump off gives the emitters nothing, bit for bit as the scalar step
    FAIL hybrid source, single-zone step: with the tank at the return the slab gets the whole curve delivery from the source and the tank keeps the pump's heat less its loss  [emitters 7.683333 want 7.683333, source 6.586856, tank 1.871826 want 2.968303]
    ok   hybrid source, D12 rows: a combi store's hot-water flux travels with the source through the scalar step and the batch twin to the bit at one and two sub-steps, single- and two-zone, and takes over source heat; free heat with the source alike; a separate tank's charge leaves the space side as th
    ok   two-zone valve batch twin at the store's floor: a store just above the coldest zone with the pump off gives the emitters nothing, bit for bit as the scalar step
    
    FAIL the census drives exactly the readers the AST enumerates (no reader undriven, no driver stale)  [[('valve_store', 'valve_two_zone_delivery'), ('zone_physics', '_batch_two_zone_direct')]]
    ok   every reader equals the unset option at 20 °C and moves the physical way in an 8 °C room (or is inert)
    
    -- the buffer's room follows an optional sensor, the number its fallback (R11-D12-tank-ambient-entity)
    FAIL the probe-following readers are the AST's readers of buffer_room_temp, plus the combi store that is the buffer  [[('thermal_model', '_space_net_kw'), ('thermal_model', 'charge_reads'), ('valve_store', 'combi_net_floored_kw'), ('zone_physics', '_batch_two_zone_direct')]]
    ok   the separate hot-water store keeps the 20 °C number under an 8 °C probe; the combi store, the buffer, takes it
    ok   the battery view's buffer, hot-water and wood tanks each lose to the room the model gives that tank
    ok   an 8 °C number raises every tank's loss; an 8 °C probe the buffer's alone; at 20 °C either is no change, bit for bit
    the last lines:
    |   ok   valve shift: open keeps max(last, outlet-curve), regulating replaces, caps at max_flow_c, ignores smart_write, expires after 60 min
    |   ok   shifted_flow_set applies only where all rooms are strictly under target (scalar and batch)
    |   ok   observe_valve_shift ignores cached state room temps when reader.read(...).ok is false (1-zone and 2-zone)
    | 
    | -- R12-SEAM-solver-tank-credit: the comfort bounds' corner, rounded or sharp
    |   ok   a rounded corner is the hinge outside its width, w/8 above it at the bound, its slope continuous; width 0 is the hinge bit for bit
    | 
    | -- D3-s1-01: a non-finite sample teaches neither the flow-curve bias nor a heat-loss learner
    |   ok   a non-finite supply or curve temperature books no sample and leaves the bias at zero
    |   ok   ... null control: a finite pair is booked
    |   ok   a non-finite residual yields no Newton step
    |   ok   ... null control: a finite residual yields one
    | 
    | -- Joint gains fold: the hours never sampled in the dark follow the mean the sampled hours hold
    |   ok   an evening above the ceiling: after 360 days the hours never sampled, which all started alike, sit within 0.01 kW of the mean the fold solved for, and have not run off to a clip bound
    |   ok   ... and the learned mean of the sampled hours is that solved mean
    |   ok   a night below zero: after 360 days the hours never sampled, which all started alike, sit within 0.01 kW of the mean the fold solved for, and have not run off to a clip bound
    |   ok   ... and the learned mean of the sampled hours is that solved mean
    | 
    | -- thermal_model: boundary guards for holiday windows, psychrometrics, coil, coast and learner step
    |   ok   thermal model: missing holiday DHW window spec yields None rather than an empty schedule
    |   ok   thermal model: dew point at zero vapour pressure is finite (clamped floor)
    |   ok   thermal model: mold-safe floor handles bone-dry air (including e==1e-9) and clamps surface RH and fRsi
    |   ok   thermal model: DHW coil passes negative draw untouched and tolerates zero setpoint-inlet span
    |   ok   thermal model: DHW coast is 0 h when target is at or above tank temperature even with zero UA
    |   ok   thermal model: learner_newton_step refuses capacity at the 1e-6 floor
    | 
    | -- R12-SURV-b3-accuracy: exact boundaries and non-finite guards in accuracy.py
    |   ok   cost_accuracy evaluates abs(total_act) == 1e-6 and returns None below 1e-6
    |   ok   power_ratio excludes predicted_power_kw == 0.05 and scores above it
    |   ok   delivered_ratio returns None at predicted_power_kw == 0.05 or actual_power_kw == 0.05
    |   ok   note_lead_prediction drops non-finite predicted_temp before appending to lead_pending
    |   ok   score_lead_predictions scores age_h == window, skips non-finite predicted, and leaves pending intact on non-finite actual
    |   ok   sigma keeps the longer bucket at distance == best - 1e-12 and switches to the longer bucket at abs(delta) == 1e-12
    |   ok   summary omits lead_sigma buckets with count 0
    | Traceback (most recent call last):
    |   File "./tests/features_model.py", line 14588, in <module>
    |     _oy_ev.record_of(_oy_fmark._learned).windows == 0, f"windows={_oy_ev.record_of(_oy_fmark._learned).windows}")
    |     ^^^^^^
    | NameError: name '_oy_ev' is not defined
tests/structure.py exit=2 inside coverage (the coverage job's measuring step), logs/000-structure.log
    the last lines:
    |   ok   dead_nested_functions 0 <= 0
    |   ok   dead_top_level_symbols 0 <= 0
    |   ok   duplication_copies 0 <= 0
    |   ok   functions_cc_over_15 23 <= 23
    |   ok   functions_cc_over_25 6 <= 6
    |   ok   import_cycle_modules 0 <= 0
    |   ok   in_function_copies 0 <= 0
    |   ok   inherited_excess_loc 756 <= 756
    |   ok   max_cc 44 <= 44
    |   ok   max_class_loc 5460 <= 5460
    |   ok   max_method_loc 333 <= 333
    |   ok   methods_over_150 9 <= 9
    |   ok   methods_over_200 4 <= 4
    |   gain module_excess_loc 17903 (budget 17904, -1; not yet recorded -- see below)
    |   ok   name_kept_members 33 <= 33
    |   ok   seam_cut_total 306 <= 306
    |   ok   unloaded_package_imports 0 <= 0
    | 
    | ########## 2 metric(s) IMPROVED and not yet recorded ##########
    |   metric                                 budget     measured      delta
    |   class_excess_loc                        14728        14725         -3  BETTER (lower is better)
    |   module_excess_loc                       17904        17903         -1  BETTER (lower is better)
    | 
    |   You made the tree better here, so write it down. The ratchet only
    |   guards numbers that are recorded: for everything in the gap between
    |   a budget and a better tree the gate is not loose, it is ABSENT, and
    |   the improvement can be given back without anything failing (#350).
    |   This belongs in the PR that earned it -- that is the only PR that can
    |   say what moved and why.
    | 
    |   Run this, and commit the result with this change:
    | 
    |       python3 tests/structure.py --record
    | 
    |   Then say in the COMMIT message which rows moved and why -- the
    |   history of main keeps a commit message, never a PR body.
    | 
    | 2 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED
    | Nothing here is a violation. Run the command above, commit the
    | table with this change, and say in the commit which rows moved.
NOTE the plan names no closures, no stress, no mutation: ask another record or GitHub for these
VERDICT: INCOMPLETE
