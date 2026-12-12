head=716afd0144d73a7d14fddf95745157af7d30e2bd
target=HEAD
main=cd983524fb22e34b93f3c1b56491194a10caefcb
merged-tree=d0c1659b0f4815420ac34d4e632e04ceebb7a52d
run.sh rc=1 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 84 steps (82 selected by selftest_scope.py select on origin/main, plus launch and unread); 0 nonzero
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Failures (run.sh, /tmp/claude-0/-home-user-heatpump-optimizer/5b9da2ff-76d1-5795-a86d-324732019a50/scratchpad/logs/gate.log):
  typing_ruler.py: census grew, optimizer.py recorded 0 var-annotated, measured 1 (real; PR diff touches optimizer.py)
  stress.py: 2 of 123 checks: production-call coverage 8 of 20 families; solver-work coverage 28 of 54 judged vs floor 40 (26 re-planned by this branch) (real)
  features.py: 4 of 6489 checks: priced-solve objective acceptance, duty-cycle and modulating-clamped plans (real)
Note: the first self-test pass had 5 detached-test failures from my harness (scope step not replayed); the re-run with the scope step is the one reported above, all rc 0.
Note: stress.py and features.py were re-run alone under /opt/hpo/venv-ha; it lacks scipy/paho, so the gate's python3 results are the ones reported.

--- gate.log tail (last 60 lines):
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only cd983524fb22e34b93f3c1b56491194a10caefcb
       5s  python3 tests/closure.py selftest
     957s  python3 tests/features.py
     259s  python3 tests/features_plan.py
      31s  python3 tests/features_surface.py
      24s  python3 tests/features_inputs.py
       7s  python3 tests/features_model.py
       3s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
     916s  python3 tests/entities.py
      11s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     151s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      22s  python3 tests/config_flow_steps.py
      51s  python3 tests/cycle_lane.py
      24s  python3 tests/structure.py
      29s  python3 tests/typing_ruler.py
       8s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      10s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     109s  python3 tests/finite_boundary.py
       5s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     315s  python3 tests/env_drift.py --all cd983524fb22e34b93f3c1b56491194a10caefcb
      56s  python3 tests/arch_score_head.py
      32s  python3 tests/validate.py
      43s  python3 tests/edge.py
      81s  python3 tests/backtest.py
     231s  python3 tests/boost_drift_replay.py
     143s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     115s  node tests/card.mjs
       5s  node tests/card_drift.mjs cd983524fb22e34b93f3c1b56491194a10caefcb
     454s  python3 tests/stress.py
     128s  python3 tests/harness_headers.py
    3212s  TOTAL (3 lane(s))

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

3 TEST SCRIPT(S) FAILED

METER started=2026-12-12T20:52:36Z finished=2026-12-12T22:33:57Z wall_s=6081 logs_bytes=3527760 model=claude-haiku-5-5
