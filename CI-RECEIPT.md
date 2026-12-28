PR: #4963
Head: 84d5833db0cb7cd01cb2701d825f99753f93cc40
Status: PASS
Checks: prepr.sh --self-test, closure.py selftest, closure.py no-copies, structure.py, selftest_wiring.py --check, selftest_scope.py static, policy_lint.mjs --budgets, brief_lint.mjs

| Check | Command | Exit | Summary |
|---|---|---:|---|
| 01-prepr-selftest | `bash tools/pr/prepr.sh --self-test` | 0 | 632 passed, 0 failed |
| 02-closure-selftest | `python3 -I tests/closure.py selftest` | 0 | ALL 137 closure shrink pins PASSED |
| 03-closure-no-copies | `python3 -I tests/closure.py no-copies` | 0 | closure: no test file defines a symbol production also defines |
| 04-structure | `python3 -I tests/structure.py` | 0 | STRUCTURE RATCHET PASSED |
| 05-selftest-wiring | `python3 -I tools/audit/seat/selftest_wiring.py --check` | 0 | 184 self-testing, 184 wired, 0 unwired; 5 controls with run lines; 0 index gaps |
| 06-selftest-scope-static | `python3 -I tools/ci/selftest_scope.py static` | 0 | 145 gated step(s), 0 problem(s) |
| 07-policy-lint-budgets | `node tools/policy/policy_lint.mjs --budgets` | 0 | all per-file and aggregate caps within budget |
| 08-brief-lint | `node tools/policy/brief_lint.mjs` | 0 | TOTAL: 0 error(s) across 43 file(s); CARRY, CONTROL, LEGACY-CONTROL, LEGACY-LISTED-CLEAN, TREEREV, PLAYBOOK, REPIN ok |
