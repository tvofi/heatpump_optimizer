head=7168fb476b884b896f894af261c9e7ad36d089f6
target=7168fb476b884b896f894af261c9e7ad36d089f6
main=99d5cea938fce3eb7836ee9f6c272274def7d642
merged-tree=36d5cfd4376d26a29994a6cab34877f59f9a219b
run.sh rc=0   MODE: SCOPED -- 28 script(s) run, 14 scoped out.
selftests rc=0 83 steps selected by selftest_scope.py select (all rc 0 in the replay; see note)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- The merge of origin/main into the head was a no-op (head already contains main), so the tested tree is the head's.
- merge_train.py owed-reds rc=0 (print only).
- Self-test replay, pass 1: the five detached steps (prepr, open-pr, pr-args, beatd, update-pr) failed rc=1 because my replay skipped the job's scope step, so $RUNNER_TEMP/selftest-scope.txt was absent and launch started nothing. That is the replay's fault, not the PR's. I wrote the file from the select output and re-ran launch plus those five.
- Pass 2 (those five ran beside the main gate and the replay): beatd, open-pr, pr-args, update-pr rc=0; prepr rc=2 with 2 FAILs: 'and passes a seat body there (null control) (got 143, wanted 0)' and 'printing an ok line, so a skipped step is visible (got 0, wanted 1)' (606 passed, 2 failed). Machine was loaded by the concurrent gate.
- Pass 3 (nothing else running): launch, prepr, open-pr, pr-args, beatd, update-pr all rc=0, prepr 770 s.
- tests/stress.py did not fail in run.sh; no alone-rerun needed.

TOKENS input_tokens=222 output_tokens=28127 cache_creation_input_tokens=130401 cache_read_input_tokens=3768070 turns=112
METER started=2026-12-17T21:07:16Z finished=2026-12-17T23:01:19Z wall_s=6843 logs_bytes=5786333 model=claude-sonnet-5-5
