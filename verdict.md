Fix review: merge bf9422e6b2e7f93b3161f231a8523943483e6e47

pending-ci: gate

A delta from 2d2ca932db86, which I gave merge on content (`probe/pre-4809-2d2ca932-local`) with one condition: main merged in and looked at again. That is done here. It holds for this exact commit; the live head b779d7ff0612 is an ancestor of it. Nothing blocks on code, tests or harness.

**Order: after #4876 and #4878.** This head contains #4878 as I reviewed it at feae23286e69, and through it #4876 at ce0ff526dd79. Neither is on main yet. Merged first, this pull request would bring both with it.

## The delta

- 48b49260def4 merges #4878's feae23286e69. One hand resolution: `measured_at` in `class_ratchet.json` takes #4878's value.
- 43f8dba9a39b merges main c5f7feb5d66f. One hand resolution: `tests/features_surface.py`, where both sides added a section at the same place. Both are kept whole; only the conflict markers are gone.
- Everything else in both is what git and the repository's merge drivers give. Compared by name, no check of either side is lost in `features_surface.py`, `features_inputs.py` and `features_model.py` (330, 207 and 359 checks and sections).
- bf9422e6b2e7 adds one line and changes one comment, both under `tests/`. The line lets the census of latch owners accept `self._issue_hass`, which main's `store.py` now latches on. The reason it gives is true: `QuarantiningStore.__init__` binds it once from a required argument, and nothing else assigns it.
- It merges into main d46b45d39808 without a conflict.

## Where the two sides meet

Both changed `coordinator.py`. Main's hunks are the factory reset and the fuse advisor's stored state; this pull request's are the tariff, the capacity caps and the scenario prices. They share no function. No other production file is changed by both.

## Budgets

Against main: `class_excess_loc` 16294 (16325), `in_function_copies` 8 (10), `max_class_loc` 7385 (7410), `module_excess_loc` 21450 (21469). No value rises.

`class_ratchet.json` differs from main only by #4878's classes. I ran each of the 27 enumerators at this head: 24 measure exactly their recorded count, P1 75, P7 31 and `N-untracked-task` 9 among them. `N-finally-return`, `N-registry-leak` and `P2` did not finish within 80 s each, so I have no result for those three.

`governance / wave-script` is red on main itself since #4870 and will be red here until #4904 lands.

Not run at this head: `tests/structure.py`, `tests/entities.py`, the three feature scripts named above, `tests/features.py`, `tests/stress.py`, `tests/class_ratchet.py` as a whole, the mutants and the gate.

## Notes

- Note: the notes of the earlier verdict stand unchanged. Carry: dismissed: already carried by the verdict on 2d2ca932db86
