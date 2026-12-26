R12-SIMPLIFY-P05 (stored data and worker pipe): the special cases the round-12 judge marked REMOVE or MERGE for group P05 leave the product. Source: audit/r12-special-cases-judge b752a0e03207 (decisions.tsv, group P05). `zone_loss_*` is left in place.

Removed or merged, and what decided each:

- Worker reply size cap (REPLY_FRAME_MAX_BYTES and the running count): judge REMOVE, a4 r243, r252. Only a corrupted answer of our own worker reaches it.
- Two "stream without descriptor" arms (send_job, read_reply): a4 patch logs/e1, listed for P05 by the judge. The worker's pipes always have a descriptor; tests now use real pipes.
- store._incomplete and Domain.required with _TILE_READ and _LINE_READ: judge MERGE (overturned from REMOVE), r286, r287, r295-r299. Replaced by one row filter at each reader (ledger.billed_total, price_tiles.restore).
- The comma-joined-column arm of store._bound_epoch and the declaration that fed it: judge MERGE, r275, r276. The draw record's load drops a map row ahead of the clock.
- The second sensor list _LEARNER_SENSORS: judge MERGE, r289, r290. Derived from SENSOR_LEARNERS.
- The second copy of the store-name expression in _log_off_domain: judge MERGE, r302. Uses _where.

Product lines: 7 files, 30 inserted, 84 deleted. Branches: 9 removed, 1 added.

Rules and constants added: no constant. One row filter in draw_range._stored_map (a map row starting after now_min is dropped; without it a row stamped by a clock that ran ahead stays in the map). The two reader filters above (without them a damaged day row stops setup, per the judge's logs/stored_data). now_min defaults to infinity, so a caller with no clock drops nothing.

One behaviour change to read: a stored receipt whose billed line lacks sek used to be dropped whole; it is now kept and that line is not billed (the brief's proof asks for the receipt to stay).

Combination matrix: the change is in storage loading and the worker's pipe; no code on either path reads zones, emitters, valves, stores, heat sources, actuators, mode or optional sensors.

| row | verdict |
|---|---|
| every install combination | same code path; no plan input, solver or plant model touched; stays as today |
| learner-sensor void on a swapped sensor | the sensor tuple is derived from the same eight keys |
| damaged stored files (receipt line, day row) | setup completes, a cycle succeeds, the receipt stays |

Tests that pinned a removed rule and changed with it: tests/worker_deadlines.py (reply-cap checks removed), tests/features.py (_T6Worker2 on real pipes), tests/replay.py (InProcessWorker on real pipes), tests/features_surface.py (#4480, #4482 checks), tests/finite_boundary.py (text-column stamp rules removed; the map column is its loader's).

## Head

bee65f63dc89236c981610813abc9e9b350405c3

## Mutation proof

tests/mutation_table.py --scope changed --pin-killed: 4 new sites, 4 pinned, 0 left unpinned (draw_range._stored_map twice, price_tiles.restore, store.admitted). Twelve ledger entries for removed code are deleted.

## Null control

A healthy stored ledger loads, cycles and saves with the same receipt total (6.0), score (77.0) and tile rows (the NULL valid case of the judge's logs/stored_data/c_store.py). On main the same four damaged files are the judge's measurement.

## Figures

none

## Architecture score

dS +0.0000 NULL (tools/audit/archscore/score.py --diff merge-base HEAD). No gate metric rises.

## Red checks

tests/stress.py, local scoped gate only, 1 of 136: the per-scenario budget factor on winter/tariff+cycle and winter/tariff+pv+cycle. The same run reads same-host sweep CPU 1.03x the merge base's (factor 1.414x), so this box's reference ratio is over the recorded budgets with or without the diff. No cheaper detector is owed; not re-recorded. All other scripts the diff reaches passed; structure, class, comment, typing (with mypy) and check_scopes pass.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
