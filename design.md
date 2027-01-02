# R13-THERMOSTAT: a turn of the thermostat is a row of the timed wish (round 2)

Finding #5168 (D17-s3-07); ADR-R13-003, -004, -007. Size L, two pull requests. Written on the built timed wish (`handoff-wip/r13-timed-wish` `b4f0b04e7c44`, design `1bbc86ef015c`) joined with the other three groups this one waits for: R13-SOLVE-INPUTS `d5d752131fcc`, R13-SEAM-SOLVE-RECORD `393ba9020ca8`, R13-HONEST-SAVING `8a39e42e0e38`. `spike/join.sh` makes that base, `spike/prototype.patch` goes on it (20 files, +680 -100) and never merges; `spike/RESULTS.md` has the commands. Round 1 is `46aa9b6b19bf`. **Every rule below is in the prototype**, also the seven that round 1 had only on paper. Files without a folder are in `custom_components/heatpump_optimizer/`.

## Owners

| fact | owner | who answered before |
|---|---|---|
| what was asked of the house or a room, until when | the book of `wishes.py`, kind `room`: `value` and `turned` | the option `target_temperature`, and a reload per turn |
| when it ends, what it waits for, how it is stored and read | the timed wish: `begin_cycle`, `waits_for`, `read_record`, its one timer. Nothing here | |
| what it means for one zone in one step | `OptimizationConfig.asked_at(hour, when)`, read by `get_comfort_temp` and `get_temp_bounds`; the field `asked` is a copy `publish_asked` alone writes | nobody: the plan never read it |
| what the house is judged by | `OptimizationConfig.scheduled_bounds` | the plan's floor |
| what a turn changes, and the answer | `thermostat.py` (new): `turn`, `press`, `settle`, `view` | `climate.py`, `coordinator.py` |

```
thermostat, button, card, voice, automation -> thermostat.turn -> settle -> book.put / held.finish
  -> publish_asked -> arm_end -> persist -> refresh -> solve: target and floor per zone and step -> note_plan (from when) -> one solve without the wish (its cost)
the end: the timer -> cycle -> begin_cycle takes it out -> publish_asked -> solve
```

## Shape

**1. The row.** `room`: lies on the plan, may have no end, waits for off, pause, away, block, boost, figures `value` and `turned`. With it comes the word `ON_PLAN`. Targets: `house`, or `zone_place(id)` of a heated zone group. No second store, no second clock. `turned` is how far the figure lies from the schedule of that moment; below zero it is a turn down.

**2. One zone, one step.** *A turn up cools no hour, a turn down warms none.* Up: target the warmer of wish and schedule, floor 0.5 K under the wish in every step it lasts, also where the schedule asks as much. Down: target the cooler of the two, the floor stays. Inside the zone's own band. Warmest temperature, fuse, quiet hours, mold guard and margins stay above it. An open window, where its option is on, lowers a wish's floor by its 1 K; Economy does not.

**3. A wish for the house, in a room.** The room moves as far as the house moves in that step; upwards no further than its own day figure moved the same way. Nothing else is stored for it. Round 1's bound ("no more than was turned") is dropped: "21 until tomorrow morning", said by day at a shown 21, moved no room at night.

**4. A valve nobody here writes** (set by hand, or read) stops a wish at its own figure, as the band does; 0 lets it through. One this integration writes follows the wish and goes back at its end.

**5. What judges the house** (learners, the "too cold" notice, the release of a person's own off-hours) reads the schedule's floor: a room on its way to a wish has missed nothing.

**6. The thermostat** shows what the plan aims at now, in Comfort mode against its stored target. Its call has no end: within 0.3 K of what is shown it changes nothing; at the schedule's figure it is the way back; else a wish that stays. A whole degree beside a half this thermostat went to by itself less than a minute ago is a mirror's echo: dropped, logged, the state written again.

**7. The action** `set_room_temperature`: `temperature`, `until`, `zone`, `active: false`, `entry_id`. `until` alone moves the end of the wish in force. `tonight` is the start of the night, or its end where it already runs. The answer is what the card shows, and `replaced`: what the new ask took the place of. `apply_schedule` with a day temperature ends the wishes; its lone target is a turn.

**8. Too cold, too warm.** Two buttons, a pair per heated zone group: a degree past both target and room, to the end of the day or the night, two hours at least, on a quarter of an hour.
**What is kept of presses:** one pair of numbers per room, on how many days it was pressed the same way, and the last of them. The third day, each within a week of the one before, makes the offer *Always*, and the pair is gone; a press the other way starts anew. Round 1 kept 20 presses with their times, to ask whether they fell in one hour; but *Always* holds day and night, so the hour decided nothing. The pair is in the `_boost` file (`feel_days`), because a reload, which every saved option makes, would forget it.
**Not in the diagnostics download:** `feel_days` is redacted there, and an end on a quarter tells no minute. Limit: a week of debug collection, which a person starts, lists every cycle with its time, and a press makes one.

**9. The answer.** From when every asked room is, and stays, within half a degree; `asked_late` where that is only after the end. Its cost is one more solve, without the wish, after the plan is out; for a wish without an end that is today's, and each day's first plan prices it again. Until a plan has answered: calculating. The comparison holds the same targets. The comfort weight is not touched; the comfort learner, where it is on, hears only how far the room stood from what was shown.

Removed: `async_set_target_temperature`, its option write and reload; `presses`, `cooler`, `_stored_room`, `asked_waits_for`'s own list, the payload key `asked`.

## What R13-PAUSE and R13-HOT-WATER-WISH inherit

Both were added to the prototype as their row alone, beside a room's wish (`spike/inherit.py`): a pause of two hours, hot water by 19:00 and 22.5 C until 22:00 were stored, came back from a restart and ended, each at its own time; the room said "waits for pause" and was worked for again at the first cycle after it.

| from here | R13-PAUSE (`c170d75e55b1`) | R13-HOT-WATER-WISH (`6183ae2ae68b`) |
|---|---|---|
| `ON_PLAN`, `value`, the store rows | not needed | there; its row names `value` alone. `turned` stays empty |
| the order of a press in `thermostat.turn`: restore awaited, `put` or `finish`, `arm_end`, `persist`, then the refresh | the same, with the hand-back after `persist` | the same |
| `put`'s return as `replaced` in the answer | a second pause names the first | replaces its own sentence on naming |
| `next_end`, `end_of` | `tonight`, `tomorrow_morning` as ends of a pause | `by` uses `end_of` for a date and time, and adds the bare time |
| `view`'s shape: figure, end, waits for, calculating, from when, late | figure and "from when" fall away | "from when" is its expected temperature |
| the word `away` in `standing` now means *set back now*, not *away switched on* | no reader | no reader: it acts under Away |
| to drop from its note | its line on adding a word to `waits_for` | its `lapse` rule, its timer, its `value`, its own Away rule |

Neither touches `thermostat.py`; the three rows do not touch each other.

## Measured

Real coordinator, every entity; `spike/matrix.py`. Houses: one zone, two zones, three rooms (21/19.5; 21/17; 22/22); no valve, set by hand to 21, written; with and without tank; with and without second source: 36.

**Null control, nothing asked.** Plan, temperatures, action and notices the same to the byte in 36 of 36; with v12.0.0's option `target_temperature` 24 and its boost file on the disk, 36 of 36. The control, base against base, 36 of 36. The solver has a fixed budget there, the product's least. With none, the 18 houses without a second source are alike too, but one house with one (rooms, written valve, tank) gives three plans in three runs of the *base* alone: no statement either way, and no reader may use an unlimited solve for a null. Golden, whole work: 56 of 56 scenarios in every number. 56 houses of the D8 finder's, two cycles, every entity: as above, and the solver's milliseconds. What a home sees: two buttons, a pair per room, and the thermostat's own figure.
**Update from v12.0.0.** Ten disks written by v12.0.0 itself (Auto and Comfort; nothing, boost, block, Away with and without an end; thermostat at 24), started 5 and 240 min later, 40 readings: plan, pump, holds and notices the same in 40. The thermostat shows 21, the schedule's, for the 24 that no plan followed; in Comfort mode it keeps 24. Control: the one notice these homes have is seen by the script in both trees.

**With a wish**, asked at 16:00 until 22:00 (room at 19 to 22 h; cost on the day's):

| house | nothing asked | 22.5 C asked | cost | 21 C asked, shown at 21 | cost |
|---|---|---|---|---|---|
| one zone | 19.7 | 21.1 | +9.2 to +9.7 on 21 to 24 | 20.5 | +0.6 to +2.2 |
| one zone, hand valve at 21 | 19.7 | 20.4 | +5.3 to +6.0 on 16 to 20 | 20.4 | the same |
| one zone, written valve | 19.7 | 20.5 | +7.6 to +8.9 on 16 to 20 | 20.4 | +4.0 to +5.1 |
| two zones, lower / upper | 18.9 / 20.1 | 23.5 / 21.7 | +8.1 to +8.3 on 17 to 21 | 20.8 / 20.8 | +2.6 to +3.0 |
| two zones, hand valve; written | 19.0 / 20.1 | 20.8 / 20.6; 21.6 / 20.8 | +2.2 to +7.2 on 14 to 17 | 20.8 / 20.6 | +1.6 to +3.1 |
| rooms of even radiators, wish shifted | 19.6, 19.4, 19.4 | 23.2, 23.0, 23.0 | +7.8 on 18 | 21.7, 21.6, 21.6 | +2.5 |
| rooms, bath radiator small | 19.0, 18.6, 18.5 | 26.3, 23.0, 21.5 | +3.9 to +4.2 on 23 to 26 | 25.5, 22.5, 21.1 | +3.6 to +3.9 |
| the same, hand valve; written | 18.8, 18.6, 18.5 | 22.1, 21.0, 20.3; 24.0, 22.4, 21.3 | +2.0 to +3.6 on 18 to 21 | 22.1, 21.0, 20.3; 22.9, 21.6, 20.7 | +2.0 to +3.2 |
| a valve and a second source | 20.5 to 22.2 | +0.0 hand valve; +0.2 to +2.0 K written | -1.8 to +1.9 on 23 to 34 | +0.0 to +0.9 K | -1.5 to +1.6 |

Tank and second source without a valve change none of these by more than 0.4 K; the coldest tank water moves by 0.00 K in all 36.

Turned 1.5 K down: no room moves in 30 of the 36, by 0.01 to 0.33 K cooler in five, and 0.36 K *warmer* in one (rooms, tank, second source: another plan of nearly the same score); cost -1.6 to +0.4. These plans already ride under the target by evening.

| question | round 1 | now |
|---|---|---|
| 21 until 22:00 at a shown 21 | floor the lowest temperature | 20.5 |
| 21 asked at night for good, next day's floor | the lowest temperature | 20.5 |
| 20.5 asked by day for good, shown at 03:00 | 20.5, the plan aimed at 19.5 | 19.5 |
| house to 20.5 at 02:00: living, office, bath | 20.5, 18, 23 (on paper) | 20.5, 18, 22 |
| house 21 until morning, asked by day: living, office at night | 19.5, 17: nothing | 21, 18.5 |
| `tonight` at 22:30 | tomorrow 22:00 | 07:00 |
| 21.5 from an automation as the schedule goes to 21 | dropped | taken |
| 22.5 asked, hand valve at 21 | paid for, not met | stops at 21, the answer names the valve |
| a heavy evening reached only at 22:30 | "not quite there" | 22:30, late |

**F7**, the finder's own harness (planned day room, thermostat at 19.5 against 22.5): base 0.003 K, prototype 1.595 K; with `--perturb` 1.58 and 1.58; its control 1.58 in all four.
**Kept for good** (round 1's figures, same rule for one house): half a degree up costs a heavy house +76, +25, +9 on its first three winter days, of 31, 68, 83.

**Refused, measured: a wish for the house without floors in the rooms.** 1.5 K more then moves the rooms 0.0 to 0.2 K in the evening, which is the finding again.

**Architecture score** dS -0.019: `coord_footprint` 2113 to 2141 is the only rise, for the new functions handed the coordinator; the pull request names it. **Structure**, after the payments (turn and press in `thermostat.py`, `apply_schedule`'s turn a helper, dead names gone): over by `class_excess_loc` 22, `max_class_loc` 5, `module_excess_loc` 59, `inherited_excess_loc` 19, `name_kept_members` 1. `seam_cut_total` +3 is the join's. Next payments, not measured: `_asked` and `lasting_target` as functions of `comfort_floor.py`; the echo's memory out of the climate class.

## Attacked

- **A restart, a reload**: the wish comes back with its end and way; ended while down it goes at the first cycle; the plan from before is republished, the answer says calculating. **Two people**: the later stands, `replaced` names the other; a turn of the house takes the rooms' wishes, a room's after it stands.
- **No price, a failing solver at the end**: the wish ends, the plan made for it stands until the next (the timed wish's rule; not run again here). **A solve that fails**: old plan, "calculating".
- **A room that is gone, or has no emitter**: its wish stays unread and costs no solve; a turn of the house clears it. **No room thermometer**: thermostat unavailable, as today; the action works. **Hot water only, summer**: accepted, nothing runs.
- **12, 35, not a number**: refused in words. **Fahrenheit** 70: 21.1 is within 0.3 K of 21.

## Refused

*A higher comfort weight*: its effect follows the price level. *An option write*: no end, and it teaches something false. *A dated band per wish*: one band per end and zone. *A length in the action*: a second spelling of an end. *Presses in memory alone*: see 8. *Raising the schedule after the third day*: moves the plan 0.1 K.

## Commits

First, alone: the texts of `apply_schedule`'s target and the option say what is true today. Pull request 1, frees R13-PAUSE, R13-HOT-WATER-WISH and R13-NZONE-ACTUATION: 1 the row, `ON_PLAN`, `turned`; 2 `scheduled_bounds` and its judges, nothing moved; 3 `asked` in the plan, rooms, valves; 4 `thermostat.py`, the climate entity, the option write gone; 5 the action, `apply_schedule`; 6 answer and cost; 7 buttons, `feel_days`, the redaction; 8 documentation. Pull request 2: the card's row, whose hunk and pictures are round 1's. Three things change in it: an end is chosen with `until` alone, `asked_late` and `asked_stopped_at` get their sentence, and a card shows the rooms of its own heat pump only (through `planTwin`).

## Tests

Failing first, `tests/features_plan.py`: F7 at least 1 K; each row of the table above; the three rooms at 02:00 and by day, up and down. `tests/boost_duration.py`: the row over a restart, without an end, with a lost one. `tests/features_surface.py`: shown, repeat, way back, echo, Comfort, `until` alone, `replaced`, and a download after a press: no `feel_days`, no minute. `tests/features.py`: quiet window, off-hours, the learner's evidence, the price again next day. `tests/features_actuation.py`: the written valve follows and goes back. `tests/entities.py`: action, refusals, buttons. `spike/matrix.py` becomes the harness in `dev/audit/harnesses/`.
Mutate: the row's each column; both arms of `beside`, its day bound; `over`, `floor` and their sign; the end and the clip in `_asked`; `wish_top_c`'s three modes; the three ways of `settle`; `is_echo`'s four tests; `note_press`'s week, way and third day; `next_end`; `rest_of`'s rounding; the late half of `_reached_at`; the price's day; `unasked` at each judge.
Checks that change: `tests/features_surface.py` and `tests/features_actuation.py` stop where they call `async_set_target_temperature` (221 and 236 checks pass before it), the second also counts the platform's buttons; `tests/guard_pins.py` stops where a stand-in lacks `_window_relax_c`; `tests/entities.py` and `tests/finite_boundary.py` were not run. Unmodified and green: `boost_duration`, `manual_plan`, `block_duty`. `features_cycle`: the same 6 of 154 fail on the base, a fault of the join. `features_plan`: no failure in the first 398 checks, where the 20 min limit ended it (base: 400).
Goldens: none moves, no claim. Closures: `thermostat.py` must be recorded. Siblings: `grep -nE 'get_comfort_temp|get_temp_bounds|scheduled_temp|target_temp\b' custom_components/heatpump_optimizer/*.py`; `scenario_savings.py`, the mold cap, the flow curve and the price tiles keep the schedule or the configured target.

## On updating

No notice, no changed plan. First line of the release note: *look through the automations that set this thermostat*: they moved the plan 0.003 K and now steer it. The thermostat follows the schedule, 19.5 at night where it said 21. Back to v12.0: it does not know the wish, drops it at its next save, and its thermostat shows the stored option again.

## Neighbours

Serial: after the four groups named above; `wishes.py`, `boost.py`, `store_schema.py` before R13-PAUSE and R13-HOT-WATER-WISH. The roster's file list lacks `away.py`, `boost.py`, `comfort_floor.py`, `const.py`, `coordinator.py`, `diagnostics.py`, `mixing_valve.py`, `optimizer.py`, `payload.py`, `price_tiles.py`, `services.py`, `services.yaml`, `store_schema.py`, `thermostat.py`, `whatif.py`, `wishes.py`; `solve_record.py`, `rooms.py` and `comfort_learning.py` need no edit. `HOUSE` moves to `comfort_floor.py`, which the solver's process can load without Home Assistant; `wishes.HOUSE` stays its name.
**R13-NZONE-ACTUATION** can start on this: a room's own thermostat calls `thermostat.turn(coord, value, zone_place(id), until=rest_of(config, now))`. The book keeps the figure as asked, 12 included; the cut to the band is one line in `_asked`, and whether a room's own 12 is read uncut is that group's change, with its floor. A later turn of the house takes the room's wish, by the timed wish's rule 4.
R13-QUICK-SOLVE owes nothing here: the answer comes with the whole solve.

## Weak points

1. **One water loop.** A wish for one room warms the others: 1.5 K more in the living room of an even house gives 2.7 K in all three. Where one room's radiator is small for it, the others pay: with a bath of a third the living room's share, 22.5 for the house puts the living room at 26.3, over its 25. That house reaches 25.9 with nothing asked. Only per-room control cures it.
2. A heavy house: an evening 1.4 K warmer adds twice the day's cost (round 1: +70 on 31), and the price is told after the turn.
3. An automation that sets a whole degree in the very minute the schedule moves to a half is dropped, with a log line.
4. The thermostat follows the schedule's switch at the next cycle, up to 30 min late.

Not run: a real Home Assistant, mypy, the card on the new attributes, `tests/entities.py`, a 23 h or 25 h day, a Pi.

## Decided in the owner's place

- The thermostat shows what the plan aims at, 19.5 at night. Else "from 21 to 22" at night asks for 2.5 K unsaid.
- A turn while Away is on waits until Away ends, else a clock's automation would end Away.
- A turn in an app, which can give no end, stays; the row names today's price and offers an end.

For the owner: what is left of the five structure rows after the next payments, before the push.
