head=0954f0664a49f5f31d1e17ea992c5b6515b2bf5f
target=0954f0664a49f5f31d1e17ea992c5b6515b2bf5f
main=fdb191b008458b883db67c305ad4d21565e58e38
merged-tree=1a435a9a66f997d2d4b2f72ee71794aa4e5b4542
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (reason: tests/closure.py changes the gate itself)
selftests rc=1 selftest_scope.py select --base origin/main: SCOPED -- 82 step(s) run; 83 steps OK, verdict-bus FAIL (run through a no-trace driver mimicking record's step loop; the strace wrapper was not used)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

## run.sh: python3 tests/entities.py FAILED (4 of 3073 ENTITY CHECKS FAILED); the only failing script
Cause printed: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records (R11-OWNER-FEATURES-SPLIT freeze). Failing checks:
  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [lines: tests/features.py has 106245 lines, above the 106244 tests/featu
  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [['lines: tests/features.
  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['li
  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [['lin

run.log tail:
     301s  python3 tests/boost_drift_replay.py
     208s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     158s  node tests/card.mjs
       0s  node tests/setup_qa_render.mjs
       8s  node tests/card_drift.mjs 187d6b2cd1452ae5ebdc946817aab4b64d195fdd
     563s  python3 tests/stress.py
     149s  python3 tests/harness_headers.py
    3854s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED

## selftests: verdict-bus FAILED in the full driver run (244.5s, output tail was git push 'src refspec verdict/7 does not match any' loops). Re-run alone afterwards: bash tools/audit/seat/bus.sh --self-test -> rc 0, no FAIL line. Treat as a load/timing flake, not confirmed.

## owed-reds (print only):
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

Note: the first gate and self-test runs were killed by a container restart (exit 137) and rerun from scratch; this result is from the rerun.
