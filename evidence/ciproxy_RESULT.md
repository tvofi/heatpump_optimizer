head=13a46c7711caba329718fae83dbb98142b5d3c53
target=13a46c7711caba329718fae83dbb98142b5d3c53
main=2d8a4d093dd1c80de57d256f61254b739e57fd56
merged-tree=67c420022ecdb9eb97f15eb3ca373a3c79cfccca
run.sh rc=0 MODE: SCOPED -- 33 script(s) run, 9 scoped out.
selftests rc=0 83 selected steps per selftest_scope.py (launch first, then every selected step, then unread); the five detached waiters (prepr, open-pr, pr-args, beatd, update-pr) were re-run once after my replay omitted the scope step's selftest-scope.txt (replay fault, not the PR); all rc 0 on the re-run
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS
Notes: origin/main was already contained in HEAD (merge was "Already up to date"); merge-base = main. merge_train.py owed-reds rc=0 (print only). FAIL-prefixed lines in run.log are negative-control output of passing self-tests; run.sh rc is 0.
TOKENS input_tokens=134 output_tokens=23374 cache_creation_input_tokens=130622 cache_read_input_tokens=4294426 turns=69
METER started=2026-12-17T10:52:46Z finished=2026-12-17T11:54:12Z wall_s=3686 logs_bytes=3009520 model=claude-sonnet-5-5
