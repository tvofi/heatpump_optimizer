# State of fix-r13-day-record

Base: refs/heads/handoff-wip/r13-repairs-joined at c30f79a4c5, which holds main 33fe6194ce. Code: refs/heads/handoff-wip/r13-day-record; `coordinator.py` is alone in the last commit.

## Done
- The approved design is built: module, calls, store schema, bundle rule, flush, README, architecture map, censuses.
- The owner's ruling: the record is deleted at removal. The lead's ruling: it is kept at a learners reset.
- The design review's notes 1 and 2: the tally of the open quarter is saved, so the longest action survives a restart; the solar, tariff and room-list houses have readings and a surplus.
- Three findings of the live review at 3ee691acdd, each with a check that failed first: a change under its debounce, rows older than two weeks after a long stop, a write after a refused unload and a removal.
- Checks green: day-record block of features_surface, debug_collect, finite_boundary, structure, class_ratchet, typing_ruler, comment_ratchet.

## Running or next
- Closures of the 34 scripts that reach the coordinator, mutation pins, the scoped gate, prepr, the body.

## Ruled out
- A plain `Store` for the delete (finite_boundary refuses it); a factory that returns the store (class N-restore-race).
- `running_now` for the cycle's credit: it says nothing while a change is pending.
