head=023de896632f531bcb4737739ddf8ae7f8349a49
target=023de896632f531bcb4737739ddf8ae7f8349a49
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=c16ba0e78a379e74dbfcfef8056fcf110d3dc57a
run.sh rc=0 MODE: SCOPED -- 35 script(s) run, 6 scoped out. (37 TEST SCRIPT(S) PASSED; 5 SCOPED OUT AND NOT RUN)
selftests rc=0 82 steps selected by selftest_scope.py select --base origin/main --head HEAD (of 133 gated); each step's run: text executed in the merged worktree, all rc 0; the five background self-tests (prepr, open-pr, pr-args, beatd, update-pr) started by the launch step and read by their waiters, rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: head is the live PR head (LIVE == HEAD); origin/main was already merged into it, so the merged tree equals the head tree. The `FAIL a3:*` lines in run.log are the gate's own negative-control fixtures; run.sh rc is 0. merge_train.py owed-reds printed the owed required contexts list (record only): policy-docs, wave-script, hassfest, pr-contract, arch-instrument, briefs, browser, closure-scope, closures, coverage, coverage-ratchet, fast (3.14), mutation, typing, validate-hacs.
