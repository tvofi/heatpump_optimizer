head=39e4508624b9969b24fb090a71ad59092ab3a41a
target=HEAD
main=0670a3b6a6a679b8580595934506a2aaf8a6e9b8
merged-tree=a621379e342d1752b286f27d36fd947da5072723
run.sh rc=1 MODE: SCOPED -- 35 script(s) run, 6 scoped out. FAILED: tests/entities.py (1 test script failed; 65 FAIL lines in log)
selftests rc=0 82 step(s) run (scope list from tools/ci/selftest_scope.py select --base origin/main; launch, unread and the 80 selected steps). First pass: prepr, open-pr, pr-args, beatd, update-pr rc=1 because the driver skipped the scope step and left selftest-scope.txt unwritten; rerun of launch and those five plus unread: all rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## Non-zero rc: tests/entities.py (run.sh step 3a), last 60 lines of its log
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 0670a3b6a6a679b8580595934506a2aaf8a6e9b8
       5s  python3 tests/closure.py selftest
     948s  python3 tests/features.py
     290s  python3 tests/features_plan.py
      41s  python3 tests/features_surface.py
      24s  python3 tests/features_inputs.py
       7s  python3 tests/features_model.py
       3s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
     905s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     149s  python3 tests/doc_claims.py
       0s  python3 tests/wood_advisor.py
      21s  python3 tests/config_flow_steps.py
      47s  python3 tests/cycle_lane.py
      24s  python3 tests/structure.py
      24s  python3 tests/typing_ruler.py
       6s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
       8s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     103s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     407s  python3 tests/env_drift.py --all 0670a3b6a6a679b8580595934506a2aaf8a6e9b8
      57s  python3 tests/arch_score_head.py
      68s  python3 tests/validate.py
      76s  python3 tests/edge.py
      86s  python3 tests/backtest.py
     222s  python3 tests/boost_drift_replay.py
     148s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     105s  node tests/card.mjs
       5s  node tests/card_drift.mjs 0670a3b6a6a679b8580595934506a2aaf8a6e9b8
     420s  python3 tests/stress.py
     132s  python3 tests/harness_headers.py
    3183s  TOTAL (3 lane(s))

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

owed-reds (print only, rc=0): see logs/3e-owed.log
TOKENS input_tokens=72 output_tokens=17586 cache_creation_input_tokens=81802 cache_read_input_tokens=2977338 turns=33
METER started=2026-12-13T04:42:43Z finished=2026-12-13T05:57:50Z wall_s=4507 logs_bytes=2772658 model=claude-haiku-5-5
