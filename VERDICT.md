Fix review: merge 701205823e1b43edf6312c18e549b276309608f5

bus-nonce: 52329297102b09d55c9bcd4114f8c4d5

## Summary

Round 1 (full scope, no prior reviewed head). The diff against the merge base a59a1b0d9a is one self-test arm in `tools/audit/check_scopes.py` (4 insertions) plus the PR's own delivery row. The arm pins the closed lower bound of `ledger_unread`'s window, and the mutation proof reproduces at both ends.

## Evidence

- RESULT mutation-proof: at the head, `ledger_unread`'s `a <= at(r["t"]) < b` (line 1443) changed to `a < at(...)` makes `check_scopes.py --repo . --self-test` print `SELF-TEST FAILED`, rc 1. The one false arm is `--round null: a seat class whose only row is at the window's first second is read` (ev/mut-head.log). Restored, it prints `SELF-TEST passed (every perturbed scope refused)`, rc 0.
- RESULT base-survivor: the same mutant at merge base a59a1b0d9a prints `SELF-TEST passed`, rc 0, which confirms the body's claim that the mutant survived on main (ev/review-run.txt).
- RESULT neighbouring mutant: upper bound `< b` changed to `<= b` in the same line also fails the head self-test, so the existing late-row arm holds the other bound.
- RESULT null control: the unmutated head self-test passes, and the new arm is itself a null arm (no gap, no unread line).
- RESULT structure: `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`.
- RESULT merge: `git merge-tree --write-tree origin/main 701205823e` exits 0 against origin/main 2749f54803 with no conflict.
- RESULT version: VERSION, the manifest and RELEASE_NOTES.md are untouched in the three-dot diff. No claim file and no golden fixture moved, so step 4 is vacuous. No budget, closure or INERT entry changed, so step 14 is vacuous.
- RESULT CI: `merge_train.py classify 701205823e1b43edf6312c18e549b276309608f5 --pr 3948` prints `GREEN 701205823e1b43edf6312c18e549b276309608f5 pending: none red: none`, rc 0 (ev/classify.txt). `tests / nightly-status` read failure in the packet digest but is not in the `owed-reds` set, so it is owed no answer.
- RESULT red history: the body answers the earlier `codeql / Analyze (javascript-typescript)` red from the range (b15a9f2c, a SARIF upload server error). This head runs the job green.
- RESULT class: this is a one-seam class, the single comparison in `ledger_unread`. The analogous `a <=` comparison in `ledger_gaps` (line 309) is already pinned by the arm `the evaluator a seat at the graded window's first second is refused`.
- RESULT figures: figure_lint resolved 4 of 4. I re-derived the self-test and structure figures above. The diff-mutant figure (`SURVIVED tools/audit/check_scopes.py:1397 STMT_DEL`) is the fixer's run, and I did not re-run it. It is the arm's own deletion, which the body records under `## Unpinned sites`.
- RESULT harness: no finder's harness is named. The instrument is the committed `check_scopes.py --self-test`, run at both ends above.
- Head reviewed: 701205823e1b43edf6312c18e549b276309608f5 (ev/HEAD.txt). It is the PR head at the verdict.
