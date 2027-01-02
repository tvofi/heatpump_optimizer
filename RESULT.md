Fix review: merge fb3ac70633e6c9eb4947e2b0ebe1487bb73dfb92

R13-DAY-RECORD, base c30f79a4c5. No blocking finding. My scripts and their output are in rv/; they are the reviewer's, not the finder's.
Home: new behaviour, not a repair: one more file in `.storage` and in backups. No entity, notice, setting, command or plan changes.

## Notes
1. Four one-line changes to day_record.py pass all of tests/features_surface.py (rv/whole_suites.txt). The code is right in each; only a check is missing.
   - `_persist`: `saved_at` moved on after a failed save. The next try then comes six hours later; today it is the next cycle (47 tries in 47 cycles on a full disk).
   - `recent`: rows ahead of the newest dropped. A clock behind, then a restart, would lose the two weeks; today 96 of 96 rows stay (20 days behind).
   - `loaded`: a reason's code not held to the list's length. A damaged file would then hand the page a code with no text. finite_boundary.py is green too.
   - `async_note_cycle`: the file read in each cycle. Same rows, more reading.
   Carry: R13-LOOK-BACK
2. One payment was not tried: hand `hear` and the cycle step the record, not the coordinator. In a copy coord_footprint is 2070 to 2081, not 2089, and dS -0.0076 (rv/payment_trial.patch; no test script was run on it). `record_of` then runs outside the record's guard, and the rise stays, so I do not ask for it here.
   Carry: dismissed: small gain that weakens the guard
3. A point for the lead.
   Carry: dismissed: told to the lead apart

## The five departures
1. Old rows left out of the file: confirmed. 20 days ahead and a restart there: 0 of 96 rows left; without the restart 96. 13 days ahead: 92 either way. It keeps the promise of two weeks on disk.
2. A stop keeps runs and reasons without energy: confirmed. An empty energy cell says not known, and the next start adds to the open quarter.
3. The room: confirmed. Dead sensor: empty at the head, 21.0 to 24.4 made up at d7448ece2b; 18.4 live at both (c1_room.py). With rooms listed, their mean.
4. Sun column: confirmed. Empty without a source, 0 in the dark; both halves of its rule have a check that fails without them.
5. `running_signal.py`: confirmed. The debounce is that module's own; the record could not know it otherwise.

## Measured at this head
- Finders' harnesses: p1_pending 0 of 1,336 quarters wrong in 12 of 12 cases (before, by its own record: up to 1,162 without a run cell); p8_edges 0 of 12,672; p4_days all right but what a kill loses by design; p9_units, c3_sensors, attack2 and sun right. Run at both ends by me: c1_room only.
- Null control, whole entries with real solves, a reload, an unload and a removal, 8 houses: three zone groups with a slab; two floors with slab, buffer and written valve; slab; layered combi; two tanks with four-way valve; cooling; no hot water; no meter or thermometer. Commands, actions, ledger and every other store are equal to the byte at base and head. The rows' kWh and cost equal the books in all 8.
- Month at 10 and at 120 min: 124 writes, 7.4 MB, file 70 KB. Full disk for a day: old file whole, one error logged, 192 of 192 rows at the first save after.
- Newer release's file: untouched for a week, what waits stops at 512 facts, deleted at a removal. Half, empty or zeroed file: starts empty, goes on. A write cut short was tried as such a file, not as a power cut in a real Home Assistant.
- Clock 1 and 2.5 h off, 20 days and a year behind, with and without a restart: at least 92 of 96 old rows, 8 of 8 right ones after, never two intervals' energy in a quarter. Both clock-change nights: 104 of 104 quarters.
- Mutants: 22 of mine, 15 seen by the record's own checks; hot-water total and room-history bounds seen by features.py, fee and scenario by features_cycle.py, four in note 1. The body's proof holds: with the bundle's line put back 1 of 239 checks in debug_collect.py fails, unchanged none. The earlier list: 65 of 69 seen, the bundle's by debug_collect.py, two no longer apply as written, one changes nothing.
- Architecture: dS -0.0132, coord_footprint 2070 to 2089, as the body says. structure.py passes; this group changes no budget, golden, claim or version. It merges into main 054dccdb97 without conflict.
- Not run: the whole gate, closures and the mutation table (the builder's, cited). My env_drift.py run only recorded the scenarios, so it is no check.
Docs: a 25th store file, what it holds, deleted at removal, kept at a reset, absent from diagnostics and bundle | 24 files, one file deleted, .storage, bundle, 14 days, backup, reset | none
Body: agrees with the change; its four carries name live groups.
Decided in the owner's place: none.
