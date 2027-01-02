# R13-PAUSE: Off, and back at a chosen time

Base `253b48c7a1`: the hold ledger `09b6786556c7` joined with the timed wish (`design/r13-timed-wish` `4cc350532583`, prototype `bccde33e9013`); main `33fe6194ce6a`, plan `c789cdac7bd3`, ADR-R13-003. The ledger's newer head `34d831aa89` joins with one conflict, `tests/structure_budgets.json`. Size S. Owning seam: overrides (`wishes.py`, new in R13-TIMED-WISH). Prototype `33972c6cc8` on `design/r13-pause-wip`, also `spike/prototype.patch`; runs in `spike/RESULTS.md`. It never merges. Files without a folder are in `custom_components/heatpump_optimizer/`.
**(D)** marks what the design asks and the prototype does not have: not measured.

## Owners, after the change

| fact | owner | who answered before |
|---|---|---|
| is the house paused, until when | the one book: `Wish("pause", "house")` | nobody |
| the mode in force | `coordinator.mode`: Off while that wish is in the book, else the mode chosen | `_mode`, read raw at 19 places |
| the mode chosen | `_mode`, written by `async_set_mode` alone | the same |
| what a change of mode owes: settling tail, hand-back, void promises | `coordinator.mode_moved` | the body of `async_set_mode` |
| what the optimizer holds, and its value back | the hold ledger's Off exit | the same; the pause adds no list of its own |
| how cold is too cold | `boost.room_at_lowest` | inside the block's release |

## Shape

**1. The chosen mode is never overwritten.** While the wish is in the book `coordinator.mode` answers Off, and every reader of Off (writers, plan, step tick, thermostat, payload) does what it does today. Taking the wish out is the whole way back. Pressed while the optimizer is Off it is refused (`pause_is_off`): there is no mode to come back to.

**2. One writer.** `async_set_mode(mode | None, *, refresh, after=wish)`: None keeps the mode chosen, `after` puts a pause in front of it. Its order: refusals, the book, the pause saved, the ledger's hand-back, the mode saved. A mode a person chooses ends the pause; Off chosen stays Off. **(D)** A mode an automation chooses (no user in the call's context, the test of `write_record.by_person`) is kept for the end and the pause stands. The pause's own switch and time act for both.

**3. The end.** A pause leaves the book at a cycle's start only, after the sensors are read and before the prices, whose outage raises. Between its time and that cycle it still is Off, because the action in hand was made under Off. So the settling alone takes a pause out, and the one timer asks for the cycle. **(D)** `Wishes.lapse(now)` stays as R13-TIMED-WISH has it and passes over the two kinds that change the mode; the prototype hands it the kinds instead.

**4. Too cold.** Only a zone a thermometer reads, at the house's own lowest temperature, ends a pause early; a pause pressed there is refused. No estimate, no outdoor temperature, no frost hold, not the block's cold-weather release. The prototype uses the block's line: the floor in force less 1.5 K, plus 0.3 K so that heat comes in time. In a pause the pump heats by itself, so **(D)** the pause's own line lies 0.3 K *under* the lowest floor the plan may use in the chosen mode at any hour (Economy's widening, the night's offset, away, a holiday), or at the block's line without its 0.3 K where that is lower. **(D)** One false reading ends nothing: the line has to be read at every cycle for ten minutes; one reading above it, or a restart, starts the count again.
The ended wish stays in the book as `pause_cut`, and the notice `pause_ended_cold` with it, over a restart, until the next mode or pause is chosen; at the latest until the time the pause had. **(D)** Instead a day after the cut, so that it outlives quiet hours, naming the minute the pause ended.

**5. A device away at the press** keeps its hold in the ledger, and the pause begins for all the others. Its return asks for a cycle at once: `InputReturnWatch.arm` also takes the entities the ledger is owed (`off_restore.unanswered`).

**6. Surface.** Switch *Pause* (two hours, as a boost; a running pause keeps its end; `finishes_at`), to be named *Pause the optimizer*, and time *Pause Until* (any end ahead). No new action: `switch.turn_on` and `datetime.set_value` reach both. The on-switch and the thermostat's turn-on end a pause in the mode chosen.

Holds always: in a pause nothing is written but what the ledger gives back; one file says that the house is paused; no raw `_mode` outside the property, the writer, load and save, which a check in the tree names **(D)**.

## Measured

Real entry and stores; the solver on its least budget (who writes when, not how good a plan is).

| question | refused shape or base | prototype |
|---|---|---|
| press in 7 houses by 4 modes | Off by hand | the same values at every entity (70), none left held, 0 writes in two hours, back after 120 min in the mode chosen: 28 of 28 |
| Pause tapped twice in Off | Auto, 3 writes | refused, mode Off, 0 writes; by the switch and by the time |
| Home Assistant stops between the two records of the press | Off for good | one record: Off until the time, then the mode chosen |
| it stops before the hand-back; it is down 30 min of two hours; down three hours | | given back at the start; Off, nothing written; the mode chosen |
| another wish pressed or taken back 3 s after a pause's time | 3 or 4 writes from Off's row before any plan | 0, 4 of 4 |
| a tick, and a pass, in the first solve after the end | after Off by hand: none; the plan's own row | the same, 4 of 4 |
| the end falls inside a running cycle; no price covers now | | the next cycle follows at once; ends on its minute |
| valve; hot-water circulation pump, away at the press: given back after they answer | 23 min; 14 min | the same minute |
| power switch, mode, set-points, space pump away | the same minute | the same minute |
| floor 19 C, room 17.9 C: -3 C out; -25 C; -25 C with the frost hold on | | stands |
| no room sensor, a silent one, lower floor without one, -25 C out | | stands |
| room, or the lower floor's own sensor, at 17.8 C; pressed there | | ends with the notice; refused |
| house kept at 14 C, room 14.6 C; away at 12 C, room 13.0 C | refused: the line never went under 15 C | allowed |

**Null control, nothing pressed** (`169c0d1ff6`; the commits after it touch turning on, a press in Off, texts): 168 houses, two cycles each, every entity, every attribute and what the cycle hands the pump. Added: the two new entities. Moved: the solver's own run time, nothing else.
**Structure budgets**: none passed, `class_excess_loc` 13921 of 13936. **Architecture score**: dS +0.98; `coordinator_private_reach` 1 to 0, and `coord_footprint` 2057 to 2085, which the rule reads as worse: the new statements that take the coordinator, most of them in `pause.py`.
**Unmodified tests**: `tests/guard_pins.py` and `tests/boost_duration.py` fail with the same lines at both ends (the base joins two unfinished groups); the large files did not finish.

## Houses

| setup | in a pause |
|---|---|
| any pump, one or two zones, valve, buffer, wood, solar, hybrid, curve, frequency, circulation pumps | what Off does there; the ledger knows each device, the pause none |
| no power switch, observe only, no hot water | less was held, or nothing; the plan rests and comes back |
| no room sensor | only the clock ends it |
| two floors; zone groups, listed rooms | the lower floor counts where a sensor reads it; the first zone, the list's mean |
| boost, block, away, manual plan running | nothing is laid on Off; they go on after it if their own end is later |
| optimizer Off | refused, stays Off |
| an automation sets the mode | **(D)** kept for the end; the prototype ends the pause |
| nobody presses | as before, two new entities aside |

## Removed and refused

Removed: 19 raw reads of `_mode`; the line written inside the block's release; the second copy of the time entity's constructor.
Refused: *overwrite the mode and keep the one before beside the wish* (two files for one fact, third row); *come back in Auto from a pause pressed in Off* (second row); *`set_mode` with an end* (it acts on every entry, and an end fits one of five values); *end by the clock wherever the book is looked at* (fifth row); *wait until every device answers* (one dead device would keep the optimizer on all the others); *switch the pump off* (the house would depend on us in the hours we are out).

## The live review's objections

1 Two taps in Off start the optimizer: taken, built, measured. 2 An automation ends the pause: taken **(D)**. 3 One false reading ends it for good: taken **(D)**, by time and not by two cycles, since a press can bring the second one within seconds. 4 The line lies over Economy's floor: taken **(D)**, the night's offset too. 5 The notice is gone before anyone is told: taken **(D)**. 6 Duties other designs hand to the pause: taken, see Neighbours. 7 `lapse(now)` as approved, passing over the pause: taken **(D)**, shape 3. 8 Raw reads in branches under way: the check lists them and commit 1 turns what it lists that day; renaming the field is refused: 154 uses in 14 test files would move, and the check names the same reader at the gate. Boost is told the chosen mode after a restart in a pause: taken **(D)**, the first settling tells it the mode in force. Name and the sentence "to stay Off, turn Pause off, then choose Off": taken.

## Commits

1 `mode` read at every site and the check, no behaviour moved; 2 `mode_moved`; 3 the wish, store rows, `after`, settling, timer; 4 the lowest temperature, the cold end, notice; 5 the returning device; 6 a person's choice and an automation's; 7 switch, time, six languages, icons, documentation.

## Tests, failing first

`tests/features_actuation.py`: each row of both tables above, `set_mode` by a person and by an automation with five values each, one false reading and ten minutes of them, the line in each mode with and without a night offset. `tests/features_cycle.py`: a stop at each step of the press, a restart in a pause (boost too), a reload. `tests/features_surface.py`: both entities, a second press, both turn-ons. `tests/features.py`: both store rows, one without an end. `tests/seam_map.json`: `mode_moved`.
Mutate: the two kinds `lapse` passes over; presence in `mode_in_force`; the place of `async_settle`; the save before the hand-back; both measured flags; `min` in `room_at_lowest`; the refusal in Off. Null control: `spike/null.py`. Goldens: none expected to move, no claim. Siblings: `grep -nE '\._mode\b' custom_components/heatpump_optimizer/*.py`.

## On updating

Two new entities, nothing else. An older release does not know the wish and runs on in the mode chosen (read in the code, not run). Documentation: `docs/configuration.md` (Turning the optimizer Off), `docs/automations.md` (modes).

## Neighbours

Serial place as the roster has it, after R13-TIMED-WISH and R13-SEAM-HOLD-LEDGER; `strings.json` after R13-THERMOSTAT. Beyond its file list: `pause.py` (new), `coordinator.py`, `boost.py`, `inputs.py`, `store_schema.py`, `datetime.py`, `climate.py`, `icons.json`, translations.
- R13-TIMED-WISH: its `lapse(now)` stays; this group adds the two kinds it passes over, else a press of another wish ends the pause in front of Off's action. `arm_end` apart from `apply` is best built there. The line under 15 C moves the block too.
- R13-THERMOSTAT: the pause adds its word to `waits_for` (a warmer room asked for in a pause waits for the pause, until its time), and the kind `room` to what is taken out at load. R13-ALL-WELL: the pause's row and sentence.
- R13-SEAM-HOLD-LEDGER: `unanswered` reads its record; `async_cycle` asks `mode`. Raw reads today also in `r13-seam-lifecycle`, `r13-solve-inputs`, `r13-seam-feeds`, `r13-message-path`, `r13-notices`.
- R13-MESSAGE-PATH: a row for `pause_ended_cold`. R13-CARD-HOUSE, R13-FAMILY-VIEW: "Off until 14:00, the heat pump runs by itself", and the ends to choose from, since the time field is empty when no pause runs. R13-SAFE-STOP: in a pause nothing is held.

## Open

- Every part marked **(D)** begins with its failing test.
- Without a room sensor only the clock ends a pause.
- Home Assistant's time field may send the day and the hour one by one; the first would already start the pause. To be tried in a browser before the texts are final.
- Not run: a real Home Assistant, a reload in a pause, the compressor frequency away at the press (never held in the rig), the large test files.
