# Design: R13-DAY-RECORD, what the pump did, quarter by quarter, for two weeks

Base: `main` at `4989674191b5`. Second round: answers the review at `probe/pre-t-review-design-r13-day-record` (`e54d60c5ac`). Group entry:
`plan/r13` at `e4dd4e5266`, ADR-R13-011. No finding and no predecessor: an accepted idea (`look-back`), so the harness is this design's:
`spike/measure.py`, `spike/totals.py`, `spike/bundle.py`, and `spike/review_points.py` (the reviewer's script, extended). `spike/prototype.patch` and `spike/tests.patch` prove the shape and never merge.

## 1. Who owns which fact

New module `custom_components/heatpump_optimizer/day_record.py` owns the record and nothing it holds. It hears each fact from its owner:

| column | owner, and how the record hears it |
|---|---|
| `on` (seconds run) | `running_signal.py`, by `subscribe`: the start and stop the counter and `duty_switch.py` hear |
| `mode`, `why_space`, `why_dhw` | the one writer of the running action, `adopt_action` in `coordinator.py`; the step tick re-cuts it each quarter while a plan runs |
| `space`, `dhw` (kWh), `cost`, `price` (spot and fee), `metered` | the settlement in `_accumulate_energy`: the same `Metered` and `SettledPart` the ledger books, in the same pass |
| `room` | `sample.actual_temp`, the accuracy sample's room |
| `lower`, `outdoor`, `tank`, `buffer` | `inputs.py`, each sensor's own reading; an absent or stale sensor leaves the cell empty, never the model's default |

Not copied: each room's temperature (`room_history.py` has the same 14 days), the plan's day promise (`accuracy.py`), month figures and
the saving's parts (`ledger.py`; R13-HONEST-SAVING). The record is for looking, never a source for the plan, a learner or a total.

## 2. Shape

One ring of 1,344 quarters (14 days of `PLAN_STEP_MINUTES`), 15 columns of `array("i")`, all allocated at start. A quarter's place is its
number modulo the ring, and its `lap` cell, the same number divided by the ring, says which quarter the row holds. Nothing grows, no row is moved,
none is ever dropped in bulk, and the length does not depend on the interval. A reader takes a row only if its `lap` is the quarter it asks for.

```mermaid
sequenceDiagram
  running_signal->>day_record: edge (when, on)
  coordinator->>day_record: note_action (action adopted)
  coordinator->>day_record: note_settled (sample, parts, metered, export price, reader)
  Note over day_record: all three only wait, 512 at most, behind one guard
  coordinator->>day_record: async_note_cycle, in its own fence
  Note over day_record: load once, credit to now, take: rows, energy, temperatures, runs, reasons. Save every 24 quarters
```

Interfaces: `hear(coord, note, *facts)`, the one guard, through which `note_settled`, `note_action`, `note_run` and `take` are called; `async_note_cycle`;
`async_flush` (unload and Home Assistant's stop: takes what waits, then saves).
`ledger.Piece` gains a last field `start`, as a part folds stretches that need not touch. `Metered.totals()` gives the three running kWh.
`room_history.py`'s `_pack`/`_unpack` become `pack`/`unpack(text, bounds, width)` and serve both records.
Store `<entry>_day_record`, version 1: `last` (newest settled quarter, still open after a restart), `codes` (the reasons as text, indexed), one comma-joined text
per column. Save through `save_held` with a callable payload, as the `store-save` repair makes every store do.

Rules, each with its general reason:
1. **A settled interval begins its quarters anew, each in its one place, and nothing else removes a row.** No clock can be proved right from inside, so the
   rule does not try: a quarter recorded on a wrong clock costs the one old row in its place, however long the clock is wrong, and the rest stand. Accepted loss:
   those rows, and the quarters that passed meanwhile. Runs and reasons never replace a row an earlier settlement closed.
2. **A held value unheard for three hours is not credited**: each cycle re-reads it, two hours apart at most.
3. **A quarter keeps the action that held it longest, its stretches summed**: the re-cut lands up to a minute into the quarter, and a cycle cuts a stretch in two.
4. **`metered` is 0 where the energy is what was asked, not measured**: the page must not call it measured.
5. **The teller never pays for the record.** Ledger, action and start counter only hand a fact to `hear`, which logs a fault once and returns; the work is done in
   the cycle's own step. A settlement leaves the queue before it is written, so a bad one is not met twice.
6. **A temperature read at an interval's close stands for the whole interval**, as its energy does: one reading per interval is all there is. An empty cell then
   means one thing, no usable reading.

Invariants: no published figure, entity, attribute, service, total or ledger line changes; no cell says 0 for "not known".

## 3. Measured on the prototype

Ten kinds of house, each at 10, 30 and 120 minutes, two days (the base cannot run these: the module is new).

| question | result |
|---|---|
| record against the ledger's running totals | kWh within 0.001 (as printed), cost within 0.0002, all 30 |
| null control: totals and ledger with and without the record | equal, all 30; and identical to the untouched base, all 30 (`totals.py`) |
| seven-minute runs, second by second | all seconds found, all 30 |
| B4, retained growth, ring not yet full | 1 to 3 bytes a cycle, of 199 |
| B6, recorded attributes | 0 bytes: no entity. One day for the page is 11 KB, by service |
| B2, B3, time on the loop | save 1.9 to 3.3 ms with its JSON, load 2.7 to 4.7 ms, cycle 0.2 to 0.5 ms traced; times 5, at most 24 ms of 100 |
| memory; file; writes | 81 KB fixed; 71 KB; 4 a day (each cycle already writes `accuracy`) |
| clock wrong for 1, 2, 10 cycles of 30 min, full ring of 1,344, 400 days ahead or behind | 1344, 1342, 1326 old rows kept: two lost per settled wrong interval, as a right clock also replaces its two oldest. First prototype after 2 cycles: 2 rows of 192; now all 192 |
| the same, 6 h behind; 1 h ahead | the wrong intervals rewrite the rows of the hours they name, and no others |
| a fault in `note_settled`, `note_action`, `note_run`, `take` or `_settle` | 0.95 kWh and cost 1.377 as without one; action adopted, next prediction opened, start counter told, unload done; 5.70 kWh over six cycles (was 6.65) |
| file unreadable for the first six hours | all 38.475 kWh and all runs there once it reads |
| quarters with a room, outdoor and tank value, at 10, 15, 30, 60, 120 min | 192 of 192 in each (was 192, 192, 96, 48, 24) |
| action held 9 min, cut by 0, 1 or 2 cycles, against one held 6 | the 9-minute one, each time |
| debug bundle with the collector on | no cell of the record in it; without the rule, it is (positive control); the store self-test still names the store |
| a price missing for one quarter | that quarter has energy and no cost; its neighbours keep theirs |
| `tests/structure.py` | every budget holds, no raise. Score dS -0.0139: `coord_footprint` 2070 to 2090, the three calls and the guard |
| with `design/r13-honest-saving-wip` (`89738d3728`) | applies, no budget rises (one falls) |

The coordinator gains three calls and an import name, paid by the three totals and a second context lookup in `_accumulate_energy`.

## 4. Houses (the same rule everywhere; a house without the thing has an empty column)

| house | what the record holds |
|---|---|
| power meter / frequency only / neither | measured energy and runs / asked energy, true runs / asked energy, `on` empty |
| no hot water; no tank sensor | `dhw` 0 and its reason as published; `tank` empty |
| buffer, mixing valve, two floors | `buffer`, `lower` where a sensor reads; else empty |
| rooms listed, no indoor sensor | `room` is the list's mean by the accuracy sample's rule; single rooms stay in `room_history.py` |
| wood, second source, diverter | the pump's own energy and cost only, as the ledger books it |
| solar cells | `cost` at the paid price, sun's share at the export price; `price` stays the bought price |
| Off, Comfort, boost, manual plan, experiment | `mode` and the code the action already carries; Off reads `untagged`, and `mode` tells it apart |
| interval over 15 minutes | energy is even over the interval and its temperatures repeat; runs and reasons stay true per quarter |

## 5. Privacy, and what a home sees on updating

On updating a home sees nothing new: no entity, notice or setting. The record starts empty and fills from the first settled interval; an older release ignores the file.
Running times and hot water tell when someone is home. So the record stays in `.storage`, is part of a Home Assistant backup,
and goes into no diagnostics file, debug bundle, assistant brief or log line. The bundle carries every store `store_schema.DOMAINS` names, so the rule has one place:
`WITHHELD` in `debugger.py`, read where the bundle's `stores` are laid out; the store self-test still judges the file and reports field names and counts only.
What the collector itself records while it is on is as before. The record stays at a reset, like `room_history`, and at
removal like every store; README's Removal and Data and privacy sections name it.

## 6. Refused, and why

- **Home Assistant's own recorder**: has no reason, no split of hot water and no paid price, and its length is the owner's to shorten.
- **A longer `AccuracySample` list**: one row per cycle, so 14 days at 30 minutes and under five at 10; it drops frozen intervals; the drift check reads it.
- **Columns in `room_history.py`**: it exists only with a room list and averages half hours, which hides a seven-minute run.
- **The arbiter's step log**: one day, only where the optimizer commands the duty.
- **A list that grows to its bound**: B4 measures it while it fills. **Seeding from `accuracy`**: no reasons or split, for one use.
- **Totals returned by `book_metered`**: pays more lines but changes what two pinned tests state.
- **A read method now**: no caller yet; it comes with R13-LOOK-BACK.

## 7. Evidence plan, by file (tests first; all fail today, as the module is absent)

- `tests/features_surface.py`: record equals totals over the houses above; runs; the clock wrong for one, two and ten cycles, both ways; restart mid-quarter; the file unreadable at first; the price gap;
  longest action, cut by a cycle; temperatures at each interval, and empty cells without sensors; a fault raised in each note, with totals, cost, action and start counter unchanged; the null control on totals and ledger; no `day_record` text in the diagnostics document.
- `tests/debug_collect.py`: the bundle with the collector on and a filled record on disk holds no cell of it (fails if `WITHHELD` is emptied), and the self-test names the store.
- `tests/stress.py`: beside `room_history_within`, the file, the fixed memory and the growth, with a list-backed ring as the positive control.
- `tests/finite_boundary.py`: the store in its three tables (`spike/tests.patch`: the sweep passes). `tests/features_cycle.py` passes unchanged, its stub behind the guard.
- Censuses in `tests/entities.py`: `_P2_FENCED`; the confounded-learner seams `DayRecord.note_settled` and `_persist` (they teach nothing);
  the store count 24 to 25 in `README.md`; the module map and the Home Assistant boundary in `architecture.md`. `tests/features.py`: `_FR_STORES`, kept. `tests/closures.json` learns the new file; every `reader.read` names its key literally.
- No golden moves. Mutation targets: the `lap` cell in `begin`, `self.open` after a settlement, `has(q)` in `_take_waiting`, the `HELD_MAX_S` test, the sum in `longest`, `add=True` in `_ran`,
  `Piece(..., when)`, `popleft` before the write, the `except` in `hear`, `WITHHELD`, `SAVE_EVERY`.

## 8. Order, files, carries

Commits: (1) `pack`/`unpack`, `Piece.start`, `Metered.totals`, no behaviour; (2) tests, failing; (3) the module, `DOMAINS`, the calls, the flush; (4) documents and censuses.
Files beyond the roster's three: `debugger.py`, `ledger.py`, `room_history.py`, `__init__.py`. `coordinator.py` after R13-CALENDAR-AND-SMALL; `store_schema.py` first; `ledger.py` before or
after R13-HONEST-SAVING. Of the five small repairs only `store-save` touches these lines (it edits `room_record.py`; the new store follows it).
Carry to R13-LOOK-BACK: one service answering one local day (23 or 25 hours at a clock change), from this ring and `room_history.py`; say "asked" where `metered` is 0, and
"not known" for an empty cell; draw temperatures as one reading per interval; take a row only if its `lap` is the quarter asked for; after a start in the middle of a quarter
`on` and energy cover part of it, and the record does not mark it; take a day's total from the record's cells and a month's only from the ledger.
Carry to R13-SEAM-STEP-PASS: `adopt_action` stays the one writer.
