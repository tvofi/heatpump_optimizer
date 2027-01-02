# R13-THERMOSTAT: a turn of the thermostat is what the plan aims at, until it ends

Finding #5168 (D17-s3-07); ADR-R13-003, -004, -007; ideas `thermostat` and `feel-buttons`. Size L. No predecessor is merged: measured on main `4989674191b5` joined with R13-TIMED-WISH `bccde33e9013`, R13-SEAM-SOLVE-RECORD `e6ede157b43f`, R13-SOLVE-INPUTS `390f304b2c45` and the write door `ef20ecc172e2`; R13-HONEST-SAVING read from its design `891bd3afc2ad`. Once merged, the fixer reads again: `Wish`, `boost._adopt_stored`, `_comfort_bounds`, `_settle_horizon`, `_command_valve_target`. Prototype: `prototype.patch` beside this note, its tree on `design/r13-thermostat-wip`. It never merges.

## Owners

| fact | owner | who answered before |
|---|---|---|
| what was asked of a room, which, until when | `wishes.py`: kind `room`, fields `value` and `cooler` | the option `target_temperature`, and a reload per turn |
| what it means for a step of a plan | `OptimizationConfig.asked_at(when)`, inside `get_comfort_temp` and `get_temp_bounds`; the field `asked` is a copy, written by `publish_asked` alone | nobody: the plan never read it |
| how a zone group reads the house's wish | `zone_solver.zone_configs` | |
| what the house is judged by | `OptimizationConfig.scheduled_bounds` | the plan's floor |
| what a call changes, what is shown, the answer | new `thermostat.py` | `climate.py`, `coordinator.py` |

```
thermostat, button, card, voice, automation -> coordinator.async_turn -> thermostat.settle -> wishes.book_of
  -> OptimizationConfig.asked -> store -> refresh -> solve: target and floor per step, [n] or [zone, n]; its comparison reads the same
  -> thermostat.note_plan (there at) -> one background solve without the wish (its cost) -> entity, action's answer, card
wishes.EndTimer -> lapse -> refresh
```

## Shape

**1. The plan.** *A turn up cools no hour, a turn down warms none.* Up: a step's target is the warmer of wish and schedule, its floor 0.5 K under that (`BAND_GAP_C`, the gap the band's own rules keep). Down: the target is the cooler of the two; the floor stays, it is the lowest temperature a person set. The way a turn went is judged against the schedule when it is made, and kept with the wish. Warmest temperature, fuse, quiet hours, mold guard and margins stay above it; what the pump cannot meet is a priced shortfall. The comfort weight is not touched. An open window, where its option is on, lowers a wish's floor by its 1 K; Economy does not.
**2. Groups and valves.** A heated group follows the house's wish at the distance its own day figure keeps, the rule for weekend figures; its own wish comes first; a group without an emitter is never asked. A turn of the house takes the rooms' wishes away. A mixing valve *the integration writes* gets the wish where that is warmer than its set room, by the hold schedule's road (`valve_targets`).
**3. What judges the house** reads the schedule's own floor: both learners, the "too cold" notice, the release of a person's own off-hours. A room on its way to a wish has missed nothing.
**4. Order.** Off, away, the wish, the schedule. A boost or block acts on the action and the wish waits behind it. `asked_waits_for` names it; R13-PAUSE, whose pause reads as Off, adds its word there.
**5. The thermostat** shows what was asked while it lasts, else the schedule's temperature now, in Comfort mode the stored target; never a set-back (#1683 stays pinned). Its call carries no end: within 0.3 K of what is shown it changes nothing, so a repeat keeps a running end; at the schedule's own value it is the way back; else it stays until changed. For a minute after the thermostat moved by itself, a call within half a degree of its new value is a mirror's echo and is dropped.
**6. An end** is a time of day, never a length: `tonight` and `tomorrow_morning` are the schedule's next night and next day. New action `set_room_temperature`, for everyone at home: `temperature` or `active: false`, `until`, `zone`, `entry_id`; it answers what the card shows. `apply_schedule` with a day temperature states the schedule and ends the wishes; its lone target is a turn.
**7. Too cold, too warm.** Two buttons, a pair per heated group: a degree past both target and room, until the end of the day or the night, two hours at least. Pressed twice, 21 is 23 until tonight (S12). On the card they are the thermostat; after a turn from anywhere the row asks how long, by the clock, and offers the way back. The third press the same way within an hour of the same time on three days of 14, none the other way: the row says so, and that *Always* keeps it. Nothing lasting changes unasked.
**8. Answer and money.** The plan says when every asked room is within half a degree. One more solve, without the wish and after the plan is out, gives its cost (`_simulate_against`, the price tiles' road). The comparison holds the same targets; stored heat counts up to the target in force at that end of the plan, for a wish without an end the wish. The comfort learner takes evidence from a turn only as far as the room stood from what was shown. A month's what-if figures leave wishes out.
**9. Store.** `_boost` gets `room: {house | zone: {until, value, cooler}}` and `presses` (20 at most), format unchanged, limits in `store_schema.py`. Ended while down, or of a group that is gone (not in the prototype): left out at load.

**Removed.** `async_set_target_temperature`, the option write and the reload per turn, and the accuracy save only that reload needed; the learner's own reading of the same turn.

## A person's view

Finder's rig: day 21, night 19.5, warmest 25, -3 °C, Wednesday 12:07 (`events.py`). "Row" is the card's.

| someone | shown at once | what the pump does, and when | the wish ends | who says so |
|---|---|---|---|---|
| turns to 23 in an app | 23 | solves at once; there 19:45 | when changed | row: when, cost, how long it should stay |
| says it by voice, or an automation does | 23 | the same | when changed, or the action's `until` | the action's answer |
| turns half a degree down, for good | 20.5 | less by day; the night as before | when changed | row: what it saves |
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
| F7, finder's harness: planned day room, thermostat 19.5 against 22.5 (`--perturb`; control) | 0.003 K (1.58; 1.58) | 1.60 K (1.57; 1.58) |
| 1.5 K more, 16 to 22 h, room at 19 to 22 h: target alone, or the schedule's floor moved / target and floor | +0.00 K | +1.4 to +3.7 K |
| half a degree down for good, cost of the day: a turn judged by its figure alone / by its way | +31 on 31, +29 on 23 | 0, 0 |
| 21 asked where 21 is shown, a heavy house: taken as a wish / the 0.3 K rule | +45 on 31 | 0 |
| a mirror of whole degrees at 22:00, echo rule out / in | 20 for good | 19.5 |
| shortfall reported in a quiet window the person set; own off-hours taken back, of 12 | 1.42 K; 12 | 0; 0 |
| three groups, house to 22.5: what a bedroom of 18 is held at, one figure for all / each its distance | 20.5 | 19.0 |
| written valve set to 21, 22.5 asked: room at 19 to 22 h | 20.75 | 21.35 |
| shown first-day saving, 1.5 K until tonight: stored heat up to the configured target / the one in force | 12 | 24 |

1.5 K more from 16 to 22 h: room at 19 to 22 h, hour within half a degree, cost on the day's (`plans-ends.tsv`, `plans-last.tsv`):

| house | room | there after | cost |
|---|---|---|---|
| heavy, one zone, with tank / without | 19.5 to 20.9 / 21.0 | 13 h / 10 h | +70 on 31 / +77 on 23 |
| the same under a power tariff | 19.5 to 20.9 | not before 22 h | +56 to +71 on 31 |
| two zones, direct slab | 19.3 to 21.9 | 6 h | +55 on 38 |
| everything on | 18.6 to 22.3 | 5 h | +44 on 58 |
| mild, wind and rain | 19.9 to 21.9 | 5 h | +49 on 24 |
| two zones, shoulder season | 20.6 to 22.2 | 2 h | +3 on 8 |

**Null control, nothing asked.** 56 of the D8 finder's 168 houses (6 topologies by 28 setups: buffer, valves, two tanks, wood, hybrid, hot water on and off, each mode, sensors missing), two cycles, every entity (`wish_cells.py`): action, energy and entities alike but the thermostat's own figure (21.0, now 19.5 at night), the solver's milliseconds and the two buttons. Golden's 57 scenarios: alike before the last three edits; being run again.
**Architecture score, structure budgets, unmodified tests.** Running.

## Houses

| setup | behaviour |
|---|---|
| one or two zones, buffer, tank | the table above; coldest tank water within 0.01 K in 25 houses with a wish until tonight |
| mixing valve written by the integration | follows the wish |
| valve set by hand or read | the room stops half a degree over that figure (21.5 for 21) and the answer says "not quite there"; 0, the recommended setting, lets the wish through |
| a boiler or a stove that keeps more already | nothing to add, no cost |
| pump on hot water only; summer | accepted, "not quite there"; nothing runs for it |
| three groups, one without emitter | house to 22.5: 19.2, 18.0, 17.8 to 22.0, 21.3, 19.4; the third is not asked, its neighbours warm it |
| room list | a listed room's shortfall counts against the house's own, so a wish is not counted twice |
| no room thermometer | the thermostat is unavailable, as today; buttons and action work |
| Comfort mode | no plan: the set-point follows at once |
| any currency | two figures; nothing shown under a hundredth of the plan's cost |
| slow machine | one more solve per turn, after the plan; the work budget bounds both |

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

Failing first. `tests/features_plan.py`: F7 as a fixture, at least 1 K; 23 until 22:00 (S12): floor 22.5 to the last step before 22:00, the schedule's after; half a degree down for good leaves every floor and every night target alone; a turn up at night leaves the day's; three groups, the one without emitter unmoved; the written valve's series. `tests/features_surface.py`: the thermostat over a day: shown, repeat, way back, echo, Fahrenheit, Comfort. `tests/boost_duration.py`: the `room` row over a restart: kept, ended while down, no readable end (dropped, never endless), a group gone. `tests/features_actuation.py`: the valve gets the wish, then its set room again. `tests/features.py`: quiet window and off-hours; the learner's evidence; the cost's solve after the plan. `tests/entities.py`: the action, its refusals, the buttons. `tests/card.mjs`: the row's ten states.
Mutate: both ends of `Asked.over`; `asked_floor`'s test and gap; `asked_at`'s end, its clip to the band and the order in `asked_as`; the `heated` test; `settle`'s two nearness tests and the kept way; the echo's time and size; `rest_of`'s two hours; each condition of `note_press`; `_stored_room`'s missing end; `unasked` at both judges; `lasting_target`; the valve's mode test.
Checks that change: those that call `async_set_target_temperature` or expect the stored option after a turn now expect the wish; callers of `solve_floor` and `FloorRaise` get the new argument; the suite's stand-in `CoordinatorEntity` gets `_handle_coordinator_update`.
Claims: none, no golden float moves with nothing asked. Closures: `thermostat.py` must be recorded.
Siblings: `grep -nE 'get_comfort_temp|get_temp_bounds|in_force_at|target_temp\b' custom_components/heatpump_optimizer/*.py`. `scenario_savings.py` stays on the schedule (a month); the away rails, circulation and the early cutoff read the lowest temperature or the target in force and need no edit; the mold cap, the flow curve and the price tiles keep the configured target.

## On updating

An old stored value stays quiet, except in Comfort mode, which keeps it; the option remains as that mode's target. Seen by a home: the thermostat follows the schedule, 19.5 at night where it said 21 all day; an automation that sets it at fixed hours moved the plan 0.003 K and now steers it, and one that repeats a value holds it at night too. Release notes, `docs/configuration.md` (the option, the actions), `docs/automations.md`, `docs/architecture.md` and `README.md` (entity counts) say so.

## Neighbours

The roster's `solve_record.py`, `rooms.py` and `comfort_learning.py` need no edit. It lacks: `optimizer.py` and `coordinator.py` (right after R13-SEAM-SOLVE-RECORD and R13-TIMED-WISH), `wishes.py`, `boost.py`, `store_schema.py` (after R13-TIMED-WISH, before R13-PAUSE), `away.py`, `comfort_floor.py`, `whatif.py`, `price_tiles.py`, `services.py`, `services.yaml`, `payload.py`, `const.py`, `thermostat.py`, the card (after R13-HONEST-SAVING, before R13-FAMILY-VIEW). Trial merges: R13-SEAM-OBJECTIVE's draft changes the line beside mine in `_settle_horizon`; R13-PAUSE's the same rows of `wishes.py`, `boost.py`, `store_schema.py`; R13-CAPS-AND-FLOORS' and R13-HONEST-SAVING's code none of mine. R13-HOT-WATER-WISH adds the same field `value`: the first to land does.
Carries out: R13-QUICK-SOLVE, the answer moves to it; R13-PAUSE, its word in `waits_for` and the kind `room` in `_adopt_stored`'s lapse; R13-NZONE-ACTUATION, a room thermostat's own turn calls `async_turn` with `rest_of` as its end; R13-FAMILY-VIEW, `asked_view`.

## Weak points

1. In a heavy winter house an evening 1.4 K warmer costs more than twice the day's heat: the plan rode 1.5 K under the shown target, and a wish ends that. The price is told after the turn, not before.
2. *Always* holds day and night; a rule for one hour needs a repeating wish.
3. Zones share one water loop: a wish for one room warms the others, and the cost is the house's.
4. A mirror slower than a minute or coarser than half a degree makes a wish of its echo. A person's own half degree within a minute of 22:00 is dropped.
5. The thermostat follows a schedule's switch at the next cycle, up to 30 min late. Home Assistant's own dialog can show a figure and no sentence.
6. Not in the prototype: integration strings, four of the card's languages, a wish of a group that is gone, renamed buttons on the card.

## For the owner

1. *The thermostat shows the schedule's temperature, 19.5 at night, not one fixed 21.* Recommended: yes. Else a turn "from 21 to 22" at night asks for 2.5 K without saying so.
2. *A turn while Away is on waits until Away ends.* Recommended: yes. The other way, a turn that ends Away, lets a clock's automation end it too.
3. *After the third press the row offers to keep the warmth for good, day and night.* Recommended for a start; for that hour alone a repeating wish is needed, a group of its own.
