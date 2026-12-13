head=1644ba4259360501b547d04bd0133b3dbfd6d0af
target=HEAD
main=9352f485a7d5c7ee8696ae7fe5b5a55fdaf3ffa1
merged-tree=f53275adbc16e789bc862933fa9515527dc9e0b4
run.sh rc=0 MODE: SCOPED -- 3 script(s) run, 38 scoped out.
selftests rc=0 43 of 43 selected steps (tools/ci/selftest_scope.py select --base 9352f485 --head HEAD) passed, names in the step logs
structure rc=0
policy_lint rc=0 brief_lint rc=0
no-copies rc=0
VERDICT: PASS

NOTES
- origin/main is already contained in HEAD ("Already up to date"), so the merged tree equals HEAD's tree. owed-reds (print only) rc=0.
- Every rc above is 0, so no failing-log tails apply.
- The gate log holds 70 lines tagged FAIL. Each is a planted-defect detection inside a harness (a3, a4, a5, a6, a8, a9, a10, a11, a12, a13, a16, hb), followed by an ok control line. The per-script results are PASSED ("ALL 3074 ENTITY CHECKS PASSED", "ALL 473 checks PASSED") and run.sh exited 0. The hb:positive_control and hb:changed_save lines are timing checks, and their FAIL lines show the box was loaded when they ran.
- Environment failures in the first self-test round, all fixed and re-run, none counted: (1) the steps write under $RUNNER_TEMP, which is unset in this shell, so budget-raise-gate and codeql-leg-scope read a missing file; (2) the detached-run prerequisites (launch step, bg/lib.sh, selftest-scope.txt) were not created, so pr-args, beatd, update-pr, open-pr, prepr failed; (3) my 200 s timeout killed the wrappers while their detached runs were still going, so those wrappers were re-run after completion. The reported results are the latest run of each step, with RUNNER_TEMP set.

TOKENS input_tokens=126 output_tokens=31245 cache_creation_input_tokens=95528 cache_read_input_tokens=6246387 turns=63
METER started=2026-12-13T02:43:40Z finished=2026-12-13T03:32:04Z wall_s=2904 logs_bytes=1301518 model=claude-haiku-5-5
