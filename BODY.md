A new record holds what the heat pump did in each quarter hour of the last 14 days: running time, energy for rooms and for hot water, cost, price, five temperatures, the sun, and the reason for the plan. It is the recorder half of the coming look-back page, and it starts early so that the page has data on its first day.

Nothing a home sees changes on updating: no entity, notice or setting. The record is for looking. The plan, the learners and the totals never read it.

- `custom_components/heatpump_optimizer/day_record.py` is one fixed ring of 1,344 quarters and 16 columns. It hears runs from `running_signal.py`, the action as the coordinator adopts it, energy and cost from the settlement the ledger books, and temperatures and sun from the sensors' own readings.
- **A fault in the record stops at the record.** Ledger, action and start counter are untouched, and the next interval is recorded.
- **It is private.** It stays in `.storage` and in Home Assistant's backups, and is in no diagnostics file and no debug bundle. No file holds a row older than two weeks.
- It is kept when the learned values are reset, and deleted when the integration is removed (both ruled on 1 January 2027).
- A cell that is not known is empty, never 0. Without a power meter the energy is what was asked, and the column `metered` says so.

The approved design is `0fb1b3e8d2` on `design/r13-day-record`. The build differs from it in five places:

1. **Old rows.** A file leaves out rows older than two weeks before the newest. The design let only a new row remove an old one. In memory that still holds, so a wrong clock that is put right costs no old row. A restart while the clock is more than two weeks ahead does cost them.
2. **A stop.** Runs and reasons of the quarters since the last settlement are kept, with no energy. The design kept only settled quarters.
3. **The room.** It is the indoor sensor's own reading, or the mean of the listed rooms when all of them read. The design took the accuracy sample's room, which is the plan's own level when the sensor is dead.
4. **The sun.** A column asked for by the look-back design. It is empty for a house with no source of it, whose plan reckons with 0.
5. **One more file.** `running_signal.py` gains `held_until`: how far the settled class is known to have held while a start or stop is under its debounce.

Known limit: a power cut costs what came after the last save, six hours at most.

The roster's five points of 2 January for this group: the dead indoor sensor, the sun column and the five lines without a check are fixed here; the zone thermometer and the diagnosis are carried to their groups under `## Forward-carry`.

## Head

fb3ac70633e6c9eb4947e2b0ebe1487bb73dfb92

## Mutation proof

`tools/audit/seat/mutant_run.py --probe` on the line that keeps the record out of the debug bundle:

PROOF custom_components/heatpump_optimizer/debugger.py:1028 LINE_REVERT: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit

The live reviewer's list of 69 one-line changes to the record and its callers: 67 make a check red, 66 in `tests/features_surface.py` and the bundle's in `tests/debug_collect.py`. One no longer applies, because the line is gone. One changes nothing: `SettledPart.priced` reads the fee of its pieces, so the fee beside them is not read.

## Null control

- Ten kinds of house at 10, 30 and 120 minutes, two days each: the energy and cost totals are identical at the base and at the head, all 30.
- Eleven kinds of house in `tests/features_surface.py`: totals and ledger are the same with and without the record. The houses are: power meter and hot water; no sensor; frequency only; two floors with buffer and valve; solar cells, twice; wood stove and buffer; a written mixing valve; no hot water; capacity tariff; a room list without an indoor sensor.
- The 29 `room_history` files the design review made are read the same by the base and the head.

## Figures

- Each row of the record equals what the ledger booked, in eleven kinds of house: kWh within 0.01, cost within 0.002, all run seconds. `python3 tests/features_surface.py`
- A start or stop under its debounce costs no second of a run. The live reviewer measured up to 1,162 of 1,336 quarters without a run cell before; the same script finds none now, in 12 of 12 cases. It is `p1_pending.py` on `probe/pre-t-review-r13-day-record`, not in this tree.
- After 60 days off, no row older than two weeks is on disk or read back; before, 96 of 120 rows were. `python3 tests/features_surface.py`
- Size with every cell full: 88 KB on disk, 89 KB in memory, under 199 bytes of growth a cycle. A list that grows with each write measures 3,600 and fails. `python3 tests/stress.py`
- Spring and autumn clock changes: 104 of 104 quarters right, all energy and run seconds. This is the design reviewer's script on `probe/pre-t-review-design-r13-day-record-2`, not in this tree.

## Architecture score

Architecture score: dS -0.0132
- coord_footprint 2070->2089: the three calls that hand the record its facts, and the guard they go through. `adopt_action` and the settlement are the only places where the action and the settled interval exist, so no other module can tell the record. The calls are paid in lines: every budget of `tests/structure.py` holds without a raise. Tried and dropped: a helper for "the room was measured" in `coordinator.py`, which raises three budgets.

## Unpinned sites

`none`. 63 sites the diff adds are pinned to `tests/features_surface.py`; `if TYPE_CHECKING:` is triaged as equivalent, as in the other modules.

## Red checks

`none`

## Forward-carry

- Into `dev/programme/rosters/wave-r13-groups.json`, as all of these: the page reads an empty cell as "not known" and says "asked" where `metered` is 0. Carry: R13-LOOK-BACK
- After a start inside a quarter, runs and energy cover part of it and the record does not mark it. A row with runs and no energy is the time up to a stop. Carry: R13-LOOK-BACK
- The own thermometer of a second or third zone group is in neither this record nor the room history, which holds the room list only. This ring has a fixed set of columns and the number of groups varies, so it is not added here. The page's design takes its zone curves from the room history. Carry: R13-LOOK-BACK
- The diagnosis of the last interval stores the plan's own level as the actual room when the indoor sensor is dead (`_settle_interval_diag`, on `main` too, not changed here). Carry: R13-SEAM-LEARN-EVIDENCE
- `adopt_action` stays the one writer of the running action. Carry: R13-SEAM-STEP-PASS

## Friction

`none`

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: `none`
