head=7120a89cddeb57a547c86cc87806e170ffe13cf5
target=7120a89cddeb57a547c86cc87806e170ffe13cf5
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=fec43ca7efef205f4873b695742cb0f03da0a885
run.sh rc=0 MODE: SCOPED -- 3 script(s) run, 38 scoped out.
selftests rc=0 selftest_scope.py select chose 43 steps (SCOPED); all ran rc 0 (the 5 detached waiters prepr, open-pr, pr-args, beatd, update-pr re-run after their launch step; the first attempt without it was a harness error, not a result)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: merge of origin/main was a no-op (already up to date). Selftests were run by extracting each selected step's run text from governance.yml and running it through tools/ci/selftest_step.sh with SELFTEST_TRACE empty. FAIL lines inside run.log are planted-defect output of passing scripts. owed-reds printed a list (not graded).
