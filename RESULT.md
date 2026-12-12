head=89f1a265697bd39affb4a3d450699c25a40df84b
target=89f1a265697bd39affb4a3d450699c25a40df84b
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=f8995861987bd0561f553a036b1dcf277594c576
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (reason: tests/closure.py changes the gate itself)
selftests rc=0 82 steps selected by selftest_scope.py select (MODE: SCOPED -- 82 step(s) run); each step's run text from governance.yml run, none failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Notes:
- The merge of origin/main was a no-op ("Already up to date"): the PR head already contains main.
- run.sh: 1 TEST SCRIPT FAILED: python3 tests/stress.py (479s, 13:58:43-14:06:42, run "alone on the box"). Its output was not captured by run.sh. Every other script passed.
- Rerun of tests/stress.py alone in the same merged worktree with PYTHONPATH=tests/hastub (as run.sh sets it): rc=0, no FAIL line. The run.sh failure did not reproduce; cause not identified (load-dependent timing is a guess, unverified).
- owed-reds (print only) lists: tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing, validate / validate-hacs (rc=0).
- Environment: python 3.14.7, blas Haswell, 4 cpus, 3 lanes.

--- last lines of run.log ---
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
       6s  python3 tests/closure.py selftest
    1337s  python3 tests/features.py
     331s  python3 tests/features_plan.py
      49s  python3 tests/features_surface.py
      35s  python3 tests/features_inputs.py
      11s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       2s  python3 tests/features_cycle.py
    1322s  python3 tests/entities.py
      13s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     153s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      22s  python3 tests/config_flow_steps.py
      44s  python3 tests/cycle_lane.py
      24s  python3 tests/structure.py
      24s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
       6s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       0s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     105s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     513s  python3 tests/env_drift.py --all dc0facbae733e874449a7733d8f349964c8c68a0
    2366s  python3 tests/arch_score.py
      62s  python3 tests/arch_score_head.py
     105s  python3 tests/validate.py
     102s  python3 tests/edge.py
     109s  python3 tests/backtest.py
     357s  python3 tests/boost_drift_replay.py
     225s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       1s  python3 tests/frontend.py
     163s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
       8s  node tests/card_drift.mjs dc0facbae733e874449a7733d8f349964c8c68a0
     479s  python3 tests/stress.py
     160s  python3 tests/harness_headers.py
    4150s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED
