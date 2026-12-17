head=bb6c3928622ca8c68cc9a8e8745a7169ccf7d84f
target=bb6c3928622ca8c68cc9a8e8745a7169ccf7d84f
main=3efca419f5cf325ea99f6190ce0aa23aa48b92f3
merged-tree=272b0f2618622d72003e24344d3c76a02f295ed7
run.sh rc=0   MODE: SCOPED -- 37 script(s) run, 5 scoped out.
selftests rc=0 the 83 steps tools/ci/selftest_scope.py selected (MODE: SCOPED -- 83 step(s) run), replayed in one pass from the merged worktree; launch first. First pass: the five detached waiters (prepr, open-pr, pr-args, beatd, update-pr) failed only because my replay lacked $RUNNER_TEMP/selftest-scope.txt (replay fault, not a finding); re-run with that file written: all five rc 0, unread rc 0. Every other step rc 0.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
merge: branch already contained origin/main (merge was a no-op). run.sh ran stress inside the gate concurrently with the self-test replay; it passed (rc 0). merge_train owed-reds rc=0 (printed only).
VERDICT: PASS
TOKENS input_tokens=205 output_tokens=33313 cache_creation_input_tokens=219235 cache_read_input_tokens=4766497 turns=105
METER started=2026-12-16T23:37:46Z finished=2026-12-17T00:59:19Z wall_s=4893 logs_bytes=23184780 model=claude-sonnet-5-5
