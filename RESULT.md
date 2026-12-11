head=7fc9bb2231515828133c35b811283590240c69a8
target=7fc9bb2231515828133c35b811283590240c69a8
main=fdb191b008458b883db67c305ad4d21565e58e38
merged-tree=73c414bd26bee692402624f8d87636faf92eb3e7
run.sh rc=1 MODE: SCOPED -- 3 script(s) run, 38 scoped out.
selftests rc=0 82 selected by selftest_scope.py select (83 steps run incl. launch), none failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

(merge of origin/main was "Already up to date": the PR head already contains main fdb191b0.)
Failing script: tests/entities.py -- 4 of 3073 ENTITY CHECKS FAILED, all one cause:
  tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records
  (checks: "keeps the freeze", "null control (seam home)", "null control (copy)", "null control (copy, aliases)")
  Remedy named by the check: net the growth out, move the test to a seam script, or raise lines through budget-raise-gate.
owed-reds (print only): rc=0, list of 15 owed checks printed by merge_train.py (see below)

--- run.sh log, entities.py FAIL lines ---
4035:  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
4039:  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` thro
4040:  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, o
4042:  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or
4057:4 of 3073 ENTITY CHECKS FAILED

--- last 60 lines of run.log ---
ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only fdb191b008458b883db67c305ad4d21565e58e38
       4s  python3 tests/closure.py selftest
    1133s  python3 tests/entities.py
     187s  python3 tests/doc_claims.py
      28s  python3 tests/config_flow_steps.py
       7s  python3 tests/layout.py
     170s  python3 tests/harness_headers.py
    1531s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/arch_score_head.py did NOT run -- no changed file is in its measured closure (closure: 164 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/block_duty.py      did NOT run -- no changed file is in its measured closure (closure: 148 files)
  tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 125 files)
  tests/boost_duration.py  did NOT run -- no changed file is in its measured closure (closure: 137 files)
  tests/card.mjs           did NOT run -- no changed file is in its measured closure (closure: 143 files)
  tests/card_drift.mjs     did NOT run -- no changed file is in its measured closure (closure: 141 files)
  tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 124 files)
  tests/debug_collect.py   did NOT run -- no changed file is in its measured closure (closure: 137 files)
  tests/deployment_shape.py did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/env_drift.py       did NOT run -- no changed file is in its measured closure (closure: 233 files)
  tests/features.py        did NOT run -- no changed file is in its measured closure (closure: 185 files)
  tests/features_actuation.py did NOT run -- no changed file is in its measured closure (closure: 143 files)
  tests/features_cycle.py  did NOT run -- no changed file is in its measured closure (closure: 121 files)
  tests/features_inputs.py did NOT run -- no changed file is in its measured closure (closure: 124 files)
  tests/features_model.py  did NOT run -- no changed file is in its measured closure (closure: 148 files)
  tests/features_plan.py   did NOT run -- no changed file is in its measured closure (closure: 144 files)
  tests/features_surface.py did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/finite_boundary.py did NOT run -- no changed file is in its measured closure (closure: 151 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/golden.py          did NOT run -- no changed file is in its measured closure (closure: 235 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 126 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/manual_plan.py     did NOT run -- no changed file is in its measured closure (closure: 144 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/plan_view.py       did NOT run -- no changed file is in its measured closure (closure: 129 files)
  tests/solar_alignment.py did NOT run -- no changed file is in its measured closure (closure: 123 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 57 files)
  tests/structure.py       did NOT run -- no changed file is in its measured closure (closure: 120 files)
  tests/typing_ruler.py    did NOT run -- no changed file is in its measured closure (closure: 120 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/wood_advisor.py    did NOT run -- no changed file is in its measured closure (closure: 129 files)
  tests/harness_headers.py ran anyway -- run_always, so no scope skips it
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

--- owed-reds ---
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
