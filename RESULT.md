head=efe8d7f5cc2b331f0f04234cc35be4e1b77ca78f
target=efe8d7f5cc2b331f0f04234cc35be4e1b77ca78f
main=3fe682eb283976047bcb9c9900f2a87886bb389a
merged-tree=9226c37ffec4b8ce8f47bf5237c22406c8f23b6e
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 86 step(s) selected by selftest_scope.py select (MODE: SCOPED -- 86 step(s) run); replayed from governance.yml's instrument-self-tests steps
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Notes (not part of the verdict lines):
- Merge of origin/main into the head was "Already up to date" (merged-tree equals the head's tree).
- run.sh's only failure: tests/stress.py, check "its report costs less than one reference solve [report 169.2 ms vs reference solve 61.2 ms]" (1 of 123 stress checks). It ran while this seat's self-test replay shared the 4-core box, so it is a timing check under load.
- tests/stress.py re-run alone afterwards (PYTHONPATH=tests/hastub, python3 of venv-ci): rc=0, no FAIL line. Not a substitute for a clean full run.sh; the orchestrator decides.
- Self-test replay: 88 steps run, one nonzero rc 127 = regret-oracle, my replay left the workflow's ${{ }} interpreter expression unevaluated (environment, not the PR); re-run with PY=python3: "SELF-TEST passed (64 arms)" rc 0.
- merge_train.py owed-reds rc=0 (printed only).

Last 60 lines of run.log:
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
       0s  python3 tests/env_drift.py --claims-only 3fe682eb283976047bcb9c9900f2a87886bb389a
       6s  python3 tests/closure.py selftest
    1407s  python3 tests/features.py
     337s  python3 tests/features_plan.py
      40s  python3 tests/features_surface.py
      37s  python3 tests/features_inputs.py
       5s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1191s  python3 tests/entities.py
      14s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     175s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      26s  python3 tests/config_flow_steps.py
      55s  python3 tests/cycle_lane.py
      28s  python3 tests/structure.py
      30s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
       8s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       0s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     118s  python3 tests/finite_boundary.py
      10s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     592s  python3 tests/env_drift.py --all 3fe682eb283976047bcb9c9900f2a87886bb389a
    2149s  python3 tests/arch_score.py
      63s  python3 tests/arch_score_head.py
      60s  python3 tests/validate.py
     114s  python3 tests/edge.py
     115s  python3 tests/backtest.py
     372s  python3 tests/boost_drift_replay.py
     256s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       1s  python3 tests/frontend.py
     170s  node tests/card.mjs
       0s  node tests/setup_qa_render.mjs
       8s  node tests/card_drift.mjs 3fe682eb283976047bcb9c9900f2a87886bb389a
     562s  python3 tests/stress.py
     149s  python3 tests/harness_headers.py
    4224s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED
