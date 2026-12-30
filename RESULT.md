# RESULT: ciproxy-brc-820242c6-cov

head=820242c65bb0f6e8631a0d9b985768e3d2442776
target=820242c65bb0f6e8631a0d9b985768e3d2442776
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=541474eda5339147295584fd79615d2a54bb2380

coverage (the coverage job's measuring step): NOT RUN to its end yet: running for 6 min, last line: ran tests/features_dhw.py exit=1 wall=38s
coverage-ratchet: NOT RUN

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
NOTE the plan names no closures, no stress, no mutation: ask another record or GitHub for these
VERDICT: INCOMPLETE
