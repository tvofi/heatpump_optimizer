batch=e62f56bbf76f39a2da9adcb5ec0b825167a74618
tree=6d1cc3827fc714ae2237d0558557af6e090e1751
base=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
part=e2
VERDICT: PASS
Joined sweep of parts e and i: governance.yml instrument-self-tests, one list in workflow order, scope and launch first, app-approval and verdict-bus last. selftest_scope select reports MODE: FULL with 135 gated steps selected.
Replay: each run block through tools/ci/selftest_step.sh, PYTHONPATH=tests/hastub, PREPR_SKIP_* and HPO_CI_EVENT unset, SELFTEST_TRACE unset (no strace, settle, drift, or artifact steps). uses: steps (checkout, setup-node, setup-python, upload-artifact) not run. Steps run: 137 (135 gated plus launch and unread, ungated).
launch (Start the five slowest self-tests beside the rest of the job) rc=0 seconds=0
#1 policy-lint-mutants (Refuse a corpus or record-mode check that survives its own deletion) rc=0 seconds=233
#2 fragment-check (Show the fragment check refusing its own perturbation) rc=0 seconds=0
#3 lane-skip-decision (Show the lane-skip decision refusing every unsafe skip) rc=0 seconds=0
#4 probe-bridge (Show the probe bridge deriving the reference and refusing without a probed run) rc=0 seconds=0
#5 plan-public (Show the plan page stager refusing a page it may not publish) rc=0 seconds=1
#6 outside-intake (Show the outside intake owing, answering once and refusing its fixtures) rc=0 seconds=10
#7 bottleneck-alert (Show the bottleneck alert tripping each rule once and silent on its null control) rc=0 seconds=0
#8 scorecard (Show the scorecard holding each of its lines to its null control) rc=0 seconds=3
#9 toolchain (Show the stable tools ref promoting only a machinery-green commit of main, fast-forward) rc=0 seconds=1
#10 replay_draws (Show replay_draws passing gh's escape flag only where this gh has it) rc=0 seconds=0
#11 round-metrics (Show the round metrics reading unread on an empty input and each read on a planted one) rc=0 seconds=58
#12 token-ledger (Show the token ledger keying usage per seat and leaving an unledgered class unread) rc=0 seconds=2
#13 session-yield (Show the session reads counting rule loads, refusals with their outcome and workflow runs) rc=0 seconds=2
#14 plant-recall (Show planted-defect recall refusing an unsound plant and reading unread on no input) rc=0 seconds=2
#15 finder-overlap (Show the two-finder overlap estimate counting after the judge and reading unread on no input) rc=0 seconds=1
#16 owner-only-launcher (Show the owner-only launcher's probe refusing an account that can publish) rc=0 seconds=73
#17 corpus-mirror (Show the corpus mirror pausing at its cursor under a rate limit and resuming exactly) rc=0 seconds=125
#18 leak-detectors (Show the leak detectors firing on a planted twin and quiet once it is masked) rc=0 seconds=1
#19 owner-only-channel (Show a planted owner-only canary reaching no public path of the audit pipeline) rc=0 seconds=97
#20 loop-ledger (Show the loop ledger reading unread on an empty or partial ledger and each read on a recorded one) rc=0 seconds=29
#21 field-coverage (Show field coverage refusing each shape it exists to refuse) rc=0 seconds=16
#22 day-chart (Show the product page's day generator holding its planner invariants) rc=0 seconds=0
#23 comment-poster (Show the comment poster refusing every body it cannot vouch for) rc=0 seconds=0
#24 record-predicate-sweep (Show the record-predicate sweep refusing its own perturbations) rc=0 seconds=0
#25 push-script-decisions (Show the push script's decisions refusing their own fixtures) rc=0 seconds=1
#26 app-push (Show the App push refusing its own fixtures) rc=0 seconds=54
#27 merge-main-bot (Show the merge-main bot refusing its own fixtures) rc=0 seconds=0
#28 superseded-run-canceller (Show the superseded-run canceller refusing its own fixtures) rc=0 seconds=1
#29 figure-block (Show the figure-block renderer refusing its own fixtures) rc=0 seconds=0
#30 dependabot-merge-decision (Show the Dependabot merge decision refusing its own fixtures) rc=0 seconds=0
#31 dependency-graph-census (Show the dependency-graph census refusing its own fixtures) rc=0 seconds=0
#32 app-verdict-poster (Show the App verdict poster refusing its own fixtures) rc=0 seconds=5
#33 budget-raise-gate (Show the budget-raise gate refusing its own fixtures) rc=0 seconds=4
#34 machinery-ratchet (Show the machinery ratchet refusing its own fixtures) rc=0 seconds=8
#35 codeql-leg-scope (Show the CodeQL leg scope refusing every unsafe skip) rc=0 seconds=0
#36 merge-fast-path (Show the merge fast path refusing its own fixtures) rc=0 seconds=0
#37 p3-move-ledger-and (Show the P3 move ledger and holdout check refusing their own fixtures) rc=0 seconds=0
#38 temp-or-machine-path (Refuse a temp or machine path in a tracked script or decision) rc=0 seconds=0
#39 bare-array-expansion (Refuse a bare array expansion in a set -u script) rc=0 seconds=1
#40 push-names-the-host (Refuse a push that names the host, and an unregistered pusher) rc=0 seconds=16
#41 sweep-template (Render the sweep template, and the policy re-read predicate) rc=0 seconds=0
#42 orchestrator-tick (Show the orchestrator tick deciding its own fixtures) rc=0 seconds=4
#43 selftest-wiring (Refuse a self-testing seat instrument that no step runs) rc=0 seconds=0
#44 review-strength-enumerator (Show the review-strength enumerator deciding its own fixtures) rc=0 seconds=7
#45 critical-path-and-flow (Show the critical-path and flow instruments deciding their own fixtures) rc=0 seconds=1
#46 body-patch (Show the body PATCH refusing its own fixtures) rc=0 seconds=31
#47 regret-oracle (Show the regret oracle reading its planted and null controls) rc=0 seconds=43
#48 self-tests-outside-seat (Show the self-tests outside tools/audit/seat/ refusing their own fixtures) rc=0 seconds=533
#49 ci-watcher (Show the CI watcher refusing its own fixtures) rc=0 seconds=2
#50 cloud-dispatcher (Show the cloud dispatcher refusing its own fixtures) rc=0 seconds=13
#51 cloud-relay (Show the cloud relay refusing its own fixtures) rc=0 seconds=242
#52 obligations-ledger (Show the obligations ledger refusing its own fixtures) rc=0 seconds=3
#53 post-merge-record-line (Show the post-merge record line refusing its own fixtures) rc=0 seconds=0
#54 post-merge-bookkeeping (Show the post-merge bookkeeping refusing its own fixtures) rc=0 seconds=6
#55 roster-queue-runner (Show the roster queue runner refusing its own fixtures) rc=0 seconds=3
#56 owed-line-reader (Show the owed-line reader refusing a stale board and a lapsed acknowledgement) rc=0 seconds=0
#57 topic-grammar (Show the topic grammar refusing a bare number and a prefix as family members) rc=0 seconds=0
#58 detached-launcher (Show the detached launcher refusing its own fixtures) rc=0 seconds=0
#59 delivery-row-writer (Show the delivery-row writer refusing its own fixtures) rc=0 seconds=0
#60 failure-log-reader (Show the failure-log reader refusing its own fixtures) rc=0 seconds=0
#61 features-block (Show the features block refusing its own fixtures) rc=0 seconds=0
#62 mutant-driver (Show the mutant driver killing, sparing and restoring its own fixtures) rc=0 seconds=39
#63 handoff-push (Show the handoff push refusing its own fixtures) rc=0 seconds=2
#64 handover-prompt (Show the handover prompt refusing its own fixtures) rc=0 seconds=0
#65 pr-merger (Show the PR merger refusing its own fixtures) rc=0 seconds=26
#66 moved-path-reader (Show the moved-path reader refusing its own fixtures) rc=0 seconds=0
#67 plan-table (Show the plan table refusing its own fixtures) rc=0 seconds=0
#68 gantt-drift (Show the gantt drift reader refusing its own fixtures) rc=0 seconds=0
#69 plan-page (Show the plan page refusing its own fixtures) rc=0 seconds=1
#70 dispatch-cap (Show the dispatch cap refusing its own fixtures) rc=0 seconds=0
#71 ci-priority (Show the CI-priority rule and the train pause refusing their own fixtures) rc=0 seconds=0
#72 open-driver (Show the open driver refusing its own fixtures) rc=0 seconds=1
#73 seat-gen (Show the seat generation token and session lock refusing their own fixtures) rc=0 seconds=6
#74 proof-watcher (Show the proof watcher refusing its own fixtures) rc=0 seconds=0
#75 ref-pruner (Show the ref pruner refusing its own fixtures) rc=0 seconds=1
#76 round-closeout (Show the round closeout refusing its own fixtures) rc=0 seconds=1
#77 programme-pulse (Show the programme pulse refusing its own fixtures) rc=0 seconds=1
#78 record-row-generator (Show the record-row generator refusing its own fixtures) rc=0 seconds=0
#79 gh-read-run (Show the workflow read runner refusing its own fixtures) rc=0 seconds=0
#80 resume-renderer (Show the resume renderer refusing its own fixtures) rc=0 seconds=0
#81 review-packet (Show the review packet refusing its own fixtures) rc=0 seconds=4
#82 review-carry (Show the review carry deciding its own fixtures) rc=0 seconds=5
#83 roster-editor (Show the roster editor refusing its own fixtures) rc=0 seconds=26
#84 roster-ops-mutation-harness (Show the roster-ops mutation harness pinning its own plants) rc=0 seconds=4
#85 stamp-round-close-mutation (Show the stamp round-close mutation harness pinning its own plants) rc=0 seconds=0
#86 ledger-mutation-harness (Show the ledger mutation harness pinning its own plants) rc=0 seconds=2
#87 mandate-guard-mutation-harness (Show the mandate-guard mutation harness pinning its own plants) rc=0 seconds=0
#88 roster-library (Show the roster library refusing its own fixtures) rc=0 seconds=3
#89 roster-sync-reconciler (Show the roster-sync reconciler refusing its own fixtures) rc=0 seconds=1
#90 twin-run-reader (Show the twin-run reader refusing its own fixtures) rc=0 seconds=0
#91 seat-venv-recipe (Show the seat venv recipe refusing its own fixtures) rc=0 seconds=0
#92 gh-call-log-shim (Show the gh call-log shim refusing its own fixtures) rc=0 seconds=9
#93 cloud-setup-profile (Show the cloud setup profile refusing its own fixtures) rc=0 seconds=0
#94 state-doc-writer (Show the state-doc writer refusing its own fixtures) rc=0 seconds=13
#95 outside-contract (Show the outside-contributor contract (tools/pr/outside.py) refusing its own fixtures) rc=0 seconds=5
#96 tick-loop (Show the tick loop refusing its own fixtures) rc=0 seconds=118
#97 heartbeat-andon (Show the heartbeat andon refusing its own fixtures) rc=0 seconds=1
#98 beat-job-rows (Show the beat's job rows refusing their own fixtures) rc=0 seconds=69
#99 selftest-absorb (Show the selftest-absorb beat row absorbing main's red runs at the tip and refusing its fixtures) rc=0 seconds=3
#100 hooks-setup (Show the hook installer refusing its own fixtures) rc=0 seconds=179
#101 offline-spy (Show the offline spy refusing its own fixtures) rc=0 seconds=0
#102 agy-local-ports (Show the Antigravity local ports refusing unset env, host paths, and invalid states) rc=0 seconds=2
#103 throwaway-git-helper (Refuse a throwaway git repository built without the shared helper) rc=0 seconds=0
#104 merge-train (Show the merge train refusing its own fixtures) rc=0 seconds=96
#105 head-readiness (Show the head-readiness table answering its own fixtures) rc=0 seconds=0
#106 carry-check-and-the (Show the carry check and the queue pre-flight refusing their own fixtures) rc=0 seconds=0
#107 train-launcher (Show the train launcher refusing its own fixtures) rc=0 seconds=37
#108 figure-check (Show the figure check refusing its own fixtures) rc=0 seconds=0
#109 figure-census (Show the figure census pinning its counting rule) rc=0 seconds=0
#110 pin-rule (Show the pin rule refusing every probe and admitting its controls) rc=0 seconds=0
#111 github-rest-client (Show the GitHub REST client (tools/ci/ghapi.py) refusing its own fixtures) rc=0 seconds=0
#112 ci-prelude (Show the CI prelude (tools/ci/prelude.py) refusing its own fixtures) rc=0 seconds=0
#113 ci-shards (Show the fast-lane shard planner (tools/ci/shards.py) refusing its own fixtures) rc=0 seconds=0
#114 gate-predicate (Show the gate predicate (tools/ci/gate.py) refusing its own fixtures) rc=0 seconds=0
#115 gate-sweep (Show the gate sweep (tools/ci/sweep.py) refusing its own fixtures) rc=0 seconds=0
#116 code-scanning-alert-lister (Show the code-scanning alert lister (tools/ci/alert_list.py) refusing its own fixtures) rc=0 seconds=0
#117 ruleset-cut-over-instrument (Show the ruleset cut-over instrument (tools/ci/ruleset_cutover.py) refusing its own fixtures) rc=0 seconds=0
#118 sweep-driver (Show the sweep driver (tools/audit/seat/sweep_driver.py) refusing its own fixtures) rc=0 seconds=0
#119 gantt-and-verdict-audit (Show the beat's Gantt, verdict-audit, owed-watch and churn-guard instruments (sweep_gantt.py, verdict_audit.py, owed_watch.py, churn_guard.py) refusing their own fixtures) rc=0 seconds=36
#120 survivor-list (Show the survivor-list check (tools/audit/seat/survivor_list.py) refusing its own fixtures) rc=0 seconds=0
#121 mutant-router (Show the mutant router (tools/audit/seat/mutant_router.py) refusing its own fixtures) rc=0 seconds=0
#122 ci-probe-instrument (Show the CI probe instrument (tools/audit/seat/ci_probe.py) refusing its own fixtures) rc=0 seconds=3
#123 code-scanning-wait (Show the code-scanning wait (tools/ci/codescan_wait.py) driving alert_list over fakes) rc=0 seconds=0
#124 ci-predictor (Show the CI predictor (tools/pr/ci_predict.py) predicting pr-contract's carry refusal) rc=0 seconds=175
#125 local-alert-lister (Show the local alert lister (tools/pr/local_alerts.py) refusing its own fixtures) rc=0 seconds=0
#126 alert-lister-mutants (Show the alert lister's mutants each refused by its self-test) rc=0 seconds=0
#127 prepr (Show the pre-PR self-check refusing its own fixtures) rc=0 seconds=0
#128 open-pr (Show the PR opener (delivery_row.sh's and pr_args.sh's self-tests) refusing its own fixtures) rc=0 seconds=0
#129 pr-args (Show the PR argument builder refusing its own fixtures) rc=0 seconds=0
#130 beatd (Show the supervised beat refusing its own fixtures) rc=0 seconds=0
#131 update-pr (Show the PR updater (delivery_row.sh's and pr_args.sh's self-tests) refusing its own fixtures) rc=0 seconds=0
#132 selftest-scope (Show the self-test scope (tools/ci/selftest_scope.py) refusing its own fixtures) rc=0 seconds=15
#133 selftest-scope-mutants (Show the self-test scope refusing each mutant of its trace rules) rc=0 seconds=41
unread (Refuse a detached self-test whose status no step read) rc=0 seconds=0
#134 app-approval (Show the App approval refusing its own fixtures) rc=0 seconds=48
#135 verdict-bus (Show the verdict bus refusing its own fixtures) rc=0 seconds=147
METER started=2026-12-23T18:40:48Z finished=2026-12-23T19:33:31Z wall_s=3163 logs_bytes=1101655 model=claude-haiku-5-5
