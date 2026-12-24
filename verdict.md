Fix review: merge 837d6856bbb3d4d61589b632c4b58d66f3542f25

pending-ci: gate

Judged as its own change over 324ee832aae8, the batch head it is stacked on: 44 files, five functions moved out of `coordinator.py` into `published_plan.py`.

## Read and measured

- **The move is a move.** Compared as syntax trees (`ev/move_check.py`, `ev/move_check_views.py`), the five functions differ only in where a value comes from: the plant, the step length, the hot-water accuracy record, the running action's channels and the second source's price field are now arguments. In `coordinator.py` only `_build_data_dict` changes, besides the five that leave it. It hands over the same expressions the functions read before.
- **One read changes its source.** The schedule's floor columns asked the payload's `two_zone_enabled` and now ask the plant's own. The payload's field is written from that same plant in the same function, so they cannot differ.
- **The published payload is the same.** The design's probe runs one real solve per setup and hashes the whole payload but for the solve time (`ev/payload.txt`). It is equal at the base and here in all six setups: one zone, two zones, no hot water, a combi store, a heat meter, and pump-duty observation.
- **The approval's conditions.** The solver's result and the accuracy record are imported for annotations alone. `tests/structure.py` and `tests/closure.py no-copies` pass at this head. The two half-payload checks, the architecture case and the class lens follow the functions to their new module.
- **The new check has expected values written out by hand**, rows, slots and totals, not taken from the function. The checks that built views through the coordinator now build them through helpers that call the module directly, so what the coordinator hands over is held by its own check, one per argument.

## Notes

- Note: this pull request has to be opened after the batch lands; until then its diff against main carries the batch. The body says so. Carry: dismissed: stated in the body
- Note: whichever of this and R12-SEAM-money-settlement lands second carries that group's change into `plan_views`. Carry: dismissed: stated in the body as a condition of the approval
- Note: the 33 closure entries follow `plan_slots.py` by rule and were not traced. Carry: dismissed: the cloud's closure lane measures them
- Note: not run by me: the suites, the mutants, the architecture score and the gate. Carry: dismissed: owed by the cloud test, see `pending-ci`
