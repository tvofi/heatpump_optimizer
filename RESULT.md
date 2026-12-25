# RESULT: d2-1a1ffae6-gate-3of4

head=1a1ffae66528975692628821187f5be7e50d9f2c
target=1a1ffae66528975692628821187f5be7e50d9f2c
main=659aa761a9d82437857193287e2270798c9fe431
tree=bbab5654b6d7020ab63e604602055de208552c0e

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features.py rc=1 (989 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py rc=1 (249 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/entities.py: NOT RUN to its end yet: running for 3 min, last line: ok   tools/audit/seat/roster_lib.py --self-test passes: the newest roster, the override, the loud refusal
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/md_tables.mjs: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/cycle_lane.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/manual_plan.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/debug_collect.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/deployment_shape.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/validate.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py: NOT RUN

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
NOTE the plan names no closures, no coverage, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features.py rc=1: FAIL every humidity-aware call in optimizer.py, dhw_planner.py, thermal_model.py and coordinator.py passes a humidity, and every function taking one reads it (the seam rule, #1520)  [open seams: [('dhw_planner.py', '_ready_when_f
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py rc=1: FAIL every planner conversion, run-up, top-up, clamp, walk and committed charge is priced at both legs' level  [not reached ['_dhw_legionella_ceilings']; at another level {}]
VERDICT: INCOMPLETE
