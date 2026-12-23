head=168acf8e0e219c4e108ffa2458fdaa1f0499846e
target=168acf8e0e219c4e108ffa2458fdaa1f0499846e
main=957fc661c1dac3969162e424fc1157738c600bd5
tree=3b251de988367eaaa925ef5c4932ff55a1c9a66b
merge: git merge --no-edit origin/main, clean (no conflict); merge commit 3b953a04b0f764340815d4f6f4a28d585611ad07

commands (rc):
- python3 tests/structure.py  rc=0  (STRUCTURE RATCHET PASSED)
- node tools/policy/policy_lint.mjs  rc=0  (TOTAL: 0 error(s) across 58 policy file(s); FIXTURE ok)
- node tools/policy/brief_lint.mjs  rc=0  (0 error(s) on each file shown; TOTAL: 0 error(s) across 43 file(s))
- python3 tests/closure.py no-copies  rc=0
- python3 tests/mutation_table.py --base 957fc661c1dac3969162e424fc1157738c600bd5 --max 0  rc=0  (MUTATION TABLE PASSED (empty pool); no mutant is both generatable and drivable)

FAIL lines: none.

Unpinned sites and survivors named: none (mutation pool empty at --max 0).

VERDICT: PASS
