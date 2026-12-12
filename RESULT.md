head=fd262e574c594a2112e0656f9c51dd018598862f
target=HEAD
main=cd983524fb22e34b93f3c1b56491194a10caefcb
merged-tree=c8abd4a8571c7433db2eb05f4b56948dd0ae3a7a
run.sh rc=1 MODE: SCOPED -- 36 script(s) run, 5 scoped out.
selftests rc=0 82 of 82 selected run (85 steps incl. scope, launch, unread), 0 failed: policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL
notes: run.sh's only failed script is tests/stress.py (462 s, FAILED), and its output was in run.sh's temp workdir, removed at exit, so the failing assertion is not in this log. A standalone rerun of tests/stress.py with run.sh's PYTHONPATH=tests/hastub, alone on the box, passed: ALL 123 STRESS CHECKS PASSED. The 62 FAIL-prefixed lines in entities.py's output are negative-control fixtures, and entities.py is ok. ciproxy/4253-fd262e57 already held an earlier PASS (commit 0782e66a, main 34f1196f, finished 21:55:52Z); this result is a fast-forward child of it, not an orphan, and nothing was force-pushed. tests/run.sh logs and owed-reds (rc=0) are in the scratch directory, not here.

--- run.sh (rc=1), last 60 lines of its log ---
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only cd983524fb22e34b93f3c1b56491194a10caefcb
       5s  python3 tests/closure.py selftest
     999s  python3 tests/features.py
     221s  python3 tests/features_plan.py
      30s  python3 tests/features_surface.py
      21s  python3 tests/features_inputs.py
       6s  python3 tests/features_model.py
       3s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
     928s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     157s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      24s  python3 tests/config_flow_steps.py
      48s  python3 tests/cycle_lane.py
      23s  python3 tests/structure.py
      24s  python3 tests/typing_ruler.py
       9s  python3 tests/manual_plan.py
       0s  python3 tests/solar_alignment.py
      10s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     107s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     446s  python3 tests/env_drift.py --all cd983524fb22e34b93f3c1b56491194a10caefcb
      57s  python3 tests/arch_score_head.py
      45s  python3 tests/validate.py
      93s  python3 tests/edge.py
      94s  python3 tests/backtest.py
     282s  python3 tests/boost_drift_replay.py
     149s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     101s  node tests/card.mjs
       6s  node tests/card_drift.mjs cd983524fb22e34b93f3c1b56491194a10caefcb
     462s  python3 tests/stress.py
     142s  python3 tests/harness_headers.py
    3248s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
METER started=2026-12-12T21:23:44Z finished=2026-12-12T22:30:28Z wall_s=4004 logs_bytes=2785604 model=withheld
