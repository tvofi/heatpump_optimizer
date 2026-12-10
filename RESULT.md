head=e3de48dbb6f935af03d0aac83221639ded62b8ee
main=cb2072352a6ec1632474f33f0fc38860b1055dea
merged-tree=06b1f0348e3e1649deca537ff630d4d25df7dace
run.sh rc=0 MODE: SCOPED -- 31 script(s) run, 10 scoped out.
selftests rc=0 FULL (selftest_scope select: a gate file changed: tools/ci/selftest_closures.json); all 135 job steps replayed untraced via selftest_step.sh in a scratch clone, 0 failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: run.sh log contains FAIL-prefixed lines that are negative fixtures inside passing self-tests (rc 0). merge_train.py owed-reds rc=0 (print-only). Selftests ran without strace (SELFTEST_TRACE empty), as on a pull request.
