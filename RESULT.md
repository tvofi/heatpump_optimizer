head=c6ee3caf9448e027c8bfe8faf859cdd713101ce7
target=HEAD
main=0670a3b6a6a679b8580595934506a2aaf8a6e9b8
merged-tree=a2f1cd4c4a269c472121cd5359544cc7ef297f43
run.sh rc=0 MODE: SCOPED -- 37 script(s) run, 4 scoped out.
selftests rc=0 (launch + the 82 steps selftest_scope.py select chose + unread; 84 ran, 0 failed)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes (not part of the verdict):
- TESTED = HEAD: LIVE pull/4258/head is c6ee3caf itself, so no merge-main step applied. Merged in a worktree at c6ee3caf with origin/main 0670a3b6 (merge commit 0d5c584b; merge was clean, no conflicts).
- run.sh ran its own three internal lanes; tests/stress.py ran alone inside it, after the other lanes finished. Its log has 61 lines matching FAIL, all inside passing scripts: planted-fixture assertions such as "FAIL a3:roster" and "FAIL a3:orjson". run.sh exited 0 and printed "39 TEST SCRIPT(S) PASSED; 3 SCOPED OUT", which differs from the MODE line's count of 37 run and 4 scoped out. Both are reported as printed.
- The self-test step had no runner of its own, so a serial local runner executed each selected step's run: text from governance.yml with bash -eo pipefail, without strace or the trace settings. The launch step's three bg_start entries (open-pr, pr-args, update-pr) still ran detached and overlapped the later steps; the other two slow self-tests ran in place. The unread check passed.
- Discarded attempts: one run stopped with SIGTERM at launch, and one period where two runners overlapped on the same worktree. In the overlap, self-tests-outside-seat printed rc=1 with FAIL D1/D2 owned-twice lines. The clean single run gave rc=0 for that step, and the cause is not known.
- No change was made to the pull request branch; the only write is this orphan commit on the ciproxy ref.

Last 60 lines of logs for nonzero rc: none (every rc is 0).

TOKENS input_tokens=172 output_tokens=41204 cache_creation_input_tokens=104448 cache_read_input_tokens=9331586 turns=86
METER started=2026-12-13T04:52:04Z finished=2026-12-13T07:22:37Z wall_s=9033 logs_bytes=2791705 model=claude-haiku-5-5
