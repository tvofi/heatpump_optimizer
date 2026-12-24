Fix review: merge 5870eac3fec322a6e4835a092c53ae493cf2cc46

pending-ci: gate

Read as a delta on two earlier readings: the merge verdict at 69b0f0a4, and the reading of the production code up to feb9956b (the tree of snapshot 616ddd0c) by another reviewer, who found no blocker there. Nothing blocks on code, tests or harness.

## After that reading

- No file under `custom_components/` changed.
- `tests/features_actuation.py`: one more arm, a refused heat-curve offset sends nothing.
- `tests/features_surface.py`: the mark of a write in flight is counted in two overlapping blocks (2, 1, none), and the pipe send runs on a thread of its own, so a send that never ends fails the check instead of hanging the suite. These two kill the two mutants that hung before.
- The mutation ledger: 13 new pins, and two triage rows leave because their mutants are now killed. Every row added or changed since the merge with batch B names a line that is in the source (15 of 15).

## The tests before that, read by me

- The merge 69a5c102 with batch B f452357c: every top-level statement of the four test files it touches was compared with both parents. Nothing from either side is lost by accident; the removed checks tested the backfill task tables, which no longer exist.
- The new checks for the unload wait, failed writes and repeated solves each have a control or name one failure. The plain names in the unload warning cover every key a write is held under, the disinfection switch included.

## Run

At this head, exit 0 each: `tests/features_surface.py` (967 checks) and `tests/features_actuation.py` (309 checks). At 616ddd0c, with the same production code: `tests/structure.py` and `closure.py no-copies`.

Not run here: `tests/entities.py`, `tests/features.py`, `tests/stress.py`, the closures, the mutants and the full gate.

## Notes

- Note: I read the new body where it stands so far, on the work ref; its push was refused because of closure and mutation lines that batch B brings, not this change. It names this head, says plainly that a reload or removal can now wait on a device, and lists the red checks inherited from batch B. The log-owner red it names is repaired in batch B at ae0c5f19. Carry: dismissed: told to the author
