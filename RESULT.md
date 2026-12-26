# RESULT: d2-next-reds

head=c50f3ecb67299ccdd1300d973a488c50e3c17d78
target=c50f3ecb67299ccdd1300d973a488c50e3c17d78
main=659aa761a9d82437857193287e2270798c9fe431
tree=3ba52befa2bd5366b13db16c8fb34c4d7feb45a3

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=1 (46 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py rc=0 (184 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py rc=0 (83 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py rc=1 (112 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py rc=1 (136 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_plan.py rc=1 (835 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features.py rc=1 (1049 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_inputs.py rc=0 (41 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/manual_plan.py rc=0 (16 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/typing_ruler.py rc=0 (22 s, logs/009.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/doc_claims.py: NOT RUN to its end yet: running for 3 min, last line: No weather forecast available — using current conditions. Predictive optimization will be limited.
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/comment_ratchet.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --all "$PINNED": NOT RUN
mypy-1: NOT RUN
mypy-2: NOT RUN
mypy-3: NOT RUN

    FAIL class_excess_loc 15539 > 15430 (+109)
    ok   const_modules_over_50 4 <= 4
    ok   coordinator_attrs 129 <= 129
    ok   coordinator_multiassigned_attrs 96 <= 96
    FAIL module_excess_loc 20069 > 19923 (+146)
    FAIL name_kept_members 36 > 35 (+1)
    ok   seam_cut_total 402 <= 402
    ok   unloaded_package_imports 0 <= 0
    FAIL name_kept_members 36 > 35 (+1)
    ok   seam_cut_total 402 <= 402
    ok   unloaded_package_imports 0 <= 0
    
    the last lines:
    |   gain max_class_loc 6812 (budget 6817, -5; not yet recorded -- see below)
    |   ok   max_method_loc 333 <= 333
    |   gain methods_over_150 10 (budget 11, -1; not yet recorded -- see below)
    |   ok   methods_over_200 6 <= 6
    | FAIL module_excess_loc 20069 > 19923 (+146)
    | FAIL name_kept_members 36 > 35 (+1)
    |   ok   seam_cut_total 402 <= 402
    |   ok   unloaded_package_imports 0 <= 0
    | 
    | ########## 2 metric(s) IMPROVED and not yet recorded ##########
    |   metric                                 budget     measured      delta
    |   max_class_loc                            6817         6812         -5  BETTER (lower is better)
    |   methods_over_150                           11           10         -1  BETTER (lower is better)
    | 
    |   You made the tree better here, so write it down. The ratchet only
    |   guards numbers that are recorded: for everything in the gap between
    |   a budget and a better tree the gate is not loose, it is ABSENT, and
    |   the improvement can be given back without anything failing (#350).
    |   This belongs in the PR that earned it -- that is the only PR that can
    |   say what moved and why.
    | 
    |   A budget is also BREACHED above, so --record would refuse this table
    |   (#370). Settle the breach first: pay for the lines, or re-record the
    |   whole table with --allow-regression="<reason>" and put that reason in
    |   the commit message.
    | 
    | 3 STRUCTURE BUDGET(S) BREACHED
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
    FAIL the census drives exactly the readers the AST enumerates (no reader undriven, no driver stale)  [[('thermal_model', 'combi_space_net_kw')]]
    ok   every reader equals the unset option at 20 °C and moves the physical way in an 8 °C room (or is inert)
    
    -- the buffer's room follows an optional sensor, the number its fallback (R11-D12-tank-ambient-entity)
    the last lines:
    | 
    | -- R12-SEAM-plant-shape-F: the pump's outlet, the coupling and the coil on each set-up
    |   ok   D2-s1-02: a hot-water charge never lifts a combi store past the pump's outlet; null: with none entered it does
    |   ok   D2-s1-02: the store's own rating stops the charge below the buffer's
    |   ok   D2-s1-02: the combi flux moves the store exactly as the plain tank step does, at and off both limits
    |   ok   D2-s1-03: however large the flow and the offset, one step leaves the buffer no colder than the wood tank
    |   ok   D2-s1-03 null: with the buffer level with the wood tank or colder nothing crosses; a small flow stays the outlet-driven flux
    |   ok   D2-s1-04: the wood tank loses exactly the heat the coil spares the hot-water tank, and never cools past the inlet
    |   ok   D2-s1-04 null: a coil the tank can feed splits the draw as before
    |   ok   D2-s2-04: the pump never charges the buffer past its outlet, one zone or two, every store; the refused heat is booked
    |   ok   D2-s2-04: the batch twin walks the same buffer and books the same refusal, bit for bit
    |   ok   D2-s2-04 null: with no outlet entered the tank passes 55 C, bit for bit the walk of one it never reaches
    |   ok   D2-s2-04: with a fire burning the batch twin still walks the scalar step's tank
    |   ok   D2-s2-04: a wood fire still heats a shared tank past the pump's outlet, and the pump then adds nothing to it
    |   ok   D2-s2-04, joined tanks at or over the outlet: the pump never leaves the buffer colder than with it off while less crosses than it makes, nor hotter than it started
    |   ok   D2-s2-04, joined tanks: the batch twin walks the scalar step, and the pump's heat is all in the tanks or refused
    |   ok   D2-s2-04: the tank's rate and its refused heat at, under and over each ceiling
    |   ok   the outlet bound and the tank's: 0 kW over the outlet, a finite figure on a zero step
    |   ok   D2-s2-04: the hold, the top draw and the warmest settled house stop at the outlet; null: the curve
    |   ok   one zone, no valve, a light slab: the batch twin sub-steps as the scalar step does
    | 
    | -- R12-SEAM-plant-shape-F: every value of the two-zone page turns Automatic on
    |   ok   D17-s1-03: every value of the two-zone page turns Automatic on, Off still wins, and no value leaves one zone
    | 
    | -- R12-SEAM-modes-F — a failed candidate never replaces a plan that solved (D5-s4-04 leads 2, 3)
    |   ok   _better_objective keeps the solved plan on either side, and a lower solved one still wins
    |   ok   _co_optimize refuses a cheaper re-plan whose solve failed and adopts one that solved
    | Traceback (most recent call last):
    |   File "./tests/features_model.py", line 9296, in <module>
    |     _mf_arms({"both": _mf_boom}, False), _mf_arms(dict.fromkeys(("both", "operand", "unpriced"), _mf_boom)),
    |     ~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "./tests/features_model.py", line 9290, in _mf_arms
    |     shipped = _mf_opt._lowest_arm(opt, through, branch)
    |   File "./custom_components/heatpump_optimizer/optimizer.py", line 2051, in _lowest_arm
    |     _arm_state(opt, shipped.kept)
    |     ~~~~~~~~~~^^^^^^^^^^^^^^^^^^^
    |   File "./custom_components/heatpump_optimizer/optimizer.py", line 2035, in _arm_state
    |     opt._space_avail, opt._dhw_requirement = state
    |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    | ValueError: too many values to unpack (expected 2, got 3)
    the last lines:
    |   ok   #4437 (separate tank, one zone): away, a tank under the away minimum is still charged to it
    |   ok   #4437 (separate tank, one zone): away, a due legionella cycle reaches a temperature that credits it, on less energy than at home
    |   ok   #4437 (separate tank, two zones): away, a 40 C tank over a 20 C away minimum plans no hot water
    |   ok   #4437 null control (separate tank, two zones): the same house at home plans hot water
    |   ok   #4437 (separate tank, two zones): away, a tank under the away minimum is still charged to it
    |   ok   #4437 (separate tank, two zones): away, a due legionella cycle reaches a temperature that credits it, on less energy than at home
    |   ok   #4437 (combi store): away, a 40 C tank over a 20 C away minimum plans no hot water
    |   ok   #4437 null control (combi store): the same house at home plans hot water
    |   ok   #4437 (combi store): away, a tank under the away minimum is still charged to it
    |   ok   #4437 (combi store): away, a due legionella cycle reaches a temperature that credits it, on less energy than at home
    |   ok   #4437 (wood tank with coil): away, a 40 C tank over a 20 C away minimum plans no hot water
    |   ok   #4437 null control (wood tank with coil): the same house at home plans hot water
    |   ok   #4437 (wood tank with coil): away, a tank under the away minimum is still charged to it
    |   ok   #4437 (wood tank with coil): away, a due legionella cycle reaches a temperature that credits it, on less energy than at home
    |   ok   a combi store after its disinfection cycle: no step without a hot-water charge warms it over the user's 55 C limit
    |   ok   the pump's space heat stops a combi store at the user's limit, or at the pump's outlet or the buffer's maximum where that is lower; other heat passes the limit up to the buffer's maximum; a store already above it cools as it would
    |   ok   null control: a separate hot-water tank leaves the buffer its own maximum
    |   ok   a floor circuit piped straight to a store that also makes the hot water is told so, as the lower floor or as a zone group
    |   ok   null control: with a valve before the floor, a hot-water tank of its own, one zone or no hot water nothing is said
    |   ok   where the emitters need water over the user's limit the pump's space heat goes to that and no further, never over the pump's outlet or the buffer's maximum; a need under the limit moves nothing
    |   ok   small radiators that need 47.8 C water keep the rooms as warm under a hot-water limit of 40, 45 or 50 C as without one (0.94, 0.52 and 0.21 kelvin-hours a day under the minimum, each within 0.1, where a strict limit of 40 gives 1.20), and the store goes no higher than they need or the limit
    |   ok   emitters that need cooler water than the limit leave the store at the limit through the cheap night
    |   ok   at a step whose hot water asks for a disinfection cycle's 60 C the pump's space heat goes to that and no further, never over the pump's outlet; null: a need of 50 C, or none, leaves the user's limit
    |   ok   the scalar, the batched and the joint walk of a plan let the pump's space heat take a combi store over the limit of 55 C at the steps a cycle asks for it, and at no other step; null: without the request none does
    |   ok   at -8 C, where the radiators take nearly all the pump makes, a due disinfection cycle in a combi store with a limit of 55 C reaches 60 C and holds it on no more than the pump's 6 kW, missing no hot water, with one efficiency for heating and hot water; the published hour is the shipped cycle
    |   ok   every step that asks the store for more than the limit is hot water with the cycle's reason, which writes 60 C to the pump, and no other step has it
    |   ok   a cycle that waits for a cheap spell on a day at -8 C starts its run-up in time: from 50 C the store meets what every step of it asks, reaches 60 C and holds it
    |   ok   a cycle that waits for a cheap spell on a day at -8 C starts its run-up in time: from 45 C the store meets what every step of it asks, reaches 60 C and holds it
    |   ok   a plan whose cheapest steps open on an Off hour runs its due disinfection cycle where the whole hold fits: 60 C for three steps, asked of the store at no Off step, and the pump rests through the Off hour
    |   ok   with a disinfection cycle due, every plan of a combi store keeps to the mode, the user's pins, the off windows and the pump's 6 kW, and lifts the store over the limit at no step the cycle may not run at
    |   ok   a mode without hot water plans no cycle and claims none, pinned or not, and releases nothing; nor does an Off window release a step
    |   ok   a manual plan holds a cycle's time only: beside the held slots where a stretch before its deadline fits, releasing none; else it takes the fewest of them, says so in released_dhw and reaches 60 C
    |   ok   nor does heating pinned on hold a cycle back past its deadline, and beside it the cycle takes other steps
    |   ok   no step of a combi store's plan asks a 6 kW pump for more than 6 kW, heating and hot water together: at one price, pinned on for both, with a least draw, and through a disinfection cycle
    |   ok   where every third step is Off no stretch holds a cycle: none is planned, none is claimed, and nothing goes over the user's limit; the timer still runs, so it stays due
    | Traceback (most recent call last):
    |   File "./tests/features_dhw.py", line 912, in <module>
    |     _lim_pl._off_for_a_cycle(_lim_off, 2, False), _lim_pl._off_for_a_cycle(np.isin(np.arange(8), (1, 3, 5, 7)), 2, False), _lim_pl._off_for_a_cycle(np.isin(np.arange(8), (1, 3, 5, 7)), 2, True),
    |     ^^^^^^^^^^^^^^^^^^^^^^^^
    | AttributeError: module 'heatpump_optimizer.dhw_planner' has no attribute '_off_for_a_cycle'. Did you mean: 'off_for_a_cycle'?
    FAIL two floors read the zone table to the bit: comfort, demand, stored heat, slab cap and terminal cost as the older forms had them  [['0x1.0e7fffffffffbp+7', '0x1.01851eb851eb7p-1', '0x1.033897396d092p+5', '0x1.0ed78d4fdf3b6p+8', '0x1.769999999999ap+4', '0x1.4d6625d51f878p+1']]
    ok   groups stored on a house whose two-floor flag is still set take the groups' arm, their ids in order; no floors, no per-zone setpoints, and the sensor's track is the first group's
    ok   the published settlement books the groups' own shortfall, each against its own target
    ok   the breach report and the reasons read the group with the least margin over its own floor, not the first
    the last lines:
    |   ok   the published settlement books the groups' own shortfall, each against its own target
    |   ok   the breach report and the reasons read the group with the least margin over its own floor, not the first
    |   ok   one zone cut into K equal groups plans as the one: the same cost, on a mild day the same temperatures, and all its groups alike, with hot water and without
    |   ok   the mold guard holds a store room at its own target, also while away, and a group without figures at the house's floor
    |   ok   a room short of its target lifts the floor of its own group alone; a colder room in no group lifts nothing
    |   ok   a group whose rooms do not read lifts nothing and blocks no other; without the groups' temperatures the lift is gated by name
    |   ok   each group's lift stops at its own target: the room between its own night floor and night target
    |   ok   a group under its floor ramps from the floor, not from where it stands
    |   ok   the why-now drop has a row per group; a caller whose configuration names no groups solves the model's
    |   ok   away with a return inside the plan holds every group at its set-back figures before it and at its own normal ones from it on, widened and on a holiday too; without a return the setback stands to the end (null)
    |   ok   one group without figures of its own reads the house's band on both sides of the return, step by step (null)
    |   ok   each group's why-now drop is its own and ends at the return, and a degree tile moves every group's target on both sides of it
    |   ok   a solve with one group and with three says why its steps run: the weather ahead is judged at the binding group's target, and heat stored before the cold is named
    |   ok   a house with groups and a valve the plan may write solves a day with a price peak; a hold asks the warmest of the groups' floors
    |   ok   a zone group's plain start descends again at the full floor price: its descent at the lower price is not taken for it (D9-s1-01)
    |   ok   a room source in the third of three groups warms that group in the plan and no other; upper and lower are the first and the second group; both, or a group that is gone, warms every group
    |   ok   one group's plan takes a room source's heat as the house without groups does, whatever zone the source names
    |   ok   null: two floors with the source upstairs take its whole heat in the first of two columns, and plan it to the bit
    |   ok   with hot water on, a room source in the last of one, two, three and six groups warms that group and no other; behind a valve the others gain only what that group then leaves of the tank's heat
    |   ok   the plan with hot water takes the last group's source at one and at three groups
    |   ok   the day without weather holds each group's own mean of its room heat, at one, two, three and five columns
    |   ok   a group whose id is a floor's name is that group wherever it stands; both is always every group by area
    |   ok   either room source's zone reads as a stored group's id or one of the three names; a group that is not stored, and anything that is no id, is both, and a value that is no text is repaired as before
    |   ok   the house's residual reads a source in any group in full, the two-floor flag set or not; of two floors, only its part upstairs
    |   ok   two sources' heat of the last interval adds up per group, and the replay's step gives each group its own; a source not observed yet adds nothing, and one that gave none is no heat at all
    | 
    | -- R12 hotfix: a finished plan is published before anything else solves
    |   ok   the first cycle after a start publishes its plan before the pump is written, and adds no what-if
    |   ok   a later cycle publishes its plan first too, then runs one what-if; the next cycle is due one interval on
    |   ok   a refresh asked for during the solve is one cycle of its own after the plan is out: no second solve inside this one, and no what-if before it (#1754)
    |   ok   a refresh asked for during the what-if ends it, and follows
    |   ok   a what-if ends when the next cycle is due, which then waits no further interval
    |   ok   requests in a row end the what-if at once, not at its limit, and one made as that runs out is taken like any other
    |   ok   a cycle that solved nothing publishes nothing early, and no plan counts as out
    | Publishing the solved plan ahead of the pump's write skipped: an entity's own fault (first occurrence; repeats log at DEBUG)
    |   ok   an entity that raises on the published plan does not keep the pump from its write
    |   ok   no plan two intervals after a start is said once in the log, and whether the solve still runs; a published plan or a mode without plans says nothing
    |   ok   the card may say 'calculating the first plan' for as long as a first solve can run, and a start arms the warning
    | 
    | 1 of 585 FEATURE CHECKS (PLAN SEAM) FAILED
    FAIL combi flux exchange: the rounds end at the first build that repeats the plan before it, before a raised cap, and the plan that ships is the raised cap's to the bit; one still moving is published after exactly four plan builds  [builds per exchange: converging [(6, 6), (16, 0), (5, 5), (4, 4), (
    ok   two-zone combi: a 2 kW hot-water flux warms the store in the scalar walk and the batch twin alike; behind no valve the same series moves no output of either
    
    -- R10-COMBI-TANK: the combi option, seed, learners and legionella default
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
    | 1 of 6490 FEATURE CHECKS FAILED
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=1: FAIL class_excess_loc 15539 > 15430 (+109)
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py rc=1: FAIL the census drives exactly the readers the AST enumerates (no reader undriven, no driver stale)  [[('thermal_model', 'combi_space_net_kw')]]
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py rc=1: AttributeError: module 'heatpump_optimizer.dhw_planner' has no attribute '_off_for_a_cycle'. Did you mean: 'off_for_a_cycle'?
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_plan.py rc=1: FAIL two floors read the zone table to the bit: comfort, demand, stored heat, slab cap and terminal cost as the older forms had them  [['0x1.0e7fffffffffbp+7', '0x1.01851eb851eb7p-1', '0x1.033897396d092p+5', '0x1.0ed78d4fdf3
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features.py rc=1: FAIL combi flux exchange: the rounds end at the first build that repeats the plan before it, before a raised cap, and the plan that ships is the raised cap's to the bit; one still moving is published after exactly four plan build
VERDICT: INCOMPLETE
