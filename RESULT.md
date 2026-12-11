head=37293114e6f9b5f1bdb9c39e5a074c34bc9862f3
target=37293114e6f9b5f1bdb9c39e5a074c34bc9862f3
main=faedc1c7cf8d660f5900faee71f22c4015e18f80
merged-tree=24fd05569b794966ea978a09f5cef15a1105a37c
run.sh rc=1 MODE: SCOPED -- 31 script(s) run, 10 scoped out.
selftests rc=0 selftest_scope.py select chose 43 steps (MODE: SCOPED), each run as governance.yml's run text; 5 detached rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Only failing script: tests/entities.py (4 of 3073 ENTITY CHECKS FAILED), all in the tests/features.py freeze check:
  tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records (+3 null-control lines naming the same).
Likely NOT caused by the PR: it does not touch tests/features.py or its budgets file; at origin/main (faedc1c7) features.py is 106245 lines vs recorded 106244, and the merged tree carries main's values unchanged. The red probably reproduces on main.
owed-reds listed: tests / coverage-ratchet, fast (3.14), mutation, typing, validate-hacs (print only).

--- entities.py failure lines (run.sh log) ---
  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or rai
  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a
  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a 
4 of 3073 ENTITY CHECKS FAILED
>>> FAILED: python3 tests/entities.py
