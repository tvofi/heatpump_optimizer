# RESULT: ciproxy-g2g1-a5b49561-gate1

head=a5b4956115a9a399e00bf0a157b2f22779569653
target=a5b4956115a9a399e00bf0a157b2f22779569653
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=b811721390a188de171cc045ac4ceb5e776e0a92

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --claims-only "$PINNED" rc=0 (0 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=2 (40 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py rc=0 (157 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_cycle.py rc=0 (6 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/block_duty.py rc=0 (17 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/wood_advisor.py rc=0 (0 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/open_meteo.py rc=0 (0 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --all "$PINNED" rc=1 (422 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/edge.py rc=0 (50 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/rolling.py rc=0 (329 s, logs/009.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/harness_headers.py: NOT RUN to its end yet: running for 3 min, last line: ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py header names at least one EXPECTED RESULT
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/finite_boundary.py: NOT RUN

    the last lines:
    |   ok   dead_nested_functions 0 <= 0
    |   ok   dead_top_level_symbols 0 <= 0
    |   ok   duplication_copies 0 <= 0
    |   ok   functions_cc_over_15 23 <= 23
    |   ok   functions_cc_over_25 6 <= 6
    |   ok   import_cycle_modules 0 <= 0
    |   ok   in_function_copies 0 <= 0
    |   ok   inherited_excess_loc 756 <= 756
    |   ok   max_cc 44 <= 44
    |   ok   max_class_loc 5460 <= 5460
    |   ok   max_method_loc 333 <= 333
    |   ok   methods_over_150 9 <= 9
    |   ok   methods_over_200 4 <= 4
    |   gain module_excess_loc 17903 (budget 17904, -1; not yet recorded -- see below)
    |   ok   name_kept_members 33 <= 33
    |   ok   seam_cut_total 306 <= 306
    |   ok   unloaded_package_imports 0 <= 0
    | 
    | ########## 2 metric(s) IMPROVED and not yet recorded ##########
    |   metric                                 budget     measured      delta
    |   class_excess_loc                        14728        14725         -3  BETTER (lower is better)
    |   module_excess_loc                       17904        17903         -1  BETTER (lower is better)
    | 
    |   You made the tree better here, so write it down. The ratchet only
    |   guards numbers that are recorded: for everything in the gap between
    |   a budget and a better tree the gate is not loose, it is ABSENT, and
    |   the improvement can be given back without anything failing (#350).
    |   This belongs in the PR that earned it -- that is the only PR that can
    |   say what moved and why.
    | 
    |   Run this, and commit the result with this change:
    | 
    |       python3 tests/structure.py --record
    | 
    |   Then say in the COMMIT message which rows moved and why -- the
    |   history of main keeps a commit message, never a PR body.
    | 
    | 2 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED
    | Nothing here is a violation. Run the command above, commit the
    | table with this change, and say in the commit which rows moved.
    the last lines:
    |          wood_two_tank.buffer_temp_trajectory[6]: 50.306193 vs 50.299361
    |          wood_two_tank.buffer_temp_trajectory[7]: 52.435318 vs 51.523659
    |          wood_two_tank.buffer_temp_trajectory[8]: 53.984468 vs 53.959826
    |          wood_two_tank.buffer_temp_trajectory[9]: 55.021694 vs 54.395912
    |          wood_two_tank.buffer_temp_trajectory[10]: 55.611302 vs 54.346888
    |   MAY-DRIFT wood_two_tank_smart_write: 654 leaves moved (machine-sensitive; the DHW plan can reach it, per local optimum)
    |          wood_two_tank_smart_write.buffer_temp_trajectory[1]: 35.447068 vs 35.4468
    |          wood_two_tank_smart_write.buffer_temp_trajectory[2]: 38.831368 vs 38.831118
    |          wood_two_tank_smart_write.buffer_temp_trajectory[3]: 41.978385 vs 41.978148
    |          wood_two_tank_smart_write.buffer_temp_trajectory[4]: 44.928686 vs 44.929309
    |          wood_two_tank_smart_write.buffer_temp_trajectory[5]: 47.712147 vs 47.712986
    |          wood_two_tank_smart_write.buffer_temp_trajectory[6]: 50.351684 vs 50.352294
    |          wood_two_tank_smart_write.buffer_temp_trajectory[7]: 52.865134 vs 52.865142
    |          wood_two_tank_smart_write.buffer_temp_trajectory[8]: 55.266689 vs 55.26578
    |          wood_two_tank_smart_write.buffer_temp_trajectory[9]: 57.5679 vs 57.565798
    |          wood_two_tank_smart_write.buffer_temp_trajectory[10]: 59.778343 vs 59.715934
    | 
    | 10 MAY-DRIFT SCENARIO(S) MOVED, plan only
    | These fixtures are non-reproducible across BLAS builds; only
    | diffs outside MAY_DRIFT_JUDGED_KEYS are exempt. Plan drift
    | is printed rather than judged:
    |   everything_on: #1207 keep-gate (2e-2 -> 2e-5), owner
    |   shoulder_two_zone: #1208 polish-every-candidate, third name
    |   tariff_plus_two_zone: #1207 keep-gate (2e-2 -> 2e-5),
    |   valve_storage: #1207 keep-gate (2e-2 -> 2e-5), widened to
    |   valve_storage_smart_write: machine-sensitive; the DHW plan can reach it, per local optimum
    |   valve_upper_direct_slab: machine-sensitive; the DHW plan can reach it, per local optimum
    |   winter_two_zone_dhw: #1207 keep-gate (2e-2 -> 2e-5), owner
    |   wood_coil: machine-sensitive; the DHW plan can reach it, per local optimum
    |   wood_two_tank: machine-sensitive; the DHW plan can reach it, per local optimum
    |   wood_two_tank_smart_write: machine-sensitive; the DHW plan can reach it, per local optimum
    | Read the leaf diffs above. Never re-record them on a
    | machine where golden.py already reports them as DIFF.
    | 
    | 2 UNCLAIMED DRIFT(S) vs 5f85c2f1743fcf3e5db7ce83e10010721040c5d1
    | This branch moved scenarios the baseline does not move in
    | this environment: a regression, or a change that must be
    | claimed in tests/golden/claimed_drift.txt and justified in
    | the PR. Never re-record the five sensitive fixtures on a
    | machine where golden.py already reports them as DIFF.
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=2: table with this change, and say in the commit which rows moved.
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --all "$PINNED" rc=1: machine where golden.py already reports them as DIFF.
VERDICT: INCOMPLETE
