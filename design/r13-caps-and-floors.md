# R13-CAPS-AND-FLOORS: an outside power limit, a mold floor from a slow mean, and one place where ceilings are made

Measured on R13-SOLVE-INPUTS `1b13ad5447` (not merged); `origin/main` was 4989674191. Decision ADR-R13-005. Beside this note, in `design/r13-caps-and-floors/`: `prototype.patch` (the whole shape below on that head, without texts, options page, notice and the re-plan on a change), `arms.py` (null, relief, limits), `cf_loop.py` and `cf_built.py` (closed loop on `tests/house_plant.py`), `night.py`, `zone_loop.py`, `mold_mean.py`, `rows.tsv`.

**Owner of each fact.** `ceilings.fold` (new module): every ceiling on the pump and its reason, for the plan and a what-if. `ceilings.relieved`: when a limit no level fits under gives way; it reads the solve's own floors. `moisture.MoistureMean` (new module), held in `CoordinatorContext` beside the tank record: the moisture indoors. `coordinator._mold_floor_series`: the mold floor, read by the plan, the rails (`away.delivered_floors_c`, each zone's own after #5108) and the Mold Floor Breach sensor. Nothing here makes a second floor.

```
power_limit_entity -> SolveReadings.outside_kw -> ceilings.fold(...) -> SolveLimits.power_caps_extra, _reasons
                                                \-> the same with the lowest level -> SolveLimits.relief
optimize(): bounds -> ceilings.relieved(limits, state, weather, floors) -> ceilings held -> plan, result.ceilings_kw
humidity, its temperature -> MoistureMean.take_in (each cycle) -> e_hpa -> mold_floors_for(outdoor, e_hpa, frsi)
```

## Shape

**1. The limit.** `power_limit_entity` (kW or W, by its unit). `ceilings.fold` is the one place: fuse and learned capacity, the outside limit, an ask's `power_cap_kw`, silent hours. New reason `idle_power_limit`. A limit of 0 is a limit. It ends when its source is unavailable, or unrenewed past its age limit: 6 hours, 30 minutes for a polled sensor. `inputs.source_polls` calls any source polled once it repeats a value, which is how a helper is renewed; so an entity of a helper domain (`input_number`, `number`) is never judged polled for this key. A change of the limit asks for a new plan, as the away entities do (`away._watch`).
**It binds for as long as the plan may stay in force:** `coordinator.plan_stale_limit_minutes` (three intervals, at least 90 minutes) counted from the asking, `SolveReadings.taken_at`. Every plan reads it anew. So a failed or slow solve cannot start the pump under a limit; after that age the plan is stale and the pump is given back to its own control, as today. A limit says nothing about tonight.
**Experiments stand down** while a limit stands: one exit beside `quiet_windows.quiet_reason` in `sysid.hold_reason`, and none starts under one. A person's boost passes the limit, as it passes the fuse plan today; the field's help text says so. It also says that the limit is the most the plan asks for: only a pump it stops is certain to draw less.
**Silent cases are told.** The options page refuses an entity without a power unit. The plan sensor's `power_limit` names the limit held now, or why there is none: no unit, too old, unavailable.

**2. Under the pump's lowest level** (0.5 kW on a 3 kW on/off pump). The plan stops the pump, and from two hours before the stopped house or its tank would leave its floor the ceiling is the lowest level. The tank's floor is the one the solver plans by: the tap minimum inside the hot-water windows, `dhw_idle_min_temp` outside them. That series comes out of `dhw_planner._build_dhw_requirements` as one function with both readers; the prototype copies the rule without weekday windows. The fuse, silent and Off windows still hold there. A lowest level stated as 0 is no level: the default one counts. The prediction is one run of the model the solve already has, over the heated zones and the tank. The plan says the ceilings it was held to (`OptimizationResult.ceilings_kw`); `solve_lead.landed` reads them there, otherwise a plan landing in the middle of a step turns the pump off again (table 2).
Reported: `power_limit_gives_way_at` beside `floor_breach_causes` on the plan sensor, and one repair notice while it is set. The frost hold acts on the switch after the plan and is not touched.

**3. The mold floor** comes from a mean of the vapour pressure, plain over the first 24 h and slow (24 h) after it, not from this minute's reading. Each humidity is paired with the temperature where it is measured: new optional `indoor_humidity_temp_entity`; unset, the room temperature, as today; set but without a live reading, nothing is taken in and there is no floor, as with a dead humidity sensor. A steady reading gives today's floor to the last bit. Without a live humidity there is no floor, as today. Stored as `moisture_mean` (value, time, hours covered) in the learners' document.

**4. Names (#5066).** PR 5077 settled the other places that show a raised floor, and that list stands. This group adds only `idle_power_limit`: narrative in six languages, `icons.json`, the card's `why.sub_*`, two notice texts. While away the card's "raised from" names the away minimum; that is the floor the guard raised, so it stays.

**Removed:** the second cap rule in `_mold_floor_series` (now `capped_floors`), the room and humidity arguments of `mold_safe_room_floor`, the cap read from `limits` in `solve_lead.landed`, and `_indoor_humidity_value` (now `moisture.live_humidity`; its tests and its line in `tests/seam_map.json` move with it).

## Measured

**Null** (`arms.py null`, run again after the review's changes): 94 houses (one, two and three zones, buffer, combi and two-tank stores, valve modes, hot water, wood, solar, fuse, away, mold guard at 45, 62 and 70 %), both entities unset: every plan, limit and floor is the same as the base's. Architecture score +0.0049, improves (coordinator footprint 2062 to 2055). `tests/structure.py`: no budget breached, three improve. That took the two new modules; with the same code inside the solver, the coordinator and `solve_record.py` four budgets broke.

**Table 1. Two winter days in closed loop**, on/off pump of 3 kW unless said, floor 19 °C. "Obey" is today's solver given the limit.

| house, limit | rule | lowest room °C | K h under | coldest tap water °C | hours of cold tap | most K told |
|---|---|---|---|---|---|---|
| one zone, 0.5 kW always | obey / hold / this design | 10.0 / 18.1 / 18.7 | 207 / 7.7 / 2.2 | -21 / 39 / 44 | 14.8 / 1.3 / 0 | 13 / 5.8 / 1.1 |
| two floors, the same | obey / hold / this design | 2.8 / 18.1 / 19.7 | 501 / 4.3 / 0 | -21 / 41 / 44 | 14.8 / 0.6 / 0 | 20 / 10.7 / 2.1 |
| buffer tank, smart valve, the same | hold / this design | 18.2 / 18.7 | 6.5 / 2.1 | 38 / 44 | 1.7 / 0 | 5.5 / 1.0 |
| combi store, the same (no limit: 0.3 h) | hold / this design | 18.3 / 18.7 | 7.8 / 1.4 | 39 / 48 | 3.4 / 0.5 | 5.5 / 0.9 |
| modulating, lowest level 1 kW, the same | obey / hold / this design | 13.2 / 14.6 / 14.8 | 133 / 118 / 108 | -21 / 44 / 43 | 14.8 / 0 / 0 | 9.3 / 7.5 / 4.1 |
| one zone, 0 kW 17 to 20 | obey / this design | 20.2 / 20.1 | 0 / 0 | 31 / 44 | 4.5 / 0 | 4.6 / 0.1 |
| modulating, 0 kW 17 to 20 | obey / this design | 19.6 / 19.7 | 0 / 0 | 38 / 44 | 2.1 / 0 | 5.2 / 0 |

(-21 is a harness tank without a frost stop. The rows were run before the code moved to `ceilings.py`; `arms.py relief` and `limits` print the same before and after the move.) In the last two, this design gives the cost, rooms and water of the same house with no limit. With a manual valve the buffer house gives the same row for this design. The modulating house gets cold because 1 kW does not heat it; with two floors it falls to 9 °C, with a combi store to 15.6 °C, both without more cold tap water than with no limit. Such a limit is obeyed as the fuse is, and the notice names it. With 0 kW from 17 to 20 the modulating combi house is exactly as without a limit, and the two-floor one within 0.2 SEK and 0.2 K.
One hour ahead of the floor in place of two: 18.6 in place of 19.1, 1.5 K h in place of 0 in the first house (`cf_loop.py --lead 2` and `--lead 4`).

Table 1 and the next table hold the limit for two plans (one hour). The shape's 90 minutes, run after that: one zone at 0.5 kW always 111.77 SEK, lowest room 18.74, 2.2 K h under, tap 43.8, cold tap 0.0 h; 0 kW 17 to 20 83.16 SEK (no limit 83.16), tap 43.8; 2 kW 17 to 20, modulating, one zone 66.65 SEK (66.65), two floors 120.53 SEK (118.88).

How long the plan takes the limit to stand, modulating pump, cost in SEK for the same two days:

| house, limit | whole plan | as long as it has stood | two plans | no limit |
|---|---|---|---|---|
| one zone, 2 kW 17 to 20 | 87.66 | 66.65 | 66.65 | 66.65 |
| two floors, 2 kW 17 to 20 | 135.16 | 121.09 | 118.86 | 118.88 |
| one zone, 2 kW always | 131.93 | 131.14 | 87.81, lowest room 18.99 | 66.65 |

The last row's dearer plans end with 44 kWh more heat in the house, bought at twice the mean price.

On the real coordinator, asked at 06:28 (`night.py`): the limit holds 105 minutes from 06:15 at an interval of 15 or 30 minutes, 195 at 60, 375 at 120. At 0 kW outside the hot-water windows the limit is held for its whole time with the tank at 50, 41, 38 or 22 °C; inside a window the pump runs from the first step.

**Table 2. One plan under 0.5 kW** (`arms.py relief`): one zone, its lowest level stated as 0, buffer with a smart and a manual valve, and an empty house away: off for the limit's hour. Two floors with hot water, combi store, mold guard at 70 %: the lowest level from the first step. (Run with the one-hour span and the tap minimum at all hours.) Main fuse full of other loads: off, 3.1 K under, `idle_fuse`. Landing in mid-step, combi store and mold guard: 3.0 kW goes on; with the ceilings read from `limits` it goes to 0. Limits of 3.5 kW, 2000 W, 0.5, 0 and unavailable in four kinds of house: what-if and plan have the same ceilings in all 40 cases (`arms.py limits`).

**Zone groups, closed loop** (`zone_loop.py`, three groups, the third unheated, 16 hours from 06:00, 0.5 kW always, on/off pump; the solver's own model stands in as the house, so there is no model error in it). Lowest °C per group: no limit [19.63, 18.65, 17.43], this design [19.58, 18.78, 17.43], obey [17.43, 12.46, 17.43]. K h under 19 °C: [0.0, 0.2, 7.13], [0.0, 0.11, 7.13], [7.13, 46.04, 7.13]. The unheated group is the same with and without the limit.

**Table 3. Mold** (`mold_mean.py`, a moisture balance over nine weathers and homes; need: the floor at the 72 h mean). K h a day above the need:

| | today's reading | 24 h mean | 48 h | 72 h |
|---|---|---|---|---|
| damp home, cold snap | 4.1 | 1.4 | 2.9 | 4.1 |
| damp home, mild | 4.5 | 0 | | |
| damp home, swings | 3.9 | 1.1 | | |

An hour of shower (50 to 80 %, 0 °C outside) lifts the floor by 9.9 K today and 0.5 K with the mean, before the cap at the target. A lasting step from 50 to 65 % lifts it by 5.5 K: 3.6 K of it after a day, 4.8 after two.
The 24 h mean is never under the need. 12 h is (0.6), and so are the smaller of reading and mean (0.9) and a mean of moisture over outdoors (2.5).

## Alternatives refused

- **Stop for as long as the limit stands** (today's solver, row "obey"): 10 °C indoors and a cold tank in two days.
- **Ignore a limit under the lowest level:** fails the request, and runs through a limit of 0 for three hours that no house would have noticed.
- **Hold: lowest level only after the floor is passed.** Cold taps in every house with a tank; told 5 to 11 K too much.
- **The limit stands for the whole plan, or as long as it has stood:** the plan heats against an evening limit that is gone by then. It also needs a clock that a restart resets.
- **The limit as `power_cap_kw` of a service call:** no end when the caller dies.
- **Mold: 12, 48 or 72 h; the smaller of reading and mean; moisture over outdoors:** table 3.
- **The mean as attributes of the coordinator:** architecture score -0.0251, worse.

## Siblings, by command

`git grep -nE "power_caps_extra|power_caps_reasons" -- custom_components`: readers after the solve are `solve_lead.py` (repaired) and `work.py`; `work.refusal` keeps refusing the short solve under such a limit, which is right. `git grep -nE "_mold_floor_series|mold_floors_for"`: three readers, one method. `git grep -n "idle_fuse"`: the twelve files that need the new reason.

## Houses (D12)

Covered above: zones (1, 2, 3 groups, one of them unheated), on/off and modulating, lowest level 0, buffer, combi and two-tank stores, valve smart, manual and none, hot water on and off, away, fuse, mold guard. Away with the guard at 70 %: null arm. No limit entity: nothing runs. Price area: a ceiling reads no price.
Not run: zone groups on a house other than the solver's own model; time on a slow machine (`relieved` adds one or two trajectories to the many a solve runs, only under such a limit); the notice and the options page.

## Evidence plan, by file

There is no finder's harness: #5066 is an owner report (limit 21.0 shown, setting 19.5, the guard the cause), pinned since PR 5077 in `tests/features_plan.py`.
Failing first. `tests/features.py`: a limit of 2 kW caps plan and what-if alike with its reason; 0 is a limit; unavailable and too old are none; it binds from the asking until the plan is stale and not after, at 15, 30 and 120 minutes; a plan kept through a failed solve starts nothing under it; the same limit written again and read 5 hours later still counts; no unit is refused in the options and named on the sensor; an evening draw and a limit of 0 at 23:00 hold until two hours before the morning window; a started probe stands down when a limit comes; a dead thermometer beside the humidity gives no floor; 0.5 kW on an on/off pump: off, then the lowest level two hours before the floor, for room and tank; the fuse wins over it; an unheated zone does not start it; `landed` in the middle of a relieved step keeps the pump on; an hour of shower moves the floor by under 0.6 K, three damp days by over 90 % of the step; steady input gives the old floor exactly; the mean survives a store round trip, and a document without it. `tests/entities.py`: option to plan, limit change to new plan, notice raised and cleared, frost hold over a limit of 0. `tests/card.mjs`: the reason in every language.
Null: `arms.py null` on both trees. Goldens: none moves; only the two option keys in the config fixtures, claimed if `tests/env_drift.py` asks.
Mutants: `< lowest - 1e-9`; the two hours; the count from `taken_at`; the `emitter_share > 0.0` mask; the tank's `|`; `sign="clamp"`; `min(1.0, gone / self.hours)`.

**Commits.** (1) failing tests; (2) `ceilings.fold` and the limit; (3) relief, `ceilings_kw`, notice; (4) moisture mean and its store entry; (5) options page, six languages, card; (6) `docs/configuration.md`, `docs/how-it-works.md`, release note.

**Hot files.** `coordinator.py` after R13-SEAM-HOLD-LEDGER, `inputs.py` after R13-SEAM-WRITE-DOOR, `solve_record.py` after R13-SOLVE-INPUTS, `whatif.py` after R13-QUICK-SOLVE. Not named by the roster: `optimizer.py`, `solve_lead.py`, `sysid.py`, `dhw_planner.py`, `thermal_model.py`, `store_schema.py`, `payload.py`, `plan_breach.py`, the card, and two new modules to classify in `tests/closures.json`. `power_guard.py` and `comfort_floor.py` need no change.
**Read again when the predecessor moves:** `solve_record.limits_for` and `SolveReadings`; that `comfort_floors_c` (#5108) still reads `_mold_floor_series`; `solve_lead.landed`.

**On updating from v12.0.0.** Both entities are unset and no ceiling changes. The store has no mean: the first humidity reading sets it, which is the floor the home had. Because the first day is a plain mean, an update in the middle of a shower is 1.7 K too high after three hours and 0.2 K after a day. A restart reads the mean back unchanged. Going back ignores the key.

**Weak points.** The plan shown for later than 90 minutes assumes the limit is gone; under a standing limit it is redrawn each time. An on/off pump on a slow floor still dips 0.3 K under for some hours under a limit that always stands, and starts more often than with hold (14 against 5 in two days).

**Decided by the lead in the owner's place.** An unrenewed limit counts for 6 hours, 30 minutes for a polled sensor; one meant to stand is written again at least that often. The pump may pass a limit it cannot run under, with a notice, never the fuse's. The thermometer beside the humidity sensor is an optional field, empty after the update.

**The live review (FOUND.md, 1 to 7).** 1 tank floor by window: taken, prototyped, run. 2 the span counted from the asking, and failed solves: taken, prototyped, span run; a failing solve itself was not run. 3 renewal turning 6 hours into 30 minutes: taken; not by one age limit for both, since two are decided, but by never judging a helper polled. 4 dead thermometer: taken, prototyped, not run. 5 no unit: taken. 6 experiments: taken; not prototyped. 7 what the limit limits: taken as help text.

**Open, not run:** zone groups on an independent house model (`tests/house_plant.py` has none), points 3, 5 and 6 above, a loop with failing solves, the notice, the options page, the re-plan on a change, a slow machine.
