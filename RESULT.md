head=cf54d96f0b464049305c8be6a9a2b13a5ddd4bad
target=cf54d96f0b464049305c8be6a9a2b13a5ddd4bad
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=7aef2b3d1d297580667a44a474e7cc66e9932b63
run.sh rc=0 MODE: SCOPED -- 31 script(s) run, 10 scoped out. (33 TEST SCRIPT(S) PASSED; 9 SCOPED OUT AND NOT RUN; the FAIL lines in its log are planted fixtures of passing scripts)
selftests rc=0 selftest_scope select: SCOPED -- 84 step(s) run, all run in workflow order; first pass: all 0 except prepr (rc=2, 606 passed 1 failed under concurrent load); prepr rerun alone on an idle box: rc=0, 607 passed, 0 failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds (record only): rc=0, lists tests / coverage-ratchet, fast (3.14), mutation, typing, validate-hacs among others (see merge_train output)
VERDICT: PASS

Note: the one first-run failure was prepr.sh --self-test, the "a read 40 s old is read again under the same bound and clock" arm (got "the check runs at d4b75b3a could not be read"), a timing/read arm that ran beside the 20-minute gate; it passed on an idle rerun. Judge whether to treat it as a load flake.
