head=6e6849800962633048e3cac57c3c2621628fb4e6
target=6e6849800962633048e3cac57c3c2621628fb4e6
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=a83a1e0f94795fb24380e2cfc02fa3763d8a4002
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 3 scoped out.  (40 passed; 2 scoped out and not run, per the final summary)
selftests rc=0 selftest_scope.py select chose 82 steps (MODE: SCOPED -- 82 step(s) run); all ran via governance.yml's own run text under tools/ci/selftest_step.sh, launch first and unread last: 0 failed (SELFTEST_TRACE off, so no drift/trace steps)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: PR head already contained origin/main (merge was "Already up to date"), so the merged tree is the head tree. owed-reds printed (rc 0) for the record. The run.log FAIL lines are a3 fixture demonstrations inside a script that exited 0.
