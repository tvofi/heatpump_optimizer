This pull request holds two hotfixes of round 13. It contains #5540, reviewed there at `fcb785fcfb`, whose commits are in this branch and land with it. Everything below the next line is about the other one, #5064; #5540's own body has its figures.

#5540 closes #5065 and #5079: a hot-water charge planned in a quarter that was over when the plan came, and a planned hot-water run that came late.

Closes #5064

Closes #5065

Closes #5079

## The fault and the rule

With "Follow the planned power on the measured draw" on and a flow set-point in whole degrees, a low-power run climbed far above its plan. The law rounded every target up onto the entity's step. On a step coarser than 0.3 K a target just under the water lands back on it or over it, so the written set-point followed the supply up.

The function is on by default and acts only at Control. The new rule applies only where the heating start hysteresis is read or given, in "Heating start hysteresis (optional)". A user whose pump has no such sensor can make a number helper with the pump's value and name it there. On a step coarser than 0.3 K, with a hysteresis over the step and over 1 K:

- **A pump drawing more than its plan keeps the set-point it has** while the water is at most the hysteresis less 0.5 K above it.
- **A draw at the plan or under it** gets the higher value after 8 minutes, or at once when it is over 0.3 kW under.
- **After a stop on a value kept this way** nothing is kept for 24 hours, over a restart too.
- **A power reading over 2 minutes old** keeps nothing, since it may hide a stop.

**With no hysteresis read, every write is main's, and the climb of #5064 is still there.** The reporting house has to name one to be rid of it. The first three minutes of a run and steps of 0.3 K or finer are written as before. The help text says in every language: enter the pump's real value, or leave the field empty.

Two neighbours are repaired for everyone. An unavailable set-point entity no longer moves the learned sensor offset (1.0 K in 20 minutes before, 0 now). And heating that runs on a step with 0 kW of planned heating keeps the last value a planned level gave; it went to the ceiling (the second effect of #5079).

## Head

`ab2cf944614283c019851b0c43e588b33e08953a`

The rows below were measured on the same rule at `bcfc40aec0`, before #5540 was merged in. The #5064 checks ran again on the joined tree.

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

**Not read, 153 rows of 153 equal main** in starts, energy and highest set-point: 144 cells of four hours with meters that lag or report each 3 or 5 minutes, #3380's 8 three-day rows and the reporting house.

**Read, the other 72 of those 216 cells:** 282 starts on main and 291 here, 249.8 and 239.4 kWh. 28 are equal. The highest set-point is higher in 1 and lower in 20. No cell has over 2 starts more than main in any one hour.

**Read, 370 cells** of 4 or 27 hours with changing plans, noise, outside stops and restarts: 489 and 494 starts, 2914.8 and 2862.7 kWh. 259 are equal. The highest set-point is higher in 12 and lower in 74. At most one start more in any one hour.

## Known and carried

None of these is repaired here. All need the hysteresis read, but the fourth and fifth.

1. **A late or slow power meter.** The reviewer measured 2 starts on main and 34 here in 24 hours, with a 2 K step and a meter that lags. The 2-minute rule sees a meter that does not report, not one that reports late. `docs/configuration.md` asks for a meter that reports every 2 minutes and does not lag. `Carry: R13-HOTFIX-LIVE-1`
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

The 19 checks of "R13-HOTFIX-LIVE-1" in `tests/features_actuation.py` hold the law. Four mutants:

- `FeedbackRun.placed` always returns the rounded value, which is main's rounding: 13 red, among them "the reporting house (1 K step and sensor, stops 5 K over, hysteresis of 2 K read) with its sensor 0.8 K over the pump's: three hours stay at 46 (was 55)".
- A hysteresis that is not read keeps 1 K: 3 red, among them "with the hysteresis not read no value is kept, and the target rounds up as in the released version".
- No age condition: 1 red, "a draw the power entity reported over 2 minutes ago may hide a stop".
- Nothing after a stop: 3 red, among them "a pump that cannot go under 0.55 kW over its plan stops at most once more in four hours than with the released version".

Main's own code under the same plant gives 8.36 kWh and 55 in the first case.

## Null control

With the hysteresis not read, on a 0.1 K step, and where the hysteresis leaves no room, the writes are main's. The check of the reporting house compares them minute for minute with the hysteresis not read.

- the block: `python3 tests/features_actuation.py`
- one case: `python3 dev/audit/harnesses/r13_setpoint_climb.py plan=0.5 step=1 sensor=1 stop_k=5 start_k=2 lift=5 low=0.5 pmin=0.5 load=8 hours=3 bias=0.8`, with `hyst=0` for not read, and `--tree` for another checkout
- no budget raised: `python3 tests/structure.py`

`tests/features_actuation.py` passes in full (762 checks) at `b89565c372`. Since then one line of code changed: the power entity is read through the typed entry config, the same value. After it the 19 checks above and `tests/structure.py` pass.

The last commit renames a helper of #5540 in `tests/layout.py`, which had the name of a production function; `python3 tests/closure.py no-copies` and `python3 tests/layout.py` pass.

## Architecture score

Architecture score: dS +0.0000 NULL

Measured between #5540's head `6e0756b6259f` and `f87753b572`; the one commit after it changes no production code. No budget is raised: `module_excess_loc` is 16625, recorded lower than main's 16666.

## Root cause

Process state (c): the process was followed and did not give the intended result. `1397b4ebcb` came with closed-loop checks, but all but one ran on a 0.1 K step, and that one asked for a single start and a falling speed, not for a draw near the plan. Countermeasure: the houses grid stays as a harness, and the actuation tests run eight of its houses, with the hysteresis read and not.

## Unpinned sites

- `custom_components/heatpump_optimizer/arbiter_record.py:83 CONST`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:127 CMP_BOUND`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:128 CLAMP_DROP`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:128 CMP_BOUND*4`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:129 BOOLOP`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:129 CMP_BOUND`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:130 RETURN_DEL`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:224 BOOLOP`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:224 CMP_BOUND*2`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:224 GUARD_OFF`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:226 CLAMP_DROP`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:226 CMP_BOUND`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:226 RETURN_DEL`: being measured
- `custom_components/heatpump_optimizer/arbiter_record.py:327 BOOLOP`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:830 GUARD_OFF`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:832 CMP_BOUND`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:832 GUARD_OFF`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:834 RETURN_DEL`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:836 CLAMP_DROP*2`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:836 RETURN_DEL`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:869 GUARD_OFF`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:895 CMP_BOUND`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:895 GUARD_OFF`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:898 BOOLOP`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:898 CMP_BOUND*2`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:900 RETURN_DEL`: being measured
- `custom_components/heatpump_optimizer/pump_arbiter.py:920 GUARD_OFF`: being measured

An earlier form of these lines had 32 such sites, and the #5064 checks killed all of them. The run on this form goes on.

## Red checks

- `tests / mutation`: red until the sites above are pinned; `mutation-autofix` pins killed sites after the push. A cheaper detector exists and ran: `tools/pr/ci_predict.py` lists them.

None other is known. `tests/entities.py` at `b89565c372` had four red checks on the test machine. One was the config read, repaired since. The other three concern the coverage job's marker, the release ZIP and bytecode of swapped mutants, which this change does not touch; GitHub's run decides them.

## Forward-carry

`dev/programme/rosters/wave-r13-groups.json` on `handoff/audit-r13-roster`, group `R13-HOTFIX-LIVE-1`: the seven items under "Known and carried", for the designed change of this law. `Carry: R13-HOTFIX-LIVE-1`

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
