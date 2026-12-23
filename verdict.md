Fix review: merge fc812189c61a66298ac9ed00e07f6d695a4d1907

Delta review of efb26448b4d2bd5c1014af05bff99dddcd98371f..fc812189c61a66298ac9ed00e07f6d695a4d1907, after the merge verdict at efb26448. No `custom_components/` file changes.

pending-ci: gate

## The merge of main

`review_carry.py` prints `FRESH-REVIEW` for both ranges: to the merge 8f0f907f86f3 because the branch's own diff differs over the new base, and to the head because two commits change content. The merge resolves nothing by hand: git's automatic merge of efb26448 and main ed93672c0413 gives the same tree, 4660d1a90790. The ten earlier branch commits are unchanged by `git range-diff`. What is left to review is 842d23d946f8 and fc812189c61a, read in full.

## The repair asked for

- **One owner.** `CLASS_READS` is gone; each class declares `reads` in `class_ratchet.json`. All 14 old scopes moved unchanged, and the four classes main gained have one (`ev/missing_reads.txt`).
- **A missing entry fails by name.** With `reads` removed from each of the four, one at a time, `tests/class_ratchet.py <class>` exits 1 with `FAIL <class>: its entry in class_ratchet.json declares no reads` (`ev/gate_missing_fail_lines.txt`); intact, each exits 0 (`ev/gate_missing.txt`). `undeclared_reads` names exactly the removed class for each of the 18. The predictor's self-test asks the same function about the real config.
- **The scopes are right for the quick classes.** The self-test runs the 15 quick enumerators, the four new ones among them, under its read hook: every tracked file opened selects its class. `class_ratchet_self_test`: 0 failed (`ev/predictor_selftest.txt`).
- **Later classes do not break the exact selections**, which are now held over the 18 named classes.
- Mutants of `undeclared_reads`: 3 of 3 killed (`ev/mutants.txt`). Not calling `reads_controls()` survives, as the body says; it removes a control, not the refusal.
- `selftest_scope.py static`: 134 steps, 0 problems. `git merge-tree` against main: no conflict.

Not run: the full predictor self-test, `--class-reads` over the three slow classes, `tests/class_ratchet.py` over all 18 at once, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, the full gate.

## Findings

- Note: merge-order: once this lands, a class added by another open pull request without `reads` turns `tests/class_ratchet.py` red, and git merges it without a conflict. Measured by merging each open head with this one (`ev/open_prs.txt`): #4876 brings `N-untracked-task` without `reads`; #4870 brings five (`I2`, `N-instrument-locator`, `N-objective-as-money`, `N-orphan-doc`, `N-vocabulary-drift`), which #4782 carries too. Whichever of them merges after this one needs its `reads` first; if one merges before, this branch needs them. Carry: #4876
- Note: merge-order, the same for the five classes of #4870. Carry: #4870
- Note: #4878 merges cleanly with main but conflicts with this head in `class_ratchet.json`. Carry: #4878
