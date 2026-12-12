head=17b56350cb7f88451e2188ab26dd2d815511ce2c
target=HEAD
main=db2027b50fee9da43a3c341ec6493d2c37dc625e
merged-tree=91855cb85b23c6f7be0af528dd5e150ed5f6afa0
run.sh rc=0 MODE: SCOPED -- 31 script(s) run, 10 scoped out.
selftests rc=0 scripts run: 84 steps selected by tools/ci/selftest_scope.py select (82 scoped plus launch and unread); 5 of them (prepr, open-pr, pr-args, beatd, update-pr) first failed from a runner bug (the scope file was not written so no detached self-test started), re-run after the fix and passing; all 84 steps pass
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS
Notes: run.sh's log has 74 lines beginning FAIL; they are negative-control assertions inside scripts that pass (the run summary reports 33 test scripts passed, 9 scoped out and not run). Merge of origin/main into the PR head was conflict-free. merge_train.py owed-reds printed (see its log in the scratchpad): exit 0.
METER started=2026-12-12T18:27:53Z finished=2026-12-12T19:31:58Z wall_s=3845 logs_bytes=2733329 model=claude-haiku-5-5
