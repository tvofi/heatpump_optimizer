PR: #4961
Head: 483b4932dacebc0409d24063dca70b67be042990
Status: PASS
Checks: tests/structure.py, tests/closure.py no-copies, tests/guard_pins.py, tests/features_inputs.py, tools/audit/seat/finder_overlap.py --self-test, tools/audit/seat/selftest_absorb.py --self-test, tools/audit/seat/merge_pr.sh --self-test, node tools/policy/policy_lint.mjs, node tools/policy/policy_lint.mjs --budgets, node tools/policy/brief_lint.mjs, node tools/policy/rules_sync.mjs --check, tools/audit/fold_ledger.py check
Main: 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af
Gate-Status: PASS
Gate-Checks: tests/structure.py, tests/closure.py no-copies, tests/guard_pins.py, tests/features_inputs.py, tools/audit/seat/finder_overlap.py --self-test, tools/audit/seat/selftest_absorb.py --self-test, tools/audit/seat/merge_pr.sh --self-test, node tools/policy/policy_lint.mjs, node tools/policy/policy_lint.mjs --budgets, node tools/policy/brief_lint.mjs, node tools/policy/rules_sync.mjs --check, tools/audit/fold_ledger.py check

## Stand-In Scoped CI Receipt (PR #4961 r5)

- Branch: `refs/heads/handoff/r12-pr4961-r5`
- Head: `483b4932dacebc0409d24063dca70b67be042990`
- Base: `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af` (`origin/main`, merge-base `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`)
- Generated: `2026-12-28T17:13:58Z`
- Verdict: `PASS` (12 of 12 checks passed, 0 failed, 1675s total)

## Check Results

| Check | Command | Exit Code | Elapsed | Verbatim Summary |
|---|---|---|---|---|
| `tests/structure.py` | `python3 -I tests/structure.py` | `0` | `223s` | STRUCTURE RATCHET PASSED (115 counting rules hold; class_excess_loc 15335<=15335, const_modules_over_50 4<=4, coordinator_attrs 123<=123, coordinator_module_reach 12<=12, coordinator_multiassigned_attrs 89<=89, coordinator_private_reach 0<=0, dead_class_constants 4<=4, dead_methods 0<=0, dead_nested_functions 0<=0, dead_top_level_symbols 0<=0, duplication_copies 1<=1, functions_cc_over_15 23<=23, functions_cc_over_25 6<=6, import_cycle_modules 0<=0, in_function_copies 2<=2, inherited_excess_loc 765<=765, max_cc 44<=44, max_class_loc 6558<=6558, max_method_loc 333<=333, methods_over_150 11<=11, methods_over_200 6<=6, module_excess_loc 19640<=19640, name_kept_members 34<=34, seam_cut_total 398<=398, unloaded_package_imports 0<=0) |
| `tests/closure.py no-copies` | `python3 -I tests/closure.py no-copies` | `0` | `46s` | closure: no test file defines a symbol production also defines |
| `tests/guard_pins.py` | `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` | `0` | `87s` | ALL 661 GUARD PIN CHECKS PASSED |
| `tests/features_inputs.py` | `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` | `0` | `432s` | ALL 392 FEATURE CHECKS (inputs) PASSED |
| `tools/audit/seat/finder_overlap.py --self-test` | `python3 -I tools/audit/seat/finder_overlap.py --self-test` | `0` | `32s` | finder_overlap self-test: ok (with mutants) |
| `tools/audit/seat/selftest_absorb.py --self-test` | `python3 -I tools/audit/seat/selftest_absorb.py --self-test` | `0` | `23s` | selftest_absorb self-test: 124 checks, 0 failed |
| `tools/audit/seat/merge_pr.sh --self-test` | `bash tools/audit/seat/merge_pr.sh --self-test` | `0` | `133s` | merge_pr self-test: 61 checks, 0 failed |
| `node tools/policy/policy_lint.mjs` | `node tools/policy/policy_lint.mjs` | `0` | `198s` | TOTAL: 0 error(s) across 58 policy file(s); KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s); FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/ |
| `node tools/policy/policy_lint.mjs --budgets` | `node tools/policy/policy_lint.mjs --budgets` | `0` | `1s` | always-loaded: ~3595 tokens (cap 3349 +band 500 = 3849); corpus: ~71156 (cap 71488 +band 500 = 71988); role fixer ~6247 (cap 5852 +band 500 = 6352); role record ~7128 (cap 7405 +band 500 = 7905); role policy ~9858 (cap 9958 +band 500 = 10458) |
| `node tools/policy/brief_lint.mjs` | `node tools/policy/brief_lint.mjs` | `0` | `496s` | CARRY: 41 carry file(s); TOTAL: 0 error(s) across 42 file(s); CARRY ok, CONTROL ok, LEGACY-CONTROL ok, LEGACY-LISTED-CLEAN ok, TREEREV ok, PLAYBOOK ok, REPIN ok |
| `node tools/policy/rules_sync.mjs --check` | `node tools/policy/rules_sync.mjs --check` | `0` | `0s` | RULES-SYNC ok: every generated rule is the generated form of its source |
| `tools/audit/fold_ledger.py check` | `python3 -I tools/audit/fold_ledger.py check` | `0` | `4s` | fold_ledger: 88 classes, 1232 instances, 336 in-tree judge survivors (rounds [8, 10, 11]), 201 rca entries; fold_ledger: 0 violation(s) |
