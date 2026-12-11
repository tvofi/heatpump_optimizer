head=c8d14f4b881683118d9a93535ee2b34f54c80233
target=c8d14f4b881683118d9a93535ee2b34f54c80233
main=fdb191b008458b883db67c305ad4d21565e58e38
merged-tree=27f9176a64abaac1208dad9f5aead3ccc4a6e9f1
run.sh rc=0 MODE: SCOPED -- 3 script(s) run, 38 scoped out. (7 test scripts passed; 36 scoped out and not run, per the final line)
selftests rc=0 selftest_scope.py select --base origin/main chose 43 steps (MODE: SCOPED -- 43 step(s) run); all 45 applicable governance.yml instrument-self-tests steps (the 43 selected plus the always-run detached-starter step 4 and bg_unread step 142) rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes:
- Merge of origin/main into the PR head was "Already up to date" (PR head contains main); the merged tree is the PR head tree. PR diff vs main: dev/programme/delivery/4238.md, tests/features.py.
- My driver also ran step 139 ("Refuse a self-test read set the committed table misses"), rc=1 (UNMEASURED steps: no trace). That step is gated in CI by env.SELFTEST_TRACE != '' (push-only, strace); it is not part of a pull-request run and I ran it by mistake of my harness. Not counted above.
- FAIL lines in the run.sh log are features.py self-test fixtures; run.sh rc=0.
- merge_train.py owed-reds: exit 0 (print-only).
