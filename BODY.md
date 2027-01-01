This pull request holds three hotfixes of round 13, so that one test run covers them together. Each has its own review.

- #5540, reviewed at `fcb785fcfb`: a hot-water charge planned in a quarter that was over when the plan came, and a planned hot-water run that came late. Its own body has its figures.
- The set-point that climbed with the supply temperature (#5064): everything below "The fault and the rule".
- A house with two floors behind a mixing valve, one of them with two kinds of emitter, got no plan (#5138): "The valve fault".

Closes #5064

Closes #5065

Closes #5079

Closes #5138

## The valve fault

`emitter_circuits` gives one circuit per listed emitter, and the steady balance in `valve_store.py` combined them with one value per floor, so every solve of such a house raised `operands could not be broadcast together`. A steady house now sums its emitter circuits by floor. The new solve test in `tests/features_model.py` is red on the base and green here. In the null matrix no house that solved before gets another plan. Cause, process state and since when: in the builder's record on `refs/heads/probe/pre-t-hotfix-r13-two-floor-valve`, taken into this body when his gate is through.

## The fault and the rule

With "Follow the planned power on the measured draw" on and a flow set-point in whole degrees, a low-power run climbed far above its plan. The law rounded every target up onto the entity's step. On a step coarser than 0.3 K a target just under the water lands back on it or over it, so the written set-point followed the supply up.

The function is on by default and acts only at Control. The new rule applies only where the heating start hysteresis is read or given, in "Heating start hysteresis (optional)". A user whose pump has no such sensor can make a number helper with the pump's value and name it there. On a step coarser than 0.3 K, with a hysteresis over the step and over 1 K:

- **A pump drawing more than its plan keeps the set-point it has** while the water is at most the hysteresis less 0.5 K above it.
- **A draw at the plan or under it** gets the higher value after 8 minutes, or at once when it is over 0.3 kW under.
- **After a stop on a value kept this way** nothing is kept for 24 hours, over a restart too.
- **A power meter whose reports come over 2 minutes apart** keeps nothing, since it may hide a stop: a value is kept only once reports have come at most 2 minutes apart for 2 minutes. With a meter that reports every 3 to 15 minutes all 96 rows of a day each equal main.

**With no hysteresis read, every write is main's, and the climb of #5064 is still there.** The reporting house has to name one to be rid of it. The first three minutes of a run and steps of 0.3 K or finer are written as before. The help text says in every language: enter the pump's real value, or leave the field empty.

Two neighbours are repaired for everyone. An unavailable set-point entity no longer moves the learned sensor offset (1.0 K in 20 minutes before, 0 now). And heating that runs on a step with 0 kW of planned heating keeps the last value a planned level gave; it went to the ceiling (the second effect of #5079).

## Head

`b6a4f5f041c4b9d00fe089bceed820c73dde80f9`

The three-hour and three-day rows and the 370 cells ran again at `33e8cc9f0a`, the last code commit of the set-point part, with the results below. They were not run again with the valve repair merged in.

## Figures

All from models: a pump, its water, its sensors and the production arbiter. No real pump was used.

The reporting house (1 K step and sensor, 0.5 kW planned, the pump starts 2 K under and stops 5 K over), sensor 0.8 K over the pump's own, three hours:

| hysteresis | main | this change |
|---|---|---|
| read as 1.5, 2, 3 or 5 K | 8.36 kWh, highest 55 | 6.14 kWh, highest 46 |
| not read | 8.36 kWh, highest 55 | the same |

With a right sensor both use 5.69 kWh, highest 45.

Three days, hysteresis read, starts / kWh / highest set-point:

| house | main | this change |
|---|---|---|
| reporting, 1 K step, mild | 6 / 39.07 / 38 | 6 / 34.69 / 37 |
| reporting, 1 K step, cold | 0 / 94.26 / 51 | 0 / 87.49 / 51 |
| reporting, 0.5 K step, mild | 6 / 38.98 / 40.5 | 6 / 35.75 / 38 |
| reporting, 0.5 K step, cold | 0 / 95.33 / 53.5 | 0 / 88.73 / 51.5 |
| starts 2 K under, stops 1 K over, 1 K step, mild | 8 / 40.05 / 39 | 9 / 34.01 / 36 |
| the same, 0.5 K step, mild | 11 / 48.97 / 55 | 12 / 35.13 / 37.5 |
| #3380, steps 0.1, 0.5, 1 and 2 K, mild and cold | 8 rows | all 8 equal main |

**Not read, 157 rows of 157 equal main** in starts, energy and highest set-point: 144 cells of four hours with meters that lag or report each 3 or 5 minutes, 12 three-day rows and the reporting house.

**Read, the other 72 of those 216 cells:** 282 starts on main and 284 here, 249.8 and 245.7 kWh. 50 are equal. The highest set-point is higher in 1 and lower in 11. No cell has over 1 start more than main in any one hour.

**Read, 370 cells** of 4 or 27 hours with changing plans, noise, outside stops and restarts: 489 and 494 starts, 2914.8 and 2862.7 kWh. 259 are equal. The highest set-point is higher in 12 and lower in 74. At most one start more in any one hour.

**Read, a slow meter, a day each.** The pump starts 2 K under and stops 0.5 K over, 0.5 K step, load and plan change with the hour; starts / kWh / highest set-point:

| the meter reports every | main | this change |
|---|---|---|
| 3 minutes | 7 / 27.06 / 46 | the same |
| 4 minutes | 22 / 25.30 / 45.5 | the same |
| 6 minutes | 5 / 26.81 / 47 | the same |
| 8 minutes | 33 / 27.98 / 55 | the same |
| 10 minutes | 30 / 29.22 / 55 | the same |
| 12 minutes | 20 / 28.16 / 55 | the same |
| 15 minutes | 57 / 27.18 / 55 | the same |

Before the last code commit the reviewer measured 14 starts every 6 minutes and 81 every 10. The value was kept after each report and let go in between. 144 more days, with meters every 1, 2, 3, 5, 10 and 15 minutes on three steps and four pumps: 13 starts on main and 13 here, and all 96 from 3 minutes up equal main.

The reporting house over a day, by its meter: 48.14 kWh and highest 46 with a report each minute, 48.64 and 48 with a report on each change over 0.01, 0.05 or 0.1 kW, 50.39 and 55 with one every 3 minutes, which is main's.

## Known and carried

None of these is repaired here. All need the hysteresis read, but the fourth and fifth.

1. **A power meter that lags but reports often.** The reviewer measured 2 starts on main and 34 here in 24 hours, with a 2 K step, and 20 against 42 in another row. The rule sees how often a meter reports, not how late its value is. `docs/configuration.md` asks for a meter that reports every 2 minutes and does not lag. `Carry: R13-HOTFIX-LIVE-1`
2. **A value that is not the pump's own.** One 1 K too high, on a pump that stops 0.5 K over: up to 11 % more energy, and 27 to 41 starts in four three-day runs (the reviewer's figures). One too low can keep a stopped pump off for hours, since the start lift is taken from it too: with the lift set to 1 K, a pump that starts 3 K under began again at minute 339 with 2 typed, and at 63 with 3. Main does the same. No right or low value broke a limit. `Carry: R13-HOTFIX-LIVE-1`
3. **A pump that starts 2 K under and stops 0.5 K over, cold.** 9 and 22 starts in three days on a 1 K step, 25 and 31 on a 0.5 K step; 109.41 and 106.34 kWh, 102.19 and 104.30. Mild it is better: 38 and 33 starts, 84.36 and 45.56 kWh. The pump stops nearer its set-point than it starts, which no sensor says. `Carry: R13-HOTFIX-LIVE-1`
4. **The climb itself where no hysteresis is named.** As on main. `Carry: R13-HOTFIX-LIVE-1`
5. **A draw over the plan where the set-point does not climb.** As on main: the reporting house with a right sensor draws 5.69 kWh in three hours against 1.5 planned. `Carry: R13-HOTFIX-LIVE-1`
6. **A higher set-point in 12 of the 370 cells.** Worst 52 against 45: the plan changes between 0 and 0.5 kW each half hour, 1 K step, the pump of item 3, 5 starts against 4 and 3.23 against 2.51 kWh in four hours. `Carry: R13-HOTFIX-LIVE-1`
7. **A meter with 0.4 kW of noise, 0.5 K step, 6 kW load:** 5.69 against 4.02 to 5.44 kWh in four hours, with no higher set-point. `Carry: R13-HOTFIX-LIVE-1`

The design of round 13 owns what is left.

## Dropped on the way

- **Keeping a value up to 1 K with no hysteresis read.** It repaired the reporting house without a setting, but #3380's house in mild weather used 69.3 kWh against 59.1 on average, 17 % more (the reviewer's figures).
- **A step under the water, with a 0.5 kW threshold.** It brought the draw nearer the plan but made pumps stop: 1586 starts against main's 1070 in 780 cells.
- **Switching the rule off for a time by more signs of a stop.** None was a cure.

Kept, since each still changes rows out of 461: the 24 hours after a stop (without them 21 rows go from 129 to 157 starts), the 8 minutes (24 three-day rows, 1590.9 kWh instead of 1537.9), and the 0.3 kW limit on a raise (the pump that stops 1 K over, 0.5 K step, cold: 8 starts instead of 0).

## Mutation proof

The 21 checks of "R13-HOTFIX-LIVE-1" in `tests/features_actuation.py` hold the law. Seven mutants:

- `FeedbackRun.placed` always returns the rounded value, which is main's rounding: 15 red, among them "the reporting house (1 K step and sensor, stops 5 K over, hysteresis of 2 K read) with its sensor 0.8 K over the pump's: three hours stay at 46 (was 55)".
- A hysteresis that is not read keeps 1 K: 3 red, among them "with the hysteresis not read no value is kept, and the target rounds up as in the released version".
- The age of the last report does not count: 2 red, among them "a draw the power entity reported over 2 minutes ago may hide a stop".
- Nothing after a stop: 3 red, among them "a pump that cannot go under 0.55 kW over its plan stops at most once more in four hours than with the released version".
- Reports far apart do not start the 2 minutes over, or the 2 minutes are not asked for: 1 red each, "a meter that reports less often than every 2 minutes keeps no value after a report either".
- The mark of a kept value is not cleared on the next pass: 1 red, "a stop counts as one on a kept value only where the last pass kept it".

Main's own code under the same plant gives 8.36 kWh and 55 in the first case.

## Null control

With the hysteresis not read, on a 0.1 K step, and where the hysteresis leaves no room, the writes are main's. The check of the reporting house compares them minute for minute with the hysteresis not read.

- the block: `python3 tests/features_actuation.py`
- one case: `python3 dev/audit/harnesses/r13_setpoint_climb.py plan=0.5 step=1 sensor=1 stop_k=5 start_k=2 lift=5 low=0.5 pmin=0.5 load=8 hours=3 bias=0.8`, with `hyst=0` for not read, and `--tree` for another checkout
- no budget raised: `python3 tests/structure.py`

At `33e8cc9f0a` the 21 checks above, `tests/structure.py` and `tests/doc_claims.py` (493 checks) pass. `tests/features_actuation.py` passes there in full (764 checks). `tests/features.py` (6453 checks) passed at `b89565c372`, and `tests/config_flow_steps.py` and `tests/typing_ruler.py` at `ab2cf94461`.

One commit renames a helper of #5540 in `tests/layout.py`, which had the name of a production function; `python3 tests/closure.py no-copies` and `python3 tests/layout.py` pass.

## Architecture score

Architecture score: dS +0.0000 NULL

Measured between #5540's head `6e0756b6259f` and `33e8cc9f0a`; the valve repair merged after it is not in that measurement. No budget is raised: `module_excess_loc` is 16625, recorded lower than main's 16666.

## Root cause

Process state (c): the process was followed and did not give the intended result. `1397b4ebcb` came with closed-loop checks, but all but one ran on a 0.1 K step, and that one asked for a single start and a falling speed, not for a draw near the plan. Countermeasure: the houses grid stays as a harness, and the actuation tests run eight of its houses, with the hysteresis read and not.

## Unpinned sites

- `custom_components/heatpump_optimizer/arbiter_record.py:84 CONST`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:132 GUARD_OFF`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:135 CMP_BOUND`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:135 GUARD_OFF`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:138 BOOLOP`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:138 CMP_BOUND*2`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:138 RETURN_DEL`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:146 CMP_BOUND`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:147 CLAMP_DROP`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:147 CMP_BOUND*4`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:148 BOOLOP`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:148 CMP_BOUND`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:149 RETURN_DEL`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:243 BOOLOP`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:243 CMP_BOUND*2`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:243 GUARD_OFF`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:245 CLAMP_DROP`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:245 CMP_BOUND`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:245 RETURN_DEL`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:346 BOOLOP`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:830 GUARD_OFF`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:832 CMP_BOUND`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:832 GUARD_OFF`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:834 RETURN_DEL`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:836 CLAMP_DROP*2`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:836 RETURN_DEL`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:869 GUARD_OFF`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:896 CMP_BOUND`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:896 GUARD_OFF`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:899 BOOLOP`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:899 CMP_BOUND`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:900 RETURN_DEL`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:920 GUARD_OFF`: being measured

The pins follow as the last commit.

## Red checks

- `tests / mutation`: red until the sites above are pinned; `mutation-autofix` pins killed sites after the push. A cheaper detector exists and ran: `tools/pr/ci_predict.py` lists them.

- `tests / closures` on #5540 and `tests / fast` on an earlier head of this branch: a helper with a production function's name, and a docstring over 40 words; both repaired here. The cheaper detectors exist and run in seconds and minutes: `tests/closure.py no-copies` and `tests/doc_claims.py`.

- `tests / coverage` and `tests / coverage-ratchet`, once, at #5540's head `fcb785fcfb`: SLOW_RUNNER, the machine's probe took 37.8 s where 35 is the limit, so the lane stopped before it measured. Both were green at the two heads measured after it. No cheaper detector exists: the probe is the first thing it runs.

None other is known. `tests/entities.py` at `ab2cf94461` has three red checks on the test machine. Two of them, on the coverage job's marker and the release ZIP, are red there at #5540's head too. The third, on the bytecode of swapped mutants, was green there without `PYTHONDONTWRITEBYTECODE`, which was set in the run here.

## Forward-carry

- The seven items under "Known and carried" go to `dev/programme/rosters/wave-r13-groups.json` on `handoff/audit-r13-roster`, for the designed change of this law. Carry: R13-HOTFIX-LIVE-1

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
