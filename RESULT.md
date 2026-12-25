# RESULT: d2-next-reds

head=c50f3ecb67299ccdd1300d973a488c50e3c17d78
target=c50f3ecb67299ccdd1300d973a488c50e3c17d78
main=659aa761a9d82437857193287e2270798c9fe431
tree=3ba52befa2bd5366b13db16c8fb34c4d7feb45a3

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=1 (46 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py: NOT RUN to its end yet: running for 3 min, last line: ok   DHW priced-stops: the first space multi-start reaches the plan its anchored seeds reach
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py: NOT RUN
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
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=1: FAIL class_excess_loc 15539 > 15430 (+109)
VERDICT: INCOMPLETE
