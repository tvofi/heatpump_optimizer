Fix review: merge ce0ff526dd797ab8f51cebaf2c11c85e77c6ec28

pending-ci: gate

A delta from 6ba90174d5cb860091fb8c7a3c313ce22510a65c, which I gave merge (`probe/pre-4876-6ba90174-local`). When this was published the pull request stood at 794b5d7880cf; the verdict holds once this exact commit is pushed to it.

This head contains #4870 at db8872358a83. Merge #4870 first, at that head: otherwise this pull request brings #4870's changes to main with it.

## What changed

- 1d34c096468c merges #4870's head db8872358a83. It has one hand resolution, `dev/audit/config/class_ratchet.json`, where both sides had added classes. Every other file is as git and the repository's own merge driver make it.
- ce0ff526dd79 merges main 0bd38e01a525. No hand edit.

## The hand resolution

I compared it by content, not by line: each of the file's 267 values against both sides and their common ancestor. All 267 are what a three-way merge should give. No value was changed on both sides, none was lost and none was added.

## Checked on this head

- `n_untracked_task.py`, `ha_task_spawners.py` and `delivery/4876.md` are the same as at the head already reviewed.
- No class of `class_ratchet.json` is left without `reads` (24 classes).
- The eight classes that differ from main ran under `ci_predict.py`'s own read hook: no tracked file is opened that would not select its class. Control: with `reads` set to `VERSION` alone, 428 of `I2`'s files do not select it.
- `tests/class_ratchet.py --only`, one at a time: `N-untracked-task`, `I2`, `N-finally-return`, `N-instrument-locator`, `N-objective-as-money`, `N-orphan-doc`, `N-uncleared-issue` and `N-vocabulary-drift` each exit 0, failed=0.

Not run: `tests/class_ratchet.py` over all classes at once, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, the closure derivation, the full gate. The combined cloud test of this head had no result yet.

## Notes

- Note: carry-gap: the cycle group's brief should name the coroutine timer `_due` in `off_restore.py`. Carry: R12-SEAM-cycle
