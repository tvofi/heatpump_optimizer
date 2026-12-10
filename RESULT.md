head=6577aaa5c0dde90d5eded917810c3246d29ad4fc
main=6ece58f66ebfe19fca2fc3d76ff3616821c59c79
merged-tree=c0617f515a14f20916308c6154528184835538e4
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 selftest_scope.py select: SCOPED -- 81 step(s) run (all 81 selected steps run, STEPFAIL none; the job's launch/unread steps included)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Note: merge of origin/main was "Already up to date". Every test script passed except tests/arch_score.py (rc 1): during the full run a child process of tools/audit/archscore/planted/redteam/04p_dup_nesteddef_uncharged.py died with SIGTERM (CalledProcessError in calibrate.live_vectors) -- an environment failure, not a check result. Rerun alone under the same environment (PYTHONPATH tests/hastub): rc=0, "ALL 280 ARCHITECTURE SCORE CHECKS PASSED". run.sh's own rc stays 1, so the verdict is not PASS.
merge_train.py owed-reds rc=0 (print only).

--- last lines of run.log ---
  ok   an idle child past the CPU limit is not killed by it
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
       1s  python3 tests/env_drift.py --claims-only 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
       5s  python3 tests/closure.py selftest
    1083s  python3 tests/features.py
     143s  python3 tests/features_plan.py
      26s  python3 tests/features_surface.py
      26s  python3 tests/features_inputs.py
       4s  python3 tests/features_model.py
       3s  python3 tests/features_actuation.py
     857s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     139s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       0s  python3 tests/wood_advisor.py
      19s  python3 tests/config_flow_steps.py
      44s  python3 tests/cycle_lane.py
      24s  python3 tests/structure.py
      25s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
       7s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
       8s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
      95s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     398s  python3 tests/env_drift.py --all 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
    1047s  python3 tests/arch_score.py
      50s  python3 tests/arch_score_head.py
      31s  python3 tests/validate.py
     106s  python3 tests/edge.py
      85s  python3 tests/backtest.py
     270s  python3 tests/boost_drift_replay.py
     178s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     143s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
       7s  node tests/card_drift.mjs 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
     400s  python3 tests/stress.py
     121s  python3 tests/harness_headers.py
    3056s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED
