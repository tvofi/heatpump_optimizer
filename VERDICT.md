Fix review: merge e9454efe08a7dd5f559b1d32ce46a829dd8a244a

bus-nonce: d8ae4d44b438c70653fb9c885cf73255

pending-ci: gate

A delta from 638142e321df, which the verdict on `probe/pre-4855-638142e3` gave merge. Nothing blocks on code, tests or harness.

## The delta is two merges and nothing else

- fe71fe6d84a9 merges the reviewed 638142e321df into the earlier live head 2479d9c28964. Its tree equals the reviewed head's.
- e9454efe08a7 merges main 9e8d9ab5f87b. `git merge-tree` gives the committed tree, with no conflict, so there is no hand resolution.
- The pull request's own diff is the reviewed one except for three lines or files that main explains: the `sensor.py` pin that main now holds itself has left the diff, `class_excess_loc` reads 16314 for 16315, and `recorded_at` is main's.
- It merges into main d46b45d39808 without a conflict.

## What main brought in

Main changed 16 production files since the reviewed head. Four files are touched by both sides: `coordinator.py`, `features.py`, `features_inputs.py` and `structure_budgets.json`. In `coordinator.py` main's hunks are the stores' read and factory-reset path (`async_peek`, `async_replace`, `async_read_landed`) and the fuse advisor's stored state. This pull request's hunks are the live entity reads. They share no function.

## Measured at this head

- `tests/structure.py`: rc 0. Against main: `class_excess_loc` 16314 (16325), `max_class_loc` 7399 (7410), `module_excess_loc` 21454 (21469), `seam_cut_total` 410 (412). Nothing rises. Both comparisons here are with main 9e8d9ab5f87b, the main this head contains.
- `n_staleness.py`: 14 flagged, equal to its recorded count; main records 18. No other count in `class_ratchet.json` differs from main.

## CI

The one red is `gate`. Its log says run 51485601746 at this head is still being judged and that run's gate decides, so it is a deferral. `typing`, `wave-script`, `arch-instrument`, `budget-raise-gate` and one `fast` shard are green; the other `fast` shards, `closures`, `coverage`, `mutation` and `replay` had not finished.

Not run by me on this head: `tests/features.py`, `tests/features_inputs.py`, `tests/features_cycle.py`, `tests/entities.py`, `tests/stress.py`, `tests/class_ratchet.py` as a whole, the mutants and the gate. The earlier verdict ran the first four and the mutants at 638142e321df.

## Notes

- Note: the earlier verdict's two carries to the `-F` part (the five unbuilt findings; the inlet and running-signal watchdog checks) stand unchanged. Carry: dismissed: already carried by the verdict on 638142e321df
