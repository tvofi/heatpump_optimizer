# State of fix-r13-day-record

Base: refs/heads/handoff-wip/r13-repairs-joined at c30f79a4c5, which holds main 33fe6194ce. Code: refs/heads/handoff-wip/r13-day-record; `coordinator.py` is alone in the last commit.

## Done
- The approved design is built: module, calls, store schema, bundle rule, flush, README, architecture map, censuses.
- The owner's ruling: the record is deleted at removal. The lead's ruling: it is kept at a learners reset.
- The design review's notes 1 and 2: the tally of the open quarter is saved, so the longest action survives a restart; the solar, tariff and room-list houses have readings and a surplus.
- Four findings of the live reviews, each with a check that failed first: a change under its debounce, rows older than two weeks after a long stop, a write after a refused unload and a removal, a dead indoor sensor recorded as the model's level. And checks for the lines no test saw.
- Head 14226b3ab22cf8876a66bcb632f6892442b6a439. Green there: the day-record block, finite_boundary, structure, typing_ruler, comment_ratchet, no-copies.

## Running or next
- Closures: 12 of 34 scripts recorded. Next: `./tests/derive_closures.sh --scripts-from <the rest> --record-only`, then `closure.py merge --partial`.
- Pins: `python3 tests/mutation_table.py --scope changed --base c30f79a4c5 --scripts tests/features_surface.py --jobs 3 --max 400 --pin-killed` (about 64 sites, 150 s each).
- Then the scoped gate, prepr, the body, the handoff.

## Ruled out
- A plain `Store` for the delete (finite_boundary refuses it); a factory that returns the store (class N-restore-race).
- `running_now` for the cycle's credit: it says nothing while a change is pending.
- A helper in coordinator.py for "the room was measured": it raises three budgets. The record reads the indoor sensor itself and takes the listed rooms' mean.
