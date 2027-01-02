# R13-SEAM-POWER-LOOP: the plan takes up the level the pump holds

Base `4989674191` (main, the three hotfixes). Predecessor R13-SEAM-WRITE-DOOR, read at `ef20ecc172` of `handoff-wip/r13-write-door-wip`. Design only: `spike/sketch.patch` is not for merging. Finding D16-s2-71, #5064; ADR-R13-002. This is the plan's safe default alone: no new write under the water. Round 2 answers the review in *The limit wins*, *Which asks carry the level* and the last three rows of *Results*.

## What was measured

A pump on a water set-point in whole or half degrees comes down only while the set-point is under its water. Where the step has no value there, a run stays at what it draws: 3.9 kW whether the plan asks 3.0 or 0.6. The plan does not know, asks for a low level again every half hour, and the house gets the difference.

That level is a fact of **this run**, not of the pump: the same pump drew 3.3 kW on an ask of 2.5 and, after a stop, 2.6 on 2.6. So nothing is learned or stored.

## Owners

| fact | owner |
|---|---|
| the loop: run, sensor offset, last stop on a kept value, held level | **new, pure** module `power_loop`: `LoopState`, `step(state, LoopPass)`, `LoopState.held_kw(now)` |
| what one pass reads | `pump_arbiter.py`: builds the frozen `LoopPass`, writes the answer through the door |
| whether a solve takes the level up | `solve_record.py`: `run_level(held_kw, config, params, caps)` |
| what a solve on a level is | `solve_record.py`: `on_level(config, params, level)`; without a level, the same two objects |
| the pump's own band | unchanged; `ThermalParameters.band_low_kw` keeps its low end beside a level |
| which level a plan was solved on | `draw_range.py`: `SolveBand.held_kw`, stamped on the plan, read by `level_of(plan)` |

## Shape

Before: meter, water -> loop -> set-point; the solve knows the configured minimum only.
After: meter, water -> `LoopPass` -> `power_loop.step` -> set-point; `held_kw` -> `run_level` -> `on_level` -> the optimizer of this one plan, with the held level as its lowest, in whole runs (`clamp_planned_levels`). The plan keeps the run at that level, or stops it.

`held_kw` is the draw of a pump that was asked for less for 15 minutes (`HELD_AFTER`, one plan step) and did not come down: the step has no value under the water down to `FEEDBACK_DOWN_K`, and the draw stays more than 15 % over the aim and within 15 % of itself. It ends when the pump stops, when its draw moves more than 15 % off it, or when no pass has come for 3 minutes.

| rule | general reason | without it |
|---|---|---|
| ends with the run, not with the overdraw | once the plan takes the level up, the draw is not over it | the next solve asks 0.6 kW again; heavy house 4.3 instead of 1.2 kWh over |
| the step has no value, not "the rounded target is over the water" | a small excess rounds up on any step | with tenths 192 of 238 passes held; 0 with it |
| 15 minutes, counted only while asked for less | early in a run the draw still falls, and a draw the plan asked for is no hold | valve house +0.48 of 17.5 on five runs, now +0.06 |
| efficiency and curve displacement stay on the pump's own band | they are read off a share of it | part-load loss of 0.2: 16.0 kWh booked for 12.8; now 12.8 |
| never where the plan writes the frequency | that draw is the plan's echo | as `solve_band` today |

## The limit wins

**A solve takes the level up only where no step of its horizon is limited under it. Otherwise it is today's solve.** The solver has one lowest level per solve, and `runs.off_under_floor` switches off every step limited under it, heating and hot water, tonight's too. `run_level` asks that same function first, with the solve's own limits (`SolveLimits.power_caps_extra`: fuse guard, learned ceiling, silent window, a what-if's).

One solve of a winter day, 3.2 kW held: kWh of heating, coldest planned zone in °C.

| house | no limit: today; now | 3.0 kW all day: today; round 1 |
|---|---|---|
| floor | 20.1, 19.2; 19.7, 19.3 | 15.8, 19.2; 0.0, 17.7 |
| radiators, hot water | 11.0, 18.0; 8.8, 17.8 | 10.7, 18.0; 0.0, 16.1 |
| two zones | 28.7, 17.0; 29.4, 17.0 | 24.7, 17.0; 0.0, 13.5 |
| second heat source | 36.0, 20.8; 40.8, 20.8 | 35.9, 20.8; 0.0, 20.8 |
| wood stove, four-way valve | 15.5, 17.0; 16.6, 16.9 | 11.4, 17.0; 0.0, 15.5 |
| one tank for both | 14.9, 19.3; 12.6, 19.3 | 12.4, 19.2; 0.0, 18.1 |

**With that limit the plan is now today's, step for step**, in all eleven kinds of house, and in the seven run with 2.5 kW all day, at night or in the evening (`spike/limits.txt`). The review's capped floor house equals main in every quarter of an hour of its closed loop; round 1 gave it 16.1 kWh for 17.5.

With every limit over the level the plan is on the level. Whole runs swing a house more: the coldest planned zone moves by -0.22 to +0.12 K, and two rows plan under the minimum of 17.0: two zones at 4.0 kW 16.84, the wood stove 16.91 (today 17.00 and 16.95). **So where a plan on a level goes more than 0.05 K under the minimum, the house's own is solved too, and the one that stays closer to it is the plan**: both rows then have today's. One more solve in such a cycle; not in the spike.

The cost: while a limit under the level stands anywhere in the horizon, the house gains nothing and its plan misses as today. What such a limit means is for R13-CAPS-AND-FLOORS.

## Which asks carry the level

| ask | level |
|---|---|
| the plan | `run_level`, stamped on the plan |
| a what-if about now | the stamp of the plan in force, as it answers a difference from that plan; none from a held start, nor under a limit of its own below it, where the difference then holds the level's cost too |
| price tiles, fuse advisor | none: built from the solve's record, the house's own |

The advisor also judges by the coldest room of the plan in force, at a tolerance of 0.05 K. So its question carries that plan's level (`FuseQuestion.level_kw`), and on one it asks nothing and keeps its date, as while a mode blocks heating. A level lasts only while the house needs about that much: below it the plan stops the run, above it the draw leaves it. Here it stood for 2 h at most. On the real coordinator (`spike/r13_power_loop_asks.py`) round 1's shape fails three times: the advisor's and the 75 % tile's solves at 3.2 kW, and an advisor that asks. This one never.

## Learners (the control ADR-R13-002 asks for)

An interval planned on a level has an ask copied from the draw, so it proves nothing about whether the pump follows. On a pump that ignores every ask, with 90 % such pairs in the window 30 of 200 windows read `follows`, with 95 % 175, with 80 % none. The pending interval therefore carries `copied` (the plan's stamp has `held_kw` and books space), and two readers refuse it: `draw_range.fold` and the COP learner's `judge_ratio`. The spike leaves this out.

## Results

Closed loop: real solver, real arbiter, a house and a pump of their own (`spike/r13_power_loop.py`), 1 K step, no hysteresis read, winter.

| house | kWh over the plan | cost | starts |
|---|---|---|---|
| buffer, 2 days, two solve minutes | 17.2 to 4.3; 18.1 to 3.9 | -0.06; -0.16 of 40 | 4 to 4; 2 to 4 |
| floor, same | 8.6 to 1.6; 9.3 to 3.4 | -0.09; +0.02 of 38 | 3 to 3; 2 to 3 |
| heavy, same | 9.7 to 1.2; 10.0 to 1.8 | 0.00; -0.45 of 40 | 2 to 2; 2 to 3 |
| radiators, same | 8.9 to 3.3; 11.4 to 2.8 | -1.62; +0.08 of 43 | 4 to 3; 7 to 6 |
| radiators, hot water, to midnight, six solve minutes | 127 to 95 in all | mean -0.79 of 54, from -3.20 to +1.79 | 33 to 37 |
| buffer and valve, to midnight, two | 4.0 to 3.5; 3.0 to 2.6 | +0.09; +0.06 of 21 | 6 to 7; 7 to 6 |
| floor, 1 day: 0.5 K step; hysteresis read; return unit | 5.2 to 0.8; 4.2 to 0.2; 12.2 to 7.6 | +0.05 each, of 20 | 1 to 1; 1 to 1; 1 to 2 |
| 1 day: 0.1 K step; light; two zones; floor with hot water; shoulder season | same | 0.00 | same |
| 1 day: second heat source; wood stove, four-way valve; one tank for both (to midnight) | 10.6; 5.8; 7.8: same | 0.00 | 20; 7; 2: same |
| 1 day: floor, 2.5 kW from 22 to 06; two zones, 4.0 kW | 0.2; 6.4: same | 0.00 | 1; 20: same |
| radiators, 4.0 kW, 1 day | 5.1 to 2.5 | -0.81 of 22 | 1 to 3 |

Cost is the bill, comfort and the heat left at the end, in the currency of the prices. The three houses the review missed hold next to no level (1 of 132 solves): there these rows are the null control, and the one-solve table shows what a level does. No house was under its minimum temperature, nor a tank colder by more than 0.6 K. One row moves by 1 to 3 % with the solve minute, so only the repeated rows weigh. All rows: `spike/rows.txt`. Not run: solar collectors, an upper zone fed past the valve, hot water beside two zones or a valve, a second solve minute for the last three rows; `run_level` does not look at the kind of house.

The finder's harness: mean 0.960 kW over a fixed plan of 2.0 at 1 K, as today, since the loop's writes do not change; over the lowest level the next solve may book 0.120 (0.5 K: 0.600 and 0.120; 0.1 K: 0.080 and 0.080).

## Houses

| house | behaviour |
|---|---|
| no water set-point, room set-point, no power meter, option off, duty only observed, frequency written by the plan | the loop or the level never applies: today's solve, on the same objects |
| a limit under the level anywhere in the horizon | today's solve |
| a nearly full tank behind a valve | the solver's repair switches the step off where the tank cannot take the whole level; the part it could take is lost too (coldest zone 0.00 to -0.04 K) |
| the draw climbs in each run, or the run stands under 1.27 times the configured minimum | no level is held: today's solve |
| step 0.3 K or finer | never held, unless a controller's limit keeps the set-point over the water, which is the same fact |
| heating start hysteresis read | the hotfix's kept value stays; held only while the water is not over it |
| hot water, on/off | a hot-water step ends the run, and with it the level; on/off never held (one day) |
| a power switch too, "No: on/off", "Yes: modulating" | applies, for the run in hand |
| fault hold, pump switched off, restart | no pass, so nothing is held; known again after 15 minutes |

On updating there is nothing to set, nothing stored and no new text. The plan shows the level the pump really runs at, and sometimes a stop where it showed a low level.

## Refused

- **A write one step under the water where the stop hysteresis is wider.** Nothing tells that hysteresis. The hotfix tried the step: 1586 starts against 1070 in 780 cells (on `probe/pre-t-hotfix-r13-setpoint-climb`).
- **A learned lowest level** (`draw_range.update_floor`): the radiator house held 1.9 to 3.7 kW within two days.
- **Whole runs at the configured minimum**: heavy house 9.0 of 9.7 kWh left.
- **The minimum raised without whole runs**: still booked under, as an average over the step, in 8 of 19 running steps (`spike/min_alone.py`).
- **A lowest level per step, or until the run's planned end**, which would serve a house with a limit tonight too: a change of the solver's model. The first solve after the stop is free of the level.

## Commits, tests first

1. **Move, no behaviour.** The module `power_loop` with `FeedbackRun`, its constants and `LoopState`; `held.feedback`, `offset_k`, `low_stop` become `held.loop.*`, the store keeps the key `low_stop`. Evidence: 150 closed-loop cases, 18,000 minutes, no written value, draw or offset differs (`spike/same_writes.py`; the loop has not changed since). About 120 lines of `tests/features.py`, `tests/features_actuation.py`, `tests/guard_pins.py` and `tests/plants.py` name the old places. New file in the closures and `docs/architecture.md`.
2. **The held level.** Failing tests:
   - a run at 3.2 kW on a plan of 2.0 in whole degrees hands a solve 15 minutes later 3.2 (today: the configured minimum), and the next solve too; a draw falling from 5.5, one the plan had just asked for, a stop, or 3 minutes without a pass: none;
   - `run_level`: none with one step limited to 3.1, a night window of 2.5, a level no higher than the band's low end, or a plan that writes the frequency; 3.2 with every limit at or over it;
   - a house with hot water at 3.0 kW all day has today's plan, step for step (round 1: 0.0 kWh, tank down to 23.3 °C);
   - `on_level` without a level returns the same objects; with one it moves neither `partload_factor` nor `_power_fraction`;
   - a plan on 3.2 that lands with 0.4 of the step gone asks 3.2 for the rest (by the review's run 4.93); the closed loop makes both calls of `solve_lead`, at solve minute 5;
   - a plan on a level at 16.84 where the house's own stays at 17.0: the house's own;
   - while the loop holds 3.2, the solves of the advisor, the 75 % tile, a held start and a what-if limited to 2.5 stay at the configured minimum, and the advisor keeps its date.
3. **The learners' control.** A window of a pump that ignores its ask reads `does_not_follow` with every pair copied; the COP scale does not move.
4. Docs: power feedback in `docs/configuration.md`, with a line on a meter that reads wrong; "A priced start" in `docs/how-it-works.md`.

Mutation targets: what sets and ends `held_kw`, `HELD_AFTER` and its clock; each condition of `run_level`; `on_level`; the readers of `band_low_kw` and of the stamp; both `copied` refusals. The finder's harness must patch `SetpointGrid.bounded` for its perturbation. Null control: `spike/null_houses.py`. No golden should move, as no fixture is known to have a live loop run; the gate will say.

For the fixer: 15 minutes is a chosen figure; count a late meter from its reports, as `FeedbackRun.heard` does; a level is the lowest of a hot-water charge too. #5064 closes with: the plan follows a run that stands at one draw, the pump does not come down, and a draw that climbs stays as it is.

## Answers to the live review (its page of 01:47Z, 0 and A to J)

- **0, a slow machine: taken; not in the spike, not measured here.** Where a solve takes 60 seconds or more, `solve_lead.held_record` and `solve_lead.landed` fit the plan into the step that runs, and count its gone part at what the old plan asked, not at what the pump drew. By the review's run the first plan on a level of 3.2 kW then asks 3.49 to 5.80 for the rest of the step, and the level is lost. So the gone part of a running leg counts at the level the solve was given; the fix is not complete without it.
- **A, rows that never held a level: taken.** Solves on a level: second heat source 0 of 48, wood stove 1 of 48, one tank for both 0 of 36, floor at 2.5 kW and two zones at 4.0 kW 0 of 48, radiators at 4.0 kW 7 of 48; round 1's rows kept no count. The first three gain nothing: 10.6, 5.8 and 7.8 kWh over the plan stay. With the second heat source the draw climbs in each run and starts the 15 minutes again; with one tank 7.0 of the 7.8 kWh fall where the plan books nothing. Starting again only at a fall is open: the rows would have to be run again.
- **B, a configured minimum that is right: not taken.** There the pump does what the plan's lowest level says; what is left is that the plan books part of a step. By the review's run a pump at its minimum of 2.5 kW draws 4.9 kWh more than the 10.7 booked (radiators), 1.4 more than 20.1 (floor). Whole runs stop that, and today only a pump planned as on/off gets them. Giving them to every house changes plans where no level was held and is not measured: open, for R13-CAPS-AND-FLOORS.
- **C, plans under the minimum: taken**, in *The limit wins*.
- **D, one run's level binds the day: taken as text.** Later runs, hot water, pinned steps and the start price follow it too. The forecast cost and saving move when a hold begins (heating by -2.3 to +4.8 kWh in the table) and back at the first solve after the stop. How often in a day is not measured.
- **E, order and files: taken**, below.
- **F, the nearly full tank: taken**, corrected in *Houses*.
- **G, the learned ceiling: refused for now.** It says the pump cannot draw the level in a colder step, so the level may be wrong there too; today's solve is the safe side. Lifting it to the level, as `_capacity_caps` does for a clamped pump, is not measured: open.
- **H, solves further apart: measured, 1 day.** heavy, 60 minutes: 1.3 to 1.1 kWh over the plan, cost +0.00 of 21, 2 of 24 solves on a level; heavy, 120: 2.3 to 0.7 kWh over the plan, cost +0.00 of 20, 1 of 12 solves on a level; floor, 60: 0.7 to 0.7 kWh over the plan, cost +0.00 of 15, 1 of 24 solves on a level.
- **I, two names: refused.** Three readers need the pump's own low end, some twenty book from `min_electrical_power`; one missed among the twenty would book under the level.
- **I, the name: taken.** `SolveLimits.held_kw` is another fact: in the product the stamp and the loop's answer are called `run_level_kw`.
- **J, the advisor's wait: no time limit.** After one it would judge a plan on a level by a solve without one, the error of round 1. The last verdict stands meanwhile. A cold day in one long run is not measured; the builder owes a test that it asks again there.

## Cost and order

Architecture score against `cac7ac6edc`: 0.0000, neutral; the coordinator's footprint stays at 2068; `tests/structure.py` finds no row over its budget and three better. Two pull requests: commit 1, then 2 to 4; after the hold ledger, before R13-SAFE-STOP. Needed from the write door: `_loop_due`, `_loop_landed` and `_note_sent` as at `ef20ecc172`, `SETPOINT_TOLERANCE` in `const.py`; from the hold ledger: `held.dropped` or its successor takes what a loop write replaced. After R13-SOLVE-INPUTS `run_level` reads the limits of the record (`solve_record.limits_for`), not `quiet.caps`; R13-CAPS-AND-FLOORS folds the outside limit into the same array; R13-SEAM-SOLVE-RECORD rewrites `optimizer.py` around `_realize_joint`, so the later of the two merges. The group's entry also needs `coordinator.py`, `solve_record.py`, `draw_range.py`, `optimizer.py`, `thermal_model.py`, `whatif.py` and `fuse_advisor.py`. R13-NZONE-ACTUATION gets a settled loop: the room shift enters `LoopPass.water_c`, nowhere else. Class `N-step-grid`: the sweep finds no unsnapped write before or after; the other writers hold no run, so the fault has no sibling there.

To run the spike: `spike/sketch.patch` at `cac7ac6edc` (at `ef20ecc172` only import lines and the old place of `SETPOINT_TOLERANCE` need merging), `spike/*.py` in `dev/audit/harnesses/`. The finished tree is `design/r13-power-loop-wip`.
