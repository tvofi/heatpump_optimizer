head=47d1ccda4ec6353cfe235dab2b845db5c85165de
tree=3157bcefcefd055293f19d272eeca6281e9fa2de
main=47d1ccda4ec6353cfe235dab2b845db5c85165de
STATUS: PARTIAL snapshot; runner still running (PID 31676)
Step | rc | time | note
002 scope Choose the self-tests this diff reaches	0	0s	no if
004 launch Start the five slowest self-tests beside the rest of the job	0	0s	if treated as true: ${{ !cancelled() }}
005 policy-lint-mutants Refuse a corpus or record-mode check that survives its own d	0	231s	scope gate policy-lint-mutants true
006 fragment-check Show the fragment check refusing its own perturbation	0	0s	scope gate fragment-check true
007 lane-skip-decision Show the lane-skip decision refusing every unsafe skip	0	0s	scope gate lane-skip-decision true
008 probe-bridge Show the probe bridge deriving the reference and refusing wi	0	0s	scope gate probe-bridge true
009 plan-public Show the plan page stager refusing a page it may not publish	0	1s	scope gate plan-public true
010 outside-intake Show the outside intake owing, answering once and refusing i	0	13s	scope gate outside-intake true
011 bottleneck-alert Show the bottleneck alert tripping each rule once and silent	0	0s	scope gate bottleneck-alert true
012 scorecard Show the scorecard holding each of its lines to its null con	0	3s	scope gate scorecard true
013 toolchain Show the stable tools ref promoting only a machinery-green c	0	1s	scope gate toolchain true
014 replay_draws Show replay_draws passing gh's escape flag only where this g	0	0s	scope gate replay_draws true
015 round-metrics Show the round metrics reading unread on an empty input and 	0	62s	scope gate round-metrics true
016 token-ledger Show the token ledger keying usage per seat and leaving an u	0	2s	scope gate token-ledger true
017 session-yield Show the session reads counting rule loads, refusals with th	0	3s	scope gate session-yield true
018 plant-recall Show planted-defect recall refusing an unsound plant and rea	0	3s	scope gate plant-recall true
019 finder-overlap Show the two-finder overlap estimate counting after the judg	0	2s	scope gate finder-overlap true
020 owner-only-launcher Show the owner-only launcher's probe refusing an account tha	0	75s	scope gate owner-only-launcher true
021 corpus-mirror Show the corpus mirror pausing at its cursor under a rate li	0	119s	scope gate corpus-mirror true
022 leak-detectors Show the leak detectors firing on a planted twin and quiet o	0	1s	scope gate leak-detectors true
023 owner-only-channel Show a planted owner-only canary reaching no public path of 	0	95s	scope gate owner-only-channel true
024 loop-ledger Show the loop ledger reading unread on an empty or partial l	0	29s	scope gate loop-ledger true
025 field-coverage Show field coverage refusing each shape it exists to refuse	0	16s	scope gate field-coverage true
026 day-chart Show the product page's day generator holding its planner in	0	0s	scope gate day-chart true
027 comment-poster Show the comment poster refusing every body it cannot vouch 	0	0s	scope gate comment-poster true
028 record-predicate-sweep Show the record-predicate sweep refusing its own perturbatio	0	0s	scope gate record-predicate-sweep true
029 push-script-decisions Show the push script's decisions refusing their own fixtures	0	1s	scope gate push-script-decisions true
030 app-push Show the App push refusing its own fixtures	0	53s	scope gate app-push true
031 app-approval Show the App approval refusing its own fixtures	0	44s	scope gate app-approval true
032 merge-main-bot Show the merge-main bot refusing its own fixtures	0	0s	scope gate merge-main-bot true
033 superseded-run-canceller Show the superseded-run canceller refusing its own fixtures	0	1s	scope gate superseded-run-canceller true
034 figure-block Show the figure-block renderer refusing its own fixtures	0	0s	scope gate figure-block true
035 dependabot-merge-decision Show the Dependabot merge decision refusing its own fixtures	0	0s	scope gate dependabot-merge-decision true
036 dependency-graph-census Show the dependency-graph census refusing its own fixtures	0	0s	scope gate dependency-graph-census true
037 app-verdict-poster Show the App verdict poster refusing its own fixtures	0	5s	scope gate app-verdict-poster true
038 verdict-bus Show the verdict bus refusing its own fixtures	0	155s	scope gate verdict-bus true
039 budget-raise-gate Show the budget-raise gate refusing its own fixtures	0	5s	scope gate budget-raise-gate true
040 machinery-ratchet Show the machinery ratchet refusing its own fixtures	0	8s	scope gate machinery-ratchet true
041 codeql-leg-scope Show the CodeQL leg scope refusing every unsafe skip	0	0s	scope gate codeql-leg-scope true
042 merge-fast-path Show the merge fast path refusing its own fixtures	0	0s	scope gate merge-fast-path true
043 p3-move-ledger-and Show the P3 move ledger and holdout check refusing their own	0	0s	scope gate p3-move-ledger-and true
044 temp-or-machine-path Refuse a temp or machine path in a tracked script or decisio	0	0s	scope gate temp-or-machine-path true
045 bare-array-expansion Refuse a bare array expansion in a set -u script	0	1s	scope gate bare-array-expansion true
046 push-names-the-host Refuse a push that names the host, and an unregistered pushe	0	13s	scope gate push-names-the-host true
047 sweep-template Render the sweep template, and the policy re-read predicate	0	0s	scope gate sweep-template true
048 orchestrator-tick Show the orchestrator tick deciding its own fixtures	0	6s	scope gate orchestrator-tick true
049 selftest-wiring Refuse a self-testing seat instrument that no step runs	0	0s	scope gate selftest-wiring true
050 review-strength-enumerator Show the review-strength enumerator deciding its own fixture	0	7s	scope gate review-strength-enumerator true
051 critical-path-and-flow Show the critical-path and flow instruments deciding their o	0	1s	scope gate critical-path-and-flow true
052 body-patch Show the body PATCH refusing its own fixtures	0	36s	scope gate body-patch true
054 regret-oracle Show the regret oracle reading its planted and null controls	0	39s	scope gate regret-oracle true
055 self-tests-outside-seat Show the self-tests outside tools/audit/seat/ refusing their	0	515s	scope gate self-tests-outside-seat true
056 ci-watcher Show the CI watcher refusing its own fixtures	0	2s	scope gate ci-watcher true
057 cloud-dispatcher Show the cloud dispatcher refusing its own fixtures	0	13s	scope gate cloud-dispatcher true
058 cloud-relay Show the cloud relay refusing its own fixtures	0	231s	scope gate cloud-relay true
059 obligations-ledger Show the obligations ledger refusing its own fixtures	0	3s	scope gate obligations-ledger true
060 post-merge-record-line Show the post-merge record line refusing its own fixtures	0	0s	scope gate post-merge-record-line true
061 post-merge-bookkeeping Show the post-merge bookkeeping refusing its own fixtures	0	4s	scope gate post-merge-bookkeeping true
062 roster-queue-runner Show the roster queue runner refusing its own fixtures	0	3s	scope gate roster-queue-runner true
063 owed-line-reader Show the owed-line reader refusing a stale board and a lapse	0	0s	scope gate owed-line-reader true
064 topic-grammar Show the topic grammar refusing a bare number and a prefix a	0	0s	scope gate topic-grammar true
065 detached-launcher Show the detached launcher refusing its own fixtures	0	0s	scope gate detached-launcher true
066 delivery-row-writer Show the delivery-row writer refusing its own fixtures	0	0s	scope gate delivery-row-writer true
067 failure-log-reader Show the failure-log reader refusing its own fixtures	0	0s	scope gate failure-log-reader true
068 features-block Show the features block refusing its own fixtures	0	0s	scope gate features-block true
069 mutant-driver Show the mutant driver killing, sparing and restoring its ow	0	36s	scope gate mutant-driver true
070 handoff-push Show the handoff push refusing its own fixtures	0	2s	scope gate handoff-push true
071 handover-prompt Show the handover prompt refusing its own fixtures	0	0s	scope gate handover-prompt true
072 pr-merger Show the PR merger refusing its own fixtures	0	21s	scope gate pr-merger true
073 moved-path-reader Show the moved-path reader refusing its own fixtures	0	0s	scope gate moved-path-reader true
074 plan-table Show the plan table refusing its own fixtures	0	0s	scope gate plan-table true
075 gantt-drift Show the gantt drift reader refusing its own fixtures	0	0s	scope gate gantt-drift true
076 plan-page Show the plan page refusing its own fixtures	0	0s	scope gate plan-page true
077 dispatch-cap Show the dispatch cap refusing its own fixtures	0	0s	scope gate dispatch-cap true
078 ci-priority Show the CI-priority rule and the train pause refusing their	0	0s	scope gate ci-priority true
079 open-driver Show the open driver refusing its own fixtures	0	1s	scope gate open-driver true
080 seat-gen Show the seat generation token and session lock refusing the	0	6s	scope gate seat-gen true
081 proof-watcher Show the proof watcher refusing its own fixtures	0	0s	scope gate proof-watcher true
082 ref-pruner Show the ref pruner refusing its own fixtures	0	1s	scope gate ref-pruner true
083 round-closeout Show the round closeout refusing its own fixtures	0	1s	scope gate round-closeout true
084 programme-pulse Show the programme pulse refusing its own fixtures	0	1s	scope gate programme-pulse true
085 record-row-generator Show the record-row generator refusing its own fixtures	0	0s	scope gate record-row-generator true
086 gh-read-run Show the workflow read runner refusing its own fixtures	0	0s	scope gate gh-read-run true
087 resume-renderer Show the resume renderer refusing its own fixtures	0	0s	scope gate resume-renderer true
088 review-packet Show the review packet refusing its own fixtures	0	4s	scope gate review-packet true
089 review-carry Show the review carry deciding its own fixtures	0	4s	scope gate review-carry true
090 roster-editor Show the roster editor refusing its own fixtures	0	23s	scope gate roster-editor true
091 roster-ops-mutation-harness Show the roster-ops mutation harness pinning its own plants	0	3s	scope gate roster-ops-mutation-harness true
092 stamp-round-close-mutation Show the stamp round-close mutation harness pinning its own 	0	0s	scope gate stamp-round-close-mutation true
093 ledger-mutation-harness Show the ledger mutation harness pinning its own plants	0	1s	scope gate ledger-mutation-harness true
094 mandate-guard-mutation-harness Show the mandate-guard mutation harness pinning its own plan	0	0s	scope gate mandate-guard-mutation-harness true
095 roster-library Show the roster library refusing its own fixtures	0	3s	scope gate roster-library true
096 roster-sync-reconciler Show the roster-sync reconciler refusing its own fixtures	0	1s	scope gate roster-sync-reconciler true
097 twin-run-reader Show the twin-run reader refusing its own fixtures	0	0s	scope gate twin-run-reader true
098 seat-venv-recipe Show the seat venv recipe refusing its own fixtures	0	0s	scope gate seat-venv-recipe true
099 gh-call-log-shim Show the gh call-log shim refusing its own fixtures	0	6s	scope gate gh-call-log-shim true
100 cloud-setup-profile Show the cloud setup profile refusing its own fixtures	0	0s	scope gate cloud-setup-profile true
101 state-doc-writer Show the state-doc writer refusing its own fixtures	0	11s	scope gate state-doc-writer true
102 outside-contract Show the outside-contributor contract (tools/pr/outside.py) 	0	4s	scope gate outside-contract true
103 tick-loop Show the tick loop refusing its own fixtures	0	115s	scope gate tick-loop true
104 heartbeat-andon Show the heartbeat andon refusing its own fixtures	0	1s	scope gate heartbeat-andon true
105 beat-job-rows Show the beat's job rows refusing their own fixtures	0	56s	scope gate beat-job-rows true
106 selftest-absorb Show the selftest-absorb beat row absorbing main's red runs 	0	2s	scope gate selftest-absorb true
VERDICT: RUNNING partial
