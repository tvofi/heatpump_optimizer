head=2d960d090165f03f968d9f9980b2b1939ec28733
target=2d960d090165f03f968d9f9980b2b1939ec28733
main=4c8394524d74a8aa1228baface554ea3921ca99e
merged-tree=082f4f37315683cf57bd33546a11150ebfe767ca
part=i
scope rc=0 seconds=0
launch rc=0 seconds=0
002-fragment-check rc=0 seconds=2
004-probe-bridge rc=0 seconds=0
006-toolchain rc=0 seconds=1
008-session-yield rc=0 seconds=8
010-finder-overlap rc=0 seconds=1
012-corpus-mirror rc=0 seconds=88
014-loop-ledger rc=0 seconds=26
016-comment-poster rc=0 seconds=0
018-app-push rc=0 seconds=51
020-merge-main-bot rc=0 seconds=0
022-dependency-graph-census rc=0 seconds=0
026-machinery-ratchet rc=0 seconds=7
028-merge-fast-path rc=0 seconds=0
030-temp-or-machine-path rc=0 seconds=0
032-push-names-the-host rc=0 seconds=30
034-selftest-wiring rc=0 seconds=0
036-critical-path-and-flow rc=0 seconds=1
038-regret-oracle rc=143 seconds=10
040-cloud-dispatcher rc=0 seconds=15
042-obligations-ledger rc=0 seconds=3
044-post-merge-bookkeeping rc=0 seconds=4
046-topic-grammar rc=0 seconds=0
048-handover-prompt rc=0 seconds=0
050-moved-path-reader rc=0 seconds=0
052-open-driver rc=0 seconds=1
054-round-closeout rc=0 seconds=1
056-review-packet rc=0 seconds=4
058-roster-editor rc=0 seconds=25
060-roster-sync-reconciler rc=0 seconds=1
062-gh-call-log-shim rc=0 seconds=7
064-outside-contract rc=0 seconds=4
066-beat-job-rows rc=0 seconds=59
068-hooks-setup rc=0 seconds=136
070-throwaway-git-helper rc=0 seconds=0
072-carry-check-and-the rc=0 seconds=0
074-ci-prelude rc=0 seconds=0
076-gantt-and-verdict-audit rc=0 seconds=23
078-mutant-router rc=0 seconds=0
080-ci-predictor rc=0 seconds=185
082-open-pr rc=0 seconds=0
084-beatd rc=0 seconds=0
086-selftest-scope rc=0 seconds=15
088-unread rc=1 seconds=0
024-verdict-bus rc=0 seconds=135
VERDICT: FAIL -- 088-unread rc=1 ('bg_unread: 5 started, 3 unread': pr-args, prepr, update-pr). Those three background self-tests are read only by odd-numbered steps, which belong to part e; this part's split leaves them unread. A replay-split artifact, not a tree failure, but not a PASS. 038-regret-oracle rc=143 on the first run; its re-run rc=0 (not counted above).

FAIL lines and the last 40 lines of each log with rc other than 0 (each line behind '    | '):

## 038-regret-oracle rc=143 seconds=10   (log: logs/pregret-oracle.log.gz)
    | (no FAIL line in this log)
    | -- last 40 lines --
    | Terminated

## 088-unread rc=1 seconds=0   (log: logs/punread.log.gz)
    | (no FAIL line in this log)
    | -- last 40 lines --
    | UNREAD pr-args: no step read its status
    | UNREAD prepr: no step read its status
    | UNREAD update-pr: no step read its status
    | bg_unread: 5 started, 3 unread

Notes:
- Selection: tools/ci/selftest_scope.py selects 87 step ids for BASE..HEAD (MODE: SCOPED). Gated steps for those ids number 88; regret-oracle-python is keyed to the regret-oracle output, so it runs with it.
- Replayed: scope, launch, then the 44 even-numbered of the 88 in governance.yml order, app-approval and verdict-bus deferred to the end. Odd-numbered steps are part e's.
- Not run in this replay: the checkout and setup-node uses: steps, and the strace install step (SELFTEST_TRACE empty). regret-oracle-python is a uses: step and was not replayed; its pip install was run inside regret-oracle, as the body does.
- Re-run: regret-oracle body re-run once with the same wrapper -> rc=0 (logs/rerun-regret-oracle.log.gz). The 143 ('Terminated' after 10 s) did not reproduce; no cause found in the log.
- Path sanitisation: host and tmp paths in logs replaced with <host-path> / <tmp-path>.
