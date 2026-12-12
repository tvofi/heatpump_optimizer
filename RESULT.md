head=16f883df0a0bda82bd17d09015858a187d465492
target=16f883df0a0bda82bd17d09015858a187d465492
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=65c84bef59d6f96d1f518ad9ac2ccd48c8c87a72
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (reason: .github/workflows/tests.yml changes the gate itself, so every closure is suspect)
selftests rc=0 85 of 133 steps selected by selftest_scope.py select (each step's run text driven through tools/ci/selftest_step.sh, bg steps as their launch commands); all 85 rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

(merge of origin/main into head was "Already up to date"; owed-reds rc=0, printed only.)

run.sh: the one failure is python3 tests/stress.py, a timing check:
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [89.4 s of solver CPU vs 1.7 s of reference CPU = 52.53x, over the 52.44x budget]
  1 of 123 STRESS CHECKS FAILED. Every other script in the FULL gate passed.
ENV NOTE: stress.py runs "alone on the box". This seat's self-test driver ran concurrently (prepr/open-pr self-tests), so the 0.2% overage is probably contention of this seat's making.
Rerun of tests/stress.py alone afterwards (GATE_SCOPE=full, same merged tree, no other load): rc 0, ALL 123 STRESS CHECKS PASSED.
The verdict stays FAIL because the gate's own run did not return 0; the orchestrator may treat the stress failure as seat-induced.

Last lines of the failing log (run.log):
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
       0s  python3 tests/env_drift.py --claims-only dc0facbae733e874449a7733d8f349964c8c68a0
       5s  python3 tests/closure.py selftest
    1576s  python3 tests/features.py
     435s  python3 tests/features_plan.py
      44s  python3 tests/features_surface.py
      37s  python3 tests/features_inputs.py
      12s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1312s  python3 tests/entities.py
      21s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     187s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      25s  python3 tests/config_flow_steps.py
      57s  python3 tests/cycle_lane.py
      30s  python3 tests/structure.py
      26s  python3 tests/typing_ruler.py
       1s  python3 tests/ha_contract.py
       8s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     115s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     528s  python3 tests/env_drift.py --all dc0facbae733e874449a7733d8f349964c8c68a0
    2163s  python3 tests/arch_score.py
      94s  python3 tests/arch_score_head.py
      50s  python3 tests/validate.py
      93s  python3 tests/edge.py
     104s  python3 tests/backtest.py
     354s  python3 tests/boost_drift_replay.py
     338s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     186s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
       7s  node tests/card_drift.mjs dc0facbae733e874449a7733d8f349964c8c68a0
     577s  python3 tests/stress.py
     184s  python3 tests/harness_headers.py
    4684s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED
