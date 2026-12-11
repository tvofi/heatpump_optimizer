head=381e25c576ce7464eea61e22bcebd11911d0e500
target=381e25c576ce7464eea61e22bcebd11911d0e500
main=9fcab2c0e8157314b64b189c7b084859d300a86b
merged-tree=cb8fcba43070ce8989d55771cb0e7f2ea70aa998
run.sh rc=1 MODE: SCOPED -- 31 script(s) run, 10 scoped out.
selftests rc=0 tools/ci/selftest_scope.py select --base origin/main: 84 steps chosen (MODE: SCOPED -- 84 step(s) run), plus scope, launch, unread; 87 steps ran, none bad (each step's run: text from governance.yml, through tools/ci/selftest_step.sh)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

merge_train.py owed-reds rc=0 (record only):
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

## run.sh failure: tests/entities.py ('4 of 3073 ENTITY CHECKS FAILED'), the one failing script
Cause, from the entities log: tests/features.py has 106245 lines, one above the 106244 that tests/features_frozen_budgets.json records (R11-OWNER-FEATURES-SPLIT freeze). Four checks fail from it: the freeze check and the null controls for seam home, copy and copy aliases. Net the growth out, move the test to a seam script, or raise 'lines' through budget-raise-gate.

## last 60 lines of run.log
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 9fcab2c0e8157314b64b189c7b084859d300a86b
       6s  python3 tests/closure.py selftest
    1271s  python3 tests/features.py
     307s  python3 tests/features_plan.py
      32s  python3 tests/features_surface.py
      31s  python3 tests/features_inputs.py
       8s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
    1007s  python3 tests/entities.py
      14s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     167s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      23s  python3 tests/config_flow_steps.py
      54s  python3 tests/cycle_lane.py
      30s  python3 tests/structure.py
      30s  python3 tests/typing_ruler.py
       9s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      12s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     116s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     567s  python3 tests/env_drift.py --all 9fcab2c0e8157314b64b189c7b084859d300a86b
      64s  python3 tests/arch_score_head.py
     351s  python3 tests/boost_drift_replay.py
       2s  python3 tests/plan_view.py
     140s  node tests/card.mjs
       7s  node tests/card_drift.mjs 9fcab2c0e8157314b64b189c7b084859d300a86b
     152s  python3 tests/harness_headers.py
    3291s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 57 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

## entities failing lines
  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or rai
  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a
  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a 
4 of 3073 ENTITY CHECKS FAILED
