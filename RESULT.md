head=c7f42a690d02337c2a5f834a77811682b375f7cf
target=HEAD
main=06ec32cd4eb813ca492a43e1ff22a73c467993b7
merged-tree=b707999d9e710e8585632c2d18cffcd7189cd171
run.sh rc=0 MODE: SCOPED -- 31 script(s) run, 10 scoped out.
selftests rc=0 84 steps selected by selftest_scope.py select, run with the instrument-self-tests job's own run text, plus the ungated launch and unread steps
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes (not verdict inputs):
- run.sh: 33 test scripts passed, 9 scoped out. Its output holds 67 lines containing FAIL; all sit inside negative-control perturbation checks, with 0 script-level failures and rc=0.
- The gate lease (ciproxy-4155) lapsed at 18:17:51 mid-run and was re-taken under the same label; nothing was queued behind it.
- Self-tests: a first pass skipped the ungated launch step, so 5 gated steps failed on a missing lib.sh. A second pass ran scope with the selected ids, then launch, then the 5 gated steps, then unread; all rc=0.
- owed-reds (print only) rc=0.
- Model id withheld per repository policy.
METER started=2026-12-12T17:45:30Z finished=2026-12-12T19:31:50Z wall_s=6380 logs_bytes=3521558 model=withheld
