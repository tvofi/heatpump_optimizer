# RESULT: batchc-f1745e2e-r-gate

head=f1745e2e5111b3aaf3c76e79d2b21185f9ddddc5
target=f1745e2e5111b3aaf3c76e79d2b21185f9ddddc5
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
tree=2d1474d144275d38e5e004a97302be55955624cb

fold_ledger check rc=0 (2 s, logs/000.log)
wave-script: Restore the check source from the base commit rc=0 (0 s, logs/001.log)
wave-script: Drive the wave script's branching rc=0 (0 s, logs/002.log)
wave-script: Refuse two readers of one concept that disagree rc=0 (35 s, logs/003.log)
wave-script: Show the agreement lane refusing each shape it exists to refuse rc=0 (1 s, logs/004.log)
wave-script: Check the bug-class register against the rounds in the tree rc=0 (2 s, logs/005.log)
closure no-copies rc=0 (16 s, logs/006.log)
policy_lint rc=0 (96 s, logs/007.log)
structure rc=1 (80 s, logs/008.log)
class_ratchet rc=0 (131 s, logs/009.log)
run.sh: NOT RUN to its end yet: running for 3 min, last line: [14:30:27] start  python3 tests/backtest.py
features: NOT RUN
features_actuation: NOT RUN
features_cycle: NOT RUN
features_dhw: NOT RUN
features_inputs: NOT RUN
features_model: NOT RUN
features_plan: NOT RUN
features_surface: NOT RUN
entities: NOT RUN
guard_pins: NOT RUN
wave-script rc=0 (5 of 5 steps)

    FAIL class_excess_loc 15642 > 15640 (+2)
    ok   const_modules_over_50 4 <= 4
    ok   coordinator_attrs 129 <= 129
    ok   coordinator_multiassigned_attrs 96 <= 96
    FAIL functions_cc_over_15 24 > 23 (+1)
    ok   functions_cc_over_25 6 <= 6
    ok   import_cycle_modules 0 <= 0
    ok   in_function_copies 4 <= 4
    FAIL max_class_loc 6880 > 6879 (+1)
    ok   max_method_loc 340 <= 340
    ok   methods_over_150 12 <= 12
    ok   methods_over_200 6 <= 6
    FAIL module_excess_loc 20372 > 20370 (+2)
    ok   name_kept_members 35 <= 35
    ok   seam_cut_total 404 <= 404
    ok   unloaded_package_imports 0 <= 0
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: structure rc=1: FAIL class_excess_loc 15642 > 15640 (+2)
VERDICT: INCOMPLETE
