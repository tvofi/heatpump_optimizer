head=8265899a67d796833bd40dc7581a83ab18aeca4e
target=8265899a67d796833bd40dc7581a83ab18aeca4e
main=ed8258cbcfa9aec655f749244a0d218d11e0afd2
merged-tree=d6f2c5ba5b09c6ee436c4454fbe5608ebee693bd
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 83 scripts: policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

--- run.sh rc=1: last 60 lines of a-run.log ---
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
       1s  python3 tests/env_drift.py --claims-only ed8258cbcfa9aec655f749244a0d218d11e0afd2
       6s  python3 tests/closure.py selftest
    1509s  python3 tests/features.py
     780s  python3 tests/features_plan.py
      83s  python3 tests/features_surface.py
      39s  python3 tests/features_inputs.py
      22s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1260s  python3 tests/entities.py
      17s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     233s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      41s  python3 tests/config_flow_steps.py
       2s  python3 tests/assistant.py
      89s  python3 tests/cycle_lane.py
      29s  python3 tests/structure.py
      29s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
       8s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      10s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     137s  python3 tests/finite_boundary.py
      10s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     507s  python3 tests/env_drift.py --all ed8258cbcfa9aec655f749244a0d218d11e0afd2
    1994s  python3 tests/arch_score.py
      74s  python3 tests/arch_score_head.py
      72s  python3 tests/validate.py
      98s  python3 tests/edge.py
     123s  python3 tests/backtest.py
     354s  python3 tests/boost_drift_replay.py
     392s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     159s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
      10s  node tests/card_drift.mjs ed8258cbcfa9aec655f749244a0d218d11e0afd2
     814s  python3 tests/stress.py
     205s  python3 tests/harness_headers.py
    5340s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED

TOKENS unavailable (no capture)
METER started=2026-12-16T10:11:37Z finished=2026-12-16T12:33:24Z wall_s=8507 logs_bytes=4857400 model=claude-haiku-5-5
