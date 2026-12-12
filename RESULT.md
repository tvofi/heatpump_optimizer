head=e78875523b95d679bea36f6c2c8833ebeb428534
target=HEAD
main=34f1196f9e2e5507311b30154e405ac13c212272
merged-tree=eeaf4f66aa4da76a5c32b08899ad39135887305a
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 82 steps selected by tools/ci/selftest_scope.py select (--base merge-base origin/main); 82 run via governance.yml instrument-self-tests run text: 77 passed in the first pass; prepr, open-pr, pr-args, beatd, update-pr failed the first pass only because the launch step's background lib was missing, and passed on a re-run after the launch step
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS
Notes: run.sh 40 test scripts passed, 2 scoped out. The FAIL a3:* lines in the gate log are negative-control assertions inside tests/entities.py, not failures. merge_train owed-reds ran and is in /root/ciproxy-logs/e-owed.log (print only).
METER started=2026-12-12T19:24:48Z finished=2026-12-12T20:41:16Z wall_s=4588 logs_bytes=2745946 model=claude-haiku-5-5
