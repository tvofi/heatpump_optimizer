head=372817bfb405a66f127e9439c06cc97deeef4dfb
target=372817bfb405a66f127e9439c06cc97deeef4dfb
main=faedc1c7cf8d660f5900faee71f22c4015e18f80
merged-tree=1d60fa594f8ed4a61ac514e7f3e6ca94ce4aba7d
run.sh rc=1 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 selftest_scope.py select --base origin/main: MODE: SCOPED -- 46 step(s) run (all 46 steps + launch run through tools/ci/selftest_step.sh, every RC 0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

Only failing script: tests/entities.py (FAILED after 866s). Cause from its log:
  tests/features.py keeps the freeze: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records (plus 3 dependent null-control FAILs).
  Not introduced by this PR: origin/main (faedc1c7) tests/features.py is already 106245 lines with budget 106244, and the PR diff touches neither file. Inherited from main.
  The other FAIL lines in the log (a3:, a4:, hb:) are self-test negative controls, not failures.

Last 60 lines of run.log:
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 187d6b2cd1452ae5ebdc946817aab4b64d195fdd
       5s  python3 tests/closure.py selftest
     958s  python3 tests/features.py
     164s  python3 tests/features_plan.py
      23s  python3 tests/features_surface.py
      21s  python3 tests/features_inputs.py
       7s  python3 tests/features_model.py
       3s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
     866s  python3 tests/entities.py
      11s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     131s  python3 tests/doc_claims.py
       0s  python3 tests/wood_advisor.py
      19s  python3 tests/config_flow_steps.py
      41s  python3 tests/cycle_lane.py
      21s  python3 tests/structure.py
      21s  python3 tests/typing_ruler.py
       6s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
       8s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
      91s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     421s  python3 tests/env_drift.py --all 187d6b2cd1452ae5ebdc946817aab4b64d195fdd
      54s  python3 tests/arch_score_head.py
      36s  python3 tests/validate.py
      88s  python3 tests/edge.py
      86s  python3 tests/backtest.py
     293s  python3 tests/boost_drift_replay.py
     142s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     103s  node tests/card.mjs
       5s  node tests/card_drift.mjs 187d6b2cd1452ae5ebdc946817aab4b64d195fdd
     378s  python3 tests/stress.py
     114s  python3 tests/harness_headers.py
    2899s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
