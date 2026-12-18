head=843f3434dfef37578a0f4262fa20460bcb00a098
target=843f3434dfef37578a0f4262fa20460bcb00a098
main=3f85f410e7b996a15c4fbc37860b9bf950b19f33
merged-tree=0893583eb267eea26d9a5020a66aca5ea6fdb1ff
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (first run rc=1: only tests/stress.py failed, 576s, run beside my self-test replay; re-run ALONE under gate lease rc=0, 123 checks passed; the a3:/a4: FAIL lines in run.log are null-control fixture output, not script failures)
selftests rc=0 83 steps selected by selftest_scope.py (MODE: SCOPED -- 83 step(s) run), all replayed from the merged worktree; prepr/open-pr/pr-args/beatd/update-pr first failed rc=1 only because my replay lacked selftest-scope.txt (replay fault), re-run after launch: all rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: PASS
TOKENS input_tokens=109 output_tokens=19810 cache_creation_input_tokens=92104 cache_read_input_tokens=2974624 turns=55
METER started=2026-12-18T12:49:41Z finished=2026-12-18T14:27:08Z wall_s=5847 logs_bytes=2988726 model=claude-sonnet-5-5
