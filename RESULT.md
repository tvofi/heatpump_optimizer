head=c890799f90c0fee79f937d76570d55b64400f4b2
target=c890799f90c0fee79f937d76570d55b64400f4b2
main=b284abb1ea4d777e36b0100addf15b61a9c6cbb4
merged-tree=e6ed6b5be6adec19cb489ae0cc8f2402d9da8c42
run.sh rc=1 MODE: SCOPED -- 34 script(s) run, 9 scoped out.
selftests rc=0 selftest_scope selected 83 steps (+launch), all replayed from governance.yml; the first replay's six waiter/verdict-bus steps failed for want of selftest-scope.txt (replay fault) and verdict-bus once (bus self-test: 261 checks, 1 failed); those six were re-run alone with the scope file and all rc=0 (verdict-bus, prepr, open-pr, pr-args, beatd, update-pr); every other step rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

Only failure: node tests/card_drift.mjs 841de52392807b9a74aca70757083f19e16c72f6 -> DRIFT setup_single_buffer (unclaimed); reproduced alone, rc=1. Not an env failure. Container restarted once at ~02:19 killing the first run; run.sh and selftests were re-run from scratch (run1.log is the killed run, same card_drift failure).
stress.py passed (ran concurrently with selftests; not in FAIL list).

--- last 60 lines of run.log
ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 841de52392807b9a74aca70757083f19e16c72f6
       6s  python3 tests/closure.py selftest
    1034s  python3 tests/features.py
     815s  python3 tests/features_plan.py
      50s  python3 tests/features_surface.py
      27s  python3 tests/features_inputs.py
      25s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1116s  python3 tests/entities.py
      13s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     208s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       0s  python3 tests/wood_advisor.py
      30s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
      61s  python3 tests/cycle_lane.py
      27s  python3 tests/structure.py
      23s  python3 tests/typing_ruler.py
       8s  python3 tests/manual_plan.py
       0s  python3 tests/solar_alignment.py
      10s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     107s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     189s  python3 tests/env_drift.py --all 841de52392807b9a74aca70757083f19e16c72f6
      71s  python3 tests/arch_score_head.py
     282s  python3 tests/boost_drift_replay.py
       1s  python3 tests/plan_view.py
     124s  node tests/card.mjs
       5s  node tests/card_drift.mjs 841de52392807b9a74aca70757083f19e16c72f6
     591s  python3 tests/stress.py
     144s  python3 tests/harness_headers.py
    4318s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 54 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

--- card_drift.mjs head (non-identical lines)
 heatpump-optimizer-card  v10.4.19 
 heatpump-optimizer-card  v10.4.17 
card_drift: 841de52392807b9a74aca70757083f19e16c72f6 = 841de5239280, tree = b713f96874a9, 50 states
  DRIFT      setup_single_buffer (unclaimed)
        --- /tmp/hpo-card-drift-YxBGJJ/setup_single_buffer.841de52392807b9a74aca70757083f19e16c72f6	2026-12-19 04:03:35.288875015 +0000
        +++ /tmp/hpo-card-drift-YxBGJJ/setup_single_buffer.tree	2026-12-19 04:03:35.292875015 +0000
        @@ -1,5 +1,5 @@
         <SHADOW-ROOT>

TOKENS input_tokens=225 output_tokens=32997 cache_creation_input_tokens=156235 cache_read_input_tokens=4529055 turns=113
METER started=2026-12-19T01:48:12Z finished=2026-12-19T04:15:03Z wall_s=8811 logs_bytes=6266479 model=claude-sonnet-5-5
