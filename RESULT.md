head=e61e0539e0b2ddf98a9b5ddb2bc6434224d470da
main=b35557330c0567cb26266b2c537c520adde32d4e
merged-tree=0672414a87616bdc07d040c231ee4424ca98c17d
run.sh rc=0 MODE: SCOPED -- 30 script(s) run, 11 scoped out.
selftests rc=0 selftest_scope.py select: MODE: FULL -- every step runs (a gate file changed: ['tools/selftest_closures.json' -> tools/ci/selftest_closures.json]); all 134 run: blocks of governance.yml's instrument-self-tests job run in order by a local driver (scope/strace/drift/absorb/unread steps skipped: trace-only)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes:
- owed-reds rc=0 (print only).
- First selftest pass: 6 steps nonzero. Five (prepr, open-pr, pr-args, beatd, update-pr) were my driver's fault (it skipped the scope step, so launch started nothing); verdict-bus failed once on "null control: a dead holder's lock is taken over (P354)" (a timing arm). Re-run of launch, those five and verdict-bus: all rc 0. verdict-bus's single failure did not reproduce.
- run.sh log carries FAIL lines (a3:roster, a3:orjson, ...) printed by negative-control fixtures; the script itself exited 0.
