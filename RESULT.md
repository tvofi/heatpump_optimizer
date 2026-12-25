# RESULT: 4924-e29a4143-whole

head=e29a41435b10ac2f4ebd01133770ed630cb1550e
target=e29a41435b10ac2f4ebd01133770ed630cb1550e
main=659aa761a9d82437857193287e2270798c9fe431
tree=a0cdbf3aa2e5ec6861e8fc58c93dac7505a8c728

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --claims-only "$PINNED" rc=0 (0 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=0 (43 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/class_ratchet.py rc=0 (67 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features.py rc=0 (1036 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_plan.py rc=0 (738 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py rc=0 (86 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_inputs.py rc=0 (33 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py rc=0 (124 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_actuation.py rc=0 (74 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_cycle.py rc=0 (2 s, logs/009.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py rc=0 (6 s, logs/010.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/entities.py rc=0 (1594 s, logs/011.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/block_duty.py rc=0 (13 s, logs/012.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_duration.py rc=0 (0 s, logs/013.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/doc_claims.py rc=0 (327 s, logs/014.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/md_tables.mjs rc=0 (0 s, logs/015.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/wood_advisor.py rc=0 (0 s, logs/016.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/config_flow_steps.py rc=0 (35 s, logs/017.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/assistant.py rc=0 (3 s, logs/018.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/cycle_lane.py rc=0 (159 s, logs/019.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/typing_ruler.py rc=0 (20 s, logs/020.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/ha_contract.py rc=0 (0 s, logs/021.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/manual_plan.py rc=0 (15 s, logs/022.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/open_meteo.py rc=0 (0 s, logs/023.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/solar_alignment.py rc=0 (0 s, logs/024.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/guard_pins.py rc=0 (11 s, logs/025.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/debug_collect.py rc=0 (2 s, logs/026.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/layout.py rc=0 (10 s, logs/027.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/deployment_shape.py rc=0 (2 s, logs/028.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --all "$PINNED" rc=0 (296 s, logs/029.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score.py: NOT RUN to its end yet: running for 18 min, last line: === architecture score calibration (R9-EG-A1) ===
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score_head.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/validate.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/edge.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/backtest.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_drift_replay.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/rolling.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/plan_view.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/frontend.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card.mjs: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/setup_qa_render.mjs: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card_drift.mjs "$PINNED": NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/harness_headers.py: NOT RUN
reach-root: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/closure.py selftest: NOT RUN
self-test launch: NOT RUN
self-test policy-lint-mutants: NOT RUN
self-test fragment-check: NOT RUN
self-test lane-skip-decision: NOT RUN
self-test probe-bridge: NOT RUN
self-test plan-public: NOT RUN
self-test outside-intake: NOT RUN
self-test bottleneck-alert: NOT RUN
self-test scorecard: NOT RUN
self-test toolchain: NOT RUN
self-test replay_draws: NOT RUN
self-test round-metrics: NOT RUN
self-test token-ledger: NOT RUN
self-test session-yield: NOT RUN
self-test plant-recall: NOT RUN
self-test finder-overlap: NOT RUN
self-test owner-only-launcher: NOT RUN
self-test corpus-mirror: NOT RUN
self-test leak-detectors: NOT RUN
self-test owner-only-channel: NOT RUN
self-test d14-gh-inputs: NOT RUN
self-test early-red-replay: NOT RUN
self-test loop-ledger: NOT RUN
self-test field-coverage: NOT RUN
self-test day-chart: NOT RUN
self-test comment-poster: NOT RUN
self-test record-predicate-sweep: NOT RUN
self-test push-script-decisions: NOT RUN
self-test app-push: NOT RUN
self-test app-approval: NOT RUN
self-test merge-main-bot: NOT RUN
self-test superseded-run-canceller: NOT RUN
self-test figure-block: NOT RUN
self-test dependabot-merge-decision: NOT RUN
self-test dependency-graph-census: NOT RUN
self-test app-verdict-poster: NOT RUN
self-test verdict-bus: NOT RUN
self-test budget-raise-gate: NOT RUN
self-test machinery-ratchet: NOT RUN
self-test codeql-leg-scope: NOT RUN
self-test merge-fast-path: NOT RUN
self-test p3-move-ledger-and: NOT RUN
self-test temp-or-machine-path: NOT RUN
self-test bare-array-expansion: NOT RUN
self-test push-names-the-host: NOT RUN
self-test sweep-template: NOT RUN
self-test orchestrator-tick: NOT RUN
self-test selftest-wiring: NOT RUN
self-test review-strength-enumerator: NOT RUN
self-test critical-path-and-flow: NOT RUN
self-test d11lib: NOT RUN
self-test dora-keys: NOT RUN
self-test governance-cost: NOT RUN
self-test body-patch: NOT RUN
self-test regret-oracle: NOT RUN
self-test self-tests-outside-seat: NOT RUN
self-test ci-watcher: NOT RUN
self-test cloud-dispatcher: NOT RUN
self-test cloud-relay: NOT RUN
self-test obligations-ledger: NOT RUN
self-test post-merge-record-line: NOT RUN
self-test post-merge-bookkeeping: NOT RUN
self-test roster-queue-runner: NOT RUN
self-test owed-line-reader: NOT RUN
self-test topic-grammar: NOT RUN
self-test detached-launcher: NOT RUN
self-test delivery-row-writer: NOT RUN
self-test failure-log-reader: NOT RUN
self-test features-block: NOT RUN
self-test mutant-driver: NOT RUN
self-test handoff-push: NOT RUN
self-test handover-prompt: NOT RUN
self-test pr-merger: NOT RUN
self-test moved-path-reader: NOT RUN
self-test plan-table: NOT RUN
self-test gantt-drift: NOT RUN
self-test plan-page: NOT RUN
self-test dispatch-cap: NOT RUN
self-test ci-priority: NOT RUN
self-test open-driver: NOT RUN
self-test seat-gen: NOT RUN
self-test proof-watcher: NOT RUN
self-test ref-pruner: NOT RUN
self-test round-closeout: NOT RUN
self-test programme-pulse: NOT RUN
self-test record-row-generator: NOT RUN
self-test gh-read-run: NOT RUN
self-test resume-renderer: NOT RUN
self-test review-packet: NOT RUN
self-test review-carry: NOT RUN
self-test roster-editor: NOT RUN
self-test roster-ops-mutation-harness: NOT RUN
self-test stamp-round-close-mutation: NOT RUN
self-test ledger-mutation-harness: NOT RUN
self-test mandate-guard-mutation-harness: NOT RUN
self-test roster-library: NOT RUN
self-test roster-sync-reconciler: NOT RUN
self-test twin-run-reader: NOT RUN
self-test seat-venv-recipe: NOT RUN
self-test gh-call-log-shim: NOT RUN
self-test cloud-setup-profile: NOT RUN
self-test state-doc-writer: NOT RUN
self-test outside-contract: NOT RUN
self-test tick-loop: NOT RUN
self-test heartbeat-andon: NOT RUN
self-test beat-job-rows: NOT RUN
self-test selftest-absorb: NOT RUN
self-test hooks-setup: NOT RUN
self-test offline-spy: NOT RUN
self-test agy-local-ports: NOT RUN
self-test throwaway-git-helper: NOT RUN
self-test merge-train: NOT RUN
self-test head-readiness: NOT RUN
self-test batch-build: NOT RUN
self-test carry-check-and-the: NOT RUN
self-test train-launcher: NOT RUN
self-test figure-check: NOT RUN
self-test figure-census: NOT RUN
self-test pin-rule: NOT RUN
self-test github-rest-client: NOT RUN
self-test ci-prelude: NOT RUN
self-test ci-shards: NOT RUN
self-test gate-predicate: NOT RUN
self-test gate-sweep: NOT RUN
self-test code-scanning-alert-lister: NOT RUN
self-test ruleset-cut-over-instrument: NOT RUN
self-test sweep-driver: NOT RUN
self-test gantt-and-verdict-audit: NOT RUN
self-test survivor-list: NOT RUN
self-test mutant-router: NOT RUN
self-test ci-probe-instrument: NOT RUN
self-test code-scanning-wait: NOT RUN
self-test ci-predictor: NOT RUN
self-test local-alert-lister: NOT RUN
self-test alert-lister-mutants: NOT RUN
self-test prepr: NOT RUN
self-test open-pr: NOT RUN
self-test pr-args: NOT RUN
self-test beatd: NOT RUN
self-test update-pr: NOT RUN
self-test dev-controls: NOT RUN
self-test seat-controls: NOT RUN
self-test mutant-driver-anchors: NOT RUN
self-test selftest-scope: NOT RUN
self-test selftest-scope-mutants: NOT RUN
self-test unread: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/finite_boundary.py: NOT RUN

NOTE the plan names no closures, no coverage, no mutation: ask another record or GitHub for these
The script was ended from outside; what is marked NOT RUN did not run.
VERDICT: INCOMPLETE
