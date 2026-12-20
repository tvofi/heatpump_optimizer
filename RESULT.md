# CI proxy result: PR #4784 (c1d3b4c8)

head=c1d3b4c870d878bc778dc71174411a8608a09f8c
target=HEAD
main=93a8170c3dcef67257f9d7cf7b89527f67badcf8
merged-tree=d4e90899706211932e4e8273b09bf9b4fc28a562
run.sh rc=0 MODE: FULL -- every test script runs (reason: tests/closure.py changes the gate itself)
selftests rc=0 86 script(s) run (replay of governance.yml instrument-self-tests for pull_request, selection from tools/ci/selftest_scope.py)
structure rc=0
policy_lint rc=0 brief_lint rc=0 (lint.rc is the combined exit of both; 0 only if both are 0)
closure-no-copies rc=0

VERDICT: PASS

Notes:
- The merge of origin/main was a no-op: the PR head already contains origin/main, so the merged tree equals the head tree.
- The self-test step was run by a replay runner (same step order, same if: semantics, same tools/ci/selftest_step.sh shell), not by GitHub Actions. tests/stress.py ran inside run.sh and passed; it was not re-run alone.
- FAIL and Traceback lines in the run.sh log are fixture output from the test suite; the rc values decide.
- owed-reds printed only (not gating).

METER started=2026-12-20T19:29:14Z finished=2026-12-20T20:52:31Z wall_s=4997 logs_bytes=22758580
