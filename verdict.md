Fix review: merge f4351f9564a929c332e5bdcd7db0467d274b201d

pending-ci: gate

A delta from 1123a9ac0574e09fe1d167af1150cd556eb09512, the head of the last verdict (merge, `probe/pre-4870-1123a9ac`). Another reviewer wrote that one; I read it and re-ran none of it.

## What changed since

- c08ddfe8ee50 merges main d92805c868dc. It is git's automatic merge, tree for tree, with no hand edit.
- f4351f9564a9 is the closures bot's commit: five new class enumerators in `tests/closures.json` and three recorded run times. GitHub's `tests / closures` was running at this head when I read it, and it decides that record.

## `reads`, mandatory since #4830

All five classes this pull request adds already declare `reads` at this head, so it needs no further commit for that. Checked on this head merged with main ebace039ed00, which is clean:

- No class of `class_ratchet.json` is left without `reads` (23 classes).
- The five entries say what the scans read. Each enumerator ran under `ci_predict.py`'s own read hook: `I2` opened 429 tracked files, `N-instrument-locator` 319, `N-orphan-doc` 12, `N-vocabulary-drift` 5 and `N-objective-as-money` 2. A change to any of them selects its class, and no entry names a path that nothing opened. Control: with `reads` set to `VERSION` alone, 427 of `I2`'s files do not select it.
- `tests/class_ratchet.py`, run for each of the five and for `N-uncleared-issue`: exit 0, failed=0.

## GitHub at this head

Read at 2026-12-23T23:01Z: 17 check runs succeeded, 6 were skipped, 10 are unfinished and none failed.

Not run: `tests/class_ratchet.py` over all classes at once, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, the full gate.

## Notes

- Note: the last verdict called the `reads` lists inert because nothing read the field then. #4830 reads it now, and the lists are right. Carry: dismissed: settled by the check above
- Note: merge-order: this head and #4876 at 6ba90174d5cb conflict in `class_ratchet.json`, so the second of the two to merge needs a hand resolution that keeps both sides, and a new verdict. Carry: dismissed: git refuses the merge itself, so it cannot pass unseen
- Note: the last verdict's notes on `n_objective_as_money.py` stand unchanged. Carry: #3771
