head=5cad07873156b590142c3890d524e8a2511922f3
target=5cad07873156b590142c3890d524e8a2511922f3
main=1a50e099de2c2955cd79d06721002e18b7d9e1fc
merged-tree=d85fb817df5caf1305e4ca7069980655622bf75c
run.sh rc=1 MODE: SCOPED -- 40 script(s) run, 2 scoped out.
selftests rc=0 83 steps selected by selftest_scope.py; all ran rc 0 (the five detached waiters prepr/open-pr/pr-args/beatd/update-pr first failed in my replay only because the skipped scope step's selftest-scope.txt was missing; re-run with launch first and the file present: all rc 0, unread rc 0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
(owed-reds rc=0, printed only)
VERDICT: FAIL

## tests/entities.py FAILED (1 of 3135 entity checks), rc=1 in run.sh; stress.py passed alone (722s)
    FAIL every optional entity role is a setup slot or deliberately unpublished  [unplaced: [scenario_entity]; stale: []]
(the a3..a16 FAIL lines in run.log are expected negative-control output of entities.py selftests)

## last 60 lines of run.log

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 1a50e099de2c2955cd79d06721002e18b7d9e1fc
       5s  python3 tests/closure.py selftest
    1235s  python3 tests/features.py
     785s  python3 tests/features_plan.py
      54s  python3 tests/features_surface.py
      32s  python3 tests/features_inputs.py
      20s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1330s  python3 tests/entities.py
      15s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     227s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      36s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
      70s  python3 tests/cycle_lane.py
      34s  python3 tests/structure.py
      27s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
       8s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     124s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     415s  python3 tests/env_drift.py --all 1a50e099de2c2955cd79d06721002e18b7d9e1fc
      86s  python3 tests/arch_score_head.py
      44s  python3 tests/validate.py
      87s  python3 tests/edge.py
      98s  python3 tests/backtest.py
     300s  python3 tests/boost_drift_replay.py
     287s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     155s  node tests/card.mjs
       7s  node tests/card_drift.mjs 1a50e099de2c2955cd79d06721002e18b7d9e1fc
     722s  python3 tests/stress.py
     140s  python3 tests/harness_headers.py
    4902s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

TOKENS input_tokens=118 output_tokens=18522 cache_creation_input_tokens=102973 cache_read_input_tokens=4467574 turns=61
METER started=2026-12-17T14:28:03Z finished=2026-12-17T15:53:03Z wall_s=5100 logs_bytes=2924670 model=claude-sonnet-5-5
