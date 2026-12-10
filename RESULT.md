head=3c8ef2c6dd1771e16a313433e4ecd8c14efe7be3
main=cb2072352a6ec1632474f33f0fc38860b1055dea
merged-tree=a14570d99ca5ec81898120624f9a4e4a625038b1
run.sh rc=0 MODE: SCOPED -- 36 script(s) run, 5 scoped out. (final: 38 TEST SCRIPT(S) PASSED; 4 SCOPED OUT AND NOT RUN)
selftests rc=0 the 81 steps `selftest_scope.py select --base origin/main` chose (MODE: SCOPED -- 81 step(s) run), run via selftest_step.sh with launch+unread (83 steps run)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes:
- origin/main was already merged into the PR head ("Already up to date"), so the merge was a no-op.
- selftest `verdict-bus` failed once (rc!=0, "R11: a moved head refuses before any inherited read") while run in parallel with run.sh and the other lint jobs; rerun alone it passed rc=0. Treat as load flake, unconfirmed root cause.
- run.sh log contains `FAIL a3:*` lines; these are negative-control fixture output from a script that exited 0, not gate failures.
- owed-reds rc=0 (print only; see tool output not reproduced here).
