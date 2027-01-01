# R13-SEAM-POWER-LOOP: the plan takes up the level the pump holds

Base `4989674191` (main, the three hotfixes). Predecessor R13-SEAM-WRITE-DOOR, read at `0978b6aaed` of `handoff-wip/r13-write-door-wip`. Design only; `spike/sketch.patch` applies to the predecessor and is not for merging. Finding D16-s2-71, #5064; ADR-R13-002. This is the plan's safe default alone: no new write under the water.

## What was measured

A pump on a water set-point in whole or half degrees comes down only while the set-point is under its water. Where the step has no value there, a run stays at what it draws: 3.9 kW whether the plan asks 3.0 or 0.6. The plan does not know, so every half hour it asks for a low level again, and the house gets the difference.

That level is a fact of **this run**, not of the pump: the same pump drew 3.3 kW on an ask of 2.5 and, after a stop, 2.6 on 2.6. So nothing is learned or stored.

## Owners

| fact | owner |
|---|---|
| the loop: run, sensor offset, last stop on a kept value, held level | **new, pure** `power_loop.py`: `LoopState`, `step(state, LoopPass)`, `LoopState.held_kw(now)` |
| what one pass reads | `pump_arbiter.py`: builds the frozen `LoopPass`, writes the answer through the door |
| which levels a solve may book | `solve_record.py`: `solve_band(..., held_kw)`, `band_fields`, `level_fields` |
| which band the arbiter maps and aims by | unchanged: the band stamped on the plan, **without** the held level |

## Shape

Before: meter, water -> loop -> set-point; the solve knows the configured minimum only.
After: meter, water -> `LoopPass` -> `power_loop.step` -> set-point, and `held_kw` -> `solve_band` -> this solve's lowest level, its plan in whole runs -> the plan keeps the run at that level, or stops it.

`held_kw` is the draw of a pump that was asked for less for 15 minutes (`HELD_AFTER`, one plan step) and did not come down: the step has no value under the water down to `FEEDBACK_DOWN_K`, and the draw stays more than 15 % over the aim and within 15 % of itself. It ends when the pump stops, when its draw moves more than 15 % off it, or when no pass has come for 3 minutes.

While it stands a solve gets `min_electrical_power = held` (not over the band's top) and `clamp_planned_levels`, for that one solve. Both callers of `solve_band` in `coordinator.py` pass it, so the plan and the card's what-if agree.

| rule | general reason | without it |
|---|---|---|
| ends with the run, not with the overdraw | once the plan takes the level up, the draw is no longer over it | the next solve asks 0.6 kW again, every other half hour; heavy house 4.3 instead of 1.2 kWh over |
| the step has no value, not "the rounded target is over the water" | a small excess rounds up on any step | with tenths 192 of 238 passes held; 0 with it |
| not in the stamped band | the loop aims at 1.1 times the band's low end | no effect measured in the heavy house; kept, since leaving the stamp alone adds nothing and the sensor shows that band |
| held for 15 minutes, counted only while asked for less | early in a run the draw still falls by itself, and a draw the plan asked for is no hold | told 5.5 kW, the plan asked for 5.5 and kept the pump there: valve house +0.48 of 17.5 on five runs, now +0.06 |
| never where the plan writes the frequency | that draw is the plan's own echo | as `solve_band` does for both ends today |

**Learners (the control ADR-R13-002 asks for).** An interval planned on a held level has an ask copied from the draw, so it proves nothing about whether the pump follows. Measured on a pump that ignores every ask: with 90 % such pairs in the window 30 of 200 windows read `follows`, with 95 % 175 of 200, with 80 % none. The pending interval therefore carries `copied` (the plan's stamp has `held_kw` and books space), and two readers refuse it: `draw_range.fold`, as it does a charged dwell, and the COP learner's `judge_ratio`. Everything else reads the same split as before. The spike leaves this out.

## Results

Closed loop: real solver, real arbiter, a house and a pump of their own (`spike/r13_power_loop.py`), 1 K step, no hysteresis read, winter.

| house | rows | kWh over the plan | cost | starts |
|---|---|---|---|---|
| buffer | 2 days, two solve minutes | 17.2 to 4.3; 18.1 to 3.9 | -0.06; -0.16 of 40 | 4 to 4; 2 to 4 |
| floor | same | 8.6 to 1.6; 9.3 to 3.4 | -0.09; +0.02 of 38 | 3 to 3; 2 to 3 |
| heavy | same | 9.7 to 1.2; 10.0 to 1.8 | 0.00; -0.45 of 40 | 2 to 2; 2 to 3 |
| radiators | same | 8.9 to 3.3; 11.4 to 2.8 | -1.62; +0.08 of 43 | 4 to 3; 7 to 6 |
| radiators, hot water | to midnight, six solve minutes | 127 to 95 in all | mean -0.79 of 54, from -3.20 to +1.79 | 33 to 37 |
| buffer and valve | to midnight, two | 4.0 to 3.5; 3.0 to 2.6 | +0.09; +0.06 of 21 | 6 to 7; 7 to 6 |
| floor: 0.5 K step; hysteresis read; return unit | 1 day, one | 5.2 to 0.8; 4.2 to 0.2; 12.2 to 7.6 | +0.05 each, of 20 | 1 to 1; 1 to 1; 1 to 2 |
| 0.1 K step; light; two zones; floor with hot water; shoulder season | 1 day, one | same | 0.00 | same |

Cost is the bill, comfort and the heat left at the end, in the currency of the prices. No house was under its minimum temperature, nor a tank colder by more than 0.6 K. Hot water drawn over the plan by the pump itself stays in the third column. A single row moves by 1 to 3 % with the solve minute, so only the repeated rows weigh. A one-day row that ends at 06:00 values the night's heat at the night price; the hot-water house read +2.22 there, which is why it was run to midnight. All rows: `spike/rows.txt`.

The finder's harness: mean 0.960 kW over a fixed plan of 2.0 at 1 K, as today, since the loop's writes do not change; over the lowest level the next solve may book 0.120 (0.5 K: 0.600 and 0.120; 0.1 K: 0.080 and 0.080).

## Houses

| house | behaviour |
|---|---|
| no water set-point, room set-point, no power meter, option off, duty only observed, frequency written by the plan | the loop or the level never applies: band and solve are the same objects as today |
| step 0.3 K or finer | never held, unless a controller's limit keeps the set-point over the water, which is the same fact |
| heating start hysteresis read | the hotfix's kept value stays; a level is held only while the water is not over that value |
| hot water, buffer, valve, two zones, radiators, on/off | as the table, on/off never (one day); a hot-water step ends the run, and with it the level |
| a power switch too, or "No: on/off" | plans runs already; now from the held level |
| declared "Yes: modulating" | applies as well, for the run in hand: the meter shows it does not come down |
| fault hold, pump switched off, restart of Home Assistant | no pass, so nothing is held; known again after 15 minutes |

## What a home sees on updating

Nothing to set, nothing stored, no new text. On a coarse step the plan shows the level the pump really runs at, and sometimes a stop where it showed a low level. Savings and forecast are counted on that. Starts: 26 to 28 over the eight two-day rows. Solves took as long as before in every row (1 to 6 s on the test box, both arms).

## Refused

- **A write one step under the water where the stop hysteresis is wider.** No setting or sensor gives the stop hysteresis; the one read is for the start. The hotfix tried the step: 1586 starts against 1070 in 780 cells (`BODY.md` on `probe/pre-t-hotfix-r13-setpoint-climb`).
- **A learned lowest level of the pump** (`draw_range.update_floor`): the wrong fact: the radiator house held levels from 1.9 to 3.7 kW within two days (1.5 to 4.4 under the earlier rule).
- **Whole runs at the configured minimum in every such house**: changes houses that have no fault, and misses it: heavy house 9.0 of 9.7 kWh left, cost +0.06.
- **Raising the minimum without whole runs**: the plan still books under it, as an average over the step: 8 of 19 running steps at 3.9 kW, none with whole runs (`spike/min_alone.py`).
- **The held level only until the run's planned end**: the solver has one lowest level per solve. The next solve after the stop is free of it, at most one interval later. This is what the valve house pays for.

## Needed from the write door

`_loop_due`, `_loop_landed` and `_note_sent` split as at `0978b6aaed`: due before the send, remembered only when it landed. `SETPOINT_TOLERANCE` moves to `const.py`, as `pump_slots.py` imports Home Assistant. Of R13-SEAM-HOLD-LEDGER, which goes first in `pump_arbiter.py`, `arbiter_record.py` and `freq_control.py`: `held.dropped` or its successor takes what a loop write replaced. `freq_control.py` needs no change here. The five small repairs touch none of these lines.

## Commits, tests first

1. **Move, no behaviour.** `power_loop.py` with `FeedbackRun`, its constants and `LoopState`; `held.feedback`, `offset_k`, `low_stop` become `held.loop.*`, the store keeps the key `low_stop`. Evidence: 150 closed-loop cases over steps, sensors, offsets, stops, restarts and hot water, 18,000 minutes, no written value, draw or offset differs (`spike/same_writes.py`, run on the finished spike). About 120 lines of `tests/features.py`, `tests/features_actuation.py`, `tests/guard_pins.py` and `tests/plants.py` name the old places; pins move with their functions. New file in the closures and in `docs/architecture.md`.
2. **The held level.** Failing tests: a run at 3.2 kW on a plan of 2.0 in whole degrees hands a solve 15 minutes later 3.2 as its lowest level (today: the configured minimum); a draw falling from 5.5 to 3.2 in those minutes, or one the plan had just asked for, hands over none; a second solve, after the plan asked 3.2, still does; in tenths, and with each house of the first row above, `band_fields` and `level_fields` are empty; the stamped `planned_min_kw` is the configured one; after a stop, and 3 minutes without a pass, none.
3. **The learners' control.** A window of a pump that ignores its ask reads `does_not_follow` with every pair copied; the COP scale does not move.
4. Docs: the power-feedback paragraph of `docs/configuration.md`, "A priced start" in `docs/how-it-works.md`.

Mutation targets: the two conditions that set and end `held_kw`, `HELD_AFTER` and what restarts its clock, the 3 minute test, `min` and `max` in `band_fields`, `level_fields`, the `plan_writes_power` test, both `copied` refusals. The finder's harness must patch `SetpointGrid.bounded` for its perturbation, since the loop no longer calls `_bounded`.

Null control, every kind of house: `spike/null_houses.py` (0 passes held, and an empty change to the solve). No golden should move, as no fixture is known to have a live loop run; that is for the gate to say.

## Cost and order

Against the predecessor: architecture score dS +0.0014 (`coord_footprint` 2068 to 2066); `module_excess_loc` 16618 to 16486, no row over its cap, no budget raised. Two pull requests: commit 1, then 2 to 4. Serial place as in the plan: after the hold ledger, before R13-SAFE-STOP. R13-SEAM-SOLVE-RECORD takes over `solve_band`'s arguments; R13-NZONE-ACTUATION gets a settled loop: the room shift enters `LoopPass.water_c`, nowhere else. Class `N-step-grid`: the class sweep finds no unsnapped write before or after; the heat curve, the valve, the circulation pumps and the frequency write open-loop values and hold no run, so the fault has no sibling there.

To run the spike: apply `spike/sketch.patch` at `cac7ac6edc` (at `0978b6aaed` only two import blocks need merging), copy `spike/*.py` into `dev/audit/harnesses/`, and take each file's command line. The finished tree is `design/r13-power-loop-wip`.
