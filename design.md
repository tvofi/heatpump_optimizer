# R13-THERMOSTAT: a turn of the thermostat is a row of the timed wish (round 3)

**Ruled by the owner, 2 January 2027:** a turn of the thermostat without an end lasts like a button's, the rest of the day or the night, and the card offers Always. No other way, no switch.

Finding #5168 (D17-s3-07); ADR-R13-003, -004, -007. Size L, two pull requests. Written on the built timed wish (`handoff-wip/r13-timed-wish` `b4f0b04e7c44`, design `1bbc86ef015c`) joined with the other three groups this one waits for: R13-SOLVE-INPUTS `d5d752131fcc`, R13-SEAM-SOLVE-RECORD `393ba9020ca8`, R13-HONEST-SAVING `8a39e42e0e38`. `spike/join.sh` makes that base, `spike/prototype.patch` goes on it, the card's row included, and never merges; commands in `spike/RESULTS.md`. Round 2: `5c97037d8dc6`. **Every rule below is in the prototype.** Files without a folder are in `custom_components/heatpump_optimizer/`.

## Owners

| fact | owner | who answered before |
|---|---|---|
| what was asked of the house or a room, until when | the book of `wishes.py`, kind `room`: `value` and `turned` | the option `target_temperature`, and a reload per turn |
| how long it lasts where nobody says | `thermostat.end_of`, for thermostat, buttons and action alike | the option: for ever |
| when it ends, what it waits for, how it is stored and read | the timed wish: `begin_cycle`, `waits_for`, `read_record`, its one timer. Nothing here | |
| what it means for one zone in one step | `OptimizationConfig.asked_at(hour, when)`, read by `get_comfort_temp` and `get_temp_bounds`; the field `asked` is a copy `publish_asked` alone writes | nobody: the plan never read it |
| how warm the one loop can make each room | `zone_solver.with_loop`, once a solve, onto the configuration | nobody |
| what the house is judged by | `OptimizationConfig.scheduled_bounds` | the plan's floor |
| what a turn changes, and the answer | `thermostat.py` (new): `turn`, `press`, `settle`, `view` | `climate.py`, `coordinator.py` |

```
thermostat, button, card, voice, automation -> thermostat.turn -> settle -> book.put / held.finish
  -> publish_asked -> arm_end -> persist -> refresh -> solve: target and floor per zone and step -> note_plan (from when) -> one solve without the wish (its cost)
the end: the timer -> cycle -> begin_cycle takes it out -> publish_asked -> solve
```

## Shape

**1. The row.** `room`: lies on the plan, may have no end, waits for off, pause, away, block, boost, figures `value` and `turned`. With it comes the word `ON_PLAN`. Targets: `house`, or `zone_place(id)` of a heated zone group. No second store, no second clock. `turned` is how far the figure lies from the schedule of that moment; below zero it is a turn down.

**2. One zone, one step.** *A turn up cools no hour, a turn down warms none.* Up: target the warmer of wish and schedule, floor 0.5 K under the wish in every step it lasts, also where the schedule asks as much. Down: target the cooler of the two, the floor stays. Inside the zone's own band. Fuse, quiet hours, mold guard and margins stay above it; for the warmest temperature see 4. An open window, where its option is on, lowers a wish's floor by its 1 K; Economy does not.

**3. A wish for the house, in a room.** The room moves as far as the house moves in that step; upwards no further than its own day figure moved the same way. Nothing else is stored for it.

**4. What stops a wish.** *A valve nobody here writes* (set by hand, or read): at its own figure; 0 lets it through. One this integration writes follows the wish and goes back at its end.
*The other rooms.* One loop heats them all, so a room with a small radiator could take another past its warmest. `with_loop` asks the linear house model what even heat, from now to the first end asked for, makes of each room, and takes no more of it than brings the first one to its own warmest. What a room can have then is the most its wish asks for; the schedule's own floors are not touched. No second solve, no setting. Steady temperatures alone are refused: a light room warms before a heavy one (Measured).
*Said:* `asked_stopped_room`, `_at`, `_by`, `_max`: "Bath gets no warmer than 21°: Living room would pass its warmest, 25°". And where the plan has a room over its warmest all the same, `asked_over`, `_at` name it and its figure.

**5. What judges the house** (learners, the "too cold" notice, the release of a person's own off-hours) reads the schedule's floor: a room on its way to a wish has missed nothing.

**6. The thermostat** shows what the plan aims at now, in Comfort mode against its stored target. Its call has no end. Within 0.3 K of what is shown it changes nothing; at the schedule's figure it is the way back; else a wish for the rest of the day or the night, two hours at least. Every other turn counts.

**7. The action** `set_room_temperature`: `temperature`, `until` (`tonight`, `tomorrow_morning`, `always`, a date and time; none: as 6), `zone`, `active: false`, `entry_id`. `until` alone moves the end of the wish in force; the card's ends are that call. `tonight` is the start of the night, or its end where it already runs. The answer is what the card shows, and `replaced`: what the new ask took the place of. A room that only follows the house's wish has no end and no way back of its own: both are refused in words, and so is an `until` where nothing is asked.
`apply_schedule` states a schedule, not a turn: its lone target stays (`always`), a day temperature ends the wishes. Either comes after every check, so a refused call leaves the wish as it was.

**8. Too cold, too warm.** Two buttons, a pair per heated zone group: a degree past both target and room, with the end of 6, on a quarter of an hour.
**What is kept of presses:** one pair of numbers per room, on how many days it was pressed the same way, and the last of them. The third day, each within a week of the one before, makes the offer *Always*, and the pair is gone; a press the other way starts anew. The pair is in the `_boost` file (`feel_days`), because a reload, which every saved option makes, would forget it.
**Not in the diagnostics download:** `feel_days` is redacted, and an end on a quarter tells no minute. Limit: debug collection, which a person starts, lists every cycle with its time, and a press makes one.

**9. The answer.** From when every asked room is, and stays, within half a degree; `asked_late` where that is only after the end. Its cost is one more solve, without the wish, after the plan is out; for a wish without an end that is today's, and each day's first plan prices it again. Until a plan has answered: calculating. The comfort learner, where it is on, hears only how far the room stood from what was shown.

**10. The card.** The row of `pictures/`: what was asked, its end with *tonight*, *tomorrow morning* and *Always*, the way back, the answer. In a house of rooms a wish of the house is one row above them; the card reads the rooms of its own heat pump only.

Removed: `async_set_target_temperature`, its option write and reload; round 1's `presses`, `cooler`, `_stored_room`, its own list of waits; round 2's echo rule.

## What R13-PAUSE and R13-HOT-WATER-WISH inherit

Both as their row alone beside a room's wish (`spike/inherit.py`): stored, back from a restart, each ended at its own time; the room said "waits for pause", and was worked for again after it.

| from here | R13-PAUSE (`c170d75e55b1`) | R13-HOT-WATER-WISH (`6183ae2ae68b`) |
|---|---|---|
| `ON_PLAN`, `value`, the store rows | not needed | there; its row names `value` alone. `turned` stays empty |
| the order in `thermostat.turn`: restore, `put` or `finish`, `arm_end`, `persist`, refresh | the same, with the hand-back after `persist` | the same |
| `next_end`, `end_of` | `tonight`, `tomorrow_morning`; its own default | `by` uses `end_of` for a date and time, and adds the bare time |
| `view`'s shape: figure, end, waits for, calculating, from when, late | figure and "from when" fall away | "from when" is its expected temperature |
| `away` in `standing` means *set back now* | no reader | no reader |
| to drop from its note | its line on adding a word to `waits_for` | its `lapse` rule, its timer, its `value`, its own Away rule |

Neither touches `thermostat.py`; the three rows do not touch each other.

## Measured

Real coordinator, every entity; `spike/matrix.py`. Houses: one zone, two zones, three rooms (21/19.5; 21/17; 22/22); no valve, set by hand to 21, written; with and without tank; with and without second source: 36.

**Null control, nothing asked, at this head.** Plan, temperatures, action and notices the same to the byte in 36 of 36. Round 2's other nulls (goldens, D8 houses, v12.0.0's option at 24) were not run again: without a wish `with_loop` returns what it was given. New to a home: the buttons, the thermostat's own figure.
**Update from v12.0.0.** Ten of its disks, 40 readings: plan, pump, holds and notices the same in 40; the thermostat shows the schedule's 21 for the 24 no plan followed, in Comfort mode 24 (round 2).

**With a wish**, asked at 16:00 until 22:00 (room at 19 to 22 h; cost on the day's):

| house | nothing asked | 22.5 C asked | cost | 21 C asked, shown at 21 | cost |
|---|---|---|---|---|---|
| one zone | 19.7 | 21.1 | +9.7 to +9.8 on 21 to 24 | 20.5 | +1.6 to +3.0 |
| one zone, hand valve at 21 | 19.7 | 20.4 | +4.5 to +5.1 on 16 to 20 | 20.4 | the same |
| one zone, written valve | 19.7 | 20.5 | +8.3 to +10.9 on 16 to 20 | 20.4 | +4.5 to +5.1 |
| two zones, lower / upper | 18.9 / 20.1 | 23.2 / 21.6 | +7.5 to +7.8 on 17 to 21 | 20.7 / 20.8 | +1.5 to +3.8 |
| two zones, hand valve; written | 19.0 / 20.1 | 20.8 / 20.6; 21.5 / 20.8 | +2.5 to +10.1 on 13 to 17 | 20.8 / 20.6 | +2.5 to +5.6 |
| rooms of even radiators | 19.6, 19.4, 19.4 | 23.2, 23.1, 23.1 | +6.6 to +9.9 on 16 to 21 | not run | |
| rooms, bath radiator small | 19.1, 18.7, 18.6 | 23.6, 21.4, 20.4 | +2.6 to +2.8 on 23 to 26 | 22.4, 20.6, 19.9 | +2.4 to +2.5 |
| the same, hand valve; written | 18.9, 18.7, 18.6 | 21.8, 20.8, 20.2; 22.6, 21.4, 20.6 | +0.4 to +2.8 on 18 to 25 | 21.8, 20.8, 20.2 | +2.2 to +2.3 |
| a valve and a second source | 20.4 to 22.2 | +0.0 hand valve; +0.2 to +1.2 K written | -0.4 to +5.0 on 23 to 34 | +0.0 K | -0.2 to +0.0 |

**The other rooms.** The review's house, living room at 19 to 22 h: 26.3 in round 2, now 23.6; hours over its 25: 6.25 with nothing asked, 6.25 with 22.5 asked (one room asked alone: a quarter of an hour more in two of 36 houses). `spike/bound.py`, 60 houses drawn at random, 1.5 to 3 K more asked:

| bound | houses where a wish takes a room 0.3 K further past its warmest | 1 K | the most | rise of the room that gains most, middle house |
|---|---|---|---|---|
| none (round 2) | 44 | 22 | 2.4 K | 5.0 K |
| steady temperatures; the same, 0.5 K under | 16; 15 | 7; 4 | 1.2 K; 1.2 K | 3.7 K; 3.3 K |
| even heat to the end (taken) | 3 | 0 | 0.6 K | 3.7 K |

What is left: the plan heats in the cheap hours, not evenly; `asked_over` says it. 12 of the 60 pass a warmest with nothing asked.

Turned 1.5 K down: no room gets warmer; the coolest by 0.13 K; cost -3.2 to +2.6, the spread between plans of nearly the same score.

**No turn is lost**, on a real entry: 21.5 by a button or the action, 22 dialled twenty seconds later: 22 until 22:00; 20 and 19 dialled forty seconds after a start at 23:07: each until 07:00. 23 dialled at noon: the next night 19.5 again; *Always* there, and it stays. An `apply_schedule` refused for a day of 18.5: the 22.5 until 22:00 stands. A mirror of whole degrees answers 19.5 with 20 each night: each ends at 07:00, +0.7 to +1.0 on 22.
Round 2's table of rules gives the same figures (`measured/rules.txt`).

**F7**, the finder's own harness (planned day room, thermostat at 19.5 against 22.5): base 0.003 K, prototype 1.595 K; with `--perturb` 1.58 and 1.58; its control 1.58 in all four.
**Refused, measured: a wish for the house without floors in the rooms**: 1.5 K more then moves them 0.0 to 0.2 K (round 2).

**Architecture score** dS -0.022: `coord_footprint` 2113 to 2146 is the only rise; the pull request names it. **Structure**: the reviewer's moves are made (`beside` is now `moved_as`). Left: `class_excess_loc` 2 (was 22), `module_excess_loc` 24 (was 59), most in `optimizer.py`; the largest class is smaller than the base's, `inherited_excess_loc` and `name_kept_members` are 0. `seam_cut_total` +3 is the join's. Next payment: `scheduled_bounds` and `_comfort_bounds` to `comfort_floor.py`.

## Attacked

- **A restart, a reload**: the wish comes back with its end and way; ended while down it goes at the first cycle. **Two people**: the later stands, `replaced` names the other; a turn of the house takes the rooms' wishes, a room's after it stands.
- **No price, a failing solver at the end**: the wish ends, its plan stands until the next. **A solve that fails**: old plan, "calculating".
- **A room that is gone, or has no emitter**: its wish stays unread and costs no solve; a turn of the house clears it. **A turn while Away is on** waits, and where its end comes before the return it ends unheard; the card says both, and offers Always. **Hot water only, summer**: accepted.
- **12, 35, not a number**: refused. **Fahrenheit** 70: 21.1 is within 0.3 K of 21.

## Refused

*A higher comfort weight*: its effect follows the price level. *An option write*: no end. *A length in the action*: a second spelling of an end. *A second solve that checks the rooms* (not tried): one more on a Pi, for 0.6 K. *Raising the schedule after the third day*: moves the plan 0.1 K.

## Commits

First, alone: the texts of `apply_schedule`'s target and the option say what is true today. Pull request 1, frees R13-PAUSE, R13-HOT-WATER-WISH and R13-NZONE-ACTUATION: 1 the row, `ON_PLAN`, `turned`; 2 `scheduled_bounds` and its judges, nothing moved; 3 `asked` in the plan, rooms, valves; 4 `thermostat.py`, the climate entity, the option write gone; 5 the action, `apply_schedule`; 6 answer and cost; 7 buttons, `feel_days`, the redaction; 8 documentation. Pull request 2: the card's row, its hunk in `spike/prototype.patch`; the other four languages are its work. `pictures/` (real card code, `room_row.mjs`; light and dark, phone and desktop): the card of a house and of rooms, and the row in twelve states, with late, the valve, point 4's two sentences. None is wider than the card.

## Tests

Failing first, `tests/features_plan.py`: F7 at least 1 K; three rooms at 02:00 and by day, up and down; the small bath: no longer over 25 than with nothing asked. `tests/boost_duration.py`: the row over a restart, without an end, with a lost one. `tests/features_surface.py`: shown, repeat, way back, two turns twenty seconds apart, a turn after a start, the next night, Comfort, `until` alone and `always`, the three refusals, `apply_schedule` refused, `replaced`, and a download after a press: no `feel_days`, no minute. `tests/features.py`: quiet window, off-hours, the learner's evidence, the price again next day. `tests/features_actuation.py`: the written valve follows and goes back. `tests/entities.py`: action, refusals, buttons. `spike/matrix.py` becomes the harness in `dev/audit/harnesses/`.
Mutate: the row's columns; both arms of `moved_as`, its day bound; `over`, `floor` and their sign; the end and both stops in `asked_of_step`; `with_loop`'s first room, its end, slab and wall; `_missed`; `wish_top_c`'s three modes; the three ways of `settle`, `_own`; `end_of`'s default and `always`; `note_press`'s week, way and third day; `next_end`; `rest_of`'s rounding; the late half of `_reached_at`; the price's day; `unasked` at each judge.
Checks that change: `tests/features_surface.py` and `tests/features_actuation.py` stop where they call `async_set_target_temperature` (round 2), the second also counts the platform's buttons; `tests/guard_pins.py` stops where a stand-in lacks `_window_relax_c`; `record_setpoint_override` is awaited now (`tests/features.py`, `features_actuation.py`, `harness.py`). Not run: `tests/entities.py`, `finite_boundary.py`. Unmodified and green at this head: `boost_duration` 113, `manual_plan` 187, `block_duty` 286.
Goldens: none moves, no claim. Closures: `thermostat.py` must be recorded. Siblings: `grep -nE 'get_comfort_temp|get_temp_bounds|target_temp\b'` over the package; `scenario_savings.py`, the mold cap, the flow curve and the price tiles keep the schedule or the configured target.

## On updating

No notice, no changed plan. First line of the release note: *look through the automations that set this thermostat*: they moved the plan 0.003 K and now steer it. At night it shows 19.5 for 21. Back to v12.0: the wish is dropped at the next save, the stored option shows again.

## Neighbours

Serial: after the four groups named above; `wishes.py`, `boost.py`, `store_schema.py` before R13-PAUSE and R13-HOT-WATER-WISH. The roster lacks `away.py`, `boost.py`, `comfort_floor.py`, `const.py`, `coordinator.py`, `diagnostics.py`, `mixing_valve.py`, `optimizer.py`, `payload.py`, `price_tiles.py`, `services.py`, `services.yaml`, `store_schema.py`, `thermostat.py`, `whatif.py`, `wishes.py`, `zone_solver.py`; `solve_record.py`, `rooms.py` and `comfort_learning.py` need no edit. `HOUSE` moves to `comfort_floor.py`, which the solver's process can load.
**R13-NZONE-ACTUATION** can start on this: a room's own thermostat calls `thermostat.turn(coord, value, zone_place(id), dial=True)`, the same end and no other word. The book keeps the figure as asked, 12 included; the cut to the band is one line in `wanted`, and whether a room's own 12 is read uncut is that group's change. `with_loop` stands until a room's valve can hold it. A later turn of the house takes the room's wish, by the timed wish's rule 4.

## Weak points

1. **One water loop.** A wish for one room warms the others, and a room with a small radiator stays short, which the answer says. Only per-room control cures it.
2. The price is told after the turn, and a heavy house pays much (round 1: an evening 1.4 K warmer +70 on 31).
3. A thermostat of whole degrees that mirrors this one holds each night half a degree warmer, its floor with it, at +0.7 to +1.0 a night. It shows on the card and ends by itself.
4. The thermostat follows the schedule's switch at the next cycle, up to 30 min late.

Not run: a real Home Assistant, mypy, `tests/entities.py`, a Pi.

## Decided in the owner's place

- The thermostat shows what the plan aims at, 19.5 at night. Else "from 21 to 22" at night asks for 2.5 K unsaid.
- A turn while Away is on does not end Away, else a clock's automation would.
- `apply_schedule`'s lone target stays: the action states a schedule, and the finder's harness, which calls it at 05:01 and reads the day, asks for it. Ended like a turn it moved that day by -0.004 K.

For the owner: what is left of the two structure rows after the next payment, before the push.
