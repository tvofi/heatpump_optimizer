Closes #5143

A save that ran while Home Assistant's startup read was still in flight built its document from the defaults in memory, waited for the read, and then wrote those defaults over what was stored. Eleven savers did this: the ten of the finding (DHW profile, DHW draws, manual plan, learner snapshots, boost, pump duty record, legionella, notifier, room history, tank memory) and one more found by the same rule, the room-source state.

`QuarantiningStore.async_save` now also takes a function and calls it after the wait (ADR-R13-010), and those savers pass one. The boost and room-source savers also wait for the session restore: it reads their stores late, so there is no read to wait on yet.

Cause: the wait added for D1-s2-52 sits inside the store's save, so it ordered the write and not the construction of the document; its docstring said no save could overwrite a pending read. Since: at least v6.7.10, where that wait moved into the store; earlier releases are not covered by this statement.

Process state: (c). The D1-s2-52 remedy and its check were made and followed, but the check raced only the five writers that finding named.

Cost test: the countermeasure is the new checks in `tests/features_cycle.py` (a few seconds a run, not timed separately). The defect is low: no ordinary start reaches it, but it loses stored state when it does. A tree-wide census of savers is not built here; the round's plan moves this seam and keeps this form.

## Head

f18e685fe34e39622ea273a71079d103f9166a6f

## Mutation proof

The new checks on the base, without the fix: `every store saver waits for the startup read before it builds its document` lists all 11 savers with the value lost, and `a startup read that never ends still lets the unload end, and its store keeps the document` fails (stored flag lost). Both pass at the head. The per-line mutation table is still running.

## Null control

On the base the third new check (the session restore saves a held boost back) passes, as it does here. `tests/scenarios.py` on both trees: running.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
