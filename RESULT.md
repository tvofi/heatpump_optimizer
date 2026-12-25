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
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_plan.py: NOT RUN to its end yet: running for 3 min, last line: ok   clamped caps K1 (combi DHW store): space + DHW stay under the cap at every step, none in (0, p_min), the breach is reported
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_inputs.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/manual_plan.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/typing_ruler.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/doc_claims.py: NOT RUN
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
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=1: FAIL class_excess_loc 15539 > 15430 (+109)
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py rc=1: FAIL the census drives exactly the readers the AST enumerates (no reader undriven, no driver stale)  [[('thermal_model', 'combi_space_net_kw')]]
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py rc=1: AttributeError: module 'heatpump_optimizer.dhw_planner' has no attribute '_off_for_a_cycle'. Did you mean: 'off_for_a_cycle'?
VERDICT: INCOMPLETE
