Fix review: merge 3fd246fc14627ede8b3a34258e12caf61a5e0e81

pending-ci: gate

A delta from ee57e0473de1, which `probe/pre-4843-ee57e047` gave merge. It holds for this exact commit; the pull request itself still stands at 3a00e18d32d8. Nothing blocks on code, tests or harness.

## The merge, 1ea6a4901cf4 (main 9e8d9ab5f87b)

- One hand resolution, `tests/features_actuation.py`: both sides added a section at the end of the file. The resolution keeps both, the pull request's first, and puts back the one closing bracket the conflict markers had swallowed. Everything else is what git and the repository's merge drivers give.
- I compared every check and section by name in the test files that differ from main: none of either side is lost.

## The new commit, 3fd246fc1462

One word: `room_source` joins the documents an undo point may hold in `store.py`. This branch adds the room-source store to the factory reset; main now lists which documents an undo point may carry. Without the word a reset's undo point would hold a document the store's own table does not name. `tests/finite_boundary.py` at this head: all 153 checks pass.

## Where main's new reset meets this branch

Main's factory reset now refuses while any learned store failed to read, and this branch adds the room-source store to that list. I read the path for an install with no room source, where that store is never loaded: `async_read_landed` answers from failed reads only, so a store nobody read does not refuse the reset. A room-source file that cannot be read does refuse it, as main intends for every learned store.

The two sides' other production hunks sit in different functions.

## Budgets

`tests/structure.py` at this head: passed. Against main: `class_excess_loc` 16307 (16325), `max_class_loc` 7374 (7410), `module_excess_loc` 21463 (21469). No value rises. `class_ratchet.json` equals main's. No version, claim, golden or policy file changes.

## Classes main has added since

#4870 reached main after this merge. This head merges into main d46b45d39808 without a conflict, and in that tree `N-instrument-locator`, `N-objective-as-money`, `N-orphan-doc` and `N-vocabulary-drift` each measure 0, as recorded. `I2` and `N-finally-return` did not finish in the time I gave them, so I have no result for those two.

Not run at this head: `tests/features_actuation.py`, `tests/features_model.py`, `tests/features.py`, `tests/entities.py`, `tests/stress.py`, `tests/class_ratchet.py` as a whole, the mutants and the gate. The earlier verdict ran the first two and the mutants at ee57e0473de1.

## Notes

- Note: the earlier verdict's notes stand unchanged; the body still has to name this head and this commit's reason before the pull request moves. Carry: dismissed: already carried by the verdict on ee57e0473de1
