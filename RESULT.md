# RESULT: ciproxy-brc-820242c6-gate1

head=820242c65bb0f6e8631a0d9b985768e3d2442776
target=820242c65bb0f6e8631a0d9b985768e3d2442776
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=541474eda5339147295584fd79615d2a54bb2380

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=1 (41 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/class_ratchet.py rc=0 (85 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py rc=1 (91 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_actuation.py rc=0 (262 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/setup_check.py rc=0 (35 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/doc_claims.py rc=1 (404 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/config_flow_steps.py rc=0 (51 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/manual_plan.py rc=0 (21 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/guard_pins.py rc=1 (19 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --all "$PINNED" rc=0 (426 s, logs/009.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/edge.py rc=0 (54 s, logs/010.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py rc=1 (250 s, logs/011.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/frontend.py rc=0 (0 s, logs/012.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card_drift.mjs "$PINNED" rc=1 (0 s, logs/013.log)

    FAIL recorded_at 1c4141bbcb26 is not an ancestor of origin/main;
    the numbers cannot be traced to a tree anyone can check out.
    Re-record with tests/structure.py --record, which stamps the
    merge base -- a branch SHA is not on main yet (#361).
    the last lines:
    |   ok   class_excess_loc 14041 <= 14041
    |   ok   const_modules_over_50 4 <= 4
    |   ok   coordinator_attrs 101 <= 101
    |   ok   coordinator_module_reach 9 <= 9
    |   ok   coordinator_multiassigned_attrs 70 <= 70
    |   ok   coordinator_private_reach 0 <= 0
    |   ok   dead_class_constants 4 <= 4
    |   ok   dead_methods 0 <= 0
    |   ok   dead_nested_functions 0 <= 0
    |   ok   dead_top_level_symbols 0 <= 0
    |   ok   duplication_copies 0 <= 0
    |   ok   functions_cc_over_15 23 <= 23
    |   ok   functions_cc_over_25 5 <= 5
    |   ok   import_cycle_modules 0 <= 0
    |   ok   in_function_copies 0 <= 0
    |   ok   inherited_excess_loc 747 <= 747
    |   ok   max_cc 44 <= 44
    |   ok   max_class_loc 5458 <= 5458
    |   ok   max_method_loc 333 <= 333
    |   ok   methods_over_150 8 <= 8
    |   ok   methods_over_200 4 <= 4
    |   ok   module_excess_loc 16700 <= 16700
    |   ok   name_kept_members 33 <= 33
    |   ok   seam_cut_total 306 <= 306
    |   ok   unloaded_package_imports 0 <= 0
    | 
    | 1 STRUCTURE BUDGET(S) BREACHED
    | Three responses, all of them deliberate: pay for the lines
    | elsewhere; re-record because the tree genuinely improved; or, for
    | a genuine new production FEATURE, RAISE the budget because the
    | capability is worth the structure it costs. Paying is the first
    | question; a raise is for when the honest answer is that you
    | cannot. A raise needs the repository OWNER'S EXPLICIT CONFIRMATION
    | before the branch is pushed -- stop and ask, do not push and
    | explain.
    | A budget may only be re-recorded deliberately, on a clean tree,
    | with the reason in the COMMIT -- never to make a failure go away.
    | --record refuses any row that moves the wrong way unless you pass
    | --allow-regression="<reason>", and that reason belongs in the commit
    | message: main's history keeps it and never a pull-request body.
    FAIL a group whose emitter takes no share gets no heat and stops no other group's  ["stopped: TypeError: _unvalved_flows() missing 1 required positional argument: 'dt'"]
    ok   the house's air is its groups' by floor area and its slab its slabs'; a house without a slab has none
    ok   the slab a stopped house starts from is its slab groups' where they have been stepped, else the house's own
    ok   a floor that is not drawn stands on the first zone drawn, a lower one on the second where there is one
    FAIL a step's measured heat stands for the pump's in a house of groups, and a second source never cools a tank  [[((<function <lambda> at 0x7f656aa42090>,), False, True), ((<function <lambda> at 0x7f656aa422a0>,), False, True)]]
    ok   a metered house's step is run again at the factor that passes the meter's heat, and once where it cannot
    ok   the pump's heat into the wood tank is a figure where the tanks are joined and all three are read, else none
    ok   a step is cut finer for a small wood tank, finer still where the pump's flow goes through it, and once without a valve or in no time
    FAIL without a valve a metered step's heat arrives whole, and a planned one's up to what the circuits can pass at their hottest  [[((None,), "stopped: TypeError: _unvalved_flows() missing 1 required positional argument: 'dt'", (True, False)), (((0.05, 35.0, 0.0),), "stopped: TypeError: _unvalved_flo
    ok   a leg is short of its minimum by more than a millionth of a minute
    
    -- Batch C: an unload in the middle of the offer's lookup leaves the next setup its answer
    FAIL a house's plant weighs its zones: its groups where stored, else its floors or its room  [[((ThermalParameters(room_thermal_mass=7.0, slab_thermal_mass=5.0, heat_loss_coefficient=0.15, house_heat_loss_scale=1.0, slab_heat_transfer=0.8, upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=8.0, 
    ok   a house of several groups has no fit of its own, and says so
    
    -- The pump's fault record (R11-OWNER-FAULT-TEXT)
    FAIL R11-OWNER-SETUP-PROCESS-VIEW P1-a: every cell's plant is distinct and complete, each pipe a drawn edge (997 cells)  [{'no_valve/zones=False/wood=False/dhw=combi internal_coil/buffer=absent/valve=True': ['part diverter present=False, expected True'], 'no_valve/zones=False/wood=False/dhw=combi in
    ok   R12-OWNER-PROCESS-FLOW-OVERHAUL D-2 Option B: diverter legs match non-two-tank and two_tank_4way (j_buf_mid / combined untagged return into heat_pump.in) (562 cells, 64 two-tank)
    ok   R11-OWNER-SETUP-PROCESS-VIEW P1-a: the buffer's presence follows its four predicates at each edge
    ok   R12-OWNER-COMBI-LAYERED: a separate tank with no exchanger answer reads coil, typical; a combi store has no answer
    FAIL (g) the exchanger answer is refused with no hot-water tank, and accepted on a combi store modelled as two tanks  [{'no hot-water tank': ([], ServiceValidationError('The hot-water exchanger applies only to a separate hot-water tank')), 'the same call switches the tank off': ([], ServiceValidatio
    ok   (g) a call that switches the separate tank on may answer its exchanger in the same write
    ok   (g) null control: a save naming no exchanger writes no exchanger key; the plant reads the typical coil
    FAIL an unrecognised stored exchanger reads as the typical coil; a combi store draws its exchanger
    FAIL an unrecognised stored exchanger reads as the typical coil; a combi store draws its exchanger
    
    -- R11-ROOM-SOURCE-ROLE-SLOTS: room-source roles as setup slots
    ok   room-source roles are setup slots exactly when the model reads them
    FAIL each of the 192 setups: a schedule alone, stepped or run whole, is its row of a batch of nine, bit for bit  [192 [(2, 'none', None, False, False, False), (2, 'none', None, False, False, True), (2, 'none', None, False, True, False), (2, 'none', None, False, True, True), (2, 'none', 'separate', F
    ok   groups lay the plant out: two tanks behind a valve, one without a wood tank, none without a valve, and a group around the valve keeps the wood tank from being its own store
    Traceback (most recent call last):
    File "./tests/features_surface.py", line 11081, in <module>
    the last lines:
    |   ok   the cause of a breach: a cap 0.02 kW under nameplate is nameplate
    |   ok   the cause of a breach: a cap 0.03 kW under nameplate is a cap
    |   ok   the cause of a breach: an Off step
    |   ok   the cause of a breach: an Off step and the fuse
    |   ok   the cause of a breach: a mode block outranks the cap under it
    |   ok   null control: a held floor adds nothing under a binding cap
    |   ok   a room exactly at its floor is not under it: the breach starts after that step
    |   ok   a room under its floor from the first step is judged from the first step
    |   ok   a cap that holds the tank under its requirement publishes the hot-water figure and its cause
    |   ok   a figure the solve already published is not written twice
    |   ok   a figure that is absent, or no number, is no breach; the hot-water one is not the room's
    |   ok   a notice needs more than 0.5 K, names one known limit, and names none for none or several
    |   ok   each cause has its notice, with both figures, in strings.json and all six languages
    | 
    | -- A stored record lacking a key its consumer indexes is skipped by it (#4480, #4482)
    |   ok   #4480: a tile day row missing its day, sum or count is dropped alone, and the tile still publishes
    |   ok   #4480: billed_total skips a stored receipt line without sek, or an empty one; a whole line is billed
    |   ok   #4482: a draw record's load drops the rows starting after now_min and keeps the rest
    |   ok   #4482: the accuracy load drops a map row ahead of the clock
    | 
    | -- R12-SEAM-entry-config: every reader of a parsed option agrees with EntryConfig (#4710)
    |   ok   every reader of a parsed number reads what EntryConfig reads, a stored zero, None, text and list included (#4710)
    |   ok   a stored hot water volume of 0 is no tank to the model, never the default tank
    |   ok   a stored wood tank volume or nominal COP of 0 is its default, and a volume of 50 l itself (#4710)
    | 
    | -- the zone groups' physics: any number of zones on one exact step, and in the diagram (R12-NZONE-PHYSICS)
    |   ok   32 rooms of 10 Wh/K joined at 5 kW/K: no coefficient of the step is negative, heat raises one node by another as it does the other by the one, and a house at the outdoor temperature stays there
    |   ok   without heat no air and no slab leaves the envelope of the stores and the outdoor air
    |   ok   the control: one explicit step of the same house leaves that envelope by thousands of kelvin
    |   ok   the stores gain exactly the heat in less the loss: under 1e-12 kWh for 32 rooms in a row, and under 1e-10 with every room joined to every other, where the step's matrix is worse conditioned
    |   ok   a group without a slab keeps its slab's place unmoved
    |   ok   a 50 Wh/K room behind 0.5 kW/K climbs to its 45 °C flow and never past it; taken in one sub-step it passes 60 °C
    |   ok   a circuit heats its slab or its air by its emitter, and draws at the curve or at the tank by its bypass
    |   FAIL each of the 192 setups: a schedule alone, stepped or run whole, is its row of a batch of nine, bit for bit  [192 [(2, 'none', None, False, False, False), (2, 'none', None, False, False, True), (2, 'none', None, False, True, False), (2, 'none', None, False, True, True), (2, 'none', 'separate
    |   ok   groups lay the plant out: two tanks behind a valve, one without a wood tank, none without a valve, and a group around the valve keeps the wood tank from being its own store
    | Traceback (most recent call last):
    |   File "./tests/features_surface.py", line 11081, in <module>
    |     and abs(_nz_wood_kw - float(_nz_vs._wood_share_vec(np.array([31.0]), np.array([34.0]), _nz_curve, np.array([20.0]))[0]) * _nz_draw) < 1e-9 and _nz_wood_kw > 0.0
    |                                 ^^^^^^^^^^^^^^^^^^^^^^
    | AttributeError: module 'heatpump_optimizer.valve_store' has no attribute '_wood_share_vec'
    FAIL every options field the docs name is a label the forms render  [["configuration.md 'Heating system and heat storage': Temperature after the wood/heat-pump mixing valve (optional)"]]
    
    -- a field the docs place on an options page is on that page (I5, D6-s1-02)
    ok   the options forms have titled pages and labelled fields (anchor)
    FAIL every surface has its home, or a reasoned exemption that still names one  [repair 'combi_store_layered' (Tell us how your combi store behaves): no home on README.md: no bold lead names its title]
    (690 surface(s), 686 homed, 3 exempt: python3 tests/doc_claims.py --surfaces lists them)
    ok   red fixture: a service planted in services.yaml with no home is the one finding
    ok   red fixture: a Default cell that disagrees with the shipped default (away_dhw_min_temperature) is a finding
    FAIL entity and docs no longer expose the deleted one-node dhw_split attribute  [(share 0). Existing combi stores migrate once to `unasked`, planned as layered (share 0) until answered via the Repairs notice. The store maximum temperature cannot be below the hot-water set-point. |]
    ok   the HA-free claim set is derived and non-empty (anchor: grid_fee states it)
    ok   the own-import-free set is derived (anchors: grid_fee in it, accuracy out)
    ok   null control: a module importing Home Assistant itself fails under the refusal
    FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)  [REFUSE custom_components/heatpump_optimizer/valve_store.py: long units 2 -> 4; new: "The valve's priority law is wood-while-usable (issue #40): draw from the wood ..." | "What the zone groups' circui
    
    -- fault-slot help and Fault alarm rows carry the fault hold (R11-OWNER-FAULT-HOLD)
    ok   every fault-slot help without the option beside it, and every Fault alarm row, names Fault hold and its 10 minutes
    the last lines:
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | Heat-curve entity number.curve_offset is unavailable: not written
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    |   ok   the null-control row: a plan is published on every install --installs prints
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | Optimization failed: planted solve failure
    | Traceback (most recent call last):
    |   File "./custom_components/heatpump_optimizer/solve_pipeline.py", line 131, in run_solve
    |     reason = await self._plan_and_commit()
    |              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "./custom_components/heatpump_optimizer/solve_pipeline.py", line 165, in _plan_and_commit
    |     record = self.reads.build_record(solve_now, horizon)
    |   File "./custom_components/heatpump_optimizer/coordinator.py", line 4124, in <lambda>
    |     build_record=lambda start, horizon: solve_gate.paced(solve_gate.gate_for(self), self._solve_record(start, horizon), _interval_in_force(self)),
    |                                                                                     ~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^
    |   File "./tests/doc_claims.py", line 6099, in <lambda>
    |     coord._solve_record = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("planted solve failure"))
    |                                           ~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "./tests/doc_claims.py", line 6099, in <genexpr>
    |     coord._solve_record = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("planted solve failure"))
    | RuntimeError: planted solve failure
    |   ok   the observable reads false when the solve raises (its null control)
    |   ok   every options-field gate is a row's or a declared not-user-facing one
    |   ok   a new gated field no row names is red (null control)
    |   ok   every row's gate is still referenced in its owning module
    |   ok   a gate its module no longer references is red (null control)
    |   ok   enumerate.py --self-test --production: the d12-installs arms, which the bare --self-test leaves out because they import the integration
    | 
    | 4 of 491 checks FAILED
    FAIL R12-4952 thermal_model: combi-layered charge_below_kw, _top_charge_share, dhw_probe_isolated, store_as_two_tanks
    ok   R12-4952 thermal_model: floored cop_nominal and emitter_design_delta_t
    ok   R12-4952 thermal_model: dhw_step_target_c cycle & grid
    ok   R12-4952 thermal_model: partload_factor scalar/0d/1d exact clamps
    FAIL brc-over-main sysid _rollout_unvalved exact & fallback
    ok   brc-over-main process_plant & topology combi store drawing
    ok   brc-over-main thermal_learning _store_admitted refuses emitter sample
    
    the last lines:
    |   ok   brc-v1135 nzone_flow_set direct_slab vs nzone
    |   ok   brc-v1135 bend/bypass/substeps/still_fans
    |   ok   brc-v1135 zone_temperatures & with_zone_temperatures upper_slab
    |   ok   brc-v1135 house_tracks upper_slab & end_only
    |   ok   brc-v1135 simulate_trajectory_with_dhw upper_slab
    |   ok   qag7 setup_check format_figure precision boundaries
    |   ok   qag7 zone_groups _read_actuation_slot guards and exact bounds
    |   ok   qag7 wood_fuel _sane_fuel price and efficiency boundaries
    |   ok   qag7 valve_store wood_valve_position r2/v3 boundaries
    |   ok   qag7 heat_energy unplanned_charge guards and paths
    |   ok   COP_CURVE_SHARE constant
    |   ok   clamps buffer_cooling_rate and house_heat_loss_scale
    |   ok   adopt_house, emitter_diagnostics, measured_heat_kw, observe_valve_shift
    |   ok   _cop_reference unobserved vs observed DHW branch
    |   ok   _watch_lift guards for DHW, disabled option, missing supply
    |   ok   _space_interval guards missing opening and out-of-range dt
    |   ok   _propagated_slab with no slab fields
    |   ok   fold_flow_lift distorted and COP_CURVE_SHARE boundary
    |   ok   _fold_aperture and track_comfort disabled guards
    |   ok   _async_earn_basis None vs positive heat_kw
    |   ok   _observe_cop_health handles tripped CUSUM
    |   ok   async_learn_buffer no-op without valve
    |   ok   _load_folds handles empty dict
    | No heating plan 15 minutes after the start; the first optimization is still running
    |   ok   r12-mg3 batchmath.rounded_hinge scalar & array
    |   ok   r12-mg3 issues.async_warn_unplanned
    |   ok   r12-mg3 solve_gate Turn/what_if_time/took/tile_status
    |   ok   r12-mg3 price_tiles due/_shift_away_band/view
    |   ok   r12-mg3 whatif dhw_windows/reference_cost/_live_key
    |   ok   r12-prefull worker_pipe timeout/eof/readline/retry
    |   ok   r12-prefull zone_physics step_single_direct slab & noslab
    |   ok   r12-prefull config_flow legionella <= setpoint returns None
    |   ok   brc-over-main wood_share margin=0.0 finite
    |   ok   brc-over-main zone_groups min_flow_share guard
    |   ok   brc-over-main comfort_terms unheated zone above target zero pull
    |   FAIL brc-over-main sysid _rollout_unvalved exact & fallback
    |   ok   brc-over-main process_plant & topology combi store drawing
    |   ok   brc-over-main thermal_learning _store_admitted refuses emitter sample
    | 
    | 2 of 937 GUARD PIN CHECKS FAILED
    FAIL dhw|one|winter_narrow|shoulder: a recorded claim still has a gap (not stale)  [claimed but gap 0.0000% is at or below the bar -- the claim closed and should be removed]
    cert dhw|one|summer_negative|shoulder obj  1.208844  re-polish +0.0000%  ladder +1.7448%  claimed=True
    ok   dhw|one|summer_negative|shoulder: no unclaimed gap above the bar (re-polish + ladder)
    ok   dhw|one|summer_negative|shoulder: a recorded claim still has a gap (not stale)
    FAIL dhw|two|winter_moderate|winter_cold: no unclaimed gap above the bar (re-polish + ladder)  [re-polish 0.3580%, ladder 0.6607%, bar 0.1000%]
    ok   dhw|two|winter_moderate|winter_cold: a recorded claim still has a gap (not stale)
    cert dhw|two|winter_extreme|winter_cold obj 131.811614  re-polish +0.0000%  ladder +0.9403%  claimed=False
    FAIL dhw|two|winter_extreme|winter_cold: no unclaimed gap above the bar (re-polish + ladder)  [re-polish 0.0000%, ladder 0.9403%, bar 0.1000%]
    FAIL dhw|two|winter_extreme|winter_cold: no unclaimed gap above the bar (re-polish + ladder)  [re-polish 0.0000%, ladder 0.9403%, bar 0.1000%]
    ok   dhw|two|winter_extreme|winter_cold: a recorded claim still has a gap (not stale)
    ok   the space-only grid holds both a clean (null) and a claimed (gapped) cell
    ok   the hot-water grid holds both a clean (null) and a claimed (gapped) cell
    the last lines:
    |   ok   dhw|two|winter_typical|winter_cold: a recorded claim still has a gap (not stale)
    |  cert dhw|two|winter_moderate|winter_cold obj 106.929656  re-polish +0.3580%  ladder +0.6607%  claimed=False
    |   FAIL dhw|two|winter_moderate|winter_cold: no unclaimed gap above the bar (re-polish + ladder)  [re-polish 0.3580%, ladder 0.6607%, bar 0.1000%]
    |   ok   dhw|two|winter_moderate|winter_cold: a recorded claim still has a gap (not stale)
    |  cert dhw|two|winter_extreme|winter_cold obj 131.811614  re-polish +0.0000%  ladder +0.9403%  claimed=False
    |   FAIL dhw|two|winter_extreme|winter_cold: no unclaimed gap above the bar (re-polish + ladder)  [re-polish 0.0000%, ladder 0.9403%, bar 0.1000%]
    |   ok   dhw|two|winter_extreme|winter_cold: a recorded claim still has a gap (not stale)
    |   ok   the space-only grid holds both a clean (null) and a claimed (gapped) cell
    |   ok   the hot-water grid holds both a clean (null) and a claimed (gapped) cell
    |  cert warm: cold 5->5 refined; warm 6->6 refined
    |   ok   the warm start adds one candidate and refines it (refined == candidates)
    | 
    | -- the two-zone continuation ships no worse plan than the plain multi-start (#3881)
    | RESULT continuation_low_tank j_on=99.332372 j_off=99.987036 regression=-0.654664
    |   ok   from a 35 C tank the two-zone continuation ships no plan worse than the same solve without it
    | 
    | -- the DHW path's space multi-start brackets the thermostat and guess anchors (D0-s1-01)
    | RESULT dhw_seed_gap[winter_typical] f_prod=87.730896 f_challenger=87.730896 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW winter_typical: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[winter_moderate] f_prod=106.929656 f_challenger=106.929656 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW winter_moderate: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[flat] f_prod=108.309812 f_challenger=108.309812 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW flat: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[flat-48h] f_prod=166.831983 f_challenger=166.831983 gap=+0.000000 candidates=6 challenger_candidates=8
    |   ok   DHW flat-48h: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[away-setback] f_prod=90.854333 f_challenger=90.854333 gap=+0.000000 candidates=6 challenger_candidates=8
    |   ok   DHW away-setback: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[combi] f_prod=81.275869 f_challenger=81.275869 gap=+0.000000 candidates=6 challenger_candidates=8
    |   ok   DHW combi: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[priced-stops] f_prod=88.276823 f_challenger=88.276823 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW priced-stops: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[wood-coil] f_prod=96.262338 f_challenger=96.262338 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW wood-coil: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[wood-coil-unsensed] f_prod=105.288534 f_challenger=105.288534 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW wood-coil-unsensed: the first space multi-start reaches the plan its anchored seeds reach
    |   ok   the DHW path's thermostat 0.35x seed is a start for one zone and two
    |   ok   the DHW path's guess 0.20x seed is a two-zone start only
    |   ok   every start of the DHW path's space set lies inside the DHW charge's headroom
    | 
    | 3 of 116 OPTIMALITY CHECKS FAILED
    FAIL: plan payload /tmp/plandata-456ec4289a59.json not found -- run tests/plan_view.py first
    the last lines:
    | FAIL: plan payload /tmp/plandata-456ec4289a59.json not found -- run tests/plan_view.py first
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=1: FAIL recorded_at 1c4141bbcb26 is not an ancestor of origin/main;
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py rc=1: FAIL a group whose emitter takes no share gets no heat and stops no other group's  ["stopped: TypeError: _unvalved_flows() missing 1 required positional argument: 'dt'"]
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/doc_claims.py rc=1: FAIL every options field the docs name is a label the forms render  [["configuration.md 'Heating system and heat storage': Temperature after the wood/heat-pump mixing valve (optional)"]]
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/guard_pins.py rc=1: FAIL R12-4952 thermal_model: combi-layered charge_below_kw, _top_charge_share, dhw_probe_isolated, store_as_two_tanks
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py rc=1: FAIL dhw|one|winter_narrow|shoulder: a recorded claim still has a gap (not stale)  [claimed but gap 0.0000% is at or below the bar -- the claim closed and should be removed]
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card_drift.mjs "$PINNED" rc=1: FAIL: plan payload /tmp/plandata-456ec4289a59.json not found -- run tests/plan_view.py first
VERDICT: INCOMPLETE
