head=ddaa547f289ce76f38c6fa9fe60150315fa2f95e
target=HEAD
main=34f1196f9e2e5507311b30154e405ac13c212272
merged-tree=02ee98bd10de63382fa0ac72dfb7a472f986b8bc
run.sh rc=0 MODE: SCOPED -- 37 script(s) run, 4 scoped out.
selftests rc=0 82 step(s) selected by selftest_scope.py select --base origin/main (MODE: SCOPED), plus the launch helper and unread check their chain needs
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

NOTES
- Live PR head equals HEAD (no movement). origin/main was already contained in HEAD, so the merge was a no-op ("Already up to date"); no conflicts.
- run.sh: the MODE line says 37 scripts run, 4 scoped out; its closing summary says 39 passed, 3 scoped out and not run. Both are reported as printed. The 73 FAIL-prefixed lines in the log are negative-control fixtures inside self-test scripts (for example "a3:roster fails when..."), each followed by the script's own ok/PASSED line. run.sh exited 0.
- selftests, first pass: 27 passed, 55 failed. All of those are harness faults, not code faults: 54 failed because the sandbox's inherited RUNNER_TEMP (/opt/hpo/runner-temp) does not exist, and 1 (regret-oracle) because a step-level PY expression referred to an unexpanded GitHub output (set to python3, the venv-ci interpreter). Re-run with RUNNER_TEMP set to a scratch directory: 50 passed, 5 failed because they need the bg/lib.sh helper written by the launch step. launch needs selftest-scope.txt, written from the selector output. Re-run as a chain: launch, prepr, open-pr, pr-args, beatd, update-pr, unread all rc 0.
- Step if: expressions were not evaluated; every selected step ran.
- owed-reds (print only, rc 0): arch-score, budget-raise-gate, codeql (3 legs), gate, governance (env-matrix, policy-docs, wave-script), hassfest, pr-contract, tests (arch-instrument, briefs, browser, closure-scope, closures, coverage, coverage-ratchet, fast 3.14, mutation, typing), validate-hacs.
- Not checked: the GitHub-side checks (ci.yml/tests.yml/codeql runs) and the full, unscoped gate.

METER started=2026-12-12T19:52:55Z finished=2026-12-12T21:06:43Z wall_s=4428 logs_bytes=3956879 model=withheld
