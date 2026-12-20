head=87b5ab3778df64dedc774634aa974986a3cbfd1a
target=HEAD
main=533daacf8a3c4668b9528e307af9f89eebcd032b
merged-tree=caabfc81cef9488d067d022c1cded628d4944f69
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 83 step(s) selected by selftest_scope.py select --base origin/main, run via tools/ci/selftest_step.sh (plus scope, launch, unread); all 86 step rc=0, the five detached self-tests (prepr, open-pr, pr-args, beatd, update-pr) rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
stress: in run.sh (concurrent with the replay, so unsound) FAILED 1 of 123 STRESS CHECKS; alone re-run rc=1 ENV failure (ModuleNotFoundError scipy under venv-ha; homeassistant missing under venv-ci; no single interpreter here has both), so no sound alone measurement
VERDICT: FAIL

===== run.sh (last 60 lines of runsh.log) =====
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
       0s  python3 tests/env_drift.py --claims-only 533daacf8a3c4668b9528e307af9f89eebcd032b
       5s  python3 tests/closure.py selftest
    1105s  python3 tests/features.py
     719s  python3 tests/features_plan.py
      48s  python3 tests/features_surface.py
      28s  python3 tests/features_inputs.py
      19s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1015s  python3 tests/entities.py
      13s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     186s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       0s  python3 tests/wood_advisor.py
      26s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
      56s  python3 tests/cycle_lane.py
      23s  python3 tests/structure.py
      20s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
       6s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       0s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
      94s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     402s  python3 tests/env_drift.py --all 533daacf8a3c4668b9528e307af9f89eebcd032b
    1397s  python3 tests/arch_score.py
      57s  python3 tests/arch_score_head.py
      54s  python3 tests/validate.py
      75s  python3 tests/edge.py
      80s  python3 tests/backtest.py
     253s  python3 tests/boost_drift_replay.py
     316s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     194s  node tests/card.mjs
       0s  node tests/setup_qa_render.mjs
       8s  node tests/card_drift.mjs 533daacf8a3c4668b9528e307af9f89eebcd032b
     575s  python3 tests/stress.py
     127s  python3 tests/harness_headers.py
    4095s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED

===== stress_alone2 (log) =====
Traceback (most recent call last):
  File "/root/ciproxy-wt/tests/stress.py", line 84, in <module>
    from scipy.optimize import minimize
ModuleNotFoundError: No module named 'scipy'
===== stress_alone (first alone attempt) =====
Traceback (most recent call last):
  File "/root/ciproxy-wt/tests/stress.py", line 51, in <module>
    from harness import Results
  File "/root/ciproxy-wt/tests/harness.py", line 31, in <module>
    from homeassistant.config_entries import ConfigEntry, ConfigEntryState
ModuleNotFoundError: No module named 'homeassistant'
METER started=2026-12-20T17:15:42Z finished=2026-12-20T19:09:20Z wall_s=6818 logs_bytes=24624590 model=claude-haiku-5-5
