# RESULT: batch-tools2-25e21cba-whole

head=25e21cba8e36db9b252c6994eee083f595340870
target=25e21cba8e36db9b252c6994eee083f595340870
main=5b44b10d9568a950a21596fb828b72a1576135c3
tree=1abf0d01fb611777c6bef7be4c08c0e4891a4e6f

fold_ledger check rc=0 (1 s, logs/000.log)
wave-script: Restore the check source from the base commit rc=0 (0 s, logs/001.log)
wave-script: Drive the wave script's branching rc=1 (3 s, logs/002.log)
wave-script: Refuse two readers of one concept that disagree rc=0 (22 s, logs/003.log)
wave-script: Show the agreement lane refusing each shape it exists to refuse rc=0 (0 s, logs/004.log)
wave-script: Check the bug-class register against the rounds in the tree rc=0 (1 s, logs/005.log)
node tools/policy/policy_lint.mjs rc=0 (66 s, logs/006.log)
node tools/policy/brief_lint.mjs rc=0 (111 s, logs/007.log)
python3 tests/closure.py no-copies rc=0 (10 s, logs/008.log)
python3 tests/env_drift.py --claims-only $PINNED rc=0 (0 s, logs/009.log)
python3 tests/structure.py rc=0 (33 s, logs/010.log)
python3 tests/class_ratchet.py rc=0 (76 s, logs/011.log)
run.sh rc=1 (5926 s, logs/012.log)
ha-start rc=2 (12 s, logs/013.log)
derive_closures: NOT RUN to its end yet: running for 21 min, last line: [06:33:11] record tests/harness_headers.py
closure-check: NOT RUN
coverage (the coverage job's measuring step): NOT RUN
mutation: NOT RUN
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
python3 tests/finite_boundary.py: NOT RUN
wave-script rc=1 (5 of 5 steps)

    FAIL the stamp, triage and decomposition drives threw: ENOENT: no such file or directory, open '$TMP/wave/.claude/workflows/web-decomp-stage.js'
    -- Every workflow script is driven
    ok   every .claude/workflows script has a drive
    FAIL every DRIVEN entry has its script no such file: web-decomp-stage.js
    FAIL every DRIVEN entry has its script no such file: web-decomp-stage.js
    FAIL (probe, expected) threw: deliberate
    ok   a throwing block is reported as a failure rather than ending the run
    
    FAIL (probe, expected) threw: deliberate
    ok   a throwing block is reported as a failure rather than ending the run
    
    324 passed, 2 failed
    the last lines:
    |   ok   the pass returns each dimension's judge-surviving count per step, refuted and unreproduced not counted (from judge)
    |   ok   and the register writer is told to write exactly that into dev/audit/config/rotation.json (from judge)
    |   ok   the read step is asked for each finding's step, or the count has nothing to key on
    |   ok   rulePaths is exported
    |   ok   and reads the same declared path globs as parseRuleFrontmatter (null control: the rule declares some)
    | -- P3: the architect, the plan reviewer, and the plan ref (R10-FLOW-AUDIT-PLAN)
    |   ok   an empty or absent draft roster stops P3
    |   ok   a triage that drops a verified finding stops P3
    |   ok   a triage that keeps one finding twice stops P3
    |   ok   a group with no move entry stops P3
    |   ok   a publish that is not a 40-hex commit stops P3
    |   ok   a plan the objective check refuses is not published (P3 stops)
    |   ok   a reviewer answering for another tree stops P3
    |   ok   a recorded verdict that is not a 40-hex commit stops P3
    |   ok   an approved plan is published once and its verdict recorded at a 40-hex commit
    |   ok   the read step is pointed at the audit-verify draft and measures the fork holdouts
    |   ok   the architect returns the objective block and the publish runs objective-check before the push (R11-ARCH-OBJECTIVE)
    |   ok   and the PLAN.json written carries the block the architect returned
    |   ok   and the publish schema requires objective_rc, so a publish that reports no check is refused
    |   ok   and the moves schema requires the objective block, so a reply without one is refused
    |   ok   the reviewer re-runs objective-check at the plan SHA
    |   ok   the reviewer is pointed at the published plan ref and its SHA
    |   ok   the verdict file carries the contract line with the SHA it answers for
    |   ok   the verdict push is the constant plan/r11 ref and opens no pull request
    |   ok   one revise round re-plans, re-publishes and approves, and the owner is not troubled
    |   ok   two revise rounds at most, then the owner gets the open points (no third review)
    |   ok   and the recorded verdict says the plan is not approved
    | -- The stamp, triage and decomposition scripts: what each guard keeps from running
    |   ok   web-stamp.js: green
    |   ok   web-stamp.js: main is red
    |   ok   web-stamp.js: held records not landed
    |   ok   web-triage.js: green
    |   FAIL the stamp, triage and decomposition drives threw: ENOENT: no such file or directory, open '$TMP/wave/.claude/workflows/web-decomp-stage.js'
    | -- Every workflow script is driven
    |   ok   every .claude/workflows script has a drive
    |   FAIL every DRIVEN entry has its script no such file: web-decomp-stage.js
    |   FAIL (probe, expected) threw: deliberate
    |   ok   a throwing block is reported as a failure rather than ending the run
    | 
    | 324 passed, 2 failed
    >>> FAILED: python3 tests/stress.py
    FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 255.4x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 268.9x over 3 re-solves (min 266.5x, max 275.7x); winter/tariff+pv+cycle at 267.9x its reference vs its own budget 212.
    ok   no scenario got dramatically cheaper without a re-record
    no scenario in the kernel doubt band
    ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
    the last lines of python3 tests/stress.py:
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 97.6 s of solver CPU against 1.3 s of reference CPU = 76.52x; same-host sweep CPU: 97.6 s vs baseline 95.0 s = 1.0279x over 54 scenario(s); factor is 1.414x (reference ratio 76.52x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded s
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 1.18x (352x x 1.1 wobble), sweep budget 0.90x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
    |   ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
    |   thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
    |   ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
    |   ok   no scenario hits the absolute pathological-solve ceiling
    | 
    | -- Economics
    |   ok   winter: cheaper than holding the setpoint
    |   ok   winter_extreme: cheaper than holding the setpoint
    |   ok   shoulder: cheaper than holding the setpoint
    |   ok   a flat price curve produces no fictitious saving
    |   ok   a flat price curve still respects comfort
    |   ok   a wider price spread yields a larger saving
    |   ok   a higher comfort weight is warmer, across the documented range
    |   ok   a higher comfort weight saves less, across the documented range
    |   ok   the README's comfort-weight table still holds
    |   ok   solver noise under an economically nil perturbation stays small
    |   ok   a capacity tariff lowers the projected peak
    |   ok   and does not wreck comfort doing it
    |   ok   a cycling cost reduces compressor starts
    |   ok   PV surplus is self-consumed
    |   ok   a more efficient heat pump is never worse, and is better somewhere
    |   ok   a leakier, larger house costs more to heat
    | 
    | -- Edge conditions
    |   ok   all 17 edge conditions produce a sound plan
    |   ok   an undersized pump runs flat out rather than giving up
    |   ok   negative prices are exploited rather than ignored
    |   ok   the baseline scenario plans electric hot water inside the 2 h horizon
    |   ok   an external heat source suppresses electric hot water
    |   ok   suppression lowers total electric DHW energy, not just moves it
    | 
    | 1 of 139 STRESS CHECKS FAILED
    the last lines:
    | error: File not found: `tests/hastub/homeassistant/package_constraints.txt`
NOTE the plan names no stress: ask another record or GitHub for these
REASON: wave-script: Drive the wave script's branching rc=1: FAIL the stamp, triage and decomposition drives threw: ENOENT: no such file or directory, open '$TMP/wave/.claude/workflows/web-decomp-stage.js'
REASON: run.sh rc=1: FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 255.4x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 268.9x over 3 re-solves (min 266.5x, max 275.7x); winter/tariff+pv+cycle at 267.9x its reference vs its ow
REASON: ha-start rc=2: error: File not found: `tests/hastub/homeassistant/package_constraints.txt`
VERDICT: INCOMPLETE
