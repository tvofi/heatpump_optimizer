head=4be447b997eb4ed15da2a274957a7c49b31ef61d
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=dcb62bbbfe46a60a8e200c04441e4ce143a8e82f
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 47 steps (SELFTESTS from selftest_scope.py select); regret-oracle rc=127 in first pass was a replay fault (unevaluated GitHub expression), re-run rc=0; second-pass summary: scope 0 launch 0 policy-lint-mutants 0 fragment-check 0 probe-bridge 0 round-metrics 0 owner-only-launcher 0 owner-only-channel 0 field-coverage 0 push-script-decisions 0 app-push 0 app-approval 0 merge-main-bot 0 dependency-graph-census 0 verdict-bus 0 budget-raise-gate 0 codeql-leg-scope 0 temp-or-machine-path 0 bare-array-expansion 0 push-names-the-host 0 orchestrator-tick 0 review-strength-enumerator 0 critical-path-and-flow 0 body-patch 0 regret-oracle 127 self-tests-outside-seat 0 record-row-generator 0 review-packet 0 roster-library 0 seat-venv-recipe 0 gh-call-log-shim 0 outside-contract 0 tick-loop 0 selftest-absorb 0 hooks-setup 0 agy-local-ports 0 throwaway-git-helper 0 merge-train 0 pin-rule 0 ci-shards 0 ci-probe-instrument 0 ci-predictor 0 prepr 0 open-pr 0 pr-args 0 beatd 0 update-pr 0 selftest-scope 0 selftest-scope-mutants 0 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

Notes:
- run.sh rc=1 is from the stress step only: first in-gate stress run reported "1 of 133 STRESS CHECKS FAILED"; FAIL line: "FAIL the retention probe for summer/1z/space ran  [probe --memory-retain produced no parsable output]".
- Alone re-run of tests/stress.py (lease ciproxy, PYTHONPATH=tests/hastub, /opt/hpo/venv-ci/bin/python3): rc=0, "ALL 135 STRESS CHECKS PASSED", no FAIL lines. Recorded for the record; the gate rc stays 1 and the verdict is FAIL, not PASS.
- Gate log 3a-run.log: 1 TEST SCRIPT(S) FAILED (stress). Other FAIL-like lines in the log are inside passing tests' output.

--- last 60 lines of run.sh log (3a-run.log) ---
  ok   a recorded run does not grade the CPU headroom (closure.py's flag)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  ok   the executed harnesses leave their committed output byte-identical
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
       4s  python3 tests/closure.py selftest
    1080s  python3 tests/features.py
     654s  python3 tests/features_plan.py
      44s  python3 tests/features_surface.py
      26s  python3 tests/features_inputs.py
      23s  python3 tests/features_model.py
       3s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       0s  python3 tests/features_dhw.py
     957s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
       0s  python3 tests/boost_duration.py
     181s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      26s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
     124s  python3 tests/cycle_lane.py
      24s  python3 tests/structure.py
      18s  python3 tests/typing_ruler.py
       1s  python3 tests/ha_contract.py
       6s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       0s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
      98s  python3 tests/finite_boundary.py
      49s  python3 tests/class_ratchet.py
       5s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     317s  python3 tests/env_drift.py --all 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
    1245s  python3 tests/arch_score.py
      53s  python3 tests/arch_score_head.py
      43s  python3 tests/validate.py
      63s  python3 tests/edge.py
      81s  python3 tests/backtest.py
     243s  python3 tests/boost_drift_replay.py
     283s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       1s  python3 tests/frontend.py
     152s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
       6s  node tests/card_drift.mjs 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
     583s  python3 tests/stress.py
     144s  python3 tests/harness_headers.py
    4083s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED

METER started=2026-12-23T08:45:39Z finished=2026-12-23T10:10:12Z wall_s=5073 logs_bytes=3341652 model=withheld
