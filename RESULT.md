# RESULT: d2-1a1ffae6-gate-4of4

head=1a1ffae66528975692628821187f5be7e50d9f2c
target=1a1ffae66528975692628821187f5be7e50d9f2c
main=659aa761a9d82437857193287e2270798c9fe431
tree=bbab5654b6d7020ab63e604602055de208552c0e

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=1 (51 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_plan.py rc=1 (782 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_actuation.py rc=0 (74 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/block_duty.py rc=0 (15 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/wood_advisor.py rc=0 (0 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/open_meteo.py rc=0 (0 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --all "$PINNED" rc=1 (307 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/edge.py rc=0 (37 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/rolling.py rc=0 (279 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/harness_headers.py rc=0 (186 s, logs/009.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/plan_view.py rc=0 (2 s, logs/010.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card.mjs: NOT RUN to its end yet: running for 3 min, last line: ok    process view valves: a diverter on hot water fills its B way and one on heating its A way, each with the common AB
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/setup_qa_render.mjs: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card_drift.mjs "$PINNED": NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/finite_boundary.py: NOT RUN

    FAIL class_excess_loc 15539 > 15430 (+109)
    ok   const_modules_over_50 4 <= 4
    ok   coordinator_attrs 129 <= 129
    ok   coordinator_multiassigned_attrs 96 <= 96
    FAIL module_excess_loc 20245 > 19923 (+322)
    ok   name_kept_members 35 <= 35
    ok   seam_cut_total 402 <= 402
    ok   unloaded_package_imports 0 <= 0
    the last lines:
    |   gain max_class_loc 6812 (budget 6817, -5; not yet recorded -- see below)
    |   ok   max_method_loc 333 <= 333
    |   gain methods_over_150 10 (budget 11, -1; not yet recorded -- see below)
    |   ok   methods_over_200 6 <= 6
    | FAIL module_excess_loc 20245 > 19923 (+322)
    |   ok   name_kept_members 35 <= 35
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
    | 2 STRUCTURE BUDGET(S) BREACHED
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
    FAIL combi: the committed build ships where the store under its own flux holds what the last round's plan held, with no step under the floor but a charge's last; refused (the slack taken away), the last round's plan ships, as it does with no ChargeRuns  [under the floor: committed 4, last round 4]
    ok   a suppression takes a committed charge whole or leaves it whole: the charge it would cut before its tail stays (no lone step under the floor), the one it covers goes, and the steps outside any charge stay suppressed; on a solve that plans no runs the mask is returned as it is, which leaves the 
    ok   the store program's grid is 0.25 K, its COP table 1 K and its margin 0.02 K, and the commit's and the combi exchange's tolerances are the planners' 0.05 K (design choices, pinned by value)
    ok   the acceptance's floor clause passes a walk exactly the tolerance under the floor and refuses the next float down
    FAIL combi: the committed build ships where its store falls exactly the slack further under the requirement than the plan the rounds settled on, and that plan ships where the slack is a float short  [(True, True, True, False, True, True); committed 0.3945956288956438 round -0.11115814018597803 slack
    ok   the store program keeps a charge that ends exactly on its charge bound (the ceiling less the margin, plus the tolerance) in its cell: on 5-minute steps a floor-level charge onto step 0's bound starts the plan at step 0, where the fill to the ceiling sits under the floor; a ceiling one float low
    ok   the store program's ceiling is the higher of the maximum and the uncommitted plan's own walk: a plan charging steps 0-2 at the run power past a 55 degC maximum ships exactly that plan
    ok   commit_charges ships the plan given, unwalked and with the store program unasked, for a store with no capacity and for a plan that charges nowhere; the same rig with a plan that charges walks it and asks
    FAIL the branched solve scores the operand and the unpriced arm exactly as each runs alone, descends once from the first call's starts, one descent and its result per single-arm stage call, and ships the winning arm's availability and hot-water requirement (R11-SEAM-solver-coopt)  [scored [1017.5384
    ok   each descent arm starts from the solve's entry availability, requirement and combi hot-water fraction, the lowest ships with its own, and an unbranched solve runs the both arm alone (R11-SEAM-solver-coopt, R11-SEAM-combi-split)
    ok   the all-off arm ships, with its own state, only where it scores lower than every descended arm by more than the 1e-9 tie margin; a tie ships the descended plan (D0-s3-02)
    FAIL a branched combi solve keeps the shipped arm's hot-water fraction, not the last arm's, and publishes the last solve's (R11-SEAM-combi-split)  [[(True, [0.08924671371333562], 0.08924671371333562, [0.08162787904058096, 0.08964147384906757, 0.08924671371333562, 0.08964147384906757]), (True, [0.093
    FAIL a branched combi solve keeps the shipped arm's hot-water fraction, not the last arm's, and publishes the last solve's (R11-SEAM-combi-split)  [[(True, [0.08924671371333562], 0.08924671371333562, [0.08162787904058096, 0.08964147384906757, 0.08924671371333562, 0.08964147384906757]), (True, [0.093
    ok   a branched first solve publishes at most the same solve unbranched, and only the first solve branches (R11-SEAM-solver-coopt; Bankaifan, pull request 3529)
    ok   a first solve under a space-power cap that does not throttle still branches over the descent arms and publishes at most each arm run alone (R11-SEAM-solver-coopt; Bankaifan, pull request 3529)
    ok   no solve branches over the descent arms under a manual pin, a throttled cap, no priced stop or no priced start, and each ships today's plan bit for bit (R11-SEAM-solver-coopt)
    FAIL clamped caps V3: a repaired buffer cap is 0 or at least p_min, and the plan stays under it, none in (0, p_min)  [sub-floor repaired=0 over-repair=10 sub=0]
    ok   clamped caps V3: the row reaches the repair's zeroing (not vacuous)
    ok   clamped caps V4: at p_min 1.2 the same throttled buffer repair zeroes no cap (null row)
    ok   clamped caps L1: no anti-legionella cycle is placed when every step is capped under p_min; L0 places it uncapped
    FAIL combi store at 0 C: the published plan is the candidate that misses least of its hot-water requirement, as it is priced (null: unpriced, the hold candidate that misses more ships)  [calls [62624.659] published [] unpriced [887362.4632305654]]
    ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, no buffer)
    ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, 750 l buffer behind a valve)
    ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (combi enabled, no buffer)
    FAIL R12 #4450: a zone over the ceiling pays what the same zone under the floor pays, scalar and batch  [{'one zone, upper, 0.001 K': ((0.00010000000000024442, 0.5005001250000006), (0.04020000000004937, 0.5005001250000006), (0.00010000000000024442, 0.5005001250000006)), 'one zone, upper, 0.5 K': ((2
    ok   R12 #4450 null: at the bounds nothing is charged
    ok   a zone's pull is quadratic in its deviation
    ok   R12 #4586: smart_write without a write entity keeps its mode and plans no hold; null: with one it plans it
    FAIL R12 #4590: a priced duty switch's arms never run the same descent twice  [8 descents, 5 distinct]
    ok   R12 #4590 null: with no stop priced nothing branches and nothing repeats
    FAIL R12 #4590: the plan is the one the repeated descents ship, to the bit  [0 descents without the memo, 8 with]
    
    FAIL R12 #4590: the plan is the one the repeated descents ship, to the bit  [0 descents without the memo, 8 with]
    
    -- R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies
    No weather forecast available — using current conditions. Predictive optimization will be limited.
    the last lines:
    |   ok   D9-s2-01: the schedule ends with its shortest series, and a plan shorter than its steps raises nowhere
    |   ok   D9-s2-01: the diagnostics count the plan's steps for each channel, and none before a plan
    |   ok   D9-s2-01: before a plan the four row lists are empty
    |   ok   loading the published plan loads neither Home Assistant, the coordinator, the accuracy record nor the solver; loading the solver is seen by the same reading
    | 
    | -- R12-SEAM-solver-tank-credit: a tank's heat is priced over its span, the reference opens settled
    |   ok   a price spread that pays for storage still charges a valved house's tank, and a flat price does not
    |   ok   where a two-floor reference opens moves the published saving and no start or step of the plan (hot water False)
    |   ok   where a two-floor reference opens moves the published saving and no start or step of the plan (hot water True)
    |   ok   a two-floor held state reads the first step's weather alone, a quarter hour by default, its room the floors' area mean
    |   ok   a held-start solve of a two-floor house starts from its settled floors
    |   ok   null: a one-zone house, and a two-floor house needing no heat, hold the level state bit for bit
    |   ok   a two-floor house needing under a kilowatt still opens settled
    |   ok   the hot-water tank settles at what charging it cost, a credit and a charge alike
    |   ok   the buffer settles over its span up to its cap, between whole degrees too
    |   ok   null: a tank too small to plan around keeps the COP of its cap
    |   ok   the span price is the integral of 1 / COP: exact where 1 / COP is linear, signed, zero on no span
    | 
    | -- R12-SEAM-solver-tank-credit: a combi store serves the hot water wherever a plan can
    |   ok   a serving arm runs from the entry state and the shipped plan on a combi store that misses any hot water, a second that solves again from the first, shipped or not, only where a miss is left; the lowest ships and leaves its state
    |   ok   no serving arm runs where a circuit drinks the store's water around the valve, whatever the plan misses
    |   ok   on a combi store heating keeps what hot water leaves the pump, and a capped step what it leaves the cap, never less for a heating ceiling the cap repair lowered; null: a pair within them stands
    |   ok   the space solve's shortfall is every kelvin under the requirement at the ranking's price, no dead band; the initial tank and a warmer step pay nothing; none asked, none priced
    |   ok   the flux exchange takes the round that misses least, the entry plan among them and the latest on a tie, with its state; the committed plan ships only where it misses no more and holds the slack
    |   ok   the continuation moves every two-floor start over corners 0.1 K wide, leaves them sharp and hands on the lowest two; null: a one-floor start stands
    |   ok   the serving arm runs after the ordinary arms, from their plan, and then solves again from its own
    |   ok   a plan pays for the hold a combi store's cycle is credited on as for the cycle; null: a tank of its own is asked for no hold
    |   ok   a second served arm asked from the plan the first served takes the first's own solve and one more, from another start both; the plan is the same to the bit
    |   ok   a combi store's plan serves the hot water in every cell where a plan can, the pump's outlet limit entered or not
    | Traceback (most recent call last):
    |   File "./tests/features_plan.py", line 11063, in <module>
    |     all(_cbs_late(r) < 0.05 and r.objective_value < _cbs_most[c] and r.predicted_cost < 31.0 and r.dhw_breach_cost == 0.0
    |     ^^^
    |   File "./tests/features_plan.py", line 11063, in <genexpr>
    |     all(_cbs_late(r) < 0.05 and r.objective_value < _cbs_most[c] and r.predicted_cost < 31.0 and r.dhw_breach_cost == 0.0
    |         ~~~~~~~~~^^^
    |   File "./tests/features_plan.py", line 11047, in _cbs_late
    |     return float(np.sum(res.power_schedule[np.flatnonzero(np.asarray(res.dhw_power_schedule) > 1e-6)[-1] + 1:]) / 4)
    |                                            ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^
    | IndexError: index -1 is out of bounds for axis 0 with size 0
    the last lines:
    |   3. do NOT re-add this fixture's claim -- it cannot make the drift
    |      real where it was absent, and only re-fails the gate. Count the
    |      recorded instances with `python3 tests/issue996_count.py`.
    | 
    | RUNNER-CONDITIONAL CANDIDATE (#996 class): this branch's own
    | claim for summer_dhw_only matched nothing the capture found against 659aa761a9d82437857193287e2270798c9fe431.
    | If a dev box showed drift for it, that drift is BLAS-build-conditional,
    | not a property of the diff (issue #996). DECISION TREE, pre-agreed:
    |   1. remove the claim -- the runner is the judge of record. If the
    |      drift has ONE direction on every host and only the SET of
    |      fixtures it lands on varies, claim its shape instead: one
    |      `shape: <leaf paths> <from> -> <to>` line
    |      (claim-files.md), which holds whichever fixtures move;
    |   2. post the instance on issue #996 with BOTH captures' numbers
    |      (the dev box's and the runner's), one marker line per
    |      instance, at column 0: 996-instance:
    |      <scenario> -- <numbers>;
    |   3. do NOT re-add this fixture's claim -- it cannot make the drift
    |      real where it was absent, and only re-fails the gate. Count the
    |      recorded instances with `python3 tests/issue996_count.py`.
    | 
    | 13 STALE CLAIM(S) vs 659aa761a9d82437857193287e2270798c9fe431
    | Nothing drifted for these -- they are entries in
    | tests/golden/claimed_drift.txt that matched no scenario:
    |   away_setback: deferred_energy_cost down (30.540 -> 29.526): #4450
    |   config_flow: the setup and options pages of R12-SEAM-config-flow-input, as listed above
    |   cool_rainy_summer: one slab temperature by 1e-6: #4450
    |   coord_all_features: data/schedule and data/dhw_schedule (both []) leave, data/horizon ({}) enters: the payload carries each planned step once (D9-s2-01)
    |   coord_dhw: data/schedule and data/dhw_schedule (both []) leave, data/horizon ({}) enters: the payload carries each planned step once (D9-s2-01)
    |   coord_grid_fee: data/schedule and data/dhw_schedule (both []) leave, data/horizon ({}) enters: the payload carries each planned step once (D9-s2-01)
    |   coord_minimal: data/schedule and data/dhw_schedule (both []) leave, data/horizon ({}) enters: the payload carries each planned step once (D9-s2-01)
    |   coord_pv_forecast_sensor: data/schedule and data/dhw_schedule (both []) leave, data/horizon ({}) enters: the payload carries each planned step once (D9-s2-01)
    |   coord_two_zone: data/schedule and data/dhw_schedule (both []) leave, data/horizon ({}) enters: the payload carries each planned step once (D9-s2-01)
    |   dhw_cold_tank: deferred_energy_cost up (32.862 -> 32.877): #4450
    |   horizon_48h: deferred_energy_cost up (32.608 -> 32.779): #4450
    |   start_above_band: deferred_energy_cost up (44.883 -> 46.006): #4450
    |   summer_dhw_only: A: savings_percentage 5.881915->13.965207, predicted_savings 0.138044->0.327752, deferred_energy_cost 1.375384->1.185675; C: dhw_heating_cost 0.833493->0.833564
    | A claim nothing uses would silently excuse the next
    | accidental drift, so it fails. Delete these lines; the
    | behaviour they describe is already gone or never came.
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=1: FAIL class_excess_loc 15539 > 15430 (+109)
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_plan.py rc=1: FAIL combi: the committed build ships where the store under its own flux holds what the last round's plan held, with no step under the floor but a charge's last; refused (the slack taken away), the last round's plan ships, a
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --all "$PINNED" rc=1: behaviour they describe is already gone or never came.
VERDICT: INCOMPLETE
