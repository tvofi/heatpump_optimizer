# R13-PAUSE: Off, and back at a chosen time

Base `253b48c7a1`: the hold ledger `09b6786556c7` joined with the timed wish (`design/r13-timed-wish` `4cc350532583`, prototype `bccde33e9013`); main `33fe6194ce6a`, plan `c789cdac7bd3`, ADR-R13-003. The ledger's newer head `34d831aa89` joins the prototype with one conflict, `tests/structure_budgets.json`, and leaves its Off exit as it was. Size S. Owning seam: overrides (`wishes.py`, new in R13-TIMED-WISH). Prototype `60e249c98d` on `design/r13-pause-wip`, also `spike/prototype.patch`; runs in `spike/RESULTS.md`. It never merges. Files without a folder are in `custom_components/heatpump_optimizer/`.

## Owners, after the change

| fact | owner | who answered before |
|---|---|---|
| is the house paused, until when | the one book: `Wish("pause", "house")` | nobody |
| the mode in force | `coordinator.mode`: Off while that wish is in the book, else the mode chosen | `_mode`, read raw at 18 places |
| the mode chosen | `_mode`, written by `async_set_mode` alone | the same |
| what a change of mode owes: settling tail, hand-back, void promises | `coordinator.mode_moved` | the body of `async_set_mode` |
| what the optimizer holds, and its value back | the hold ledger's Off exit | the same; the pause adds no list of its own |
| how cold is too cold | `boost.room_at_lowest`, one line for a block and a pause | inside the block's release |

## Shape

**1. The chosen mode is never overwritten.** A pause is one wish in the one book. While it is there `coordinator.mode` answers Off, and every reader of Off (writers, plan, step tick, thermostat, payload) does what it does today. Taking the wish out is the whole way back.

**2. One writer.** `async_set_mode(mode | None, *, refresh, after=wish)`: None keeps the mode chosen; `after` a pause the mode runs from its end. Any mode chosen ends a pause; Off chosen stays Off. Its order: both stored files read, refusals, the book, the pause saved, the ledger's hand-back, the mode saved.

**3. The end.** A pause leaves the book at a cycle's start only, after the sensors are read and before the prices, whose outage raises. Between its time and that cycle it still is Off: the action in hand was made under Off. So `Wishes.lapse(now, kinds)` takes the kinds its caller owns, and the one timer asks for the cycle. An end inside a running cycle is followed by another (`solve_gate.absorb_request`).

**4. Too cold.** Only a zone a thermometer reads, at the comfort floor in force less economy's 1.5 K (plus the 0.3 K margin a block has), ends a pause early; a pause pressed there is refused. No estimate, no outdoor temperature, no frost hold, and not the block's cold-weather release. The ended wish stays in the book as `pause_cut` until the time the person had chosen, and the notice `pause_ended_cold` stands exactly as long: over a restart, and gone with the next mode or pause chosen.

**5. A device that is away at the press** keeps its hold in the ledger and the pause begins for all the others. Its return asks for a cycle at once: `InputReturnWatch.arm` also takes the entities the ledger is owed (`off_restore.unanswered`). (rows for entities that are no input: running)

**6. Surface.** Switch *Pause* (two hours, as a boost; a running pause keeps its end; `finishes_at`) and time *Pause Until* (any end ahead). No new action: both are reached by `switch.turn_on` and `datetime.set_value`. The on-switch and the thermostat's turn-on end a pause in the mode chosen.

```
press -> async_set_mode(None, after=wish) -> refuse | book -> save -> mode_moved: ledger gives back -> save -> refresh
cycle -> sensors -> pause.async_settle (time over | room at the line -> mode_moved, save, timer, notice) -> prices -> plan -> write
timer, device back -> asks for a cycle
```

Holds always: nothing is written in a pause but what the ledger gives back; one file says that the house is paused; no raw `_mode` outside the property, the writer, load and save.

## Measured

Real entry, real stores; the solver on its least budget (who writes when, not how good a plan is).

| question | refused shape or base | prototype |
|---|---|---|
| Home Assistant stops between the two records of the press | Off for good, also after the time chosen | one record: Off until the time, then the mode chosen |
| it stops after the record, before the hand-back | | given back at the start, nothing held |
| another wish pressed or taken back 3 s after the end, pause of 45 min | 3 or 4 writes from Off's row before any plan, one of them the pump's switch off | 0 |
| first solve after the end: what a tick, and a pass, write | Off left by hand: none; the plan's own row | the same, 4 of 4 |
| no price covers now at the end, 45 and 120 min | | ends on its minute |
| Home Assistant down 30 min of two hours; down three hours | | Off, nothing written; the mode chosen at the start |
| press in 7 houses by 5 modes,  entities held | Off by hand | (running) |
| room 17.9 C, floor 19 C: -3 C out; -25 C; -25 C with the frost hold on | | stands, all three |
| no room sensor, a silent one, lower floor without a sensor, -25 C out | | stands, all three |
| room, or the lower floor's own sensor, at 17.8 C; pressed at 17.8 C | | ends with the notice; refused |
| house kept at 14 C, room 14.6 C; away at 12 C, room 13.0 C | refused: the line never went under 15 C | allowed |

Null control (running).
Architecture score (running).
Unmodified tests (running).

## Houses

| setup | in a pause |
|---|---|
| any pump, one or two zones, valve, buffer, wood, solar, hybrid, curve, frequency, circulation pumps | what Off does there; the ledger knows each device, the pause none |
| no power switch, or observe only | nothing was held, or less; the plan rests and comes back |
| no hot water | no difference |
| no room sensor | only the clock ends it |
| two floors | the lower one counts where a sensor reads it |
| zone groups, listed rooms | as the block's line: the first zone, the list's mean |
| boost, block, away, manual plan running | nothing is laid on Off; they go on after it if their own end is later |
| nobody presses | byte for byte as before, two new entities aside |

## Removed

18 raw reads of `_mode`; the line written inside the block's release; `BoostState.expire` from both writers of away, who lapse their own kind. Tried and dropped: a second listener on entities that do not answer.

## Refused

- *Overwrite the mode and keep the one before beside the wish*: two files for one fact, and the first table row; an older release would stay Off for good.
- *`set_mode` with an end*: the action acts on every entry, and an end is valid for one of five values.
- *End by the clock wherever the book is looked at*: the third row.
- *Wait with the pause until every device answers*: one dead device would keep the optimizer on all the others.
- *Switch the pump off in a pause*: the house would depend on us in the hours we are out.
- *A value field on `Wish`, or the mode to come back to*: nothing reads either.

## Commits

1 `mode` read at every site, no behaviour moved; 2 `mode_moved`; 3 the wish, store rows, `after`, settling and timer; 4 the line shared with the block and never over the house's own floor, the cold end, notice; 5 the returning device; 6 switch, time, six languages, icons, documentation.

## Tests, failing first

`tests/features_actuation.py`: a press in each mode gives back every held entity as Off does and leaves the mode chosen; a device away at the press; an end between two cycles writes nothing before a plan, in a cycle it is followed; no price at the end; the cold end and each row that must stand; the press at the line. `tests/features_cycle.py`: a stop at each step of the press, a restart in a pause and past it, a mode chosen before the book is read, a reload of the entry. `tests/features_surface.py`: both entities, a second press, Off chosen in a pause, the on-switch. `tests/features.py`: both store rows, one without an end. A tree check: no raw `_mode` elsewhere.
Mutate: the kinds given to `lapse`; presence in `mode_in_force`; the place of `async_settle`; the save before the hand-back; both measured flags; `min` in `room_at_lowest`; `comes_back`.
Null control: `spike/null.py`, 168 houses. Goldens: none expected to move, no claim.
Siblings: `grep -nE '\._mode\b' custom_components/heatpump_optimizer/*.py`.

## On updating

Two new entities, nothing else. An older release does not know the wish: it runs on in the mode chosen, never stuck in Off.
Documentation: `docs/configuration.md` (Turning the optimizer Off, Actions, Entities), `docs/automations.md` (modes).

## Neighbours

Serial place as the roster has it; `strings.json` after R13-THERMOSTAT. Beyond its file list: `pause.py` (new), `coordinator.py`, `boost.py`, `inputs.py`, `store_schema.py`, `datetime.py`, `climate.py`, `icons.json`, translations, so after R13-TIMED-WISH and R13-SEAM-HOLD-LEDGER in each.
- R13-TIMED-WISH: `lapse` by kind and `arm_end` apart from `apply` are best built there; its note calls `lapse(now)`. The line under 15 C moves the block too.
- R13-SEAM-HOLD-LEDGER: the Off exit, and `unanswered`, a reader of its record.
- R13-MESSAGE-PATH: a row for `pause_ended_cold`, urgency look. R13-CARD-HOUSE, R13-FAMILY-VIEW: "Off until 14:00, the heat pump runs by itself"; the time field is empty when no pause runs, so a card offers the ends. R13-SAFE-STOP: in a pause nothing is held.

## Open

- At a restart boost is told the mode chosen before the book is read: with Boost chosen in a pause the learners rest until its end. The safe side; told after the read it is right.
- `class_excess_loc` is at its budget with the prototype (13936); any line more in the coordinator has to be paid.
