# RESULT: d2-1a1ffae6-gate-3of4

head=1a1ffae66528975692628821187f5be7e50d9f2c
target=1a1ffae66528975692628821187f5be7e50d9f2c
main=659aa761a9d82437857193287e2270798c9fe431
tree=bbab5654b6d7020ab63e604602055de208552c0e

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features.py rc=1 (989 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py rc=1 (249 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/entities.py rc=-9 (2306 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/md_tables.mjs rc=0 (0 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/cycle_lane.py rc=0 (145 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/manual_plan.py rc=0 (15 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/debug_collect.py rc=0 (1 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/deployment_shape.py rc=0 (2 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/validate.py rc=0 (23 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py rc=1 (196 s, logs/009.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py: NOT RUN to its end yet: running for 3 min, last line: solve-time guard: reference solve 28.5 ms of CPU on this machine, budget 387x that per scenario (= 11.1 s of CPU), sweep budget 69x, absolute wall ceiling 60000

    FAIL every humidity-aware call in optimizer.py, dhw_planner.py, thermal_model.py and coordinator.py passes a humidity, and every function taking one reads it (the seam rule, #1520)  [open seams: [('dhw_planner.py', '_ready_when_full', 'marginal_cop', 974)]]
    ok   and every allow-list entry still names a live call (none is stale)
    ok   and the rule finds every pre-fix shape -- no humidity, an alias, an explicit None by keyword or position, a dropped pass-through, an unread parameter -- and passes the positional and forwarded ones
    ok   R9-F1.1 N-shared-config: mid-solve under an away setback the thermostat publishes the configured 21.0, not the 16.0 setback
    FAIL R9-F2.1 P3 / R12 #4450: a zone over max_temp pays what one under the floor pays  [over 16.000000 8.000000, under 48.000000 32.000000]
    RESULT f21_p3_two_zone=1 j_plain=104.118299 j_continuation_off=104.394915 continuation_gain=+0.276616 j_seeded_half_price=104.115949
    ok   R9-F2.1 P3: the rounded-corner continuation buys a strictly better storage plan than the same solve without it
    RESULT f21_p3_two_zone=0 j_plain=90.643165 j_continuation_off=90.643165 continuation_gain=+0.000000 j_seeded_half_price=90.643165
    FAIL combi flux exchange null control: with no exchange round the space side drains the store below the requirement; with them it does not, the serving arm off in both  [worst shortfall without the exchange 0.0030465671291040053, with it 0.0030465671291040053]
    ok   combi_store_view census: outside thermal_model.py nothing reads the separate tank's capacity or loss; every reader takes the store view
    FAIL combi_flux_live census: every DHW walk the planner runs, and each of its three affine recursions, carries the space side's flux, and both space walks read the DHW side's  [12 walks, blind at [], affine without flux ['_dhw_legionella_ceilings'], space walks without it []]
    ok   combi_tap_limit census: every tap-stated minimum the planner and the hold horizon read enters the store frame, and the legionella target never does
    FAIL combi_flux_live census: every DHW walk the planner runs, and each of its three affine recursions, carries the space side's flux, and both space walks read the DHW side's  [12 walks, blind at [], affine without flux ['_dhw_legionella_ceilings'], space walks without it []]
    ok   combi_tap_limit census: every tap-stated minimum the planner and the hold horizon read enters the store frame, and the legionella target never does
    
    -- R10-COMBI-TANK: the combi store's guards and clamps, at the inputs that move them
    FAIL off the combi option the buffer's store volume, capacity and UA evaluate no combi predicate; null control: with the option on the volume evaluates it and adds the coil  [off: 3 predicate evaluation(s), (504.0, 0.58464, 0.0022852941176470585); on: 1, 544.0]
    ok   combi: a 50 C buffer rating caps the store's charge limit and rating alike; null control: off, the separate tank keeps its own
    ok   store_step: no capacity holds the temperature and books nothing; a charge below the rating warms the store and refuses nothing; a store above its rating cools by its loss and refuses nothing; a zero-length step from below the floor returns the floor without dividing by zero
    ok   combi_space_net_kw: a zero-length step books the standing loss and no gain, a finite series
    FAIL combi flux exchange: the rounds end at the first build that repeats the plan before it, under a raised cap too, and where none does, at the cap, where the rounds past the fourth miss no less hot water; one still moving is published after exactly four plan builds  [builds per exchange: convergin
    ok   two-zone combi: a 2 kW hot-water flux warms the store in the scalar walk and the batch twin alike; behind no valve the same series moves no output of either
    
    -- R10-COMBI-TANK: the combi option, seed, learners and legionella default
    FAIL cap-tighten re-solve runs once a round, seeded, and ships  [seeded=1 unseeded=1 obj=1.0]
    ok   the valve recommendation reaches the coordinator's data
    ok   with the reasoning attached, not just a number
    ok   and stays out of the data entirely without a valve to set
    the last lines:
    |   ok   the measured-COP fold refuses an unplanned charge as frozen; no rise, or a planned hot-water share, is not frozen (null controls)
    |   ok   the energy totals book an unplanned charge as hot water, read on the settled interval's own split (the next interval's hot-water ask does not decide it); null controls: no rise books space, a planned share books by the plan (review item c4e1a3b2)
    |   ok   an unplanned charge is a rise past the band, not at it: a rise equal to UNPLANNED_CHARGE_RISE_K is no charge, a 1.5 K rise is one; a plan with no space in it (idle) is never one, whatever the tank did; no tank reading is never one (design 3.2)
    |   ok   an unplanned charge during an experiment reaches its hold as the freeze and stands it down through stand_down; no rise reaches it as no freeze (null control)
    |   ok   a counter span whose tank rise is spread under the band on every cycle but past it over the span is an unplanned charge at its close; a span with no rise is not (null control)
    |   ok   a span closed on an unplanned charge reaches neither the house learner nor the COP fold, refuses the COP as frozen and notes the freeze once; the same span with no charge reaches both (null control)
    |   ok   the draw-range window refuses an unplanned charge on the pending interval's own split (frozen=True, so no window sample and no map run commits); null controls: no rise, or a planned hot-water share, hands frozen=False
    |   ok   a ceiling sample at the floor in force (learned 1.5 kW, or the configured 1.0 kW unlearned) is ceiling-frozen and reaches neither the ceiling store nor the window; a 4.0 kW ceiling sample is kept in the store (null control) (D2-s3-09, note 9b3d1e15); a floor in force of 0 kW is no running f
    |   ok   the coordinator's ceiling ask freezes a draw at the floor in force and keeps a 4.0 kW draw and an unread one (null controls)
    |   ok   the interval's space power is None on an unplanned charge; no rise, or a planned hot-water share, gives the commanded space draw (null controls)
    |   ok   the coordinator's own cycle read hands the tank sensor to the meter: a rise past the band over an unobserved, plan-space-only cycle leaves the interval no space power; the same cycles with the tank flat give the commanded space draw (null control)
    |   ok   a stale first tank read is no evidence: the meter's tank span opens on None and the interval keeps its commanded space draw; the fresh rise and fresh flat arms above are its controls (review of 3d8679b765)
    |   ok   a cycle heated the house alone only by its attribution: an unplanned charge did not, nor a planned hot-water share, an idle plan, no split, or an observed hot-water dwell the plan called space; null controls: no rise, and an observed space dwell whatever the tank did
    |   ok   the room history counts a cycle as space heating on the settled interval's own split through the meter: an unplanned charge is not, a settled hot-water interval is not though the next plan asks space; null controls: no rise counts, and a settled space interval counts though the next plan as
    |   ok   an unplanned charge pauses the house and lower-floor learners as frozen on it, the reason each records; the same cycle with no rise records nothing (null control), and neither arm closes an interval
    |   ok   a 60-minute charge whose start dip reaches a heated sample books no draw (the interval ending on it is charge-open: no unheated rise ever takes the dip back) (D2-s3-08); null control, the same 4 K fall with no charge flag books it
    |   ok   an unheated fall over an interval outside the sample window (30 s, or past DHW_COOLING_MAX_SAMPLE_HOURS) teaches neither a draw nor the usage hours; null control, the same 4 K fall over 10 minutes teaches both
    |   ok   the defrost inference folds no ratio once the probe reads the ask ignored; pending folds it (null control), and so does a defrosting interval, the derate's own evidence (#944, note 9b3d1e16)
    | 
    | -- #3616 R11-OUTSIDE-ROOMS-3B: the room lift on the solve's record, the why-now row and the narrative
    |   ok   R11-OUTSIDE-ROOMS-3B: a heating step within 0.15 K of the lifted floor but above the floor less the lift is room_floor (19.95 and 20.0 against 20.15 and 19.65); one within 0.15 K of both stays comfort_floor (19.6), one above both keeps today's label; null control, no lift labels steps 0-2 c
    |   ok   R11-OUTSIDE-ROOMS-3B: the last step is judged on the trajectory's last temperature and a step exactly at the floor less the lift plus 0.15 K is not the lift's; null control, step 1 (19.95) is room_floor
    |   ok   R11-OUTSIDE-ROOMS-3B: with a trajectory as long as the steps the last step reads its last temperature (20.1: room_floor); null control, step 1 reads 19.6 and stays comfort_floor
    |   ok   R11-OUTSIDE-ROOMS-3B: the narrative groups room_floor apart and its kWh plus comfort_floor's equals the unsplit run's comfort_floor (1.5 kWh = 0.5 + 1.0), one sentence per language naming the room lift; null control, the unsplit run has no room_floor group
    |   ok   R11-OUTSIDE-ROOMS-3B: with a lift the drivers carry a room_lift row after comfort_floor, its push the lift over the half band (0.5 / 1.5 on steps 1-3), and comfort plus room_lift equals today's comfort push where nothing clips; null control, step 0 (no lift) has a zero room_lift push and to
    |   ok   R11-OUTSIDE-ROOMS-3B: a 3 K lift under a 0.5 K half band reads a room_lift push of 1 (clipped), the comfort push against the unlifted floor 1 (clipped); null control, the lift is 6 half bands unclipped
    |   ok   R11-OUTSIDE-ROOMS-3B null control: room_lifts None gives the five pre-3B codes and the room_lift row is absent; a zero lift array gives the same five weights byte-equal and a 0.0 room_lift; floor_limits with a zero or absent held lift, or a 0.5 K lift the band clips to zero at every step, h
    |   ok   R11-OUTSIDE-ROOMS-3B: floor_limits' margins are the P2 solve's array and its room lifts the margins less the base, and a what-if's room lifts equal the baseline's after the readings change; null control, the lift is 0.2 K (the 0.5 K day band less the 0.3 K base) once the ramp from 0 has cau
    |   ok   R11-OUTSIDE-ROOMS-3B: the solve's room lifts are the held floor less the floor without the lift (0.5 on the open band), 0 where the mold floor (22.0) or the ceiling clip (19 + 4.1 and 19 + 3.6 both past 22.5) covers the lift, and None without the input; the held floor is clipped to the ceil
    |   ok   R11-OUTSIDE-ROOMS-3B: the room lifts never exceed the margins that carry them (0.2 and 0 of a 0.5 K lift over margins 0.2 and 0; 0 with no margins), and a lift longer than the horizon is cut to it; null control, margins carrying the whole lift attribute 0.5
    |   ok   R11-OUTSIDE-ROOMS-3B: a margin series shorter than the horizon raises only its own steps, and a negative margin raises nothing (0.3 then 0; 0 then 0.3); null control, the same margins at full length raise both
    | 
    | -- R11-OWNER-CARD-EXTERNAL-HEAT: the binary sensors the card reads by id suffix
    |   ok   each binary sensor suffix the card derives an id from is the slug of its sensor class's en.json name (_external_heat_source, _input_problem); null control, the suffix with its last letter dropped does not match
    |   ok   a stored true where a number is declared loads as absent at each of the six loaders the P1 sweep named and at the accuracy tracker's pending leads; the numbers beside it load as stored (null control)
    |   ok   every declaration in store.DOMAINS that declares a number (a real, an int, a choice of numbers) loads a stored true as absent and in_domain refuses it; every other declaration keeps it; a numeric choice's member loads as stored; the census placed every declaration and drove each numeric kin
    |   ok   a stored energy-totals start that is empty or not text is no start; an ISO day is (D3-g03)
    |   ok   a stored sample count of 0 or exactly 2**31 is kept; -1 and 2**31 + 1 are refused (D3-g12)
    | 
    | 7 of 6489 FEATURE CHECKS FAILED
    FAIL every planner conversion, run-up, top-up, clamp, walk and committed charge is priced at both legs' level  [not reached ['_dhw_legionella_ceilings']; at another level {}]
    ok   a top-up beside space heat adds the heat asked for at both legs' level
    ok   at a derate a shared step re-plans hot water with no step pinned; not at derate 0 or with no shared step
    ok   a step is shared only with more than 1e-6 kW of hot water in it
    FAIL D2-s2-04 null: with no outlet entered the tank passes 55 C, bit for bit the walk of one it never reaches
    ok   D2-s2-04: with a fire burning the batch twin still walks the scalar step's tank
    ok   D2-s2-04: a wood fire still heats a shared tank past the pump's outlet, and the pump then adds nothing to it
    ok   D2-s2-04, joined tanks at or over the outlet: the pump never leaves the buffer colder than with it off while less crosses than it makes, nor hotter than it started
    the last lines:
    | Update gap of 240 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    | Update gap of 240 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    |   ok   ... a restart inside one long cycle is no outage: at 120 min a save up to 150 min old opens no recovery window; null controls, past 1.25 intervals, past 90 min at 72 min and under, and after four hours it does, and with recovery off none does
    |   ok   ... a defrost window of an experiment's half-hour cycle, and the configured one that closes at its start, teach the derate; null control, a stub, a short window outside an experiment and one three intervals long do not
    |   ok   #4666: a drift fit whose error is not finite widens nothing; null control, a fit that explains the night does
    |   ok   the ECL110 state subscription asks for the configured quality of service
    |   ok   D7-s2-01: a night whose heat was not metered is adopted at a weight of at most 0.5; null control, a metered one at 1.0, and a wide interval's own lower weight stands either way
    |   ok   ... a fit is metered where every heating sample was, the relax's zero needing no meter; one estimated sample leaves it unmetered, a faint one too
    |   ok   D3-s1-03: the told half-width of the #4564 night is 0.0266 unmetered and 0.0192 metered, within 5 %, which a COP prior or an outdoor prior halved or doubled leaves
    |   ok   #4666: a drift whose F is exactly the 95 % bar widens nothing; null control, a hair above it, the whole intercept difference
    |   ok   a tariff with no price, a negative one or no finite threshold bills nothing, plan by plan and in the batch
    |   ok   a priced tariff bills the windows over the threshold at their hour's factor, bit for bit alike in the batch
    | 
    | -- D6-s1-88, D6-s11-10: an experiment runs on its own interval, never longer than the configured one
    |   ok   D6-s1-88: at every interval from 10 to 120 min each of a sweep's five levels stands half an hour, the last one too, and it says five of five
    |   ok   ... a second sweep counts its own levels, not the first one's: cut after two, it says two
    |   ok   ... the interval in force is the longest of 10, 15 and 30 min not above the configured one, in the settle, the step and the relax alone; null control, armed, done, aborted and idle keep the configured one
    |   ok   ... the command an experiment ended on stands one interval of it, a re-run inside that included; null control, from then on, before any command, and by a clock set back, the configured interval holds
    |   ok   D6-s1-88: a probe commands the hours it was sized for, states them, and ends by the close of the cheap night at every interval; armed at 04:00 it waits and names the short night
    |   ok   ... the start gate asks each kind for its own fewest cycles: two are left at 02:30, enough for both, and a probe that needed three would wait while the sweep starts
    |   ok   ... a probe with exactly two cheap cycles left runs both
    |   ok   ... and a probe whose cheap hours shrank during the settle ends with that reason, unmissed
    |   ok   D6-s1-88, driven: at 120 min the coordinator updates every 30 min while the experiment runs and every 120 after it ends, is aborted or is frozen; the published next update, the cut-off's cycle end and the quiet credit all say so, the credits sum to the time elapsed, and no next-room tempera
    | heatpump_optimizer_xi_30_finish_slab_state: stored instant 2026-01-16T04:01:10+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_30_finish_slab_state: stored instant 2026-01-16T02:00:50+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_60_finish_slab_state: stored instant 2026-01-16T04:01:00+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_60_finish_slab_state: stored instant 2026-01-16T02:00:40+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_90_finish_slab_state: stored instant 2026-01-16T05:01:00+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_90_finish_slab_state: stored instant 2026-01-16T03:00:40+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_120_finish_slab_state: stored instant 2026-01-16T04:00:55+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_120_finish_slab_state: stored instant 2026-01-16T04:00:55+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_120_finish_slab_state: stored instant 2026-01-16T02:00:35+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    |   ok   D6-s1-88, driven: the last command of every experiment kind stands half an hour like the others at 60, 90 and 120 min, so each commands as long as at 30 min, the null control, and none runs past the cheap night
    | heatpump_optimizer_xi_30_finish_slab_state: stored instant 2026-01-16T02:00:50+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    |   ok   ... null control, at 30 min nothing shortens
    | 
    | -- R12-SEAM-solver-tank-credit: the comfort bounds' corner, rounded or sharp
    |   ok   a rounded corner is the hinge outside its width, w/8 above it at the bound, its slope continuous; width 0 is the hinge bit for bit
    | 
    | 2 of 683 FEATURE CHECKS (MODEL SEAM) FAILED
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
    ok   a5:pages_ok  [39 step(s) save-or-menu]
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
    FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['diagnose_interval__dup', 'factory_reset__dup', 'set_thermal_parameters__dup']; missing=[]]
    FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['diagnose_interval__dup', 'factory_reset__dup', 'set_thermal_parameters__dup']; missing=[]]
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
    ..   hb:positive_control| stall >= 202 ms; loop thread:
    FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
    ok   hb:positive_control passes on any one try that reads all three, and never on three readings split across tries
    ..   hb:positive_control| stall >= 202 ms; loop thread:
    ..   hb:positive_control|   File "./tests/entities.py", line 23378, in <module>
    FAIL hb:positive_control  [a 600 ms spin read as 724.8 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    ..   hb:positive_control| stall >= 203 ms; loop thread:
    ..   hb:positive_control|   File "./tests/entities.py", line 23384, in <module>
    ..   hb:positive_control|   File "./tests/entities.py", line 23369, in _hb_spy_run
    FAIL hb:positive_control  [a 600 ms spin read as 600.3 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    ok   hb:positive_control survives one hung py-spy sample: a fresh spin answers on try 2, the hang cut at the sample's timeout with the spin held across it
    ok   and a try whose sample misses the spin, or names it at rc!=0, is retried, not accepted
    ok   the control rests between tries: two tries with a 1 s rest take at least the rest plus both spins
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
    FAIL the unpinned total may only fall: the recorded cap holds at this head and refuses growth  [(head passes, one more site, cap raised, cap removed) -> ['1001 unpinned site(s) against max_unpinned_sites=779: pin or triage the excess', True, True, True]]
    ok   the drain plan deals whole anchors by their charged sweep under each shard's budget; a plan of another head or shard count is refused (the draw falls back to drain_pool)
    ok   mutation-ledger-push applies a drained slice once, and on a moved main only the pins whose killer still reaches the mutated module
    ok   mutation-ledger-push lands a drained slice on a main whose merges touched every killer's closure, and drops only the pins whose site or driver the head lost
    the last lines:
    |   ok   the ledger writer may only add killed_by rows, and its job reddens a slice that did not land
    |   ok   --drain is wired: its slice from drain_pool, its pins written out, the ledger here untouched
    |   ok   mutation-ledger measures without a write grant and mutation-ledger-push writes only rows
    |   ok   a branch-ref dispatch reaches neither mutation-ledger nor mutation-ledger-push; main's schedule and dispatch reach both
    |   ok   one schedule cron, nightly.yml's; required lanes share that run (#1930 (d))
    |   ok   nightly-ha runs on schedule, on dispatch, and on a pull request whose diff touches its driver's reads, and on nothing else
    |   ok   every file nightly-ha's driver stages from outside the package is a path whose change runs nightly-ha on the pull request
    |   ok   the ledger writer's secrets are read by mutation-ledger-push alone, in the ledger environment
    |   ok   mutation-ledger-push sends one row commit on main's tip, and its diff of the measured head fails closed
    |   ok   --drain draws every unmeasured anchor before a recorded survivor on unchanged line text
    |   ok   a night's survivors are recorded by anchor and line text, and leave once pinned or edited
    |   ok   the ledger writer may also rewrite the survivor record in place, and nothing beside it
    |   ok   the nightly drain reads the survivor record and the ledger push writes it
    |   ok   every accepted gap and survivor row is owned and dated, graded offline on every lane and by date nightly
    |   ok   the nightly writer keeps a routed row's owner and since, and dates a new row unowned
    |   ok   the nightly routing step's live roster list is the newest round's live groups, red when unreadable or empty
    |   ok   the --routing board read prints the summary, proposals and expiries, and exits 1 on a refusal and 2 on a bad date
    |   ok   the nightly ledger push grades survivor routing on main after its report
    |   ok   the ledger writer's token and auth header are masked before their first use
    |   ok   a mutant is driven only by the scripts whose closure reaches its file
    |   ok   the default driver list can reach tests/manual_plan.py's module (#1225)
    |   ok   and the default list still drives nothing into a file no closure reaches
    |   ok   the driver net is the recorded gate set minus named exclusions (#1211)
    |   ok   the differential golden step is drivable as the gate drives it (#1211)
    |   ok   the ref-driven pair skips by the gate's own rule, not a vacuous run (#1211)
    |   ok   and ref-driven drivers get run.sh's own resolution (#1211)
    |   ok   a survivor triaged equivalent is off the fraction; an unmarked one stays (#1217)
    |   ok   survivor_gaps unpacks equivalent beside gaps (#1885)
    |   ok   and only an `equivalent` verdict applies, pinned line text and all (#1217)
    |   ok   a triage entry without a verdict, reason or line pin is refused (#1217)
    |   ok   the recorded triage marks the D3-07 equivalent, verdict and reason (#1217)
    |   ok   and every mark still names a mutant this tree generates, pin and all (#1217)
    |   ok   both instruments are classified: NOT_A_TEST, and not on INERT
    |   ok   the CI ratchet is classified: NOT_A_TEST, and not on INERT
    |   ok   the host probe is classified: NOT_A_TEST, and not on INERT
    |   ok   the host probe's work is the recorded work (one round's checksum)
    |   ok   every heavy tests job runs the host probe once, named for the python it installs, with a reference the ratchet prices it by
    |   ok   and the probe rule finds no step where none runs (ci-ratchet, its null control)
    |   ok   the CI ratchet is wired into a push-to-main job that never --records
    |   ok   the CI ratchet refuses a non-finite, mistyped or unknown budget row
    FAIL one|summer_negative|shoulder: no unclaimed gap above the bar (re-polish + ladder)  [re-polish 0.0057%, ladder 10.5539%, bar 0.1000%]
    ok   one|summer_negative|shoulder: a recorded claim still has a gap (not stale)
    ok   one|shoulder|winter_cold: every candidate is refined (refined == candidates)
    cert one|shoulder|winter_cold         obj 48.411316  re-polish +0.0000%  ladder +0.1218%  claimed=True
    FAIL dhw|one|winter_narrow|shoulder: no unclaimed gap above the bar (re-polish + ladder)  [re-polish 0.0000%, ladder 0.2393%, bar 0.1000%]
    ok   dhw|one|winter_narrow|shoulder: a recorded claim still has a gap (not stale)
    cert dhw|one|summer_negative|shoulder obj  1.226158  re-polish +0.0001%  ladder +1.4799%  claimed=True
    ok   dhw|one|summer_negative|shoulder: no unclaimed gap above the bar (re-polish + ladder)
    FAIL dhw|two|winter_extreme|winter_cold: no unclaimed gap above the bar (re-polish + ladder)  [re-polish 0.0000%, ladder 0.3675%, bar 0.1000%]
    ok   dhw|two|winter_extreme|winter_cold: a recorded claim still has a gap (not stale)
    ok   the space-only grid holds both a clean (null) and a claimed (gapped) cell
    ok   the hot-water grid holds both a clean (null) and a claimed (gapped) cell
    the last lines:
    |   ok   dhw|two|winter_typical|winter_cold: a recorded claim still has a gap (not stale)
    |  cert dhw|two|winter_moderate|winter_cold obj 106.856303  re-polish +0.0000%  ladder +0.7814%  claimed=True
    |   ok   dhw|two|winter_moderate|winter_cold: no unclaimed gap above the bar (re-polish + ladder)
    |   ok   dhw|two|winter_moderate|winter_cold: a recorded claim still has a gap (not stale)
    |  cert dhw|two|winter_extreme|winter_cold obj 131.359434  re-polish +0.0000%  ladder +0.3675%  claimed=False
    |   FAIL dhw|two|winter_extreme|winter_cold: no unclaimed gap above the bar (re-polish + ladder)  [re-polish 0.0000%, ladder 0.3675%, bar 0.1000%]
    |   ok   dhw|two|winter_extreme|winter_cold: a recorded claim still has a gap (not stale)
    |   ok   the space-only grid holds both a clean (null) and a claimed (gapped) cell
    |   ok   the hot-water grid holds both a clean (null) and a claimed (gapped) cell
    |  cert warm: cold 5->5 refined; warm 6->6 refined
    |   ok   the warm start adds one candidate and refines it (refined == candidates)
    | 
    | -- the two-zone continuation ships no worse plan than the plain multi-start (#3881)
    | RESULT continuation_low_tank j_on=99.377161 j_off=99.586255 regression=-0.209094
    |   ok   from a 35 C tank the two-zone continuation ships no plan worse than the same solve without it
    | 
    | -- the DHW path's space multi-start brackets the thermostat and guess anchors (D0-s1-01)
    | RESULT dhw_seed_gap[winter_typical] f_prod=87.776365 f_challenger=87.776365 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW winter_typical: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[winter_moderate] f_prod=106.856303 f_challenger=106.856303 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW winter_moderate: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[flat] f_prod=108.459112 f_challenger=108.459112 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW flat: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[flat-48h] f_prod=166.536939 f_challenger=166.536939 gap=+0.000000 candidates=6 challenger_candidates=8
    |   ok   DHW flat-48h: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[away-setback] f_prod=90.494591 f_challenger=90.494591 gap=+0.000000 candidates=6 challenger_candidates=8
    |   ok   DHW away-setback: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[combi] f_prod=83.824475 f_challenger=83.824475 gap=+0.000000 candidates=6 challenger_candidates=8
    |   ok   DHW combi: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[priced-stops] f_prod=88.607258 f_challenger=88.607258 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW priced-stops: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[wood-coil] f_prod=96.665572 f_challenger=96.665572 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW wood-coil: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[wood-coil-unsensed] f_prod=104.842381 f_challenger=104.842381 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW wood-coil-unsensed: the first space multi-start reaches the plan its anchored seeds reach
    |   ok   the DHW path's thermostat 0.35x seed is a start for one zone and two
    |   ok   the DHW path's guess 0.20x seed is a two-zone start only
    |   ok   every start of the DHW path's space set lies inside the DHW charge's headroom
    | 
    | 3 of 116 OPTIMALITY CHECKS FAILED
NOTE the plan names no closures, no coverage, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features.py rc=1: FAIL every humidity-aware call in optimizer.py, dhw_planner.py, thermal_model.py and coordinator.py passes a humidity, and every function taking one reads it (the seam rule, #1520)  [open seams: [('dhw_planner.py', '_ready_when_f
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py rc=1: FAIL every planner conversion, run-up, top-up, clamp, walk and committed charge is priced at both legs' level  [not reached ['_dhw_legionella_ceilings']; at another level {}]
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/entities.py rc=-9: FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_prob
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py rc=1: FAIL one|summer_negative|shoulder: no unclaimed gap above the bar (re-polish + ladder)  [re-polish 0.0057%, ladder 10.5539%, bar 0.1000%]
VERDICT: INCOMPLETE
