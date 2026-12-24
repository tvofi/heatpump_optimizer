Fix review: merge db8872358a83530931244f7591bed1cfcb068d04

pending-ci: gate

A delta from f4351f9564a929c332e5bdcd7db0467d274b201d, which I gave merge (`probe/pre-4870-f4351f95-local`). When this was published the pull request still stood at f4351f9564a9; the verdict holds once this exact commit is pushed to it.

## What changed

- One commit, the merge of main 957fc661c1da. Its tree is exactly what git makes with the repository's own merge driver, so it holds no hand edit. The driver joined `tests/closures.json` as a set.
- The pull request's own diff against main is line for line the one already reviewed.
- Main had also touched `class_ratchet.json`, `tests/closures.json` and `tests/entities.py`, which this pull request edits. All three merged without a conflict.
- It merges cleanly with main 0bd38e01a525.

## Checked on this head

- No class of `class_ratchet.json` is left without `reads` (23 classes).
- Each of the seven classes that touch this pull request's files ran under `ci_predict.py`'s own read hook: no tracked file is opened that would not select its class. Control: with `reads` set to `VERSION` alone, 427 of `I2`'s files do not select it.
- `tests/class_ratchet.py --only`, one at a time: `I2`, `N-instrument-locator`, `N-objective-as-money`, `N-orphan-doc`, `N-uncleared-issue`, `N-vocabulary-drift` and `N-finally-return` each exit 0, failed=0.

Not run: `tests/class_ratchet.py` over all classes at once, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, the closure derivation, the full gate. The combined cloud test of this head had no result yet.

## Notes

- Note: merge-order: #4876 at ce0ff526dd79 contains this head, so this pull request goes first. Carry: dismissed: the verdict on #4876 states the same order as its condition
- Note: the earlier notes on `n_objective_as_money.py` stand unchanged. Carry: #3771
