head=9b06298b68023cab19a7c2b9d87eb4c949029a30
target=9b06298b68023cab19a7c2b9d87eb4c949029a30
main=3b50a93ddc92ca8d5ad41f8b39713af70dc03790
merged-tree=5a73457c6d258ab57f93c071c46912f7d6adaa1c
run.sh rc=0 MODE: SCOPED -- 41 script(s) run, 2 scoped out.
selftests rc=0 (alone-run result; see note) 83 selected steps replayed: 86 lines in the replay log; the only nonzero was prepr (rc 2 beside run.sh, rc 0 re-run alone, 608 passed 0 failed); verdict-bus rc 0 (128 s)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: PASS

Note: first-run prepr self-test (tools/pr/prepr.sh --self-test) beside run.sh: rc 2, '606 passed, 2 failed'. FAIL lines:
    FAIL a commit with no check run yet is read cold with the other 519 (no red stands) (got 3:the check runs at 1ad2b5eb615b00ce7bde73b78e602cf91f02c345 could not be read, so the ancestry reds are UNCHECKED this run, not confirmed empty:377, wanted 0::520)
    FAIL a red landing on that commit in the hour is named on the warm read: it and the tip alone are read again, never kept (got 0:closures:145, wanted 0:closures:2)
Alone, after every other check finished: rc 0, 608 passed, 0 failed. tests/stress.py ran inside run.sh with nothing else running (rc 0). verdict-bus passed in the first run.
TOKENS input_tokens=173 output_tokens=22864 cache_creation_input_tokens=156381 cache_read_input_tokens=7117629 turns=90
METER started=2026-12-19T05:46:42Z finished=2026-12-19T07:04:49Z wall_s=4687 logs_bytes=3132104 model=claude-sonnet-5-5
