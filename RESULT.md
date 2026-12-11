head=716a96c053dd724e03fd86e3c9c951366815fe0c
target=716a96c053dd724e03fd86e3c9c951366815fe0c
main=faedc1c7cf8d660f5900faee71f22c4015e18f80
merged-tree=e417ddc437b0907f6c04d747306bae216adbe630
run.sh rc=1 MODE: SCOPED -- 31 script(s) run, 10 scoped out.
selftests rc=0 82 gated steps selected by selftest_scope.py (MODE: SCOPED -- 82 step(s) run), all OK, run untraced via selftest_step.sh
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

owed-reds rc=0 (print only; log: see below)
Failed scripts: tests/entities.py, tests/harness_headers.py
Notes (seat's reading, not a re-check):
- entities.py: the one real FAIL is 'features.py keeps the freeze': tests/features.py has 106245 lines vs 106244 in tests/features_frozen_budgets.json. origin/main itself has 106245 lines and budget 106244, so this is inherited from main (the 3 null-control FAILs repeat the same message). The a3/a4 FAIL lines in the log are the suite's own negative-control output.
- harness_headers.py: 'executed harnesses leave their committed output byte-identical' fails: dev/audit/rounds/round4/D6/claims.json/.md change 111 -> 112 links (C108). The PR edits docs/setup.md and docs/configuration.md; main's committed claims do not say 112.
- Environment: container restarted twice during the run; run.sh and the self-tests were restarted from scratch each time. Reported results are from the last complete run.

---- entities.py tail ----
  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', "seam: tests/features_model.py holds span 'planted dhw span', whose home is tests/features_dhw.py"] ['lines: tests/features.py has 106245 lines, above the 106244
  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:4469 binds _PaCoord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from test
  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:4474 binds _t2_coord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from test

4 of 3073 ENTITY CHECKS FAILED

---- harness_headers.py tail ----
  dev/audit/rounds/round4/D9/h9_batch_cost_loop.py: cpu=4.5s of the 60s bound
  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]

1 of 112 HARNESS HEADER CHECKS FAILED

---- owed-reds ----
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
