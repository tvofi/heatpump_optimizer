head=50fb5520ef79024ee176194ed618c190716d9165
target=50fb5520ef79024ee176194ed618c190716d9165
main=b14d6c1dea3bd80d12c8570f648e65fadc7b6403
merged-tree=f0b090af4405ba6c2f79c32c5eae2841fb6af82e
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (gate file changed: tools/ci/selftest_closures.json)
selftests rc=0 all 133 gated steps selected (MODE: FULL, same gate file); ran 136 steps of instrument-self-tests locally untraced, 0 failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Failed scripts (2):
1. tests/entities.py: real FAIL "tests/features.py keeps the freeze: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records" (+3 dependent null-control FAILs). INHERITED: origin/main's own tests/features.py is 106245 lines; the PR does not touch features.py or its budget file (PR diff vs main = tools/ci/selftest_closures.json only), so main fails the same check.
2. tests/stress.py: "the sweep as a whole costs what it has always cost: 96.9 s solver CPU vs 1.8 s reference = 54.67x, over the 52.44x budget". Timing verdict; this proxy ran the 136-step self-test job concurrently, so treat as environmental/contended, unconfirmed.
All other FAIL lines in the log are planted-control demonstrations inside passing scripts.
owed-reds (print only): tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing, validate / validate-hacs

--- last 60 lines of run.sh log ---
  ok   a spinning child is killed at the CPU limit
  ok   an idle child past the wall cap reports 124
  ok   a bounded child runs with every BLAS pool pinned to one thread
  ok   a recorded run does not grade the CPU headroom (closure.py's flag)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  ok   the executed harnesses leave their committed output byte-identical
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 3fe682eb283976047bcb9c9900f2a87886bb389a
       5s  python3 tests/closure.py selftest
    1383s  python3 tests/features.py
     294s  python3 tests/features_plan.py
      38s  python3 tests/features_surface.py
      38s  python3 tests/features_inputs.py
      12s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1285s  python3 tests/entities.py
      17s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     202s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      36s  python3 tests/config_flow_steps.py
      65s  python3 tests/cycle_lane.py
      34s  python3 tests/structure.py
      31s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
      10s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      15s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     129s  python3 tests/finite_boundary.py
      11s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     480s  python3 tests/env_drift.py --all 3fe682eb283976047bcb9c9900f2a87886bb389a
    2446s  python3 tests/arch_score.py
      75s  python3 tests/arch_score_head.py
      91s  python3 tests/validate.py
      99s  python3 tests/edge.py
     100s  python3 tests/backtest.py
     348s  python3 tests/boost_drift_replay.py
     278s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     189s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
       9s  node tests/card_drift.mjs 3fe682eb283976047bcb9c9900f2a87886bb389a
     701s  python3 tests/stress.py
     185s  python3 tests/harness_headers.py
    4509s  TOTAL (3 lane(s))

2 TEST SCRIPT(S) FAILED
