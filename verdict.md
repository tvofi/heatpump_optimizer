Fix review: merge ab09cd6f91327353b115a45dff02aad7b3408752

pending-ci: gate

Round 4, a delta review from the block at 21b15ccd (`probe/pre-4879-21b15ccd`, another review seat's). Given mostly from reading: this machine was too loaded for the long suites, which are named below as not run.

## Both blocks are resolved

1. `ISSUES` defined twice: `tests/validate.py` now names its list `FOUND`, at all five uses. `closure.py no-copies` exits 0 on this head merged with main 7fb57fa3.
2. The conflict with main in `tests/features_surface.py`: 404749e2 keeps both sections whole. Against git's own merge it differs only by the three conflict markers and a blank line.

## The delta

- From 21b15ccd: one merge of main 9e8d9ab5, the rename, the merge of the live head's bot commit e3bcf5b8, and three ledger rows. e3bcf5b8 is an ancestor, so the push is a fast-forward.
- Against the reviewed code head c13ba7ea, the pull request's own changed lines are the same in 57 files. The others are `tests/validate.py`, the three ledger rows, three recorded run times or results, and the budgets. No production line is among them.
- `class_excess_loc` 16318 against main's 16325. `tests/structure.py` passes on the merge with main 7fb57fa3, so no budget is raised over it.
- The three rows pin the mode guards of `async_set_mode`, `_file_lead_predictions` and `_predicted_next_room_temp`. Their text is the lines CI named as `ADDED UNPINNED` in job 159038543700.

## Not run

- `tests/features_surface.py` did not finish within 400 s here, so it is not a pass. `tests/validate.py`, `tests/features.py` under the three pinned mutants, `tests/entities.py` and the gate were not run by me. The author reports `validate.py` and `entities.py` green at this head, and `features_surface.py` green at 404749e2. pending-ci: gate

## Findings

- Note: main-merge-needed: with git's plain merge this head conflicts with main 7fb57fa3 in `tests/structure_budgets.json`, so GitHub shows a conflict and runs nothing. The repository's ledger driver resolves it, and nothing else conflicts. Merge main with the driver when pushing. Carry: dismissed: the push that updates the pull request does it
