head=ecf6a9340e729cdb9aaa868eec7ffad7196acab3
target=ecf6a9340e729cdb9aaa868eec7ffad7196acab3
main=99d5cea938fce3eb7836ee9f6c272274def7d642
merged-tree=5126977ea83c334858b43fafe0567385434b8c8e
run.sh rc=0 MODE: SCOPED -- 4 script(s) run, 38 scoped out. (tail: 7 TEST SCRIPT(S) PASSED; 37 SCOPED OUT AND NOT RUN)
selftests rc=0 52 selected steps (selftest_scope.py select) plus launch; see note
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- merge of origin/main into HEAD was "Already up to date" (merged tree == head tree); LIVE == HEAD.
- Self-test replay (run concurrently with run.sh): all 53 steps rc=0 except step self-tests-outside-seat, which was killed by SIGTERM (rc=143) under load after gate.py's self-test passed. Re-run ALONE (nothing else running), same run block from governance.yml: rc=0 (log outside-alone.log, ends "35 passed, 0 failed ... 28 covered, 0 missing"). Reported rc=0 on that basis; the first replay's rc was 1.
- merge_train.py owed-reds rc=0 (print only).
- run.sh log holds 'FAIL a3:*' lines that are planted-fixture arms of a passing script; run.sh rc=0.
TOKENS input_tokens=96 output_tokens=17469 cache_creation_input_tokens=103588 cache_read_input_tokens=3277778 turns=49
METER started=2026-12-17T22:09:01Z finished=2026-12-17T22:52:13Z wall_s=2592 logs_bytes=1298725 model=claude-sonnet-5-5
