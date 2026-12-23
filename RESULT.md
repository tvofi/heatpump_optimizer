batch=e62f56bbf76f39a2da9adcb5ec0b825167a74618
tree=6d1cc3827fc714ae2237d0558557af6e090e1751
base=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
part=i
selftest-scope: MODE: FULL (136 run steps selected, plus scope and launch)
scope rc=0 seconds=0
launch rc=0 seconds=0
step Choose the self-tests this diff reaches rc=0 0s
step Start the five slowest self-tests beside the rest of the job rc=0 0s
step 2 fragment-check rc=0 1s
step 4 probe-bridge rc=0 0s
step 6 outside-intake rc=0 10s
step 8 scorecard rc=0 3s
step 10 replay_draws rc=0 0s
step 12 token-ledger rc=0 2s
step 14 plant-recall rc=0 3s
step 16 owner-only-launcher rc=0 73s
step 18 leak-detectors rc=0 1s
step 20 loop-ledger rc=0 28s
step 22 day-chart rc=0 0s
step 24 record-predicate-sweep rc=0 0s
step 26 app-push rc=0 50s
step 28 merge-main-bot rc=0 1s
step 30 figure-block rc=0 0s
step 32 dependency-graph-census rc=0 0s
step 36 machinery-ratchet rc=0 8s
step 38 merge-fast-path rc=0 0s
step 40 temp-or-machine-path rc=0 0s
step 42 push-names-the-host rc=0 14s
step 44 orchestrator-tick rc=0 5s
step 46 review-strength-enumerator rc=0 8s
step 48 body-patch rc=0 30s
step 50 self-tests-outside-seat rc=0 446s
step 52 cloud-dispatcher rc=0 15s
step 54 obligations-ledger rc=0 4s
step 56 post-merge-bookkeeping rc=0 6s
step 58 owed-line-reader rc=0 0s
step 60 detached-launcher rc=0 0s
step 62 failure-log-reader rc=0 1s
step 64 mutant-driver rc=0 38s
step 66 handover-prompt rc=0 0s
step 68 moved-path-reader rc=0 0s
step 70 gantt-drift rc=0 0s
step 72 dispatch-cap rc=0 0s
step 74 open-driver rc=0 2s
step 76 proof-watcher rc=0 0s
step 78 round-closeout rc=0 1s
step 80 record-row-generator rc=0 1s
step 82 resume-renderer rc=0 0s
step 84 review-carry rc=0 5s
step 86 roster-ops-mutation-harness rc=0 5s
step 88 ledger-mutation-harness rc=0 2s
step 90 roster-library rc=0 3s
step 92 twin-run-reader rc=0 0s
step 94 gh-call-log-shim rc=0 9s
step 96 state-doc-writer rc=0 13s
step 98 tick-loop rc=0 118s
step 100 beat-job-rows rc=0 71s
step 102 hooks-setup rc=0 163s
step 104 agy-local-ports rc=0 3s
step 106 merge-train rc=0 85s
step 108 carry-check-and-the rc=0 1s
step 110 figure-check rc=0 0s
step 112 pin-rule rc=0 0s
step 114 ci-prelude rc=0 1s
step 116 gate-predicate rc=0 0s
step 118 code-scanning-alert-lister rc=0 0s
step 120 sweep-driver rc=0 0s
step 122 survivor-list rc=0 0s
step 124 ci-probe-instrument rc=0 3s
step 126 ci-predictor rc=0 138s
step 128 alert-lister-mutants rc=0 1s
step 130 open-pr rc=0 0s
step 132 beatd rc=0 0s
step 134 selftest-scope rc=0 15s
step 136 unread rc=1 0s
step 34 verdict-bus rc=0 156s
selected-count=136 part-i-ran=68 (even numbers: 2..136)
background self-tests: beatd rc=0, open-pr rc=0, pr-args rc=0, prepr rc=0, update-pr rc=0

VERDICT: FAIL -- step 136 (unread) rc=1: bg_unread reports prepr, pr-args and update-pr unread; their bg_wait waiter steps (governance.yml lines 1722, 1740, 1758) are in part e's half, so this replay split leaves them unread. All part-i steps otherwise rc=0. Needs the joined sweep with part e (or the orchestrator's rule for split replays) to clear.

FAIL lines:
UNREAD pr-args: no step read its status
UNREAD prepr: no step read its status
UNREAD update-pr: no step read its status
bg_unread: 5 started, 3 unread

Last 60 lines of step 136 log:
UNREAD pr-args: no step read its status
UNREAD prepr: no step read its status
UNREAD update-pr: no step read its status
bg_unread: 5 started, 3 unread

METER started=2026-12-23T17:49:52Z finished=2026-12-23T18:22:29Z wall_s=1957 logs_bytes=623540 model=claude-haiku-5-5
