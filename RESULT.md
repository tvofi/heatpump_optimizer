VERDICT: INCOMPLETE

head=dc840245bf838748d902e18f18e64ca5f3b29892
target=dc840245bf838748d902e18f18e64ca5f3b29892
main=d46b45d398089621ed95b75472d37d67034498f9
tree=2d2aeaa5f899eb6739e37b2618559fb7b89be509
job: governance.yml instrument-self-tests, steps 1 to 132 of 145 step items (the brief says 148)
PYTHONPATH=tests/hastub:custom_components:tests; GATE_SCOPE not used; PR-event env (SELFTEST_TRACE empty)
Steps with uses: checkout, setup-node and setup-python are emulated, not run.

PLANNED COMMANDS (rc or status):
  1 EMULATED rc=0 actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1  [emulated: repository already at the head by the seat setup]
  2 EMULATED rc=0 actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce  [emulated: node v22.24.0 present; workflow pins 22]
  3 PASS rc=0 Choose the self-tests this diff reaches
  4 SKIP-IF Install strace for the read-set measurement  [if false: env.SELFTEST_TRACE != '']
  5 PASS rc=0 Start the five slowest self-tests beside the rest of the job
  6 PASS rc=0 Refuse a corpus or record-mode check that survives its own deletion
  7 PASS rc=0 Show the fragment check refusing its own perturbation
  8 PASS rc=0 Show the lane-skip decision refusing every unsafe skip
  9 PASS rc=0 Show the probe bridge deriving the reference and refusing without a probed run
 10 PASS rc=0 Show the plan page stager refusing a page it may not publish
 11 PASS rc=0 Show the outside intake owing, answering once and refusing its fixtures
 12 PASS rc=0 Show the bottleneck alert tripping each rule once and silent on its null control
 13 PASS rc=0 Show the scorecard holding each of its lines to its null control
 14 PASS rc=0 Show the stable tools ref promoting only a machinery-green commit of main, fast-forward
 15 PASS rc=0 Show replay_draws passing gh's escape flag only where this gh has it
 16 PASS rc=0 Show the round metrics reading unread on an empty input and each read on a planted one
 17 PASS rc=0 Show the token ledger keying usage per seat and leaving an unledgered class unread
 18 PASS rc=0 Show the session reads counting rule loads, refusals with their outcome and workflow runs
 19 PASS rc=0 Show planted-defect recall refusing an unsound plant and reading unread on no input
 20 PASS rc=0 Show the two-finder overlap estimate counting after the judge and reading unread on no input
 21 PASS rc=0 Show the owner-only launcher's probe refusing an account that can publish
 22 PASS rc=0 Show the corpus mirror pausing at its cursor under a rate limit and resuming exactly
 23 PASS rc=0 Show the leak detectors firing on a planted twin and quiet once it is masked
 24 PASS rc=0 Show a planted owner-only canary reaching no public path of the audit pipeline
 25 PASS rc=0 Show the loop ledger reading unread on an empty or partial ledger and each read on a recorded one
 26 PASS rc=0 Show field coverage refusing each shape it exists to refuse
 27 PASS rc=0 Show the product page's day generator holding its planner invariants
 28 PASS rc=0 Show the comment poster refusing every body it cannot vouch for
 29 PASS rc=0 Show the record-predicate sweep refusing its own perturbations
 30 PASS rc=0 Show the push script's decisions refusing their own fixtures
 31 FAIL rc=1 Show the App push refusing its own fixtures  [ok   app_mint.sh: MINT_ID=hpo-approver reads hpo-approver.{appid.txt,pem}, not the author's | ok   (null control: no MINT_ID reads hpo-author.{appid.txt,pem}) | app_push self-test: 220 checks, 2 failed]
 32 PASS rc=0 Show the App approval refusing its own fixtures
 33 PASS rc=0 Show the merge-main bot refusing its own fixtures
 34 PASS rc=0 Show the superseded-run canceller refusing its own fixtures
 35 PASS rc=0 Show the figure-block renderer refusing its own fixtures
 36 PASS rc=0 Show the Dependabot merge decision refusing its own fixtures
 37 PASS rc=0 Show the dependency-graph census refusing its own fixtures
 38 PASS rc=0 Show the App verdict poster refusing its own fixtures
 39 PASS rc=0 Show the verdict bus refusing its own fixtures
 40 PASS rc=0 Show the budget-raise gate refusing its own fixtures
 41 PASS rc=0 Show the machinery ratchet refusing its own fixtures
 42 PASS rc=0 Show the CodeQL leg scope refusing every unsafe skip
 43 PASS rc=0 Show the merge fast path refusing its own fixtures
 44 PASS rc=0 Show the P3 move ledger and holdout check refusing their own fixtures
 45 PASS rc=0 Refuse a temp or machine path in a tracked script or decision
 46 PASS rc=0 Refuse a bare array expansion in a set -u script
 47 PASS rc=0 Refuse a push that names the host, and an unregistered pusher
 48 PASS rc=0 Render the sweep template, and the policy re-read predicate
 49 PASS rc=0 Show the orchestrator tick deciding its own fixtures
 50 PASS rc=0 Refuse a self-testing seat instrument that no step runs
 51 PASS rc=0 Show the review-strength enumerator deciding its own fixtures
 52 PASS rc=0 Show the critical-path and flow instruments deciding their own fixtures
 53 PASS rc=0 Show the body PATCH refusing its own fixtures
 54 EMULATED rc=0 actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0  [emulated: python-path output set to the seat interpreter]
 55 PASS rc=0 Show the regret oracle reading its planted and null controls
 56 PASS rc=0 Show the self-tests outside tools/audit/seat/ refusing their own fixtures
 57 PASS rc=0 Show the CI watcher refusing its own fixtures
 58 PASS rc=0 Show the cloud dispatcher refusing its own fixtures
 59 PASS rc=0 Show the cloud relay refusing its own fixtures
 60 PASS rc=0 Show the obligations ledger refusing its own fixtures
 61 PASS rc=0 Show the post-merge record line refusing its own fixtures
 62 PASS rc=0 Show the post-merge bookkeeping refusing its own fixtures
 63 PASS rc=0 Show the roster queue runner refusing its own fixtures
 64 PASS rc=0 Show the owed-line reader refusing a stale board and a lapsed acknowledgement
 65 PASS rc=0 Show the topic grammar refusing a bare number and a prefix as family members
 66 PASS rc=0 Show the detached launcher refusing its own fixtures
 67 PASS rc=0 Show the delivery-row writer refusing its own fixtures
 68 PASS rc=0 Show the failure-log reader refusing its own fixtures
 69 PASS rc=0 Show the features block refusing its own fixtures
 70 PASS rc=0 Show the mutant driver killing, sparing and restoring its own fixtures
 71 PASS rc=0 Show the handoff push refusing its own fixtures
 72 PASS rc=0 Show the handover prompt refusing its own fixtures
 73 PASS rc=0 Show the PR merger refusing its own fixtures
 74 PASS rc=0 Show the moved-path reader refusing its own fixtures
 75 PASS rc=0 Show the plan table refusing its own fixtures
 76 PASS rc=0 Show the gantt drift reader refusing its own fixtures
 77 PASS rc=0 Show the plan page refusing its own fixtures
 78 PASS rc=0 Show the dispatch cap refusing its own fixtures
 79 PASS rc=0 Show the CI-priority rule and the train pause refusing their own fixtures
 80 PASS rc=0 Show the open driver refusing its own fixtures
 81 PASS rc=0 Show the seat generation token and session lock refusing their own fixtures
 82 PASS rc=0 Show the proof watcher refusing its own fixtures
 83 PASS rc=0 Show the ref pruner refusing its own fixtures
 84 PASS rc=0 Show the round closeout refusing its own fixtures
 85 PASS rc=0 Show the programme pulse refusing its own fixtures
 86 PASS rc=0 Show the record-row generator refusing its own fixtures
 87 PASS rc=0 Show the workflow read runner refusing its own fixtures
 88 PASS rc=0 Show the resume renderer refusing its own fixtures
 89 PASS rc=0 Show the review packet refusing its own fixtures
 90 PASS rc=0 Show the review carry deciding its own fixtures
 91 PASS rc=0 Show the roster editor refusing its own fixtures
 92 PASS rc=0 Show the roster-ops mutation harness pinning its own plants
 93 PASS rc=0 Show the stamp round-close mutation harness pinning its own plants
 94 PASS rc=0 Show the ledger mutation harness pinning its own plants
 95 PASS rc=0 Show the mandate-guard mutation harness pinning its own plants
 96 PASS rc=0 Show the roster library refusing its own fixtures
 97 PASS rc=0 Show the roster-sync reconciler refusing its own fixtures
 98 PASS rc=0 Show the twin-run reader refusing its own fixtures
 99 PASS rc=0 Show the seat venv recipe refusing its own fixtures
100 PASS rc=0 Show the gh call-log shim refusing its own fixtures
101 PASS rc=0 Show the cloud setup profile refusing its own fixtures
102 PASS rc=0 Show the state-doc writer refusing its own fixtures
103 PASS rc=0 Show the outside-contributor contract (tools/pr/outside.py) refusing its own fixtures
104 PASS rc=0 Show the tick loop refusing its own fixtures
105 PASS rc=0 Show the heartbeat andon refusing its own fixtures
106 PASS rc=0 Show the beat's job rows refusing their own fixtures
107 PASS rc=0 Show the selftest-absorb beat row absorbing main's red runs at the tip and refusing its fixtures
108 PASS rc=0 Show the hook installer refusing its own fixtures
109 PASS rc=0 Show the offline spy refusing its own fixtures
110 PASS rc=0 Show the Antigravity local ports refusing unset env, host paths, and invalid states
111 PASS rc=0 Refuse a throwaway git repository built without the shared helper
112 PASS rc=0 Show the merge train refusing its own fixtures
113 PASS rc=0 Show the head-readiness table answering its own fixtures
114 PASS rc=0 Show the carry check and the queue pre-flight refusing their own fixtures
115 PASS rc=0 Show the train launcher refusing its own fixtures
116 PASS rc=0 Show the figure check refusing its own fixtures
117 PASS rc=0 Show the figure census pinning its counting rule
118 PASS rc=0 Show the pin rule refusing every probe and admitting its controls
119 PASS rc=0 Show the GitHub REST client (tools/ci/ghapi.py) refusing its own fixtures
120 PASS rc=0 Show the CI prelude (tools/ci/prelude.py) refusing its own fixtures
121 PASS rc=0 Show the fast-lane shard planner (tools/ci/shards.py) refusing its own fixtures
122 PASS rc=0 Show the gate predicate (tools/ci/gate.py) refusing its own fixtures
123 PASS rc=0 Show the gate sweep (tools/ci/sweep.py) refusing its own fixtures
124 PASS rc=0 Show the code-scanning alert lister (tools/ci/alert_list.py) refusing its own fixtures
125 PASS rc=0 Show the ruleset cut-over instrument (tools/ci/ruleset_cutover.py) refusing its own fixtures
126 NOT RUN
127 NOT RUN
128 NOT RUN
129 NOT RUN
130 NOT RUN
131 NOT RUN
132 NOT RUN

FAIL lines: 1
FAIL 31 Show the App push refusing its own fixtures rc=1: ok   app_mint.sh: MINT_ID=hpo-approver reads hpo-approver.{appid.txt,pem}, not the author's | ok   (null control: no MINT_ID reads hpo-author.{appid.txt,pem}) | app_push self-test: 220 checks, 2 failed
STEPS RUN: 125 of 132 (through step 125)
