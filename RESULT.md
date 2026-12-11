head=52b44c5b1ec1ab11f350c5e51693a43ea33955ea
target=52b44c5b1ec1ab11f350c5e51693a43ea33955ea
main=13ff565ec038a724f60cce53b01092b03ed9f7e2
merged-tree=8d53324f1f853ae4776ea6d0ad95939ac7bd3b9f
run.sh rc=1 MODE: SCOPED -- 21 script(s) run, 20 scoped out.
selftests rc=0 selftest_scope.py select --base origin/main: MODE: SCOPED -- 82 step(s) run; 77 steps run via selftest_step.sh plus prepr, beatd, open_pr, pr_args, update_pr self-tests, all rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

## run.sh: one failure, python3 tests/entities.py (4 of 3073 entity checks failed, all one cause)
tests/features.py has 106245 lines, above the 106244 recorded in tests/features_frozen_budgets.json (features freeze, R11-OWNER-FEATURES-SPLIT). Failing checks: 'tests/features.py keeps the freeze' and the three null controls (seam home, copy, copy aliases) that read the same line count. The merged tree is one line over; it is unknown whether the PR or main's own growth added it (main alone not measured).

### last 60 lines of run.log
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only fdb191b008458b883db67c305ad4d21565e58e38
       6s  python3 tests/closure.py selftest
    1098s  python3 tests/features.py
      25s  python3 tests/features_surface.py
       8s  python3 tests/features_model.py
       3s  python3 tests/features_actuation.py
     971s  python3 tests/entities.py
      14s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     160s  python3 tests/doc_claims.py
      23s  python3 tests/config_flow_steps.py
      25s  python3 tests/structure.py
      25s  python3 tests/typing_ruler.py
       7s  python3 tests/manual_plan.py
     106s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     454s  python3 tests/env_drift.py --all fdb191b008458b883db67c305ad4d21565e58e38
      58s  python3 tests/arch_score_head.py
       7s  python3 tests/plan_view.py
     134s  node tests/card.mjs
      12s  node tests/card_drift.mjs fdb191b008458b883db67c305ad4d21565e58e38
     157s  python3 tests/harness_headers.py
    2639s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 125 files)
  tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 124 files)
  tests/debug_collect.py   did NOT run -- no changed file is in its measured closure (closure: 137 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/features_cycle.py  did NOT run -- no changed file is in its measured closure (closure: 121 files)
  tests/features_inputs.py did NOT run -- no changed file is in its measured closure (closure: 124 files)
  tests/features_plan.py   did NOT run -- no changed file is in its measured closure (closure: 144 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 126 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/solar_alignment.py did NOT run -- no changed file is in its measured closure (closure: 123 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 57 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/wood_advisor.py    did NOT run -- no changed file is in its measured closure (closure: 129 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

### merge_train owed-reds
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
