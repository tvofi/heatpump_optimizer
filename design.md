# R13-THERMOSTAT: a turn of the thermostat is what the plan aims at, until it ends

Finding #5168 (D17-s3-07); ADR-R13-003, -004, -007; ideas `thermostat` and `feel-buttons`. Size L. No predecessor is merged: measured on main `4989674191b5` joined with R13-TIMED-WISH `bccde33e9013`, R13-SEAM-SOLVE-RECORD `e6ede157b43f`, R13-SOLVE-INPUTS `390f304b2c45` and the write door `ef20ecc172e2`; R13-HONEST-SAVING read from its design `891bd3afc2ad`. Since then the solve record went to `7e852f6f08f0` and the write door to `e36625c8885d`: both merge cleanly with the prototype. Once they are merged the fixer reads again: `Wish`, `boost._adopt_stored`, `_comfort_bounds`, `_settle_horizon`, `_command_valve_target`. Prototype: `prototype.patch` beside this note, on that join, 18 files, +777 -97. It never merges.

**(F1) to (F14)** mark what a live review changed (`FOUND.md` at `2df7820160` on `probe/pre-t-par-e-thermostat`, answered below). The prototype still has the form before it; every figure under "Measured" is of a case both forms treat alike, unless it says otherwise.

## Owners

| fact | owner | who answered before |
|---|---|---|
| what was asked of a room, which, until when | `wishes.py`: kind `room`, fields `value` and `turned` | the option `target_temperature`, and a reload per turn |
| what it means for a step of a plan, and what is aimed at now | `OptimizationConfig.asked_at(when)`, inside `get_comfort_temp` and `get_temp_bounds`; the field `asked` is a copy, written by `publish_asked` alone | nobody: the plan never read it |
| what the house is judged by | `OptimizationConfig.scheduled_bounds` | the plan's floor |
| what a call changes, for which rooms, the answer | new `thermostat.py` | `climate.py`, `coordinator.py` |

```
thermostat, button, card, voice, automation -> coordinator.async_turn -> thermostat.settle -> wishes.book_of
  -> OptimizationConfig.asked -> store -> refresh -> solve: target and floor per step, [n] or [zone, n]; its comparison reads the same
  -> thermostat.note_plan (there at) -> one background solve without the wish (its cost) -> entity, action's answer, card
wishes.EndTimer -> lapse -> refresh
```

## Shape

**1. The plan.** *A turn up cools no hour, a turn down warms none.* Up: a step's target is the warmer of wish and schedule, its floor 0.5 K under the wish (`BAND_GAP_C`, the gap the band's own rules keep) in every step the wish lasts, also where the schedule asks as much (F1). Down: the target is the cooler of the two; the floor stays, it is the lowest temperature a person set. How far it was turned from the schedule of that moment is kept with the wish, in degrees (`turned`; the prototype keeps only its sign, `cooler`): below zero it is a turn down. Warmest temperature, fuse, quiet hours, mold guard and margins stay above it; what the pump cannot meet is a priced shortfall. An open window, where its option is on, lowers a wish's floor by its 1 K; Economy does not.
**2. Groups and valves.** A turn of the house moves every heated group's own schedule by what was turned, in each step by no more than the house itself moves there, inside the group's own band (F6). At 02:00, house 19.5 to 20.5: an office set back to 17 goes to 18, a bath of 22 to 23; by day all are as scheduled. House to 23 by day, for good: at night 23, the office 19, the bath 24. A room's own turn replaces its part, a turn of the house all of them; a group without an emitter is never asked. A mixing valve *the integration writes* gets the wish where that is warmer than its set room, by the hold schedule's road (`valve_targets`); one set by hand stops the wish at its own figure (F13).
**3. What judges the house** reads the schedule's own floor: both learners, the "too cold" notice, the release of a person's own off-hours. A room on its way to a wish has missed nothing.
**4. Order.** Off, away, the wish, the schedule. A boost or block acts on the action and the wish waits behind it. `asked_waits_for` names it; R13-PAUSE, whose pause reads as Off, adds its word there.
**5. The thermostat** shows what the plan aims at now, never a set-back (#1683 stays pinned): the warmer or cooler of wish and schedule, in Comfort mode of wish and stored target (F9); the card's row says what was asked. Its call carries no end: within 0.3 K of what is shown it changes nothing, so a repeat keeps a running end; at the schedule's own value it is the way back; else it is a new turn and stays until changed. For a minute after the thermostat moved by itself, a whole degree beside a shown half, at most half a degree off, is the echo of a mirror of whole degrees (F2): dropped, logged, the state written again.
**6. An end** is a time of day, never a length. `tonight` is the schedule's next night, or the end of the night that already runs (F10); `tomorrow_morning` its next day. New action `set_room_temperature`, for everyone at home: `temperature` or `active: false`, `until`, `zone`, `entry_id`; it answers what the card shows. `apply_schedule` with a day temperature states the schedule and ends the wishes; its lone target is a turn.
**7. Too cold, too warm.** Two buttons, a pair per heated group: a degree past both target and room, until the end of the day or the night, two hours at least. Pressed twice, 21 is 23 until tonight (S12). On the card, which takes those of its own heat pump only (F14), they are the thermostat; after a turn from anywhere the row asks how long, by the clock, and offers the way back. The third press the same way within an hour of the same time on three days of 14, none the other way: the row says so, and that *Always* keeps it. Nothing lasting changes unasked.
**8. Answer and money.** The plan says from when every asked room is, and stays, within half a degree, also where that is after the wish has ended: "not before 05:00, after it ends" (F4). One more solve, without the wish and after the plan is out, gives its cost (`_simulate_against`, the price tiles' road). For a wish without an end that is the first day's: the row says so, and each day's first plan prices it again (F12). The comparison holds the same targets; stored heat counts up to the target in force at that end of the plan. Until the room is there the row adds that today's saving includes warming the house up (F3). A wish never touches the comfort weight. The comfort learner, where it is on, still hears a turn, but only how far the room stood from what was shown (F5). A month's what-if figures leave wishes out.
**9. Store.** `_boost` gets `room: {house | zone: {until, value, turned}}` and `presses` (20 at most), format unchanged, limits in `store_schema.py`. Ended while down, unreadable, or of a group that is gone: left out at load.

**Removed.** `async_set_target_temperature`, the option write and the reload per turn, and the accuracy save only that reload needed; the learner's own reading of the same turn.

## A person's view

Finder's rig: day 21, night 19.5, warmest 25, -3 °C, Wednesday 12:07 (`events.py`). "Row" is the card's.

| someone | shown at once | what the pump does, and when | the wish ends | who says so |
|---|---|---|---|---|
| turns to 23 in an app | 23 | solves at once; there 19:45 | when changed | row: when, cost, how long it should stay |
| says it by voice, or an automation does | 23 | the same | when changed, or the action's `until` | the action's answer |
| in a heavy house, 16:00, 22.5 until 22:00 | 22.5 | 20.9 in the evening, 22 at 05:00 | 22:00 | row: not before 05:00, after it ends, and the cost (F4) |
| turns half a degree down, for good | 20.5, at night 19.5 (F9) | less by day; the night as before | when changed | row: 20.5 asked, what it saves |
| has a wall thermostat of whole degrees mirror it past 22:00 | 19.5 | nothing: its echo 20 is dropped | | |
| and another person: 23, then within a minute 20 | 20 | the last one | its own | row; the same 23 twice keeps the first end |
| is away until tomorrow noon | 23 | keeps away's 16, heats for the return to 23, there 20:00 | its own, also while away | row: waits until you are home |
| has it Off or paused; a 2 h boost; a 2 h block | 23 | that first; then there 19:45; 19:45; 19:30 | its own | row: waits for it |
| asks for 12, 35 or not a number | unchanged | nothing | | a translated refusal |
| turns to 70 °F; 73 °F | 21; 22.8 | nothing; there 19:00 | when changed | row |
| and Home Assistant restarts a minute later | 23 | the same | the same; passed while down: 19.5 | row |
| and the solve is cut short; fails | 23 | the cut plan is there 19:45; the old plan runs, the next solve answers | | row: calculating |
| has a room without heating | no buttons | the house's wish asks nothing of it | | the action refuses it and names the rooms it has |
| updates from v12.0.0 with 24 stored | 21, the schedule's | nothing moves | | release notes |
| does so in Comfort mode | 24 | 24 as before; a turn moves the set-point at once | when changed | row, without a time |

## Measured

| question | without | with |
|---|---|---|
| F7 of the finder (`D17/s3/h_findings.py` at `45451cf66e4`): planned day room, thermostat 19.5 against 22.5 (`--perturb`; control) | 0.003 K (1.58; 1.58) | 1.60 K (1.58; 1.58) |
| 1.5 K more, 16 to 22 h, room at 19 to 22 h: target alone, or the schedule's floor moved / target and floor | +0.00 K | +1.4 to +3.7 K |
| half a degree down for good, cost of the day: a turn judged by its figure alone / by its way | +31 on 31, +29 on 23 | 0, 0 |
| 21 asked where 21 is shown, a heavy house: a call with an end, held at 20.5 (F1) / the thermostat itself, 0.3 K rule | +45 on 31 | 0 |
| a mirror of whole degrees at 22:00, echo rule out / in | 20 for good | 19.5 |
| shortfall reported in a quiet window the person set; own off-hours taken back, of 12: judged by the plan's floor / the schedule's | 1.42 K; 12 | 0; 0 |
| three groups by day, house to 22.5: what a bedroom of 18 is held at, one figure for all / its own | 20.5 | 19.0 |
| written valve set to 21, 22.5 asked, room at 19 to 22 h: valve stays / follows | 20.75 | 21.35 |
| first-day saving shown, 1.5 K until tonight, heavy house (68 without): stored heat up to the configured target / the one in force | 12 | 24 |
| the same saving with the wish kept (F3): heavy with tank, without, mild, power tariff | 68, 63, 40, 65 | -1, -10, -19, -2 |
| 21 until tonight at a shown 21, evening in three houses: the prototype's floor / the floor of 1 (F1, the reviewer's run) | 18.64, 19.51, 20.55 | 20.59, 20.52, 20.81 |
| half a degree up for good, added on days 1, 2, 3 (F12, the reviewer's run): heavy with tank; without; everything on | 31, 68, 83; 23, 47, 55; 58, 80, 80 | +76, +25, +9; +73, +30, +17; +68, +26, +25 |

1.5 K more from 16 to 22 h (`plans-last.tsv`; rows with a star from `plans-ends.tsv`, an earlier edit with the same rule for a turn up):

| house | room at 19 to 22 h | there after | cost on the day's |
|---|---|---|---|
| heavy, one zone, with tank / without | 19.5 to 20.9 / 21.0 | 13 h / 10 h | +70 on 31 / +77 on 23 |
| the same under a power tariff | 19.5 to 20.9 | not before 22 h | +56 on 32 |
| two zones, direct slab * | 19.3 to 21.9 | 6 h | +55 on 38 |
| everything on * | 18.6 to 22.3 | 5 h | +44 on 58 |
| mild, wind and rain | 19.9 to 21.9 | 5 h | +49 on 24 |
| two zones, shoulder season | 20.6 to 22.2 | 2 h | +3 on 8 |

**Null control, nothing asked.** Golden: 56 of 56 scenarios alike in every number. 56 of the D8 finder's 168 houses (6 topologies by 28 setups: buffer, valves, two tanks, wood, hybrid, hot water on and off, each mode, sensors missing), two cycles, every entity (`wish_cells.py`): action, energy and entities alike but the thermostat's own figure (21.0, now 19.5 at night), the solver's milliseconds and the two buttons. **1.5 K more in the same 56:** every thermostat shows it, no error; 44 plans turn warmer, by up to 3.4 K; 12 do not: 6 wait (off, away, boost), 2 are in Comfort mode, where the set-point follows, 2 pumps heat only water, 2 hybrid houses have a hand valve at 21.
**Architecture score** at both ends: one figure moves, the coordinator's footprint, 2067 to 2106, dS -0.027.
**Structure budgets.** The join alone breaks two (module excess +2, seam cut +3). The prototype adds: two complexity counts, both `handle_apply_schedule` (20 to 28; its turn becomes a helper); two unread imports, which go; the coordinator's class 30 lines longer, 22 past its budget (`async_press` and the body of `async_turn` go to `thermostat.py`, as `boost.py` keeps its own); 16 lines of inherited and 85 of module excess. These payments are not measured; what is left of the last two goes to the owner before the push.

## The live review, point by point

| | answer |
|---|---|
| F1 wish at the schedule's own figure | taken: the floor follows the wish, not the comparison; "there" means it stays there |
| F2 echo rule eats automations | taken: only a whole degree beside a shown half, logged, state written back. Refused: that a start is no move. A mirror repeats its figure after a restart too, and its 20 at a shown 19.5 would stay for good |
| F3 first-day saving of a wish that stays | taken: the row above, and the sentence in 8 |
| F4 warm after the end | taken: the instant is given, the row and the action say it is after the end |
| F5 learner and weight | the exception stays, named in 8. Without a turn the learner hears only that nobody complained, and the weight could only fall |
| F6 distance of the groups | taken, with a bound: a group moves with the house in each step, but by no more than was turned. Without it a 23 kept over the night asks a bath of 22 for 25.5. At 02:00 and by day both give the review's table |
| F7 `wishes.py` in three shapes | see Neighbours |
| F8 updating | taken, with the review's corrected figures: first line of the release note; question 4 |
| F9 shown against aimed at | taken: `shown_c` gives the plan's own aim |
| F10 `tonight` at 22:30 | taken: the end of the running night, as `rest_of` |
| F11 budgets | taken: question 5 |
| F12 the first day's cost stays on the card | taken: 8, the row under Measured, weak point 1, question 4 |
| F13 valve set by hand; slow machine | the valve taken: this note's figure was wrong, "Houses" has the measured one, and the wish stops there. The times it quotes are of an earlier edit (`plans-ends.tsv`); "Houses" has the last one's |
| F14 another heat pump's rooms on the card | taken: the groups' pairs are found through `planTwin`, as the house's own is |

## Houses

| setup | behaviour |
|---|---|
| one or two zones, buffer, tank | the table above; coldest tank water within 0.01 K in 25 houses with a wish until tonight |
| mixing valve written by the integration | follows the wish |
| valve set by hand or read | set to 21, the evening is 20.75 whatever is asked, 21.04 at most, and the prototype pays +29 to +52 on 39 for it (F13, the reviewer's run). So the wish stops at the valve's figure as at the band's end: the thermostat shows 21, the row "23 asked, the mixing valve is set to 21"; 0, the recommended setting, lets the wish through |
| a boiler or a stove that keeps more already | nothing to add, no cost |
| pump on hot water only; summer | accepted, "not quite there"; nothing runs for it |
| three groups, one without emitter | house to 22.5 by day: 19.2, 18.0, 17.8 to 22.0, 21.3, 19.4; the third is not asked, its neighbours warm it |
| room list | a listed room's shortfall counts against the house's own, so a wish is not counted twice |
| no room thermometer | the thermostat is unavailable, as today; buttons and action work |
| any currency | two figures; nothing shown under a hundredth of the plan's cost |
| slow machine | the plan's own solve: 48 s with a wish against 47 without, over 5 houses by 4 wishes, the worst 0.82 against 0.14 (`plans-last.tsv`); one more per turn, and per day of a wish without an end, after the plan; the work budget bounds each |

## Refused

- *A higher comfort weight*: the effect follows the price level. *An option write*: no end, and it teaches the learner something false.
- *A dated band* as away has: one band per end and zone, and overlapping wishes multiply them.
- *An array in `SolveLimits`*: the runtime readers of the comfort target would need a second road.
- *A ceiling for a turn down*: moves the room 0.03 K at most. *A comparison that warms up too*: counts the warm-up twice in the month.
- *A length in the action*: a second spelling of an end. *Raising the schedule after three presses*: moves the plan 0.1 K.
- *A thermostat per zone here*: R13-NZONE-ACTUATION gives the room's own one the same wish through `async_turn`.

## Commits

First the text, its own small pull request: `apply_schedule`'s `target_temperature` ("Indoor temperature the plan holds") and the option's help say what is true today. Pull request 1, frees R13-PAUSE and R13-NZONE-ACTUATION: 1 `value`, `cooler`, the store; 2 the schedule's own floor and its judges, nothing moved; 3 `asked` in the plan, groups, valve; 4 `thermostat.py`, the climate entity, the option write gone; 5 the action and `apply_schedule`; 6 answer and cost; 7 the buttons; 8 documentation. Pull request 2, frees R13-FAMILY-VIEW: the card's row (`pictures/`: light and dark, phone and desktop).

## Tests

Failing first. `tests/features_plan.py`: F7 as a fixture, at least 1 K; 23 until 22:00 (S12): floor 22.5 to the last step before 22:00, the schedule's after; 21 until 22:00 at a shown 21: floor 20.5; 21 asked at 22:30 for good: 20.5 by day too; half a degree down for good leaves every floor and every night target alone; a turn up at night leaves the day's target; four rooms (21/19.5, 21/17, 22/22, 18/17): at 02:00, house up and down a degree, each moves one; house to 23 by day for good, at night 23, 19, 24, 19; the one without emitter unmoved; a wish past a hand valve's figure stops there; the written valve's series. `tests/features_surface.py`: the thermostat over a day: shown, repeat, way back, Fahrenheit, Comfort, a turn down by day read at night; echo 20 at a shown 19.5 dropped, 21.5 at 07:00 and after a start kept; `tonight` at 22:30 ends 07:00. `tests/boost_duration.py`: the `room` row over a restart: kept, ended while down, no readable end (dropped, never endless), a group gone. `tests/features_actuation.py`: the valve gets the wish, then its set room again. `tests/features.py`: quiet window and off-hours; the learner's evidence; the cost's solve after the plan, and again the next day for a wish without an end. `tests/entities.py`: the action, its refusals, the buttons. `tests/card.mjs`: the row's states, "the first day", and two heat pumps, each card with its own rooms.
Mutate: both ends of `Asked.over`; `asked_floor`'s way test and gap; `asked_at`'s end and its clip to the band; each group's figure, its bound by the house's own move, the `heated` test; the hand valve's stop; `settle`'s two nearness tests and the kept `turned`; the price's day; the echo's time, size and whole-degree test; `rest_of`'s two hours; each condition of `note_press`; `_stored_room`'s missing end; `unasked` at both judges; `lasting_target`; the valve's mode test.
Checks that change: `tests/entities.py`, `tests/features_actuation.py` and `tests/features_surface.py` stop where they call `async_set_target_temperature` or a stand-in coordinator has no `comfort_now`, `tests/guard_pins.py` where one has no `_window_relax_c`; the list of entry writers in `tests/config_flow_steps.py` loses the removed write; the list of the platform's buttons grows by two; callers of `solve_floor` and `FloorRaise` get the new argument; `tests/seam_map.json` gets seven methods for one. Up to those stops every other failing check fails on the join alone too: 33 of 53 in `tests/boost_duration.py`, 17 in `tests/features_actuation.py`, 3 in `tests/guard_pins.py`, 1 in `tests/features_surface.py`, and `tests/features_plan.py` stops after the same 69 checks (line 1494), so the new ones there need the predecessors' repair first. `tests/finite_boundary.py` stops at `apply_override_payload`, whose signature the timed wish changed (not run on the join). `tests/manual_plan.py` and `tests/features_cycle.py` pass (`measured/suite.txt`).
Claims: none, no golden float moves with nothing asked. Closures: `thermostat.py` must be recorded.
Siblings: `grep -nE 'get_comfort_temp|get_temp_bounds|in_force_at|target_temp\b' custom_components/heatpump_optimizer/*.py`. `scenario_savings.py` stays on the schedule (a month); the away rails, circulation and the early cutoff read the lowest temperature or the target in force and need no edit; the mold cap, the flow curve and the price tiles keep the configured target.

## On updating

An old stored value stays quiet, except in Comfort mode, which keeps it; the option remains as that mode's target. First line of the release note (F8): *look through the automations that set this thermostat before you update*. One that sets it at fixed hours moved the plan 0.003 K and now steers it; one that never takes its value back holds it day and night, and in a heavy house half a degree more costs +73 on 23 (+76 on 31 with a tank) on the first winter day, +17 on 55 (+9 on 83) on the third. Seen by a home: the thermostat follows the schedule, 19.5 at night where it said 21 all day. `docs/configuration.md` (the option, the actions), `docs/automations.md`, `docs/architecture.md` and `README.md` (entity counts) say so.

## Neighbours

The roster's `solve_record.py`, `rooms.py` and `comfort_learning.py` need no edit. It lacks: `optimizer.py` and `coordinator.py` (right after R13-SEAM-SOLVE-RECORD and R13-TIMED-WISH), `wishes.py`, `boost.py`, `store_schema.py` (after R13-TIMED-WISH, before R13-PAUSE), `away.py`, `comfort_floor.py`, `whatif.py`, `price_tiles.py`, `services.py`, `services.yaml`, `payload.py`, `const.py`, `thermostat.py`, the card (after R13-HONEST-SAVING, before R13-FAMILY-VIEW). Trial merges: R13-SEAM-OBJECTIVE's draft changes the line beside mine in `_settle_horizon`; R13-PAUSE's the same rows of `wishes.py`, `boost.py`, `store_schema.py`; R13-CAPS-AND-FLOORS' and R13-HONEST-SAVING's code none of mine.
**`wishes.py` (F7).** This group adds `value` (or finds it, if R13-HOT-WATER-WISH was first), `turned` and `presses`, and changes no signature. `lapse`: as main has it; R13-PAUSE, which follows, adds `kinds` and names `room` in it; were it first, this group passes the kind. The timer: as main has it; with R13-HOT-WATER-WISH's `next_end(now)` a room's end is found there, being in the book. `HOUSE` stays in `wishes.py`; the prototype's move is undone.
Carries out: R13-QUICK-SOLVE, the answer moves to it; R13-PAUSE, its word in `waits_for`; R13-NZONE-ACTUATION, a room thermostat's own turn calls `async_turn` with `rest_of` as its end; R13-FAMILY-VIEW, `asked_view`.

## Weak points

1. In a heavy winter house an evening 1.4 K warmer adds twice the day's whole cost (+70 on 31), and its warmth peaks at night: the plan rode 1.5 K under the shown target, and a wish ends that. Kept for good, the climb is paid once: 1.5 K costs +94, then +21 and +12 (F12). The price is told after the turn, not before.
2. *Always* holds day and night; a rule for one hour needs a repeating wish.
3. Zones share one water loop: a wish for one room warms the others, and the cost is the house's.
4. A mirror slower than a minute makes a wish of its echo. An automation that sets a whole degree in the minute in which the schedule moves to a half is dropped, with a log line.
5. The thermostat follows a schedule's switch at the next cycle, up to 30 min late. Home Assistant's own dialog can show a figure and no sentence.

**Open, not measured.** The rules as F2, F4, F6, F9, F10, F12 and F13 now have them (F1's floor is, by the reviewer): the fixer runs `events.py`, `wish_groups.py`, the four rooms and the hand valve on them before commit 3. The scripts of the suite not named above, and what comes after a stop; the payments for the structure budgets; the two rows with a star on the last edit; integration strings and four of the card's languages; renamed buttons on the card.

## For the owner

1. *The thermostat shows what the plan aims at, 19.5 at night, not one fixed 21.* Recommended: yes. Else a turn "from 21 to 22" at night asks for 2.5 K without saying so.
2. *A turn while Away is on waits until Away ends.* Recommended: yes. The other way, a turn that ends Away, lets a clock's automation end it too.
3. *After the third press the row offers to keep the warmth for good, day and night.* Recommended for a start; for that hour alone a repeating wish is needed, a group of its own.
4. *A turn in an app, which can give no end, stays for good.* Half a degree up costs a heavy house +73 to +76 on the first winter day (of 23 and 31), +17 and +9 on the third (of 55 and 83). Recommended: yes, it is today's meaning of such a call; the row names the first day's price and offers an end.
5. *Two structure budgets may have to rise: inherited excess (the prototype: 16 lines) and module excess (85), less what the payments take.* Recommended: decide on what is left, before the push; nothing changes at home.
