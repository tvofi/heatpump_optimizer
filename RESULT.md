head=00a1fbe7fdb88571458b5b8e23247a99d4a99219
target=00a1fbe7fdb88571458b5b8e23247a99d4a99219
main=faedc1c7cf8d660f5900faee71f22c4015e18f80
merged-tree=b119f0dd4efb2747e21f1a44799c0abf6f7b0ae2
run.sh rc=1 MODE: SCOPED -- 3 script(s) run, 38 scoped out.
selftests rc=0 selftest_scope.py select --base origin/main chose 82 steps (MODE: SCOPED); all 82 pass (77 run in order; the 5 detached ones prepr beatd open-pr pr-args update-pr run through the launch step's bg_run, all rc 0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds rc=0 (printed below)
VERDICT: FAIL

## run.sh failure: tests/entities.py (4 of 3073 ENTITY CHECKS FAILED)
Cause: tests/features.py freeze check. features.py has 106245 lines vs 106244 in tests/features_frozen_budgets.json. The PR does not touch either file (empty three-dot diff); origin/main itself holds 106245 vs 106244, so this red is inherited from main, not introduced by the PR. The PR's own head (without main) has 106371 vs 106372 and passes that check.
Only 3 scripts ran (entities, doc_claims, config_flow_steps) plus run_always layout/harness_headers; all others passed.

### last 60 lines of run.log
ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 3fe682eb283976047bcb9c9900f2a87886bb389a
       5s  python3 tests/closure.py selftest
    1167s  python3 tests/entities.py
     178s  python3 tests/doc_claims.py
      27s  python3 tests/config_flow_steps.py
      10s  python3 tests/layout.py
     173s  python3 tests/harness_headers.py
    1560s  TOTAL (3 lane(s))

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

### owed-reds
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
