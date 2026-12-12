head=eaadaaba11dcf821b2d8494f98e2f598ae4d295b
target=eaadaaba11dcf821b2d8494f98e2f598ae4d295b
main=15612092bf12006db7b44b28a458e807f25312f0
merged-tree=fef46c7b036498a9b2b9fba5d6b9388cd98816e6
run.sh rc=0 MODE: SCOPED -- 36 script(s) run, 5 scoped out. (38 TEST SCRIPT(S) PASSED; 4 SCOPED OUT AND NOT RUN)
selftests rc=0 selftest_scope.py select --base <merge-base>: MODE: SCOPED -- 82 step(s) run (of 133 gated), plus the ungated steps; all ran rc=0 (a hand runner over governance.yml's steps; it also ran the push-only `drift` step, which needs SELFTEST_TRACE and so is not part of a PR run, and that step refused for want of strace traces, which is expected and excluded)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes:
- origin/main equals the PR's merge base, so `git merge origin/main` was "Already up to date"; the merged tree is the head's tree.
- merge_train.py owed-reds rc=0 (print only): tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing, validate / validate-hacs.
- The two `FAIL a3:...` lines in run.log are the mutation arms of a script that passed (each is followed by the passing arm).
- tests/run.sh is not a full gate (scoped); typing and mutation jobs were not run by this seat.
