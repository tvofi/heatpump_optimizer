# RESULT: batchf-0bb87ad2-selftests-replay

head=0bb87ad2d4b0f6d9bf26619873e17dd89f8e7f05
target=0bb87ad2d4b0f6d9bf26619873e17dd89f8e7f05
main=659aa761a9d82437857193287e2270798c9fe431
tree=e1f1190ec4e6c3d5f3765ee6df28afd206274698

replay rc=1 (1875 s, logs/000.log)
self-test launch rc=0 (0 s, logs/001.log)
self-test policy-lint-mutants rc=0 (179 s, logs/002.log)
self-test fragment-check rc=0 (0 s, logs/003.log)
self-test lane-skip-decision rc=0 (0 s, logs/004.log)
self-test probe-bridge rc=0 (0 s, logs/005.log)
self-test plan-public rc=0 (0 s, logs/006.log)
self-test toolchain rc=0 (1 s, logs/007.log)
self-test round-metrics rc=0 (48 s, logs/008.log)
self-test session-yield rc=0 (8 s, logs/009.log)
self-test plant-recall rc=0 (2 s, logs/010.log)
self-test finder-overlap rc=0 (1 s, logs/011.log)
self-test owner-only-launcher rc=0 (71 s, logs/012.log)
self-test corpus-mirror rc=0 (90 s, logs/013.log)
self-test owner-only-channel rc=0 (80 s, logs/014.log)
self-test loop-ledger rc=0 (24 s, logs/015.log)
self-test field-coverage rc=0 (17 s, logs/016.log)
self-test comment-poster rc=0 (0 s, logs/017.log)
self-test push-script-decisions rc=0 (1 s, logs/018.log)
self-test app-push rc=0 (49 s, logs/019.log)
self-test app-approval rc=0 (36 s, logs/020.log)
self-test merge-main-bot rc=0 (0 s, logs/021.log)
self-test figure-block rc=0 (0 s, logs/022.log)
self-test dependency-graph-census rc=0 (0 s, logs/023.log)
self-test app-verdict-poster rc=0 (4 s, logs/024.log)
self-test verdict-bus rc=0 (127 s, logs/025.log)
self-test budget-raise-gate rc=0 (3 s, logs/026.log)
self-test machinery-ratchet rc=0 (6 s, logs/027.log)
self-test codeql-leg-scope rc=0 (0 s, logs/028.log)
self-test merge-fast-path rc=0 (0 s, logs/029.log)
self-test p3-move-ledger-and rc=0 (0 s, logs/030.log)
self-test temp-or-machine-path rc=0 (0 s, logs/031.log)
self-test bare-array-expansion rc=0 (1 s, logs/032.log)
self-test push-names-the-host rc=0 (24 s, logs/033.log)
self-test orchestrator-tick rc=0 (3 s, logs/034.log)
self-test selftest-wiring rc=0 (0 s, logs/035.log)
self-test review-strength-enumerator rc=0 (6 s, logs/036.log)
self-test critical-path-and-flow rc=0 (1 s, logs/037.log)
self-test body-patch rc=0 (31 s, logs/038.log)
self-test regret-oracle rc=0 (36 s, logs/039.log)
self-test self-tests-outside-seat: NOT RUN to its end yet: running for 3 min, last line: leaving out d12-installs: tests/doc_claims.py runs its arms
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
self-test selftest-scope: NOT RUN
self-test selftest-scope-mutants: NOT RUN
self-test unread: NOT RUN

    FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1137 over its budget 1065 | loop_cpu_ratio 0.4156 over its budget 0.2503]
    
    -- graded synthetic-dhw-only.json
    graded on the job's rulers: ref_ms 27.78 (class ref28), loop_ref_ms 83.62
    FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 2.763 over its budget 2.708 | loop_cpu_ratio 0.3124 over its budget 0.1838]
    ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle cpu
    ok   synthetic-dhw-only.json: the cpu arm doubles the whole span cpu_ratio times
    ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle memory
    the last lines:
    |   ok   synthetic-dhw-only.json: the replay ran to the end (confirmation)
    |   48 cycles over 84 entities in 12.5 s; cost {'cpu_ratio': 2.7633, 'peak_kib': 1987.2, 'loop_cpu_ratio': 0.3085, 'timed': 23, 'traced': 24, 'ref_ms': 28.270930999999777, 'loop_ref_ms': 84.66814999999971}
    | 
    | -- graded install-away.json
    |   graded on the job's rulers: ref_ms 27.78 (class None), loop_ref_ms 83.62
    |   ok   install-away.json: at least one cycle and one entity
    |   ok   install-away.json: finite
    |   ok   install-away.json: unit
    |   ok   install-away.json: state_class
    |   ok   install-away.json: no_default
    |   ok   install-away.json: agreement
    |   ok   install-away.json: cycle
    |   ok   install-away.json: not_frozen
    |   ok   install-away.json: away
    |   FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1137 over its budget 1065 | loop_cpu_ratio 0.4156 over its budget 0.2503]
    | 
    | -- graded synthetic-dhw-only.json
    |   graded on the job's rulers: ref_ms 27.78 (class ref28), loop_ref_ms 83.62
    |   ok   synthetic-dhw-only.json: at least one cycle and one entity
    |   ok   synthetic-dhw-only.json: finite
    |   ok   synthetic-dhw-only.json: unit
    |   ok   synthetic-dhw-only.json: state_class
    |   ok   synthetic-dhw-only.json: no_default
    |   ok   synthetic-dhw-only.json: agreement
    |   ok   synthetic-dhw-only.json: cycle
    |   ok   synthetic-dhw-only.json: not_frozen
    |   ok   synthetic-dhw-only.json: away
    |   FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 2.763 over its budget 2.708 | loop_cpu_ratio 0.3124 over its budget 0.1838]
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle cpu
    |   ok   synthetic-dhw-only.json: the cpu arm doubles the whole span cpu_ratio times
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle memory
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle loop
    |   ok   synthetic-dhw-only.json: the loop arm doubles the whole span loop_cpu_ratio times
    |   ok   AWAY_COVERED names committed fixtures
    |   ok   the doubled-cost arms are skipped on committed fixtures only, never all
    | 
    | replay lane wall time 1875.3 s
    |   ok   lane wall time within the pull-request replay job's headroom
    | 
    | 2 of 233 replay checks FAILED
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: replay rc=1: FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1137 over its budget 1065 | loop_cpu_ratio 0.4156 over its budget 0.2503]
VERDICT: INCOMPLETE
