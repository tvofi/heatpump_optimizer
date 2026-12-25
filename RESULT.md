# RESULT: d2-1a1ffae6-gate-4of4

head=1a1ffae66528975692628821187f5be7e50d9f2c
target=1a1ffae66528975692628821187f5be7e50d9f2c
main=659aa761a9d82437857193287e2270798c9fe431
tree=bbab5654b6d7020ab63e604602055de208552c0e

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=1 (51 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_plan.py: NOT RUN to its end yet: running for 12 min, last line: ok   a second served arm asked from the plan the first served takes the first's own solve and one more, from another start both; the plan is the same to the bit
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_actuation.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/block_duty.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/wood_advisor.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/open_meteo.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --all "$PINNED": NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/edge.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/rolling.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/harness_headers.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/plan_view.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card.mjs: NOT RUN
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
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=1: FAIL class_excess_loc 15539 > 15430 (+109)
VERDICT: INCOMPLETE
