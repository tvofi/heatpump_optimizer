# RESULT: d2-next-reds

head=c50f3ecb67299ccdd1300d973a488c50e3c17d78
target=c50f3ecb67299ccdd1300d973a488c50e3c17d78
main=659aa761a9d82437857193287e2270798c9fe431
tree=3ba52befa2bd5366b13db16c8fb34c4d7feb45a3

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=1 (46 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py rc=0 (184 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py rc=0 (83 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py rc=1 (112 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_plan.py: NOT RUN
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
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=1: FAIL class_excess_loc 15539 > 15430 (+109)
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py rc=1: FAIL the census drives exactly the readers the AST enumerates (no reader undriven, no driver stale)  [[('thermal_model', 'combi_space_net_kw')]]
VERDICT: INCOMPLETE
