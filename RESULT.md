VERDICT: INCOMPLETE

# instrument-self-tests job, second half, at d46b45d398089621ed95b75472d37d67034498f9

head=d46b45d398089621ed95b75472d37d67034498f9
target=d46b45d398089621ed95b75472d37d67034498f9
main=d46b45d398089621ed95b75472d37d67034498f9
tree=74fd39c4fc67aff24699f2bd98025d360d610f19

Scope: steps 73 to 145 of the job (the middle step 73 is also run here, so none falls between the halves), plus steps 3 (scope) and 5 (launch) as their prerequisites. Step 4 (strace install) and steps 142 to 144 are trace-only and are skipped by their own if: on this non-push run (SELFTEST_TRACE unset); steps 143 and 144 are uses: upload steps with no run body. Environment: PYTHONPATH=tests/hastub:custom_components:tests, PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 (scoped), no PREPR_FULL.

## Steps (file order)
- 3 scope: rc=0 -- Choose the self-tests this diff reaches
- 5 launch: rc=0 -- Start the five slowest self-tests beside the rest of the job
- 73 pr-merger: rc=0 -- Show the PR merger refusing its own fixtures
- 74 moved-path-reader: rc=0 -- Show the moved-path reader refusing its own fixtures
- 75 plan-table: rc=0 -- Show the plan table refusing its own fixtures
- 76 gantt-drift: rc=0 -- Show the gantt drift reader refusing its own fixtures
- 77 plan-page: rc=0 -- Show the plan page refusing its own fixtures
- 78 dispatch-cap: rc=0 -- Show the dispatch cap refusing its own fixtures
- 79 ci-priority: rc=0 -- Show the CI-priority rule and the train pause refusing their own fixtures
- 80 open-driver: rc=0 -- Show the open driver refusing its own fixtures
- 81 seat-gen: rc=0 -- Show the seat generation token and session lock refusing their own fixtures
- 82 proof-watcher: rc=0 -- Show the proof watcher refusing its own fixtures
- 83 ref-pruner: rc=0 -- Show the ref pruner refusing its own fixtures
- 84 round-closeout: rc=0 -- Show the round closeout refusing its own fixtures
- 85 programme-pulse: rc=0 -- Show the programme pulse refusing its own fixtures
- 86 record-row-generator: rc=0 -- Show the record-row generator refusing its own fixtures
- 87 gh-read-run: rc=0 -- Show the workflow read runner refusing its own fixtures
- 88 resume-renderer: rc=0 -- Show the resume renderer refusing its own fixtures
- 89 review-packet: rc=0 -- Show the review packet refusing its own fixtures
- 90 review-carry: rc=0 -- Show the review carry deciding its own fixtures
- 91 roster-editor: rc=0 -- Show the roster editor refusing its own fixtures
- 92 roster-ops-mutation-harness: rc=0 -- Show the roster-ops mutation harness pinning its own plants
- 93 stamp-round-close-mutation: rc=0 -- Show the stamp round-close mutation harness pinning its own plants
- 94 ledger-mutation-harness: rc=0 -- Show the ledger mutation harness pinning its own plants
- 95 mandate-guard-mutation-harness: rc=0 -- Show the mandate-guard mutation harness pinning its own plants
- 96 roster-library: rc=0 -- Show the roster library refusing its own fixtures
- 97 roster-sync-reconciler: rc=0 -- Show the roster-sync reconciler refusing its own fixtures
- 98 twin-run-reader: rc=0 -- Show the twin-run reader refusing its own fixtures
- 99 seat-venv-recipe: rc=0 -- Show the seat venv recipe refusing its own fixtures
- 100 gh-call-log-shim: rc=0 -- Show the gh call-log shim refusing its own fixtures
- 101 cloud-setup-profile: rc=0 -- Show the cloud setup profile refusing its own fixtures
- 102 state-doc-writer: rc=0 -- Show the state-doc writer refusing its own fixtures
- 103 outside-contract: rc=0 -- Show the outside-contributor contract (tools/pr/outside.py) refusing its own fixtures
- 104 tick-loop: rc=0 -- Show the tick loop refusing its own fixtures
- 105 heartbeat-andon: rc=0 -- Show the heartbeat andon refusing its own fixtures
- 106 beat-job-rows: rc=0 -- Show the beat's job rows refusing their own fixtures
- 107 selftest-absorb: rc=0 -- Show the selftest-absorb beat row absorbing main's red runs at the tip and refusing its fixtures
- 108 hooks-setup: rc=0 -- Show the hook installer refusing its own fixtures
- 109 offline-spy: rc=0 -- Show the offline spy refusing its own fixtures
- 110 agy-local-ports: rc=0 -- Show the Antigravity local ports refusing unset env, host paths, and invalid states
- 111 throwaway-git-helper: rc=0 -- Refuse a throwaway git repository built without the shared helper
- 112 merge-train: rc=0 -- Show the merge train refusing its own fixtures
- 113 head-readiness: rc=0 -- Show the head-readiness table answering its own fixtures
- 114 carry-check-and-the: rc=0 -- Show the carry check and the queue pre-flight refusing their own fixtures
- 115 train-launcher: rc=0 -- Show the train launcher refusing its own fixtures
- 116 figure-check: rc=0 -- Show the figure check refusing its own fixtures
- 117 figure-census: rc=0 -- Show the figure census pinning its counting rule
- 118 pin-rule: rc=0 -- Show the pin rule refusing every probe and admitting its controls
- 119 github-rest-client: rc=0 -- Show the GitHub REST client (tools/ci/ghapi.py) refusing its own fixtures
- 120 ci-prelude: rc=0 -- Show the CI prelude (tools/ci/prelude.py) refusing its own fixtures
- 121 ci-shards: rc=0 -- Show the fast-lane shard planner (tools/ci/shards.py) refusing its own fixtures
- 122 gate-predicate: rc=0 -- Show the gate predicate (tools/ci/gate.py) refusing its own fixtures
- 123 gate-sweep: rc=0 -- Show the gate sweep (tools/ci/sweep.py) refusing its own fixtures
- 124 code-scanning-alert-lister: rc=0 -- Show the code-scanning alert lister (tools/ci/alert_list.py) refusing its own fixtures
- 125 ruleset-cut-over-instrument: rc=0 -- Show the ruleset cut-over instrument (tools/ci/ruleset_cutover.py) refusing its own fixtures
- 126 sweep-driver: rc=0 -- Show the sweep driver (tools/audit/seat/sweep_driver.py) refusing its own fixtures
- 127 gantt-and-verdict-audit: rc=0 -- Show the beat's Gantt, verdict-audit, owed-watch and churn-guard instruments (sweep_gantt.py, verdict_audit.py, owed_watch.py, churn_guard.py) refusing their own fixtures
- 128 survivor-list: rc=0 -- Show the survivor-list check (tools/audit/seat/survivor_list.py) refusing its own fixtures
- 129 mutant-router: rc=0 -- Show the mutant router (tools/audit/seat/mutant_router.py) refusing its own fixtures
- 130 ci-probe-instrument: rc=0 -- Show the CI probe instrument (tools/audit/seat/ci_probe.py) refusing its own fixtures
- 131 code-scanning-wait: rc=0 -- Show the code-scanning wait (tools/ci/codescan_wait.py) driving alert_list over fakes
- 132 ci-predictor: rc=0 -- Show the CI predictor (tools/pr/ci_predict.py) predicting pr-contract's carry refusal
- 133 local-alert-lister: rc=0 -- Show the local alert lister (tools/pr/local_alerts.py) refusing its own fixtures
- 134 alert-lister-mutants: rc=0 -- Show the alert lister's mutants each refused by its self-test
- 135 prepr: rc=0 -- Show the pre-PR self-check refusing its own fixtures
- 136 open-pr: rc=0 -- Show the PR opener (delivery_row.sh's and pr_args.sh's self-tests) refusing its own fixtures
- 137 pr-args: rc=0 -- Show the PR argument builder refusing its own fixtures
- 138 beatd: rc=0 -- Show the supervised beat refusing its own fixtures
- 139 update-pr: rc=0 -- Show the PR updater (delivery_row.sh's and pr_args.sh's self-tests) refusing its own fixtures
- 140 selftest-scope: rc=0 -- Show the self-test scope (tools/ci/selftest_scope.py) refusing its own fixtures
- 141 selftest-scope-mutants: rc=0 -- Show the self-test scope refusing each mutant of its trace rules
- 142 drift: SKIPPED (if: SELFTEST_TRACE is unset on this event) -- Refuse a self-test read set the committed table misses
- 145 unread: rc=0 -- Refuse a detached self-test whose status no step read

## FAIL lines
(none)

## Known red
prepr 6b ("refuses a recording that exited non-zero as failed") passed in this run (logs/135-prepr.log has its ok line), so no known red reproduced.

## Run summary
72 planned step(s) rc 0; 0 rc != 0; 0 NOT RUN
VERDICT: PASS
