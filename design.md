# Design: R13-DAY-RECORD, what the pump did, quarter by quarter, for two weeks

Base: `d162a52a6ae45f8774d5795d4018bd75d8fc53a0` (`handoff-wip/r13-hotfix-joined`; `main` is `080843615d`). Group entry:
`plan/r13` at `e4dd4e5266`, ADR-R13-011. No finding and no predecessor: an accepted idea (`look-back`), so the harness is this design's:
`spike/measure.py`, `spike/totals.py`. `spike/prototype.patch` and `spike/tests.patch` prove the shape and never merge.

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

One ring of 1,344 quarters (14 days of `PLAN_STEP_MINUTES`), 14 columns of `array("i")`, all allocated at start. A quarter's place is its
number modulo the ring: nothing grows, no row is moved, and the length does not depend on the interval.

```mermaid
sequenceDiagram
  running_signal->>day_record: edge (when, on)
  coordinator->>day_record: note_action (action adopted)
  Note over day_record: both wait, 512 at most
  coordinator->>day_record: note_settled (sample, parts, metered, export price, reader)
  Note over day_record: opens the rows, writes energy and temperatures, takes what waited
  coordinator->>day_record: async_note_cycle: credit to now, save every 24 quarters
```

Interfaces: `note_settled`, `note_action`, `async_note_cycle`, `async_flush` (unload; Home Assistant's stop saves too).
`ledger.Piece` gains a last field `start`, as a part folds stretches that need not touch. `Metered.totals()` gives the three running kWh.
`room_history.py`'s `_pack`/`_unpack` become `pack`/`unpack(text, bounds, width)` and serve both records.
Store `<entry>_day_record`, version 1: `last` (newest quarter's number), `codes` (the reasons as text, indexed), one comma-joined text
per column. Save through `save_held` with a callable payload, as the `store-save` repair makes every store do.

Rules, each with its general reason:
1. **Only a settlement opens or drops rows.** In the first prototype one reading from a clock a year ahead emptied the record. A settled interval
   had two cycles and a price covering now, which a wrong clock does not have.
2. **A held value unheard for three hours is not credited**: each cycle re-reads it, two hours apart at most.
3. **A quarter keeps the action that held it longest**: the re-cut lands up to a minute into the quarter.
4. **`metered` is 0 where the energy is what was asked, not measured**: the page must not call it measured.

Invariants: no published figure, entity, attribute, service, total or ledger line changes; no cell says 0 for "not known".

## 3. Measured on the prototype

Ten kinds of house, each at 10, 30 and 120 minutes, two days (the base cannot run these: the module is new).

| question | result |
|---|---|
| record against the ledger's running totals | kWh within 0.0001, cost within 0.0002, all 30 |
| null control: totals and ledger with and without the record | equal, all 30; and identical to the untouched base, all 30 (`totals.py`) |
| seven-minute runs, second by second | all seconds found, all 30 |
| B4, retained growth, ring not yet full | 1 to 3 bytes a cycle, of 199 |
| B6, recorded attributes | 0 bytes: no entity. One day for the page is 11 KB, by service |
| B2, B3, time on the loop | save 1.8 to 5.8 ms, load 3 to 4 ms, cycle 0.4 ms traced; times 5, at most 29 ms of 100 |
| memory; file; writes | 75 KB fixed; 64 KB; 4 a day (each cycle already writes `accuracy`) |
| clock an hour behind, in 1972, three days ahead, a year ahead | all 192 rows kept in each |
| a price missing for one quarter | that quarter has energy and no cost; its neighbours keep theirs |
| `tests/structure.py` | every budget holds, no raise. Score dS -0.0104: `coord_footprint` 2070 to 2085, the three calls |
| with `design/r13-honest-saving-wip` (`bb51d1b0bb`) | applies cleanly, budgets hold |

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
| interval over 15 minutes | energy is even over the interval; runs and reasons stay true per quarter |

## 5. Privacy, and what a home sees on updating

On updating a home sees nothing new: no entity, notice or setting. The record starts empty and fills from the first settled interval; an older release ignores the file.
Running times and hot water tell when someone is home. So the record stays in `.storage`, is part of a Home Assistant backup,
and goes into no diagnostics file, debug bundle, assistant brief or log line. It stays at a reset, like `room_history`, and at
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

- `tests/features_surface.py`: record equals totals over the houses above; runs; the four clock faults; restart mid-quarter; the price gap;
  longest action; empty cells without sensors; the null control on totals and ledger; no `day_record` text in the diagnostics document.
- `tests/stress.py`: beside `room_history_within`, the file, the fixed memory and the growth, with a list-backed ring as the positive control.
- `tests/finite_boundary.py`: the store in its three tables (`spike/tests.patch`: the sweep passes). `tests/features_cycle.py`: one stub gains `actual_temp`.
- Censuses in `tests/entities.py`: `_P2_FENCED`; the confounded-learner seams `DayRecord.note_settled` and `_persist` (they teach nothing);
  the store count 24 to 25 in `README.md`; the module map and the Home Assistant boundary in `architecture.md`. `tests/features.py`: `_FR_STORES`, kept.
- No golden moves. Mutation targets: the `end_at` call, the `HELD_MAX_S` test, `longest`, `add=True` in `_ran`, `Piece(..., when)`, `SAVE_EVERY`.

## 8. Order, files, carries

Commits: (1) `pack`/`unpack`, `Piece.start`, `Metered.totals`, no behaviour; (2) tests, failing; (3) the module, `DOMAINS`, the calls, the flush; (4) documents and censuses.
Files beyond the roster's three: `ledger.py`, `room_history.py`, `__init__.py`. `coordinator.py` after R13-CALENDAR-AND-SMALL; `store_schema.py` first; `ledger.py` before or
after R13-HONEST-SAVING. Of the five small repairs only `store-save` touches these lines (it edits `room_record.py`; the new store follows it).
Carry to R13-LOOK-BACK: one service answering one local day (23 or 25 hours at a clock change), from this ring and `room_history.py`; say "asked" where `metered` is 0, and
"not known" for an empty cell; take a day's total from the record's cells and a month's only from the ledger.
Carry to R13-SEAM-STEP-PASS: `adopt_action` stays the one writer.
