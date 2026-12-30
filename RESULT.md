# RESULT: ciproxy-brc-820242c6-cov

head=820242c65bb0f6e8631a0d9b985768e3d2442776
target=820242c65bb0f6e8631a0d9b985768e3d2442776
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=541474eda5339147295584fd79615d2a54bb2380

coverage (the coverage job's measuring step) rc=0 (2224 s, logs/000.log)
coverage-ratchet rc=1 (0 s, logs/001.log)
coverage rc=1 (2 of 2 steps)

    FAIL every module >= 95.0 %  (13 below)
    log_latch.py: 67.27 %
    process_worker.py: 75.00 %
    dhw_approach.py: 75.95 %
    the last lines:
    |   ok   pragmas 8 <= 8
    |        custom_components/heatpump_optimizer/config_flow.py: 1
    |        custom_components/heatpump_optimizer/coordinator.py: 1
    |        custom_components/heatpump_optimizer/dhw_planner.py: 2
    |        custom_components/heatpump_optimizer/inputs.py: 1
    |        custom_components/heatpump_optimizer/optimizer.py: 3
    |   ok   package coverage 98.27 % >= 96.0 % (42714/43466 statements, at or above the ceiling)
    |   ok   config_flow.py coverage 100.00 % >= 100.0 %
    |   FAIL every module >= 95.0 %  (13 below)
    |        log_latch.py: 67.27 %
    |        process_worker.py: 75.00 %
    |        dhw_approach.py: 75.95 %
    |        notifier.py: 84.89 %
    |        zone_flow.py: 89.73 %
    |        comfort_floor.py: 90.91 %
    |        duty_switch.py: 90.95 %
    |        duty_legs.py: 92.89 %
    |        room_history.py: 92.92 %
    |        early_cutoff.py: 93.18 %
    |        flow_limit.py: 94.44 %
    |        repairs.py: 94.74 %
    |        accuracy.py: 94.79 %
    | 
    | COVERAGE RATCHET BREACHED
    |   - 13 module(s) below the 95.0 % per-module floor: log_latch.py 67.27 %, process_worker.py 75.00 %, dhw_approach.py 75.95 %, notifier.py 84.89 %, zone_flow.py 89.73 %, comfort_floor.py 90.91 %, duty_switch.py 90.95 %, duty_legs.py 92.89 %, room_history.py 92.92 %, early_cutoff.py 93.18 %, flow_li
tests/features_plan.py exit=1 inside coverage (the coverage job's measuring step), logs/000-features-plan.log
    the last lines:
    |   ok   the store program keeps a store that coasts exactly onto its floor bound (the floor less the tolerance, plus the margin) in its cell and coasts through the first step; a first floor one float higher leaves the coast outside and the program charges on the first step
    |   ok   the store program's grid ends at its top knot: a store a combi flux carries one cell past it has no plan, and the same store carried onto the top knot plans
    |   ok   a space plan under zero commits as no space plan: under the program's dear early charge it hides no start, and the plan that ships is the one that ships with a zero space plan, not the early charge (which the acceptance passes)
    |   ok   the store program keeps a charge that ends exactly on its charge bound (the ceiling less the margin, plus the tolerance) in its cell: on 5-minute steps a floor-level charge onto step 0's bound starts the plan at step 0, where the fill to the ceiling sits under the floor; a ceiling one float
    |   ok   the store program's ceiling is the higher of the maximum and the uncommitted plan's own walk: a plan charging steps 0-2 at the run power past a 55 degC maximum ships exactly that plan
    |   ok   commit_charges ships the plan given, unwalked and with the store program unasked, for a store with no capacity and for a plan that charges nowhere; the same rig with a plan that charges walks it and asks
    |   ok   a solve that prices a stop commits both descents and ships the lower: on the duty-cycle days at 2 and -1 degC every commit call scores one committed plan per descent and ships the one that scores lowest
    |   ok   and the choice is live: on some commit call the unpriced descent's committed plan scores below the operand's, so shipping the first descent's plan would ship the higher
    | 
    | -- R11-OUTSIDE-START-APPROACH: a run's first steps draw what the pump draws (Bankaifan, comment 6944433306 on #3670)
    |   ok   approach learner: zero evidence and two runs (bins under MIN_COUNT) read no approach; five series-D runs read an entry whose energy over the floor is series D's within one bin, and series H's ramp
    |   ok   approach learner folds nothing from a frozen, a distorted or a defrost interval, nor an entry asked above the floor (a higher ask draws more by asking more)
    |   ok   a stored approach round-trips, a bad cell costs only that cell, and a changed configured range drops it
    |   ok   after a gap the live run's age is unknown and no entry sample is folded across it
    |   ok   approach learner boundaries: three runs read a profile; an ask at the tolerance's edge is an entry sample; a draw at standby is no ramp sample; an interval one interval after the last is no gap; a gap in a live run reads its age unknown; the last covered bin is inside and the next is not
    |   ok   the first pause interval after a space run folds a ramp sample and no idle reading; after a pause (null control) the same interval is an idle reading and no ramp sample
    |   ok   runs.received: a 15-minute run from off takes the mean of the first three bins, the pause after it the ramp's share; unknown age books nothing; no approach is the shipped array itself
    |   ok   a charge before a space run leaves the run an entry while the combined draw starts once
    |   ok   runs.received of a batch is the one-row answer per row, bit for bit, the live age continued at step 0
    |   ok   approach clock: a stamp one float step before a bin's edge reads into that bin; the age at the entry instant is 0.0; a stored live run without its entry stamp reads not running
    |   ok   approach profile: the entry spans two hours and the ramp fifteen minutes, a bin keeps its latest nine samples, a stored 0.0 cell is kept and a negative one dropped
    |   ok   approach levels: a bin at the tolerance's edge ends the entry and the ramp (null: one above reads a level each); a zero floor and no profile read none
    |   ok   a charge right after a space run folds no ramp sample; the same interval asking nothing does
    |   ok   runs.received: an entry with no ramp is read; a level above the entry's stays shipped; a step at the running rule's draw is no entry (null: above it is); a step whose hot water fills p_max stays shipped; an entry bin under the level adds no energy
    |   ok   solve_approach: none without a window or under another configured range (null: its own reads one); an entry with no ramp learned is read; an empty or absent published schedule is returned as it is
    |   ok   the true objective's received draw is runs.received of the shipped plan; a descent and no approach receive the shipped array itself
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (space-only solve)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (hot-water solve)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (combi hot-water store)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (buffer tank behind a valve)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (two zones behind a mixing valve)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (secondary heat: a wood tank beside two zones)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (on/off pump, min == max)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (duty-cycle reading: no start price, levels unclamped)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (each descent arm under a priced stop, branch_descents=True)
    | Traceback (most recent call last):
    |   File "./tests/features_plan.py", line 3311, in <module>
    |     _sa_exo = _sa_om._at_exo
    |               ^^^^^^^^^^^^^^
    | AttributeError: module 'heatpump_optimizer.optimizer' has no attribute '_at_exo'
tests/features_surface.py exit=1 inside coverage (the coverage job's measuring step), logs/000-features-surface.log
    FAIL a group whose emitter takes no share gets no heat and stops no other group's  ["stopped: TypeError: _unvalved_flows() missing 1 required positional argument: 'dt'"]
    ok   the house's air is its groups' by floor area and its slab its slabs'; a house without a slab has none
    ok   the slab a stopped house starts from is its slab groups' where they have been stepped, else the house's own
    ok   a floor that is not drawn stands on the first zone drawn, a lower one on the second where there is one
    FAIL a step's measured heat stands for the pump's in a house of groups, and a second source never cools a tank  [[((<function <lambda> at 0x7fddcc8c0880>,), False, True), ((<function <lambda> at 0x7fddcc8c0a90>,), False, True)]]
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
tests/features_dhw.py exit=1 inside coverage (the coverage job's measuring step), logs/000-features-dhw.log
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
tests/features_model.py exit=1 inside coverage (the coverage job's measuring step), logs/000-features-model.log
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
tests/features.py exit=1 inside coverage (the coverage job's measuring step), logs/000-features.log
    FAIL #779: first-order identify still admits 1 of the 64 two-state cells  [2/64 completed — the identified UA stays a room-only lumped figure]
    ok   null: 6.0 kW thermal via real step() completes rows=7 at conf 0.445 matching identify() on the STEP+RELAX samples (sysid_bias.py plant)
    ok   perturbation: 0.3 x nameplate (6 kW el, COP 3, no sizer) completes
    ok   perturbation: 0.15 x nameplate-equivalent (2.7 kW thermal) aborts on undershoot
    FAIL D2-s2-01: at the settlement cap the slab-fed zone holds the target under every learned heat-loss scale, one- and two-zone  [drift K/h [-0.0001, -0.0003, -0.0006, -0.0004, -0.0009, -0.0019]]
    ok   D2-s2-01: the hold demand, the detector's space demand and the forecast's solar fraction scale with the learned heat-loss scale
    
    -- Comfort band validation is shared, not per-form
    FAIL …but a combi store with no potable water runs no cycle and gets no card  [issues ['dhw_legionella_above_setpoint']]
    
    -- Weather staleness is surfaced (M2)
    No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    FAIL combi setup: dhw_source is combi while both tanks keep the standard pump edges  [combi [['heat_pump', 'buffer_tank'], ['buffer_tank', 'mixing_valve'], ['mixing_valve', 'upper_zone'], ['buffer_tank', 'dhw_tank']]]
    ok   combi advisor: with a buffer probe the hot water probe's miss prices nothing; null controls: without the buffer probe, and off combi with it, it prices the coast
    ok   combi pre-fill: a changed type writes its preset's two numbers; a kept type keeps the user's 40 l; custom writes nothing
    ok   combi presets: the coil preset's 45 C tap minimum is a 51.2 C store floor (design §T.2)
    FAIL the emitters got what the valve outlet says they got  [recomputed 3.8064 kW into the slab against 3.7955 kW the slab's own dynamics show; a starved draw would show up here as a gap]
    ok   and one two-tank step balances to the last bit
    FAIL a ceiling-saturating burn leaves the whole-system identity closed  [worst per-step residual 1.78e-03 kWh; without the wood ceiling's refused ledger the same balance is off by the deleted amount on every clamped step]
    ok   the 95 C ceiling's refusal is booked, not deleted
    FAIL a ceiling-saturating burn leaves the whole-system identity closed  [worst per-step residual 1.78e-03 kWh; without the wood ceiling's refused ledger the same balance is off by the deleted amount on every clamped step]
    ok   the 95 C ceiling's refusal is booked, not deleted
    FAIL a tank the burn cannot saturate books nothing and still balances  [3000 L ended 84.3 C with 0.0000 kWh booked -- the ledger keys on the cap, not on the burn]
    ok   a wood tank read above the ceiling cools at its physical rate
    FAIL a tank the burn cannot saturate books nothing and still balances  [3000 L ended 84.3 C with 0.0000 kWh booked -- the ledger keys on the cap, not on the burn]
    ok   a wood tank read above the ceiling cools at its physical rate
    FAIL the tank's rate divides by the capacity the tank has, not by the guard  [one step at 5 L (C_buf = 0.00580 kWh/K) closes to -1.725e-07 kWh; a max(C_buf, 0.01) divisor leaves the tank's own discharge partly unaccounted]
    FAIL and is unchanged above the guard (10 L floor, 200 L null arm)  [200 L closes to -1.725e-07 kWh and 10 L -- the config flow's own floor, C_buf = 0.01160 -- to -1.725e-07: the repair is inert for every schema-reachable volume]
    FAIL the tank's rate divides by the capacity the tank has, not by the guard  [one step at 5 L (C_buf = 0.00580 kWh/K) closes to -1.725e-07 kWh; a max(C_buf, 0.01) divisor leaves the tank's own discharge partly unaccounted]
    FAIL and is unchanged above the guard (10 L floor, 200 L null arm)  [200 L closes to -1.725e-07 kWh and 10 L -- the config flow's own floor, C_buf = 0.01160 -- to -1.725e-07: the repair is inert for every schema-reachable volume]
    FAIL the wood tank's rate divides by its own capacity too  [one two-tank step at 5 L wood closes to -1.725e-07 kWh; the same max(C_w, 0.01) divisor was written on that store's rate]
    ok   the refill coil takes the same heat from a 5 L wood tank as a 200 L one
    FAIL and is unchanged above the guard (10 L floor, 200 L null arm)  [200 L closes to -1.725e-07 kWh and 10 L -- the config flow's own floor, C_buf = 0.01160 -- to -1.725e-07: the repair is inert for every schema-reachable volume]
    FAIL the wood tank's rate divides by its own capacity too  [one two-tank step at 5 L wood closes to -1.725e-07 kWh; the same max(C_w, 0.01) divisor was written on that store's rate]
    ok   the refill coil takes the same heat from a 5 L wood tank as a 200 L one
    ok   the batched two-zone step divides by the same capacity, bit for bit
    FAIL the wood tank's rate divides by its own capacity too  [one two-tank step at 5 L wood closes to -1.725e-07 kWh; the same max(C_w, 0.01) divisor was written on that store's rate]
    ok   the refill coil takes the same heat from a 5 L wood tank as a 200 L one
    ok   the batched two-zone step divides by the same capacity, bit for bit
    ok   and its schedule is one the compared axes can see the divisor in
    FAIL a flat fee moves no energy INTO either half of the day — the null control  [day 48.33 -> 41.17 kWh, night 16.89 -> 18.81 kWh under a uniform fee]
    ok   …and the hot-water schedule it produces is untouched by one
    ok   a höglast fee moves energy out of the hours it prices up and into the ones it does not
    
    the last lines:
    |     ...<6 lines>...
    |         off_steps=off_steps,
    |         ^^^^^^^^^^^^^^^^^^^^
    |     )
    |     ^
    |   File "./custom_components/heatpump_optimizer/dhw_planner.py", line 493, in _dhw_legionella_due
    |     ramp = self._dhw_plan_temps(
    |         legionella_charge(n_steps, p_dhw_run, off),
    |         float(initial_state.dhw_temperature), outdoor_temps, draw_rates, dt, humidity)
    |   File "./custom_components/heatpump_optimizer/dhw_planner.py", line 1485, in _dhw_plan_temps
    |     self.model.simulate_dhw_only(
    |     ~~~~~~~~~~~~~~~~~~~~~~~~~~~~^
    |         initial_temp=initial_temp,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^
    |     ...<5 lines>...
    |         **walk_beside(self._beside_kw),
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |     )
    |     ^
    |   File "./tests/features.py", line 45866, in _g2_count_sim
    |     return _g2_sim_orig(self, *a, **k)
    |   File "./custom_components/heatpump_optimizer/thermal_model.py", line 3240, in simulate_dhw_only
    |     return self.extend_dhw_temps(
    |            ~~~~~~~~~~~~~~~~~~~~~^
    |         temps,
    |         ^^^^^^
    |     ...<6 lines>...
    |         **({} if beside_kw is None else {"beside_kw": beside_kw}),
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |     )
    |     ^
    |   File "./tests/features.py", line 45918, in _g2_extend_via_full_sim
    |     new = self.simulate_dhw_only(
    |         initial_temp=float(temps[0]),
    |     ...<6 lines>...
    |         beside_kw=beside_kw,
    |     )
    |   File "./tests/features.py", line 45866, in _g2_count_sim
    |     return _g2_sim_orig(self, *a, **k)
    | TypeError: ThermalModel.simulate_dhw_only() got an unexpected keyword argument 'exo_kw'
tests/typing_ruler.py exit=1 inside coverage (the coverage job's measuring step), logs/000-typing-ruler.log
    FAIL errors did not grow  [recorded 0, measured 3 (+3)]
    FAIL by_code[return-value] did not grow  [recorded 0, measured 1 (+1)]
    FAIL by_code[union-attr] did not grow  [recorded 0, measured 2 (+2)]
    ok   type_ignores did not grow
    FAIL by_code[return-value] did not grow  [recorded 0, measured 1 (+1)]
    FAIL by_code[union-attr] did not grow  [recorded 0, measured 2 (+2)]
    ok   type_ignores did not grow
    
    FAIL by_code[union-attr] did not grow  [recorded 0, measured 2 (+2)]
    ok   type_ignores did not grow
    
    3 of 11 typing-ruler checks FAILED
    FAIL the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; its own output is above. A non-zero exit is the census growing, or guard 2 refusing an unpinned interpreter]
    
    1 of 12 typing-ruler source checks FAILED
    the last lines:
    | 
    | === typing ruler, source-only (no toolchain needed) ===
    |   ok   every recorded typing count is a finite non-negative integer
    |   ok   type_ignores did not grow
    |   ok   the typing job's hashed lock installs the recorded pins
    |   ok   no mypy configuration exists to suppress error codes from
    |   ..   census recorded  [0 errors across 0 codes at d8c47a7b02be]
    |   ok   guard 5: a failing pinned run reddens a check here
    |   ok   guard 5: a passing pinned run does not
    |   ok   guard 5: guard 2 refuses an unpinned interpreter rather than measuring
    |   ok   the budget barrier refuses every non-finite or malformed count
    |   ok   and both lanes refuse a NaN budget before comparing
    |   ok   the lock check refuses a lock that disagrees with the budget
    |   ok   guard 5: unset prints how to enable it and fails nothing
    | 
    | === typing ruler (mypy 2.4.1, homeassistant-stubs 2026.9.3, stub-free) ===
    |   ok   every recorded typing count is a finite non-negative integer
    |   ok   interpreter is at least Python 3.14.2
    |   ok   mypy is pinned at 2.4.1
    |   ok   homeassistant-stubs is pinned at 2026.9.3
    |   ..   third-party resolution (chosen by the stubs, recorded not asserted)  [aiohttp==3.14.5, numpy==2.5.5, scipy-stubs==1.18.1.1, threadpoolctl==3.8.0, voluptuous==0.16.0]
    |   ok   every third-party requirement is installed
    |   ok   mypy exited 0 or 1 (clean, or errors found)
    |   ok   production-only by construction: every error line is under custom_components/heatpump_optimizer/
    | 
    | ########## errors by module (reported, not ratcheted) ##########
    |   zone_physics.py                     2
    |   assistant.py                        1
    |   FAIL errors did not grow  [recorded 0, measured 3 (+3)]
    |   FAIL by_code[return-value] did not grow  [recorded 0, measured 1 (+1)]
    |   FAIL by_code[union-attr] did not grow  [recorded 0, measured 2 (+2)]
    |   ok   type_ignores did not grow
    | 
    | 3 of 11 typing-ruler checks FAILED
    |   FAIL the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; its own output is above. A non-zero exit is the census growing, or guard 2 refusing an unpinned interpreter]
    | 
    | 1 of 12 typing-ruler source checks FAILED
tests/structure.py exit=1 inside coverage (the coverage job's measuring step), logs/000-structure.log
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
tests/guard_pins.py exit=1 inside coverage (the coverage job's measuring step), logs/000-guard-pins.log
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
tests/doc_claims.py exit=1 inside coverage (the coverage job's measuring step), logs/000-doc-claims.log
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
tests/golden.py exit=1 inside coverage (the coverage job's measuring step), logs/000-golden.log
    the last lines:
    |   DIFF confidence_margins
    |          baseline_cost: 123.221414 -> 124.893586
    |          deferred_energy_cost: 16.149201 -> 17.085959
    |          dhw_heating_cost: 8.002513 -> 8.779495
    |          dhw_power_schedule: 21/96 values differ, first at index 0: 4.000723 -> 4.476287
    |          dhw_reasons: 81/96 values differ, first at index 1: idle -> idle_other_channel
    |          dhw_temp_trajectory: 90/97 values differ, first at index 7: 54.374706 -> 55.0
    |          ... and 13 more fields
    |   DIFF direct_flow_carnot
    |          baseline_cost: 116.240501 -> 119.921163
    |          buffer_temp_trajectory: length 0 -> 97
    |          compressor_starts: 5 -> 1
    |          deferred_energy_cost: 30.181856 -> 70.785724
    |          dhw_heating_cost: 8.173093 -> 9.10245
    |          dhw_power_schedule: 21/96 values differ, first at index 1: 1.742408 -> 2.258673
    |          ... and 17 more fields
    |   DIFF coord_minimal
    |          data.battery.components: length 3 -> 2; data.battery.discharge_rate_kw: 2.413 -> 2.4; data.battery.hours_of_autonomy: 27.33 -> 27.08; (+5 more); data.dhw_usage_profile: 24/24 values differ, first at index 0: 0.207792 -> 0.205263
    |          sensors.dhw_cost_total.extra_state_attributes.split_method: 'apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when
    |   DIFF coord_dhw
    |          data.battery.components: length 4 -> 3; data.battery.discharge_rate_kw: 2.51 -> 2.497; data.battery.hours_of_autonomy: 27.19 -> 26.96; (+5 more); data.dhw_advisor.candidates: 7/7 values differ, first at index 0: {'cost_per_day': 2.67, 'meets_heaviest_window': False, 'setpoint': 48} -> {'s
    |          sensors.dhw_cost_total.extra_state_attributes.split_method: 'apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when
    |   DIFF coord_two_zone
    |          data.battery.components: length 4 -> 3; data.battery.discharge_rate_kw: 2.413 -> 2.4; data.battery.hours_of_autonomy: 28.98 -> 28.75; (+5 more); data.dhw_usage_profile: 24/24 values differ, first at index 0: 0.207792 -> 0.205263
    |          sensors.dhw_cost_total.extra_state_attributes.split_method: 'apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when
    |   DIFF coord_grid_fee
    |          data.battery.components: length 3 -> 2; data.battery.discharge_rate_kw: 2.413 -> 2.4; data.battery.hours_of_autonomy: 27.33 -> 27.08; (+5 more); data.dhw_usage_profile: 24/24 values differ, first at index 0: 0.207792 -> 0.205263
    |          sensors.dhw_cost_total.extra_state_attributes.split_method: 'apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when
    |   DIFF coord_all_features
    |          data.battery.components: length 4 -> 3; data.battery.discharge_rate_kw: 2.51 -> 2.497; data.battery.hours_of_autonomy: 27.19 -> 26.96; (+5 more); data.dhw_advisor.candidates: 7/7 values differ, first at index 0: {'cost_per_day': 2.67, 'meets_heaviest_window': False, 'setpoint': 48} -> {'s
    |          sensors.dhw_cost_total.extra_state_attributes.split_method: 'apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when
    |   DIFF coord_pv_forecast_sensor
    |          sensors.dhw_cost_total.extra_state_attributes.split_method: 'apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when
    |   ok   config_flow
    | 
    | 56 of 57 GOLDEN SCENARIOS CHANGED
    | 
    | Read the diffs before re-recording. A change here is either a bug
    | or a deliberate behaviour change that should be justified in the
    | commit message; `--record` is meant to be a decision, not a reflex.
tests/entities.py exit=1 inside coverage (the coverage job's measuring step), logs/000-entities.log
    FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sen
    ok   a3:roster fails when the registered ids are not collect()'s set
    ok   a3:orjson serialises through Home Assistant's json_bytes
    ok   a3:orjson  [0 failed HA json_bytes]
    FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
    ok   a3:orjson fails a payload orjson rejects, and passes a finite one
    ok   a3:orjson  [0 failed HA json_bytes]
    ok   json_bytes_ha returning b"{}" leaves a3:orjson green on an orjson-illegal payload
    FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
    ok   a3:finite  [0 non-finite]
    ok   a3:finite fails a non-finite attribute and passes a finite one
    ok   a3:device_class_state_class reads DEVICE_CLASS_STATE_CLASSES
    FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
    ok   a3:device_class_state_class  [0 forbidden pair(s)]
    ok   a3:device_class_state_class fails a pair the HA table forbids
    ok   a3:no_constructor_defaults  [0 constructor default(s) published as available]
    FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
    FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    ok   a3:no_constructor_defaults fails an empty sweep
    FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    ok   a3:no_constructor_defaults fails an empty sweep
    ok   a3:no_constructor_defaults passes unavailable records
    FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    ok   a3:no_constructor_defaults fails an empty sweep
    ok   a3:no_constructor_defaults passes unavailable records
    ok   a3:no_constructor_defaults fails available indoor at the constructor default
    FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    ok   a4:failed  [last_update_success=False]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    ok   a4:failed  [last_update_success=False]
    FAIL a4:failed  [last_update_success=True]
    FAIL a4:failed  [last_update_success=True]
    ok   a4:failed fails when last_update_success stayed True
    ok   a4:unavailable  [2 unavailable]
    FAIL a4:unavailable  [0 still published: []]
    FAIL a4:unavailable  [0 still published: []]
    FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    ok   a4:unavailable fails an empty sweep and a leftover available state
    ok   a4:buttons  [1 button(s) unavailable]
    FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    ok   a4:unavailable fails an empty sweep and a leftover available state
    ok   a4:buttons  [1 button(s) unavailable]
    FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    FAIL a4:buttons  [no button entity in the enabled roster]
    ok   a4:buttons fails a clickable button and a roster with no button
    ok   a4:no_stale  [2 pre-break value(s) gone]
    FAIL a4:buttons  [no button entity in the enabled roster]
    ok   a4:buttons fails a clickable button and a roster with no button
    ok   a4:no_stale  [2 pre-break value(s) gone]
    FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    FAIL a4:no_stale  [no available value before the break]
    ok   a4:no_stale fails a leftover pre-break value and an empty before-set
    ok   a4:recovered  [recovered 2 after last_update_success=True]
    FAIL a4:no_stale  [no available value before the break]
    ok   a4:no_stale fails a leftover pre-break value and an empty before-set
    ok   a4:recovered  [recovered 2 after last_update_success=True]
    FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
    ok   and passing A4 checks still keep their detail
    FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
    ok   and passing A4 checks still keep their detail
    ok   the nightly demands A10 privacy checks by name
    FAIL a10:no_credential  [token(s) in payload: secret-token]
    ok   a10:no_credential fails a payload that still carries the token
    FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    ok   a10:no_precise_location fails a coordinate beyond two decimals
    FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    ok   a10:no_precise_location fails a coordinate beyond two decimals
    ok   and a passing A10 check still keeps its detail
    ok   A5/A8/A9 named escapes are unique E-identifiers
    FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
    ok   a5:pages_ok  [41 step(s) save-or-menu]
    FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    ok   a5:pages_ok accepts an empty-submit refusal only on a page registered for it, with its own error
    FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    ok   a5:pages_ok accepts an empty-submit refusal only on a page registered for it, with its own error
    ok   a5:pages_ok fails a raise or a short walk, and passes a complete save-or-menu walk
    ok   option_resubmit posts the sectioned shape the comfort schema validates
    FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
    ok   a5:byte_unchanged fails the #542 wipe and ignores a new None optional
    FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    ok   a5:byte_unchanged names the keys that moved, in all three directions
    FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    ok   a5:byte_unchanged names the keys that moved, in all three directions
    ok   the probe marker is emitted as a log record, not appended to the log file
    ok   a5:service_examples  [10 example(s) accepted]
    FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
    ok   a5:service_examples fails a rejected example and passes the registered catalog
    ok   a5:service_bounds  [98 bound(s) accepted]
    FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.5 for dictionary value @ data['house_thermal_mass']"]]
    FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.5 for dictionary value @ data['house_thermal_mass']"]]
    ok   a5:service_bounds fails an out-of-range bound and passes the yaml edges
    ok   a8:register_once  [18 registered after two entries; catalog 18; extra=[]; missing=[]]
    FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_topology__dup', 'export_tuning_brief__dup', 'restore_learned_snapshot__dup']; missing=[]]
    FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_topology__dup', 'export_tuning_brief__dup', 'restore_learned_snapshot__dup']; missing=[]]
    ok   a8:register_once fails a doubled catalog and passes the yaml set
    ok   a8:deregister  [18 registered after unload; catalog 18; extra=[]; missing=[]]
    FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_sna
    FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_sna
    FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    ok   a8:deregister fails an empty catalog and leftover names, and passes the yaml set
    ok   a8:already_configured  [duplicate setup aborted as 'already_configured']
    FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    ok   a8:deregister fails an empty catalog and leftover names, and passes the yaml set
    ok   a8:already_configured  [duplicate setup aborted as 'already_configured']
    FAIL a8:already_configured  [duplicate setup aborted as None]
    FAIL a8:already_configured  [duplicate setup aborted as None]
    ok   a8:already_configured fails a missing abort and passes already_configured
    ok   A8's ConfigEntry construction names discovery_keys and subentries_data
    ok   A8 surfaces InvalidData.schema_errors instead of the path-only message
    FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
    ok   a9:reload_loaded fails a short or not-loaded series
    ok   a9:roster_unchanged  [1 id(s) unchanged]
    FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    ok   a9:roster_unchanged fails a grown roster
    ok   a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=1/4/1]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    ok   a9:no_growth  [ceiling tasks=0 listeners=0 stop=0; max t/l/s=0/0/0]
    ok   a9:no_growth fails the #540 neutered series and passes the shipped dip
    ok   the nightly a4 check reads after the trailing refresh's solve, and a stuck entity still reds
    FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    ok   a9:roster_unchanged  [1 id(s) unchanged]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    ok   a9:roster_unchanged  [1 id(s) unchanged]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    ok   a9:no_growth samples after the reload's background work settles, and a leak still grows
    ok   A9's growth ceiling is the first sample, not a hard zero
    ok   and passing A5/A8/A9 checks still keep their detail
    FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise
    ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    ..   hb:positive_control| stall >= 204 ms; loop thread:
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    ..   hb:positive_control| stall >= 204 ms; loop thread:
    ..   hb:positive_control|   File "./tests/entities.py", line 23879, in <module>
    FAIL hb:positive_control  [a 600 ms spin read as 735.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    ..   hb:positive_control| stall >= 207 ms; loop thread:
    ..   hb:positive_control|   File "./tests/entities.py", line 23885, in <module>
    ..   hb:positive_control|   File "./tests/entities.py", line 23870, in _hb_spy_run
    FAIL hb:positive_control  [a 600 ms spin read as 600.2 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    ok   hb:positive_control survives one hung py-spy sample: a fresh spin answers on try 2, the hang cut at the sample's timeout with the spin held across it
    ok   and a try whose sample misses the spin, or names it at rc!=0, is retried, not accepted
    ok   the control rests between tries: two tries with a 1 s rest take at least the rest plus both spins
    FAIL pub:before_next_solve  [plans held: [{'plan': 1, 'wait': None, 'started': ['solve', 'solve']}, {'plan': 2, 'wait': None, 'started': ['solve']}]]
    ok   pub:before_extra_solve  [plans held: []]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 1, 'wait': None, 'started': ['solve', 'solve']}, {'plan': 2, 'wait': None, 'started': ['solve']}]; all: [None, None, 0.1]]
    ok   pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 0.1, 'started': []}]]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 1, 'wait': None, 'started': ['solve', 'solve']}, {'plan': 2, 'wait': None, 'started': ['solve']}]; all: [None, None, 0.1]]
    ok   pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 0.1, 'started': []}]]
    ok   pub:exercised  [3 main solves finished, 2 requests during one, 1 extra solves; both arms took 31 s]
    ok   pub:before_next_solve  [plans held: []]
    FAIL pub:before_extra_solve  [plans held: [{'plan': 3, 'wait': 6.1, 'started': ['extra']}]]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 3, 'wait': 6.1, 'started': ['extra']}]; all: [0.1, 0.1, 6.1]]
    FAIL pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 3.1, 'started': []}]]
    ok   pub:exercised  [3 main solves finished, 2 requests during one, 1 extra solves; both arms took 55 s]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 3, 'wait': 6.1, 'started': ['extra']}]; all: [0.1, 0.1, 6.1]]
    FAIL pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 3.1, 'started': []}]]
    ok   pub:exercised  [3 main solves finished, 2 requests during one, 1 extra solves; both arms took 55 s]
    ok   pub:before_next_solve  [plans held: []]
    FAIL pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 3.1, 'started': []}]]
    ok   pub:exercised  [3 main solves finished, 2 requests during one, 1 extra solves; both arms took 55 s]
    ok   pub:before_next_solve  [plans held: []]
    ok   pub:before_extra_solve  [plans held: []]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 1, 'wait': 3.1, 'started': []}, {'plan': 2, 'wait': 3.1, 'started': []}, {'plan': 3, 'wait': 3.1, 'started': []}]; all: [3.1, 3.1, 3.1]]
    ok   pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 0.1, 'started': []}]]
    FAIL pub:exercised  [3 main solves finished, 0 requests during one, 1 extra solves; both arms took 25 s]
    ok   pub:before_next_solve  [plans held: []]
    FAIL pub:exercised  [3 main solves finished, 0 requests during one, 1 extra solves; both arms took 25 s]
    ok   pub:before_next_solve  [plans held: []]
    ok   pub:before_extra_solve  [plans held: []]
    ok   pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: [0.1, 0.1, 0.1]]
    FAIL pub:exercised  [3 main solves finished, 2 requests during one, 0 extra solves; both arms took 25 s]
    ok   pub:before_next_solve  [plans held: []]
    ok   pub:before_extra_solve  [plans held: []]
    ok   pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: [0.1, 0.1, 0.1]]
    FAIL pub:quiet  [no request, no extra solve: []]
    FAIL pub:exercised  [0 main solves finished, 0 requests during one, 0 extra solves; both arms took 0 s]
    FAIL pub:before_next_solve  [plans held: []]
    FAIL pub:before_extra_solve  [plans held: []]
    FAIL pub:exercised  [0 main solves finished, 0 requests during one, 0 extra solves; both arms took 0 s]
    FAIL pub:before_next_solve  [plans held: []]
    FAIL pub:before_extra_solve  [plans held: []]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: []]
    FAIL pub:before_next_solve  [plans held: []]
    FAIL pub:before_extra_solve  [plans held: []]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: []]
    ok   A17 names what held a finished plan, and refuses a run that did not exercise it
    FAIL pub:before_extra_solve  [plans held: []]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: []]
    ok   A17 names what held a finished plan, and refuses a run that did not exercise it
    
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: []]
    ok   A17 names what held a finished plan, and refuses a run that did not exercise it
    
    -- Nightly leftover A6/A11/A12/A13
    FAIL a6:list  [raised=True applied=False]
    FAIL a6:list  [raised=False applied=True]
    ok   a6:loaded  [entry loaded after corrupt stores]
    FAIL a6:loaded  [entry down after corrupt stores]
    FAIL a6:list  [raised=False applied=True]
    ok   a6:loaded  [entry loaded after corrupt stores]
    FAIL a6:loaded  [entry down after corrupt stores]
    ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
    FAIL a6:loaded  [entry down after corrupt stores]
    ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
    ok   A6 stages four corrupt stores, not a carried anecdote
    ok   a11:invalid  [service raised]
    FAIL a11:invalid  [service no-op]
    ok   a11:invalid fails a silent no-op and passes a raise
    ok   a12:migrates  [after=7 expected=7]
    FAIL a12:migrates  [after=1 expected=7]
    FAIL a12:migrates  [after=1 expected=7]
    ok   a12:migrates fails an unstamped older version and passes the current stamp
    ok   A12 seeds an older schema version than CONFIG_ENTRY_VERSION
    ok   a13:currency  [coordinator='EUR' instance='EUR']
    FAIL a13:currency  [coordinator='SEK' instance='EUR']
    ok   a13:currency fails a hardcoded SEK on an EUR instance
    ok   A13's instance currency is not the SEK fallback
    ok   write_corrupt_stores emits one HA store file per A6 case
    FAIL the reach tracer reads a clean run's row: an executed line is reached, one no process executed is never, and a SIGKILLed child's line counts  [rc=0 never={2: True, 6: True, 10: True} processes={'started': 1, 'recorded': 2} problems=[]]
    FAIL and every way the row can be blind refuses the skip: a source read, a non-Python child (through subprocess or a bare os.posix_spawn), a Python child without the tracer's environment or its PYTHONPATH (started, never recorded), and a red run, which returns no row at all  [(rc, has row, skipped) 
    FAIL and a Popen child started through os.posix_spawn reads the same clean row  [rc=0 problems=[] processes={'started': 1, 'recorded': 2}]
    FAIL and a forked child's executed line counts, the row still clean  [rc=0 problems=[] processes={'started': 2, 'recorded': 3}]
    FAIL and every way the row can be blind refuses the skip: a source read, a non-Python child (through subprocess or a bare os.posix_spawn), a Python child without the tracer's environment or its PYTHONPATH (started, never recorded), and a red run, which returns no row at all  [(rc, has row, skipped) 
    FAIL and a Popen child started through os.posix_spawn reads the same clean row  [rc=0 problems=[] processes={'started': 1, 'recorded': 2}]
    FAIL and a forked child's executed line counts, the row still clean  [rc=0 problems=[] processes={'started': 2, 'recorded': 3}]
    ok   and no row, a red run's row or an instruction-less line drives the pair
    FAIL and a Popen child started through os.posix_spawn reads the same clean row  [rc=0 problems=[] processes={'started': 1, 'recorded': 2}]
    FAIL and a forked child's executed line counts, the row still clean  [rc=0 problems=[] processes={'started': 2, 'recorded': 3}]
    ok   and no row, a red run's row or an instruction-less line drives the pair
    ok   the coverage ratchet is wired into a job that runs on pull requests
    FAIL and a forked child's executed line counts, the row still clean  [rc=0 problems=[] processes={'started': 2, 'recorded': 3}]
    ok   and no row, a red run's row or an instruction-less line drives the pair
    ok   the coverage ratchet is wired into a job that runs on pull requests
    ok   and no CI job passes either instrument --record
    FAIL a structure run that only IMPROVED a metric is not a kill  [base rc=1, improved rc=1: an unrecorded gain names no failing check, so the mutant it came from is a survivor]
    ok   and a structure run that BREACHED a budget still is
    FAIL a status is a kill for no driver unless the output names a failing check  [rc 2 with no failing check reads the same from every driver; a FAIL line beside it is a kill whatever the status]
    ok   the structure ratchet's unsettled-row rules hold in real repositories
    FAIL a status is a kill for no driver unless the output names a failing check  [rc 2 with no failing check reads the same from every driver; a FAIL line beside it is a kill whatever the status]
    ok   the structure ratchet's unsettled-row rules hold in real repositories
    FAIL the structure ratchet refuses a non-finite or malformed cap by name  [nan: rc=1; inf: rc=1; -inf: rc=1; null: rc=1; string: rc=1; string-nan: rc=1; true: rc=1; negative: rc=1; huge-int: rc=1; float: rc=1; absent: rc=1; real table rc=1 (the null control)]
    ok   every grader's copy of the barrier is the original, character for character
    FAIL the structure ratchet refuses a non-finite or malformed cap by name  [nan: rc=1; inf: rc=1; -inf: rc=1; null: rc=1; string: rc=1; string-nan: rc=1; true: rc=1; negative: rc=1; huge-int: rc=1; float: rc=1; absent: rc=1; real table rc=1 (the null control)]
    ok   every grader's copy of the barrier is the original, character for character
    ok   the mutation table refuses a non-finite or malformed survivor cap
    ok   the coverage ratchet refuses a non-finite or malformed floor or cap
    the last lines:
    |   ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it
    | 
    | -- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
    |   ok   R11 N-confounded-learner barrier: the census returns 368 seams (consumer arm 148, mutator arm 137, tripwire 158), its preconditions hold, and every seam is dispositioned with its guard deciding a branch
    |   ok   R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam
    |   ok   R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse
    |   ok   R11 N-confounded-learner guard binding (#4568): gutting heat_loss_refit's settle filter alone refuses it, and a token matching two branch tests refuses guard-ambiguous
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
    |   ok   learning_reset/finalize buttons are categorised and DebugFinalizeButton is enabled with and without a collector (#4740, #4473, #4366)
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
    |   ok   the diagnostics download's cop_scale, cop_samples, house_heat_loss_scale, curve_learner and cop_learner are the learners' own values
    |   ok   a learner changes only through ThermalLearning's own methods: outside its module it is read, never set, filled, called to change or handed on
    |   ok   ... each planted change is refused; null control: reads, a copy and a named method are not
    |   ok   no function is asked with a learner here and with the coordinator there: a record kept by its owner has one owner; the planted one is seen
    | 
    | 7 of 3495 ENTITY CHECKS FAILED
tests/features_plan.py exit=1 inside coverage-ratchet, logs/001-features-plan.log
    the last lines:
    |   ok   the store program keeps a store that coasts exactly onto its floor bound (the floor less the tolerance, plus the margin) in its cell and coasts through the first step; a first floor one float higher leaves the coast outside and the program charges on the first step
    |   ok   the store program's grid ends at its top knot: a store a combi flux carries one cell past it has no plan, and the same store carried onto the top knot plans
    |   ok   a space plan under zero commits as no space plan: under the program's dear early charge it hides no start, and the plan that ships is the one that ships with a zero space plan, not the early charge (which the acceptance passes)
    |   ok   the store program keeps a charge that ends exactly on its charge bound (the ceiling less the margin, plus the tolerance) in its cell: on 5-minute steps a floor-level charge onto step 0's bound starts the plan at step 0, where the fill to the ceiling sits under the floor; a ceiling one float
    |   ok   the store program's ceiling is the higher of the maximum and the uncommitted plan's own walk: a plan charging steps 0-2 at the run power past a 55 degC maximum ships exactly that plan
    |   ok   commit_charges ships the plan given, unwalked and with the store program unasked, for a store with no capacity and for a plan that charges nowhere; the same rig with a plan that charges walks it and asks
    |   ok   a solve that prices a stop commits both descents and ships the lower: on the duty-cycle days at 2 and -1 degC every commit call scores one committed plan per descent and ships the one that scores lowest
    |   ok   and the choice is live: on some commit call the unpriced descent's committed plan scores below the operand's, so shipping the first descent's plan would ship the higher
    | 
    | -- R11-OUTSIDE-START-APPROACH: a run's first steps draw what the pump draws (Bankaifan, comment 6944433306 on #3670)
    |   ok   approach learner: zero evidence and two runs (bins under MIN_COUNT) read no approach; five series-D runs read an entry whose energy over the floor is series D's within one bin, and series H's ramp
    |   ok   approach learner folds nothing from a frozen, a distorted or a defrost interval, nor an entry asked above the floor (a higher ask draws more by asking more)
    |   ok   a stored approach round-trips, a bad cell costs only that cell, and a changed configured range drops it
    |   ok   after a gap the live run's age is unknown and no entry sample is folded across it
    |   ok   approach learner boundaries: three runs read a profile; an ask at the tolerance's edge is an entry sample; a draw at standby is no ramp sample; an interval one interval after the last is no gap; a gap in a live run reads its age unknown; the last covered bin is inside and the next is not
    |   ok   the first pause interval after a space run folds a ramp sample and no idle reading; after a pause (null control) the same interval is an idle reading and no ramp sample
    |   ok   runs.received: a 15-minute run from off takes the mean of the first three bins, the pause after it the ramp's share; unknown age books nothing; no approach is the shipped array itself
    |   ok   a charge before a space run leaves the run an entry while the combined draw starts once
    |   ok   runs.received of a batch is the one-row answer per row, bit for bit, the live age continued at step 0
    |   ok   approach clock: a stamp one float step before a bin's edge reads into that bin; the age at the entry instant is 0.0; a stored live run without its entry stamp reads not running
    |   ok   approach profile: the entry spans two hours and the ramp fifteen minutes, a bin keeps its latest nine samples, a stored 0.0 cell is kept and a negative one dropped
    |   ok   approach levels: a bin at the tolerance's edge ends the entry and the ramp (null: one above reads a level each); a zero floor and no profile read none
    |   ok   a charge right after a space run folds no ramp sample; the same interval asking nothing does
    |   ok   runs.received: an entry with no ramp is read; a level above the entry's stays shipped; a step at the running rule's draw is no entry (null: above it is); a step whose hot water fills p_max stays shipped; an entry bin under the level adds no energy
    |   ok   solve_approach: none without a window or under another configured range (null: its own reads one); an entry with no ramp learned is read; an empty or absent published schedule is returned as it is
    |   ok   the true objective's received draw is runs.received of the shipped plan; a descent and no approach receive the shipped array itself
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (space-only solve)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (hot-water solve)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (combi hot-water store)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (buffer tank behind a valve)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (two zones behind a mixing valve)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (secondary heat: a wood tank beside two zones)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (on/off pump, min == max)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (duty-cycle reading: no start price, levels unclamped)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (each descent arm under a priced stop, branch_descents=True)
    | Traceback (most recent call last):
    |   File "./tests/features_plan.py", line 3311, in <module>
    |     _sa_exo = _sa_om._at_exo
    |               ^^^^^^^^^^^^^^
    | AttributeError: module 'heatpump_optimizer.optimizer' has no attribute '_at_exo'
tests/features_surface.py exit=1 inside coverage-ratchet, logs/001-features-surface.log
    FAIL a group whose emitter takes no share gets no heat and stops no other group's  ["stopped: TypeError: _unvalved_flows() missing 1 required positional argument: 'dt'"]
    ok   the house's air is its groups' by floor area and its slab its slabs'; a house without a slab has none
    ok   the slab a stopped house starts from is its slab groups' where they have been stepped, else the house's own
    ok   a floor that is not drawn stands on the first zone drawn, a lower one on the second where there is one
    FAIL a step's measured heat stands for the pump's in a house of groups, and a second source never cools a tank  [[((<function <lambda> at 0x7fddcc8c0880>,), False, True), ((<function <lambda> at 0x7fddcc8c0a90>,), False, True)]]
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
tests/features_dhw.py exit=1 inside coverage-ratchet, logs/001-features-dhw.log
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
tests/features_model.py exit=1 inside coverage-ratchet, logs/001-features-model.log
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
tests/features.py exit=1 inside coverage-ratchet, logs/001-features.log
    FAIL #779: first-order identify still admits 1 of the 64 two-state cells  [2/64 completed — the identified UA stays a room-only lumped figure]
    ok   null: 6.0 kW thermal via real step() completes rows=7 at conf 0.445 matching identify() on the STEP+RELAX samples (sysid_bias.py plant)
    ok   perturbation: 0.3 x nameplate (6 kW el, COP 3, no sizer) completes
    ok   perturbation: 0.15 x nameplate-equivalent (2.7 kW thermal) aborts on undershoot
    FAIL D2-s2-01: at the settlement cap the slab-fed zone holds the target under every learned heat-loss scale, one- and two-zone  [drift K/h [-0.0001, -0.0003, -0.0006, -0.0004, -0.0009, -0.0019]]
    ok   D2-s2-01: the hold demand, the detector's space demand and the forecast's solar fraction scale with the learned heat-loss scale
    
    -- Comfort band validation is shared, not per-form
    FAIL …but a combi store with no potable water runs no cycle and gets no card  [issues ['dhw_legionella_above_setpoint']]
    
    -- Weather staleness is surfaced (M2)
    No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    FAIL combi setup: dhw_source is combi while both tanks keep the standard pump edges  [combi [['heat_pump', 'buffer_tank'], ['buffer_tank', 'mixing_valve'], ['mixing_valve', 'upper_zone'], ['buffer_tank', 'dhw_tank']]]
    ok   combi advisor: with a buffer probe the hot water probe's miss prices nothing; null controls: without the buffer probe, and off combi with it, it prices the coast
    ok   combi pre-fill: a changed type writes its preset's two numbers; a kept type keeps the user's 40 l; custom writes nothing
    ok   combi presets: the coil preset's 45 C tap minimum is a 51.2 C store floor (design §T.2)
    FAIL the emitters got what the valve outlet says they got  [recomputed 3.8064 kW into the slab against 3.7955 kW the slab's own dynamics show; a starved draw would show up here as a gap]
    ok   and one two-tank step balances to the last bit
    FAIL a ceiling-saturating burn leaves the whole-system identity closed  [worst per-step residual 1.78e-03 kWh; without the wood ceiling's refused ledger the same balance is off by the deleted amount on every clamped step]
    ok   the 95 C ceiling's refusal is booked, not deleted
    FAIL a ceiling-saturating burn leaves the whole-system identity closed  [worst per-step residual 1.78e-03 kWh; without the wood ceiling's refused ledger the same balance is off by the deleted amount on every clamped step]
    ok   the 95 C ceiling's refusal is booked, not deleted
    FAIL a tank the burn cannot saturate books nothing and still balances  [3000 L ended 84.3 C with 0.0000 kWh booked -- the ledger keys on the cap, not on the burn]
    ok   a wood tank read above the ceiling cools at its physical rate
    FAIL a tank the burn cannot saturate books nothing and still balances  [3000 L ended 84.3 C with 0.0000 kWh booked -- the ledger keys on the cap, not on the burn]
    ok   a wood tank read above the ceiling cools at its physical rate
    FAIL the tank's rate divides by the capacity the tank has, not by the guard  [one step at 5 L (C_buf = 0.00580 kWh/K) closes to -1.725e-07 kWh; a max(C_buf, 0.01) divisor leaves the tank's own discharge partly unaccounted]
    FAIL and is unchanged above the guard (10 L floor, 200 L null arm)  [200 L closes to -1.725e-07 kWh and 10 L -- the config flow's own floor, C_buf = 0.01160 -- to -1.725e-07: the repair is inert for every schema-reachable volume]
    FAIL the tank's rate divides by the capacity the tank has, not by the guard  [one step at 5 L (C_buf = 0.00580 kWh/K) closes to -1.725e-07 kWh; a max(C_buf, 0.01) divisor leaves the tank's own discharge partly unaccounted]
    FAIL and is unchanged above the guard (10 L floor, 200 L null arm)  [200 L closes to -1.725e-07 kWh and 10 L -- the config flow's own floor, C_buf = 0.01160 -- to -1.725e-07: the repair is inert for every schema-reachable volume]
    FAIL the wood tank's rate divides by its own capacity too  [one two-tank step at 5 L wood closes to -1.725e-07 kWh; the same max(C_w, 0.01) divisor was written on that store's rate]
    ok   the refill coil takes the same heat from a 5 L wood tank as a 200 L one
    FAIL and is unchanged above the guard (10 L floor, 200 L null arm)  [200 L closes to -1.725e-07 kWh and 10 L -- the config flow's own floor, C_buf = 0.01160 -- to -1.725e-07: the repair is inert for every schema-reachable volume]
    FAIL the wood tank's rate divides by its own capacity too  [one two-tank step at 5 L wood closes to -1.725e-07 kWh; the same max(C_w, 0.01) divisor was written on that store's rate]
    ok   the refill coil takes the same heat from a 5 L wood tank as a 200 L one
    ok   the batched two-zone step divides by the same capacity, bit for bit
    FAIL the wood tank's rate divides by its own capacity too  [one two-tank step at 5 L wood closes to -1.725e-07 kWh; the same max(C_w, 0.01) divisor was written on that store's rate]
    ok   the refill coil takes the same heat from a 5 L wood tank as a 200 L one
    ok   the batched two-zone step divides by the same capacity, bit for bit
    ok   and its schedule is one the compared axes can see the divisor in
    FAIL a flat fee moves no energy INTO either half of the day — the null control  [day 48.33 -> 41.17 kWh, night 16.89 -> 18.81 kWh under a uniform fee]
    ok   …and the hot-water schedule it produces is untouched by one
    ok   a höglast fee moves energy out of the hours it prices up and into the ones it does not
    
    the last lines:
    |     ...<6 lines>...
    |         off_steps=off_steps,
    |         ^^^^^^^^^^^^^^^^^^^^
    |     )
    |     ^
    |   File "./custom_components/heatpump_optimizer/dhw_planner.py", line 493, in _dhw_legionella_due
    |     ramp = self._dhw_plan_temps(
    |         legionella_charge(n_steps, p_dhw_run, off),
    |         float(initial_state.dhw_temperature), outdoor_temps, draw_rates, dt, humidity)
    |   File "./custom_components/heatpump_optimizer/dhw_planner.py", line 1485, in _dhw_plan_temps
    |     self.model.simulate_dhw_only(
    |     ~~~~~~~~~~~~~~~~~~~~~~~~~~~~^
    |         initial_temp=initial_temp,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^
    |     ...<5 lines>...
    |         **walk_beside(self._beside_kw),
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |     )
    |     ^
    |   File "./tests/features.py", line 45866, in _g2_count_sim
    |     return _g2_sim_orig(self, *a, **k)
    |   File "./custom_components/heatpump_optimizer/thermal_model.py", line 3240, in simulate_dhw_only
    |     return self.extend_dhw_temps(
    |            ~~~~~~~~~~~~~~~~~~~~~^
    |         temps,
    |         ^^^^^^
    |     ...<6 lines>...
    |         **({} if beside_kw is None else {"beside_kw": beside_kw}),
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |     )
    |     ^
    |   File "./tests/features.py", line 45918, in _g2_extend_via_full_sim
    |     new = self.simulate_dhw_only(
    |         initial_temp=float(temps[0]),
    |     ...<6 lines>...
    |         beside_kw=beside_kw,
    |     )
    |   File "./tests/features.py", line 45866, in _g2_count_sim
    |     return _g2_sim_orig(self, *a, **k)
    | TypeError: ThermalModel.simulate_dhw_only() got an unexpected keyword argument 'exo_kw'
tests/typing_ruler.py exit=1 inside coverage-ratchet, logs/001-typing-ruler.log
    FAIL errors did not grow  [recorded 0, measured 3 (+3)]
    FAIL by_code[return-value] did not grow  [recorded 0, measured 1 (+1)]
    FAIL by_code[union-attr] did not grow  [recorded 0, measured 2 (+2)]
    ok   type_ignores did not grow
    FAIL by_code[return-value] did not grow  [recorded 0, measured 1 (+1)]
    FAIL by_code[union-attr] did not grow  [recorded 0, measured 2 (+2)]
    ok   type_ignores did not grow
    
    FAIL by_code[union-attr] did not grow  [recorded 0, measured 2 (+2)]
    ok   type_ignores did not grow
    
    3 of 11 typing-ruler checks FAILED
    FAIL the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; its own output is above. A non-zero exit is the census growing, or guard 2 refusing an unpinned interpreter]
    
    1 of 12 typing-ruler source checks FAILED
    the last lines:
    | 
    | === typing ruler, source-only (no toolchain needed) ===
    |   ok   every recorded typing count is a finite non-negative integer
    |   ok   type_ignores did not grow
    |   ok   the typing job's hashed lock installs the recorded pins
    |   ok   no mypy configuration exists to suppress error codes from
    |   ..   census recorded  [0 errors across 0 codes at d8c47a7b02be]
    |   ok   guard 5: a failing pinned run reddens a check here
    |   ok   guard 5: a passing pinned run does not
    |   ok   guard 5: guard 2 refuses an unpinned interpreter rather than measuring
    |   ok   the budget barrier refuses every non-finite or malformed count
    |   ok   and both lanes refuse a NaN budget before comparing
    |   ok   the lock check refuses a lock that disagrees with the budget
    |   ok   guard 5: unset prints how to enable it and fails nothing
    | 
    | === typing ruler (mypy 2.4.1, homeassistant-stubs 2026.9.3, stub-free) ===
    |   ok   every recorded typing count is a finite non-negative integer
    |   ok   interpreter is at least Python 3.14.2
    |   ok   mypy is pinned at 2.4.1
    |   ok   homeassistant-stubs is pinned at 2026.9.3
    |   ..   third-party resolution (chosen by the stubs, recorded not asserted)  [aiohttp==3.14.5, numpy==2.5.5, scipy-stubs==1.18.1.1, threadpoolctl==3.8.0, voluptuous==0.16.0]
    |   ok   every third-party requirement is installed
    |   ok   mypy exited 0 or 1 (clean, or errors found)
    |   ok   production-only by construction: every error line is under custom_components/heatpump_optimizer/
    | 
    | ########## errors by module (reported, not ratcheted) ##########
    |   zone_physics.py                     2
    |   assistant.py                        1
    |   FAIL errors did not grow  [recorded 0, measured 3 (+3)]
    |   FAIL by_code[return-value] did not grow  [recorded 0, measured 1 (+1)]
    |   FAIL by_code[union-attr] did not grow  [recorded 0, measured 2 (+2)]
    |   ok   type_ignores did not grow
    | 
    | 3 of 11 typing-ruler checks FAILED
    |   FAIL the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; its own output is above. A non-zero exit is the census growing, or guard 2 refusing an unpinned interpreter]
    | 
    | 1 of 12 typing-ruler source checks FAILED
tests/structure.py exit=1 inside coverage-ratchet, logs/001-structure.log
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
tests/guard_pins.py exit=1 inside coverage-ratchet, logs/001-guard-pins.log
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
tests/doc_claims.py exit=1 inside coverage-ratchet, logs/001-doc-claims.log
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
tests/golden.py exit=1 inside coverage-ratchet, logs/001-golden.log
    the last lines:
    |   DIFF confidence_margins
    |          baseline_cost: 123.221414 -> 124.893586
    |          deferred_energy_cost: 16.149201 -> 17.085959
    |          dhw_heating_cost: 8.002513 -> 8.779495
    |          dhw_power_schedule: 21/96 values differ, first at index 0: 4.000723 -> 4.476287
    |          dhw_reasons: 81/96 values differ, first at index 1: idle -> idle_other_channel
    |          dhw_temp_trajectory: 90/97 values differ, first at index 7: 54.374706 -> 55.0
    |          ... and 13 more fields
    |   DIFF direct_flow_carnot
    |          baseline_cost: 116.240501 -> 119.921163
    |          buffer_temp_trajectory: length 0 -> 97
    |          compressor_starts: 5 -> 1
    |          deferred_energy_cost: 30.181856 -> 70.785724
    |          dhw_heating_cost: 8.173093 -> 9.10245
    |          dhw_power_schedule: 21/96 values differ, first at index 1: 1.742408 -> 2.258673
    |          ... and 17 more fields
    |   DIFF coord_minimal
    |          data.battery.components: length 3 -> 2; data.battery.discharge_rate_kw: 2.413 -> 2.4; data.battery.hours_of_autonomy: 27.33 -> 27.08; (+5 more); data.dhw_usage_profile: 24/24 values differ, first at index 0: 0.207792 -> 0.205263
    |          sensors.dhw_cost_total.extra_state_attributes.split_method: 'apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when
    |   DIFF coord_dhw
    |          data.battery.components: length 4 -> 3; data.battery.discharge_rate_kw: 2.51 -> 2.497; data.battery.hours_of_autonomy: 27.19 -> 26.96; (+5 more); data.dhw_advisor.candidates: 7/7 values differ, first at index 0: {'cost_per_day': 2.67, 'meets_heaviest_window': False, 'setpoint': 48} -> {'s
    |          sensors.dhw_cost_total.extra_state_attributes.split_method: 'apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when
    |   DIFF coord_two_zone
    |          data.battery.components: length 4 -> 3; data.battery.discharge_rate_kw: 2.413 -> 2.4; data.battery.hours_of_autonomy: 28.98 -> 28.75; (+5 more); data.dhw_usage_profile: 24/24 values differ, first at index 0: 0.207792 -> 0.205263
    |          sensors.dhw_cost_total.extra_state_attributes.split_method: 'apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when
    |   DIFF coord_grid_fee
    |          data.battery.components: length 3 -> 2; data.battery.discharge_rate_kw: 2.413 -> 2.4; data.battery.hours_of_autonomy: 27.33 -> 27.08; (+5 more); data.dhw_usage_profile: 24/24 values differ, first at index 0: 0.207792 -> 0.205263
    |          sensors.dhw_cost_total.extra_state_attributes.split_method: 'apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when
    |   DIFF coord_all_features
    |          data.battery.components: length 4 -> 3; data.battery.discharge_rate_kw: 2.51 -> 2.497; data.battery.hours_of_autonomy: 27.19 -> 26.96; (+5 more); data.dhw_advisor.candidates: 7/7 values differ, first at index 0: {'cost_per_day': 2.67, 'meets_heaviest_window': False, 'setpoint': 48} -> {'s
    |          sensors.dhw_cost_total.extra_state_attributes.split_method: 'apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when
    |   DIFF coord_pv_forecast_sensor
    |          sensors.dhw_cost_total.extra_state_attributes.split_method: 'apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when
    |   ok   config_flow
    | 
    | 56 of 57 GOLDEN SCENARIOS CHANGED
    | 
    | Read the diffs before re-recording. A change here is either a bug
    | or a deliberate behaviour change that should be justified in the
    | commit message; `--record` is meant to be a decision, not a reflex.
tests/entities.py exit=1 inside coverage-ratchet, logs/001-entities.log
    FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sen
    ok   a3:roster fails when the registered ids are not collect()'s set
    ok   a3:orjson serialises through Home Assistant's json_bytes
    ok   a3:orjson  [0 failed HA json_bytes]
    FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
    ok   a3:orjson fails a payload orjson rejects, and passes a finite one
    ok   a3:orjson  [0 failed HA json_bytes]
    ok   json_bytes_ha returning b"{}" leaves a3:orjson green on an orjson-illegal payload
    FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
    ok   a3:finite  [0 non-finite]
    ok   a3:finite fails a non-finite attribute and passes a finite one
    ok   a3:device_class_state_class reads DEVICE_CLASS_STATE_CLASSES
    FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
    ok   a3:device_class_state_class  [0 forbidden pair(s)]
    ok   a3:device_class_state_class fails a pair the HA table forbids
    ok   a3:no_constructor_defaults  [0 constructor default(s) published as available]
    FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
    FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
    FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    ok   a3:no_constructor_defaults fails an empty sweep
    FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
    FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    ok   a3:no_constructor_defaults fails an empty sweep
    ok   a3:no_constructor_defaults passes unavailable records
    FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
    ok   a3:no_constructor_defaults fails an empty sweep
    ok   a3:no_constructor_defaults passes unavailable records
    ok   a3:no_constructor_defaults fails available indoor at the constructor default
    FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    ok   a4:failed  [last_update_success=False]
    FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
    ok   a4:bridged fails a failed update, a missing repair, an unavailable entity and an empty before-set
    ok   a4:failed  [last_update_success=False]
    FAIL a4:failed  [last_update_success=True]
    FAIL a4:failed  [last_update_success=True]
    ok   a4:failed fails when last_update_success stayed True
    ok   a4:unavailable  [2 unavailable]
    FAIL a4:unavailable  [0 still published: []]
    FAIL a4:unavailable  [0 still published: []]
    FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    ok   a4:unavailable fails an empty sweep and a leftover available state
    ok   a4:buttons  [1 button(s) unavailable]
    FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    ok   a4:unavailable fails an empty sweep and a leftover available state
    ok   a4:buttons  [1 button(s) unavailable]
    FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
    FAIL a4:buttons  [no button entity in the enabled roster]
    ok   a4:buttons fails a clickable button and a roster with no button
    ok   a4:no_stale  [2 pre-break value(s) gone]
    FAIL a4:buttons  [no button entity in the enabled roster]
    ok   a4:buttons fails a clickable button and a roster with no button
    ok   a4:no_stale  [2 pre-break value(s) gone]
    FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    FAIL a4:no_stale  [no available value before the break]
    ok   a4:no_stale fails a leftover pre-break value and an empty before-set
    ok   a4:recovered  [recovered 2 after last_update_success=True]
    FAIL a4:no_stale  [no available value before the break]
    ok   a4:no_stale fails a leftover pre-break value and an empty before-set
    ok   a4:recovered  [recovered 2 after last_update_success=True]
    FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
    FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
    ok   and passing A4 checks still keep their detail
    FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
    ok   a4:recovered fails a stuck entity and a coordinator that stayed failed
    ok   and passing A4 checks still keep their detail
    ok   the nightly demands A10 privacy checks by name
    FAIL a10:no_credential  [token(s) in payload: secret-token]
    ok   a10:no_credential fails a payload that still carries the token
    FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    ok   a10:no_precise_location fails a coordinate beyond two decimals
    FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
    ok   a10:no_precise_location fails a coordinate beyond two decimals
    ok   and a passing A10 check still keeps its detail
    ok   A5/A8/A9 named escapes are unique E-identifiers
    FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
    ok   a5:pages_ok  [41 step(s) save-or-menu]
    FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    ok   a5:pages_ok accepts an empty-submit refusal only on a page registered for it, with its own error
    FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
    ok   a5:pages_ok accepts an empty-submit refusal only on a page registered for it, with its own error
    ok   a5:pages_ok fails a raise or a short walk, and passes a complete save-or-menu walk
    ok   option_resubmit posts the sectioned shape the comfort schema validates
    FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
    ok   a5:byte_unchanged fails the #542 wipe and ignores a new None optional
    FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    ok   a5:byte_unchanged names the keys that moved, in all three directions
    FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
    ok   a5:byte_unchanged names the keys that moved, in all three directions
    ok   the probe marker is emitted as a log record, not appended to the log file
    ok   a5:service_examples  [10 example(s) accepted]
    FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
    ok   a5:service_examples fails a rejected example and passes the registered catalog
    ok   a5:service_bounds  [98 bound(s) accepted]
    FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.5 for dictionary value @ data['house_thermal_mass']"]]
    FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.5 for dictionary value @ data['house_thermal_mass']"]]
    ok   a5:service_bounds fails an out-of-range bound and passes the yaml edges
    ok   a8:register_once  [18 registered after two entries; catalog 18; extra=[]; missing=[]]
    FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_topology__dup', 'export_tuning_brief__dup', 'restore_learned_snapshot__dup']; missing=[]]
    FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_topology__dup', 'export_tuning_brief__dup', 'restore_learned_snapshot__dup']; missing=[]]
    ok   a8:register_once fails a doubled catalog and passes the yaml set
    ok   a8:deregister  [18 registered after unload; catalog 18; extra=[]; missing=[]]
    FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_sna
    FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_sna
    FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    ok   a8:deregister fails an empty catalog and leftover names, and passes the yaml set
    ok   a8:already_configured  [duplicate setup aborted as 'already_configured']
    FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
    ok   a8:deregister fails an empty catalog and leftover names, and passes the yaml set
    ok   a8:already_configured  [duplicate setup aborted as 'already_configured']
    FAIL a8:already_configured  [duplicate setup aborted as None]
    FAIL a8:already_configured  [duplicate setup aborted as None]
    ok   a8:already_configured fails a missing abort and passes already_configured
    ok   A8's ConfigEntry construction names discovery_keys and subentries_data
    ok   A8 surfaces InvalidData.schema_errors instead of the path-only message
    FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
    ok   a9:reload_loaded fails a short or not-loaded series
    ok   a9:roster_unchanged  [1 id(s) unchanged]
    FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
    ok   a9:roster_unchanged fails a grown roster
    ok   a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=1/4/1]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
    ok   a9:no_growth  [ceiling tasks=0 listeners=0 stop=0; max t/l/s=0/0/0]
    ok   a9:no_growth fails the #540 neutered series and passes the shipped dip
    ok   the nightly a4 check reads after the trailing refresh's solve, and a stuck entity still reds
    FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    ok   a9:roster_unchanged  [1 id(s) unchanged]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    ok   a9:reload_loaded  [5 of 5 reload(s) loaded (need 5)]
    ok   a9:roster_unchanged  [1 id(s) unchanged]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
    ok   a9:no_growth samples after the reload's background work settles, and a leak still grows
    ok   A9's growth ceiling is the first sample, not a hard zero
    ok   and passing A5/A8/A9 checks still keep their detail
    FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
    ok   hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
    FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    ok   hb:changed_save  [max gap 10.0 ms over 1 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise
    FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
    ok   hb scenario passes under the freeze bound and fails at it, on a reload mismatch, on no ticks, and on a raise
    ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
    ok   hb:positive_control passes at the spin, and fails just under it, without the spin's frame, or without the sampler's own rc=0 section naming it
    ok   hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    ..   hb:positive_control| stall >= 204 ms; loop thread:
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    ..   hb:positive_control| stall >= 204 ms; loop thread:
    ..   hb:positive_control|   File "./tests/entities.py", line 23879, in <module>
    FAIL hb:positive_control  [a 600 ms spin read as 735.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    ..   hb:positive_control| stall >= 207 ms; loop thread:
    ..   hb:positive_control|   File "./tests/entities.py", line 23885, in <module>
    ..   hb:positive_control|   File "./tests/entities.py", line 23870, in _hb_spy_run
    FAIL hb:positive_control  [a 600 ms spin read as 600.2 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    ok   hb:positive_control survives one hung py-spy sample: a fresh spin answers on try 2, the hang cut at the sample's timeout with the spin held across it
    ok   and a try whose sample misses the spin, or names it at rc!=0, is retried, not accepted
    ok   the control rests between tries: two tries with a 1 s rest take at least the rest plus both spins
    FAIL pub:before_next_solve  [plans held: [{'plan': 1, 'wait': None, 'started': ['solve', 'solve']}, {'plan': 2, 'wait': None, 'started': ['solve']}]]
    ok   pub:before_extra_solve  [plans held: []]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 1, 'wait': None, 'started': ['solve', 'solve']}, {'plan': 2, 'wait': None, 'started': ['solve']}]; all: [None, None, 0.1]]
    ok   pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 0.1, 'started': []}]]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 1, 'wait': None, 'started': ['solve', 'solve']}, {'plan': 2, 'wait': None, 'started': ['solve']}]; all: [None, None, 0.1]]
    ok   pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 0.1, 'started': []}]]
    ok   pub:exercised  [3 main solves finished, 2 requests during one, 1 extra solves; both arms took 31 s]
    ok   pub:before_next_solve  [plans held: []]
    FAIL pub:before_extra_solve  [plans held: [{'plan': 3, 'wait': 6.1, 'started': ['extra']}]]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 3, 'wait': 6.1, 'started': ['extra']}]; all: [0.1, 0.1, 6.1]]
    FAIL pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 3.1, 'started': []}]]
    ok   pub:exercised  [3 main solves finished, 2 requests during one, 1 extra solves; both arms took 55 s]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 3, 'wait': 6.1, 'started': ['extra']}]; all: [0.1, 0.1, 6.1]]
    FAIL pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 3.1, 'started': []}]]
    ok   pub:exercised  [3 main solves finished, 2 requests during one, 1 extra solves; both arms took 55 s]
    ok   pub:before_next_solve  [plans held: []]
    FAIL pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 3.1, 'started': []}]]
    ok   pub:exercised  [3 main solves finished, 2 requests during one, 1 extra solves; both arms took 55 s]
    ok   pub:before_next_solve  [plans held: []]
    ok   pub:before_extra_solve  [plans held: []]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: [{'plan': 1, 'wait': 3.1, 'started': []}, {'plan': 2, 'wait': 3.1, 'started': []}, {'plan': 3, 'wait': 3.1, 'started': []}]; all: [3.1, 3.1, 3.1]]
    ok   pub:quiet  [no request, no extra solve: [{'plan': 1, 'wait': 0.1, 'started': []}]]
    FAIL pub:exercised  [3 main solves finished, 0 requests during one, 1 extra solves; both arms took 25 s]
    ok   pub:before_next_solve  [plans held: []]
    FAIL pub:exercised  [3 main solves finished, 0 requests during one, 1 extra solves; both arms took 25 s]
    ok   pub:before_next_solve  [plans held: []]
    ok   pub:before_extra_solve  [plans held: []]
    ok   pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: [0.1, 0.1, 0.1]]
    FAIL pub:exercised  [3 main solves finished, 2 requests during one, 0 extra solves; both arms took 25 s]
    ok   pub:before_next_solve  [plans held: []]
    ok   pub:before_extra_solve  [plans held: []]
    ok   pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: [0.1, 0.1, 0.1]]
    FAIL pub:quiet  [no request, no extra solve: []]
    FAIL pub:exercised  [0 main solves finished, 0 requests during one, 0 extra solves; both arms took 0 s]
    FAIL pub:before_next_solve  [plans held: []]
    FAIL pub:before_extra_solve  [plans held: []]
    FAIL pub:exercised  [0 main solves finished, 0 requests during one, 0 extra solves; both arms took 0 s]
    FAIL pub:before_next_solve  [plans held: []]
    FAIL pub:before_extra_solve  [plans held: []]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: []]
    FAIL pub:before_next_solve  [plans held: []]
    FAIL pub:before_extra_solve  [plans held: []]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: []]
    ok   A17 names what held a finished plan, and refuses a run that did not exercise it
    FAIL pub:before_extra_solve  [plans held: []]
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: []]
    ok   A17 names what held a finished plan, and refuses a run that did not exercise it
    
    FAIL pub:in_time  [bound 3 s, solver slowed by 6 s; over it: []; all: []]
    ok   A17 names what held a finished plan, and refuses a run that did not exercise it
    
    -- Nightly leftover A6/A11/A12/A13
    FAIL a6:list  [raised=True applied=False]
    FAIL a6:list  [raised=False applied=True]
    ok   a6:loaded  [entry loaded after corrupt stores]
    FAIL a6:loaded  [entry down after corrupt stores]
    FAIL a6:list  [raised=False applied=True]
    ok   a6:loaded  [entry loaded after corrupt stores]
    FAIL a6:loaded  [entry down after corrupt stores]
    ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
    FAIL a6:loaded  [entry down after corrupt stores]
    ok   a6:list fails a raise or an applied corrupt payload, and a6:loaded fails a down entry
    ok   A6 stages four corrupt stores, not a carried anecdote
    ok   a11:invalid  [service raised]
    FAIL a11:invalid  [service no-op]
    ok   a11:invalid fails a silent no-op and passes a raise
    ok   a12:migrates  [after=7 expected=7]
    FAIL a12:migrates  [after=1 expected=7]
    FAIL a12:migrates  [after=1 expected=7]
    ok   a12:migrates fails an unstamped older version and passes the current stamp
    ok   A12 seeds an older schema version than CONFIG_ENTRY_VERSION
    ok   a13:currency  [coordinator='EUR' instance='EUR']
    FAIL a13:currency  [coordinator='SEK' instance='EUR']
    ok   a13:currency fails a hardcoded SEK on an EUR instance
    ok   A13's instance currency is not the SEK fallback
    ok   write_corrupt_stores emits one HA store file per A6 case
    FAIL the reach tracer reads a clean run's row: an executed line is reached, one no process executed is never, and a SIGKILLed child's line counts  [rc=0 never={2: True, 6: True, 10: True} processes={'started': 1, 'recorded': 2} problems=[]]
    FAIL and every way the row can be blind refuses the skip: a source read, a non-Python child (through subprocess or a bare os.posix_spawn), a Python child without the tracer's environment or its PYTHONPATH (started, never recorded), and a red run, which returns no row at all  [(rc, has row, skipped) 
    FAIL and a Popen child started through os.posix_spawn reads the same clean row  [rc=0 problems=[] processes={'started': 1, 'recorded': 2}]
    FAIL and a forked child's executed line counts, the row still clean  [rc=0 problems=[] processes={'started': 2, 'recorded': 3}]
    FAIL and every way the row can be blind refuses the skip: a source read, a non-Python child (through subprocess or a bare os.posix_spawn), a Python child without the tracer's environment or its PYTHONPATH (started, never recorded), and a red run, which returns no row at all  [(rc, has row, skipped) 
    FAIL and a Popen child started through os.posix_spawn reads the same clean row  [rc=0 problems=[] processes={'started': 1, 'recorded': 2}]
    FAIL and a forked child's executed line counts, the row still clean  [rc=0 problems=[] processes={'started': 2, 'recorded': 3}]
    ok   and no row, a red run's row or an instruction-less line drives the pair
    FAIL and a Popen child started through os.posix_spawn reads the same clean row  [rc=0 problems=[] processes={'started': 1, 'recorded': 2}]
    FAIL and a forked child's executed line counts, the row still clean  [rc=0 problems=[] processes={'started': 2, 'recorded': 3}]
    ok   and no row, a red run's row or an instruction-less line drives the pair
    ok   the coverage ratchet is wired into a job that runs on pull requests
    FAIL and a forked child's executed line counts, the row still clean  [rc=0 problems=[] processes={'started': 2, 'recorded': 3}]
    ok   and no row, a red run's row or an instruction-less line drives the pair
    ok   the coverage ratchet is wired into a job that runs on pull requests
    ok   and no CI job passes either instrument --record
    FAIL a structure run that only IMPROVED a metric is not a kill  [base rc=1, improved rc=1: an unrecorded gain names no failing check, so the mutant it came from is a survivor]
    ok   and a structure run that BREACHED a budget still is
    FAIL a status is a kill for no driver unless the output names a failing check  [rc 2 with no failing check reads the same from every driver; a FAIL line beside it is a kill whatever the status]
    ok   the structure ratchet's unsettled-row rules hold in real repositories
    FAIL a status is a kill for no driver unless the output names a failing check  [rc 2 with no failing check reads the same from every driver; a FAIL line beside it is a kill whatever the status]
    ok   the structure ratchet's unsettled-row rules hold in real repositories
    FAIL the structure ratchet refuses a non-finite or malformed cap by name  [nan: rc=1; inf: rc=1; -inf: rc=1; null: rc=1; string: rc=1; string-nan: rc=1; true: rc=1; negative: rc=1; huge-int: rc=1; float: rc=1; absent: rc=1; real table rc=1 (the null control)]
    ok   every grader's copy of the barrier is the original, character for character
    FAIL the structure ratchet refuses a non-finite or malformed cap by name  [nan: rc=1; inf: rc=1; -inf: rc=1; null: rc=1; string: rc=1; string-nan: rc=1; true: rc=1; negative: rc=1; huge-int: rc=1; float: rc=1; absent: rc=1; real table rc=1 (the null control)]
    ok   every grader's copy of the barrier is the original, character for character
    ok   the mutation table refuses a non-finite or malformed survivor cap
    ok   the coverage ratchet refuses a non-finite or malformed floor or cap
    the last lines:
    |   ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it
    | 
    | -- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
    |   ok   R11 N-confounded-learner barrier: the census returns 368 seams (consumer arm 148, mutator arm 137, tripwire 158), its preconditions hold, and every seam is dispositioned with its guard deciding a branch
    |   ok   R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam
    |   ok   R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse
    |   ok   R11 N-confounded-learner guard binding (#4568): gutting heat_loss_refit's settle filter alone refuses it, and a token matching two branch tests refuses guard-ambiguous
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
    |   ok   learning_reset/finalize buttons are categorised and DebugFinalizeButton is enabled with and without a collector (#4740, #4473, #4366)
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
    |   ok   the diagnostics download's cop_scale, cop_samples, house_heat_loss_scale, curve_learner and cop_learner are the learners' own values
    |   ok   a learner changes only through ThermalLearning's own methods: outside its module it is read, never set, filled, called to change or handed on
    |   ok   ... each planted change is refused; null control: reads, a copy and a named method are not
    |   ok   no function is asked with a learner here and with the coordinator there: a record kept by its owner has one owner; the planted one is seen
    | 
    | 7 of 3495 ENTITY CHECKS FAILED
NOTE the plan names no closures, no stress, no mutation: ask another record or GitHub for these
REASON: coverage-ratchet rc=1: FAIL every module >= 95.0 %  (13 below)
VERDICT: INCOMPLETE
