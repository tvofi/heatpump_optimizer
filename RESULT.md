head=40001a6a1e24958ea8f2417f26c32b31ccc157d6
target=40001a6a1e24958ea8f2417f26c32b31ccc157d6
main=9fcab2c0e8157314b64b189c7b084859d300a86b
merged-tree=56155f8dca1b5c8c8e099665641f7f48c3af2934
run.sh rc=1 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 selftest_scope.py select -> MODE: SCOPED -- 46 step(s) run; all 46 selected steps + launch + unread ran rc=0 (emulated runner; regret-oracle used venv python3)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Only failing script: tests/entities.py ("4 of 3073 ENTITY CHECKS FAILED"). The PR does not touch tests/features.py; the merged tree's tests/features.py has 106245 lines and origin/main's has the count printed in the seat's check (see below), against the budget in tests/features_frozen_budgets.json. The four FAIL lines are the freeze check plus three null controls that embed the same message.
main features.py lines: 106245; budget:  "lines": 106244,

owed-reds (print only):
arch-score / arch-score
budget-raise-gate / budget-raise-gate
codeql / Analyze (actions)
codeql / Analyze (javascript-typescript)
codeql / Analyze (python)
gate
governance / env-matrix
governance / policy-docs
governance / wave-script
hassfest / hassfest
pr-contract / pr-contract
tests / arch-instrument
tests / briefs
tests / browser
tests / closure-scope
tests / closures
tests / coverage
tests / coverage-ratchet
tests / fast (3.14)
tests / mutation
tests / typing
validate / validate-hacs

--- last 60 lines of run.log tail excerpt (entities failure) ---
14060:  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
14064:  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` thr
14065:  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, 
14067:  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, o
>>> FAILED: python3 tests/entities.py
1 TEST SCRIPT(S) FAILED
