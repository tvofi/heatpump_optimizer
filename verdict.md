Fix review: merge 6ba90174d5cb860091fb8c7a3c313ce22510a65c

pending-ci: gate

A delta from 794b5d7880cf409bc5202d30ff9c673d15663294, whose verdict set one condition: the class `N-untracked-task` needed `reads` in `class_ratchet.json` once #4830 was on main. #4830 is on main, and this head has the entry. The condition is met. When this was published the pull request still stood at 794b5d7880cf; the verdict holds once this exact commit is pushed to it.

## What changed

- 0a999a8defd4 merges #4830 at fc812189c61a. It is git's automatic merge, tree for tree, with no hand edit.
- 6ba90174d5cb adds three lines: `"reads": ["pkg_py_r"]` on `N-untracked-task`.
- Merged with main ebace039ed00, the old and the new head differ by those three lines only. Both merges are clean.

## Checked on this head merged with main ebace039ed00

- The entry says what the scan reads. The enumerator, run under `ci_predict.py`'s own read hook, opened 130 tracked files, and a change to any of them selects the class. Control: with `reads` set to `VERSION` alone, 129 of them do not.
- `tests/class_ratchet.py N-untracked-task`: exit 0, failed=0. At the old head it exits 1 for the missing entry.
- No class of `class_ratchet.json` is left without `reads` (19 classes).

Not run: `tests/class_ratchet.py` over all classes at once, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, the full gate.

## Notes

- Note: carry-gap: the cycle group's brief should name the coroutine timer `_due` in `off_restore.py`. Carry: R12-SEAM-cycle
- Note: merge-order: this head and #4870 at f4351f9564a9 conflict in `class_ratchet.json`, so the second of the two to merge needs a hand resolution that keeps both sides, and a new verdict. Carry: dismissed: git refuses the merge itself, so it cannot pass unseen
