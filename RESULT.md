# RESULT: ciproxy-g2g1-a5b49561-rest

head=a5b4956115a9a399e00bf0a157b2f22779569653
target=a5b4956115a9a399e00bf0a157b2f22779569653
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=b811721390a188de171cc045ac4ceb5e776e0a92

python3 -I tools/audit/fold_ledger.py check rc=0 (1 s, logs/000.log)
wave-script: Restore the check source from the base commit rc=0 (0 s, logs/001.log)
wave-script: Drive the wave script's branching rc=0 (5 s, logs/002.log)
wave-script: Refuse two readers of one concept that disagree rc=0 (37 s, logs/003.log)
wave-script: Show the agreement lane refusing each shape it exists to refuse rc=0 (1 s, logs/004.log)
wave-script: Check the bug-class register against the rounds in the tree rc=0 (2 s, logs/005.log)
node tools/policy/policy_lint.mjs rc=0 (92 s, logs/006.log)
node tools/policy/brief_lint.mjs rc=0 (164 s, logs/007.log)
python3 tests/closure.py no-copies: NOT RUN
python3 tests/env_drift.py --claims-only: NOT RUN
python3 tests/structure.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/class_ratchet.py: NOT RUN
self-test launch: NOT RUN
self-test policy-lint-mutants: NOT RUN
self-test fragment-check: NOT RUN
self-test lane-skip-decision: NOT RUN
self-test probe-bridge: NOT RUN
self-test plan-public: NOT RUN
self-test toolchain: NOT RUN
self-test round-metrics: NOT RUN
self-test token-ledger: NOT RUN
self-test session-yield: NOT RUN
self-test plant-recall: NOT RUN
self-test owner-only-launcher: NOT RUN
self-test corpus-mirror: NOT RUN
self-test owner-only-channel: NOT RUN
self-test early-red-replay: NOT RUN
self-test loop-ledger: NOT RUN
self-test field-coverage: NOT RUN
self-test comment-poster: NOT RUN
self-test push-script-decisions: NOT RUN
self-test app-push: NOT RUN
self-test app-approval: NOT RUN
self-test merge-main-bot: NOT RUN
self-test figure-block: NOT RUN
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
self-test orchestrator-tick: NOT RUN
self-test selftest-wiring: NOT RUN
self-test review-strength-enumerator: NOT RUN
self-test critical-path-and-flow: NOT RUN
self-test dora-keys: NOT RUN
self-test governance-cost: NOT RUN
self-test body-patch: NOT RUN
self-test regret-oracle: NOT RUN
self-test self-tests-outside-seat: NOT RUN
self-test cloud-dispatcher: NOT RUN
self-test cloud-relay: NOT RUN
self-test obligations-ledger: NOT RUN
self-test post-merge-record-line: NOT RUN
self-test post-merge-bookkeeping: NOT RUN
self-test roster-queue-runner: NOT RUN
self-test topic-grammar: NOT RUN
self-test mutant-driver: NOT RUN
self-test handover-prompt: NOT RUN
self-test pr-merger: NOT RUN
self-test moved-path-reader: NOT RUN
self-test plan-page: NOT RUN
self-test open-driver: NOT RUN
self-test ref-pruner: NOT RUN
self-test round-closeout: NOT RUN
self-test record-row-generator: NOT RUN
self-test review-packet: NOT RUN
self-test review-carry: NOT RUN
self-test roster-editor: NOT RUN
self-test roster-library: NOT RUN
self-test roster-sync-reconciler: NOT RUN
self-test seat-venv-recipe: NOT RUN
self-test gh-call-log-shim: NOT RUN
self-test state-doc-writer: NOT RUN
self-test outside-contract: NOT RUN
self-test tick-loop: NOT RUN
self-test beat-job-rows: NOT RUN
self-test selftest-absorb: NOT RUN
self-test hooks-setup: NOT RUN
self-test agy-local-ports: NOT RUN
self-test throwaway-git-helper: NOT RUN
self-test merge-train: NOT RUN
self-test batch-build: NOT RUN
self-test carry-check-and-the: NOT RUN
self-test pin-rule: NOT RUN
self-test ci-prelude: NOT RUN
self-test ci-shards: NOT RUN
self-test gantt-and-verdict-audit: NOT RUN
self-test survivor-list: NOT RUN
self-test mutant-router: NOT RUN
self-test ci-probe-instrument: NOT RUN
self-test ci-predictor: NOT RUN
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
wave-script rc=0 (5 of 5 steps)

NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: INCOMPLETE
