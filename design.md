# R13-TIMED-WISH: what a person asked for until when (round 2)

Base `c4e55564b1c1` (R13-FIX-BLOCK-FLOOR) joined with main `33fe6194ce`; ADR-R13-003; size L, two pull requests. `spike/` holds prototype and scripts and never merges; the figures' commands are in `spike/RESULTS.md`. Round 1 (`4cc350532583`) let each later group write its own end, loading rule, waiting rule and timer. This round has one table for them.

## The record

One row per kind, in the new `wishes.py`. Boost, block and away are built here. Which sentences of the three other notes this replaces: `replaces.md`. The last three are shown on the prototype by adding exactly these rows, and are their own groups' to build.

| kind | targets | lies on | no end | mode | asks for a cycle | waits for, in the order told | figures |
|---|---|---|---|---|---|---|---|
| `boost` | `space`, `dhw` | the action | no | | | off, pause, pump mode | |
| `block` | `space`, `dhw` | the action | no | | | off, pause | |
| `away` | `house` | the house's state | yes | | | | |
| `pause` (R13-PAUSE) | `house` | the house's state | no | Off | | | |
| `room` (R13-THERMOSTAT) | `house`, a zone's id | the plan | yes | | | off, pause, away, block, boost | `value`, later `turned` |
| `hot_water_by` (R13-HOT-WATER-WISH) | `dhw` | the plan | no | | 1 h before its end | off, pause, block | `value` |

**1. Who ends one.** `BoostState.expire(now, cycle=False)` ends what is over; `finish(kind, target, now)` ends one early: taken back, met, or a room too cold. Both take it out *and* pay what it owes (the learners' rest at the wish's own end, the new plan, the save); nobody else removes a wish. When a wish ends follows from what it lies on:
- *the action*: at its minute, whoever opens the record first; the running plan shows again.
- *the plan, or the house's state*: when a cycle starts (`begin_cycle`: after the sensors, **before the prices**). Until then it is in force, so no press or tick between its end and the cycle can lose it. `begin_cycle` returns what ended, also what ended while Home Assistant was down; the kind's group tells it from there.
- A plan made for another *state of the house* does not outlive that state. If the cycle brings no new plan (no price, a failing solver), the old one counts as stale and the pump gets back what its owner had set (`void`). A plan made for a *wish* may stand.

**2. Which mode runs.** `coordinator.mode` is what was chosen: selector, store, `mode` in the payload. `plan_mode` is the mode in force: a standing wish's mode, else Away's rule (Comfort and Boost run as Auto), else the chosen one. Every other reader asks `plan_mode`: the solve, the fixed modes' table, the hand-back, the pump's rows, the learners, the predicted temperature, the plan's judges. 17 reads move; raw `_mode` stays in `__init__`, the two properties, `async_set_mode`, load and save. `_mode_moved()` compares the mode in force with the one last told and tells learners and ledger, so a choice, Away and a pause share one path. New in the payload: `mode_in_force`.

**3. Why one waits.** `Wishes.waits_for(wish, now, standing)` returns the first word of its row that holds, or none; the one closed list is off, pause, away, block, boost, pump_mode. `BoostState.active` means *in force*: standing and waiting for nothing. Overlay, pump switch, booked energy and the device's text ask the same question.

**4. The newest ask wins.** `put` returns what it replaced, and the answer names it. A wish for the house replaces every target of its kind; a room asked after that has its own again. A room's figure is its own wish, else the house's (the thermostat's reader).

**5. The timer.** One per entry, `arm_end(coord, now)`, at `next_wake(now)`. At equal instants the cycle wins, since it does the overlay's work too.

**6. The store.** The `_boost` file, version unchanged. Boost and block keep v12's keys; every later kind is at `wishes.<kind>.<target>: {until, <figures>}`. `until: null` is "no end" and valid only in a row that allows it. A wish with an unreadable or missing end or figure is dropped; an unknown kind is left out. One reader, `read_record`. At the update the Away switch moves into the record: record saved first, then the old file with `active: false, wish: true`. A file without that mark was written by an older release after a step back, and is then the newer word.

**7. A block's floors.** `zones_read(snap, listed, floors)` pairs each zone a thermometer reads with its own floor: room, lower floor, and each heated zone group by the mean of its listed rooms. The first group falls back to the house's thermometer, as today, also where it has no radiator itself. The block ends at that floor less economy's widening, never under 15 C. R13-PAUSE calls it with its own line.

Unchanged from round 1: nothing laid on the action in Off (#5109); a duty the pump's mode cannot serve is zeroed in fixed modes too (#5124); one pump's cap comes last (#5277); above 70 C the full-step target (#5102); a tank block needs a tank reading (#5110); Away settled in every cycle (#5167).

## Measured

Base = the tree without the prototype; round 1 = its prototype; the reviewer's scripts where a point is named, `spike/kinds.py` for the kinds.

| question | base or round 1 | now |
|---|---|---|
| point 1: a boost the pump's mode blocks, minutes the pump's switch is on, of 120 | 115 | 0 |
| 2: Comfort or Boost with Away, every solve failing: the pump is handed back | never | at 120 min, as in Auto |
| 3: Away in Comfort or Boost: learners; mode told | stand still; `comfort` | learn; `comfort`, in force `auto` |
| 5: Away and a boost with one end: plan still away after it | 25 min | 0 |
| 5: a block ended while down: learners rest | no | until the same hour as with Home Assistant up |
| 6: an end unreadable, a number, empty | Away on for good | dropped, as a boost's |
| 6: a start whose clock reads before an Away that is over | 16 C again | not away |
| 7: an Away that ends in a price outage | still away 170 min later | ended on its minute, pump handed back in the cycle of its end |
| 8: bedrooms cool under a block, own floor 17 C | down to 8 C, never | 15.0 C; the ground floor (19 C) 17.0 C |

**A pause is one row.** Against Off by hand, in Auto, Economy, Comfort and Boost, with and without a boost pressed into it (8 pairs): the same pump entities, held values, kW, booked energy and writes; at its minute the chosen mode runs. A restart inside it stays paused; one after it runs the chosen mode. An outage of prices or a failing solver at its end: it ends and the plan from before is not resumed. Off chosen in a pause: Off after its end. An automation's mode waits for the end.
**A room's wish is one row.** Same room again: replaced and named. House turned: both rooms' wishes named and gone. One room after it: its own again. "No end" survives a restart, a lost end does not. It waits by name for boost, block, away, pause and Off. With 23 C asked of the house for four hours the plan's room is 21.1 C after three hours, 20.45 without.
**Hot water by a time is one row.** A cycle on its due minute; held through the hour; met: out at that cycle; unmet: told once, also with a boost pressed in its last minute and when it ended while down.

**No wish pressed**, 168 houses (`spike/null.py`): every entity and action the same but `block_release` on the hot-water block of a house whose tank nobody reads (8 cells), which is #5110.

**Found on the way.** In a price outage the base never gives back the pump's mode and flow: after 120 min the plan is too old, yet a pump left in `Heating` stays there, without hot water, until prices return (210 min run, `spike/outage.py`). The cycle that fails to read now applies "let go" as any other does; back at 120 min. It is the same line `void` needs.

## Attacked

- **A restart inside a wish.** Each kind comes back with its end, figure and waiting word. What ended while down is paid at its own end and told once. The chosen mode is stored, the one in force never, so a pause cannot turn into a chosen Off. A reload hands the plan over: one that is `void` must not be (not on the prototype; test it with an outage over the reload). A stop between the two saves of the Away move finds the switch in both files, and the old one wins once more: the same answer. An Away stored here, then an older release on which nobody touches Away, then this one again: it is on again, as the last word.
- **An update from v12.0.0.** Disks written by v12.0.0 itself with held pump values on them: nothing, boost, block, Away with and without an end, in Auto, Comfort and Off, started 5 and 240 min later, read by v12.0.0 and here (`spike/update.py`, 60 readings). Nothing and Away in Auto, and every boost outside Off, read the same, held values too. What differs is asked for: Away acts in Comfort; Off knows of Away; a boost pressed in Off waits (5 kW was stated in Off before); the learners rest after a block that ended while down; an Away that is over no longer shows its old return time.
- **Two people, one kind.** `put` is one step without an await, the save writes what is then held, so two presses cannot mix. The later stands, shorter or longer; the second caller is told what went, the first sees it on the entity. Two Aways: the second without an end keeps the first's end, as today. A house turn after a room's takes the room's, a room's after the house's stands beside it. Boost against block on one duty: the later, as today.
- **Equipment a house has not got.** It never sees these: no tank: every `dhw` target, `hot_water_by`, taken out by target whatever the kind, also when the tank is removed later; no zone groups: room targets, only the house; no pump-mode entity: the word pump mode; no presence entity: Away by its switch alone; no room sensor: no block or pause ends by cold, the clock does; one-duty pump: a boost of the other duty waits and says so. Boost, block, Away and pause exist everywhere. One thing is seen with nothing pressed: a house in Comfort or Boost whose presence sensor says nobody is home now sets back (#5167).

## Decided in the owner's place

- A hot-water wish acts under Away, a room's wish waits: the first is asked for a time, by somebody who will be there; the second is for people in the room. One word in a row turns either.
- Away told by a presence sensor lowers a house in Comfort or Boost, as in Auto: one rule for one temperature. First line of the release note.
- A boost pressed in Off is accepted, waits and says so; refusing it would break automations that run today.

## Refused

*A second owner for the mode* (a pause that overwrites `mode`): Off could not be chosen in a pause and the selector would not show what comes back. *Ending plan wishes by the clock*: the action in hand was made under them. *A kind `pause_cut`*: an early end is an end; what is left is a notice, and it lives until the next ask of that kind. *`lapse` with a list of kinds*: the row knows. *One flat key per kind in the store*: a loader per key. *Asked by whom*: no reader yet.

## Cost

`tools/audit/archscore/`: dS +0.568 (`coordinator_private_reach` 2 to 1); the verdict is still "worsens", because `coord_footprint` 2070 to 2094 is a rise, for the new functions handed the coordinator; the pull request names it. Structure: `class_excess_loc` +17, `module_excess_loc` +18, `name_kept_members` +1 over budget. To pay in the files touched: `standing` and the body of `_mode_moved` as functions beside `begin_cycle`, and `_resolve_away`'s call of `away.resolve` moved into `away.py`. No raise is asked for.

## Commits

First pull request: 1 the record, its table, one door, the reader (#5100); 2 `plan_mode` at every reader, `_mode_moved`, `mode_in_force`; 3 `begin_cycle` before the prices, `void`, the timer; 4 overlay: in force, cap, modes (#5102, #5109, #5124, #5277); 5 `zones_read`, tank reading (#5110); 6 `boost_waits` from `waits_for` (not on the prototype). Second (#5167): 7 Away in the record, its file's mark; 8 documentation.

## Tests

Failing first, in `features_actuation.py`: each row above; days of 23 and 25 hours and two equal ends (rtw-2); `power_normalized` with both boosts (rtw-1); a later release's kind in the store; the way back to v12.0 and forward; a test kind per value of `lies_on` in a patched `KINDS`, so that the table is pinned and not three kinds. Mutate: each column's reader, both sides of `ended`, `cycle or`, the order of `waits`, `put`'s house rule, the tie in `next_wake`, `owes_plan`/`void` and where they clear, the mark, the group fallback. A check in `tests/entities.py` names the allowed raw `_mode` reads.
Checks that change, with round 1's reasons: `features.py` (boost beside hot water 5.8 kW; 55 C above 70; the Away store's five), `boost_duration.py` D12 E7. `finite_boundary.py`: the Away file's empty payload carries `wish`, and `apply_override_payload` takes the coordinator.
Run unmodified over an adapter for the old names: `features_surface` (1479), `features_cycle`, `features_dhw`, `guard_pins`, `block_duty`, `manual_plan` green; `boost_duration` moves 2 of 75 (one through the adapter alone), `finite_boundary` the one above. `features_actuation`: 766 of 767; the last caught a fault of this prototype (a first zone group without a radiator lost the house's thermometer), cured, and its 18 cells pass; the whole script was not run again. `features_plan` and `features.py` were not run to their end.

## On updating

Running boosts, blocks and Away go on. Back to an older release: Away off, boosts kept; what that release then writes wins on the way forward. Each store file is written once at the first start. Seen: Away works in Comfort and Boost; a boost ends on its minute, and in Off says that it waits; a block ends by each zone's floor.

## Neighbours

Files: the roster's, and `away.py`, `datetime.py`, `entity.py`, `legionella.py`, `plan_breach.py`, `pump_arbiter.py`, `solve_gate.py`, `store_schema.py`. HOT-FILES: `coordinator.py` after R13-SEAM-WRITE-DOOR, before R13-SEAM-HOLD-LEDGER; `wishes.py`, `boost.py`, `store_schema.py`: this, R13-THERMOSTAT, R13-PAUSE, R13-HOT-WATER-WISH; the three rows do not touch each other. R13-NZONE-ACTUATION gets a wish (`asked`) and a floor (`zones_read`) per group. R13-FIX-STORE-SAVE changes `persist`: keep both sides. R13-CARD-HOUSE shows `boost_waits`.
Not measured: 25 h days on this prototype, mypy, goldens, a real Home Assistant. A clock put ahead by hand ends a plan's wish at the next cycle, up to one interval late.
