# RESULT: ciproxy-brc-820242c6-gate1

head=820242c65bb0f6e8631a0d9b985768e3d2442776
target=820242c65bb0f6e8631a0d9b985768e3d2442776
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=541474eda5339147295584fd79615d2a54bb2380

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=1 (41 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/class_ratchet.py rc=0 (85 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_actuation.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/setup_check.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/doc_claims.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/config_flow_steps.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/manual_plan.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/guard_pins.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --all "$PINNED": NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/edge.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/frontend.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card_drift.mjs "$PINNED": NOT RUN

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
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=1: FAIL recorded_at 1c4141bbcb26 is not an ancestor of origin/main;
VERDICT: INCOMPLETE
