Question: no defect exists on origin/main for this hotfix to fix; the red reads only on pull-request heads cut before #4209. Close this hotfix as no-change and have the stale heads take origin/main (the merge-main path), or name a different defect to fix?

Seat: fixer-r11-hotfix-selftest-scopes-pair. Base measured: origin/main 12c3eaaad88b7e2aff3611950c2d1221aa88ada9. No code was written.

## What was measured

1. Both arms pass at origin/main 12c3eaaad8 (job command lines, governance.yml step `self-tests-outside-seat` and the scope-shape step):
   - `python3 -I tools/audit/check_scopes.py --self-test --repo .` -> `SELF-TEST passed (every perturbed scope refused)`, rc=0
   - the scope-shape arm's harness -> `RESULT arms=48 failed=0`, rc=0
2. Both arms fail at #4148's head 1dfd1b9afeea (the tree job 148924980094 checked out: `git checkout ... -B fix/r11-d17-lower-setpoint-max`, a dispatch on the PR branch, no merge with main):
   - scope-shape arm -> `RESULT arms=48 failed=1`, rc=1
   - `python3 -I tools/audit/check_scopes.py --repo .` -> `FAIL D5 ... over ledger.max_units 4500: s10 holds 4564 units`
   The audit-scope self-test's failing arms in the CI log are the live-scope ones (`ledger arms: live False`, `default verdict: live False`, `default invocation: live rc=1`); `--open-cards ... unmarked rc=1 ['UNMARKED C2', 'UNMARKED C3']` is the arm's expected output, not a failure. The scope-shape arm fails for the same reason: it runs check_scopes over the live scopes plus its planted shape.
3. Cause: D5 seat s10 over ledger.max_units on trees lacking c1a4f2e18e (#4209, d30c3c1c4c). None of d30c3c1c4c, a70a1db678 (#4195), c30f7b682b, c1a4f2e18e is an ancestor of 1dfd1b9a (`git merge-base --is-ancestor`, each NOT). 1dfd1b9a is dated 2026-12-10 01:55Z; d30c3c1c4c 03:44Z.
4. Mutation of the cause: at origin/main, `git show c1a4f2e18e -- dev/audit/config/scopes.json | git apply -R` -> `FAIL D5 ... s10 holds 4587 units`, rc=1; restored -> passes (item 1). So #4209 did cure it; the premise that it persists after #4209 does not hold on main.
5. Census of open PR heads (`pulls?state=open`, 35 PRs; ancestor test on d30c3c1c4c): heads containing #4209 are 4222, 4221, 4211, 4153, 4067; their instrument-self-tests check-runs read success (d2d0118e15, 70bdaf37cc, d7e88db84b, b8f7b894cd) or queued (659b70e577). 1dfd1b9afe (#4148) reads failure twice. Every head not containing #4209 is expected red until it takes origin/main.

## Residual risk (not a defect today)

D5 margins at origin/main under ledger.max_units 4500: s7 4445 (one file, cannot be re-cut by cells), s5 4426, s9 4211. A branch adding comment-bearing lines to those cells crosses the cap again and reddens both arms the same way. A structural answer (cap per seat derived from the cell, or a re-cut rule in check_scopes) is a design question for the owner of the D5 ledger, not this hotfix.
Carry: dismissed: needs an orchestrator ruling first; no live group owns the D5 ledger cap.
