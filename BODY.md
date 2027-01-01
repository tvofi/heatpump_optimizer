With "Follow the planned power on the measured draw" on and a flow set-point in whole degrees, a low-power run climbed far above its plan. The law rounded every target up onto the entity's step. On a step coarser than 0.3 K a target just under the water lands back on it or over it, so the written set-point followed the supply up.

The rule now, on such a step only:

- **A pump drawing more than its plan keeps the set-point it has** while the water is at most 1 K above it. Where the heating start hysteresis is read, that is the hysteresis less 0.5 K instead, and nothing where it is no larger than the step or 1 K: every write is then main's.
- **A draw at the plan or under it** gets the higher value after 8 minutes, or at once when it is over 0.3 kW under.
- **After a stop on a value kept this way** the target rounds up as in main for 24 hours, over a restart too.

The first three minutes of a run and steps of 0.3 K or finer are written as before. The law never asks for a step under the water, so a pump can still draw more than its plan; its set-point no longer climbs with the water.

Two neighbours are repaired too. An unavailable set-point entity no longer moves the learned sensor offset (1.0 K in 20 minutes before, 0 now). And heating that runs on a step with 0 kW of planned heating keeps the last value a planned level gave; it went to the ceiling (the second effect of #5079; the rest of that issue stays open).

Closes #5064

## Head

`622f26324e742902cf99f57f342de660d9579a85`

## Figures

All from models: a pump, its water, its sensors and the production arbiter. No real pump was used. Measured on `256ca59ef4`, whose rule is the head's; the commit after it only folds two returns into one.

The reporting house (1 K step and sensor, the pump stops 5 K over, hysteresis not read, 0.5 kW planned), three hours:

| case | main | this change |
|---|---|---|
| sensor right | 5.69 kWh, highest 45 | the same |
| sensor 0.8 K over | 8.36 kWh, highest 55 | 6.14 kWh, highest 46 |
| cold start at 33 | 8.78 kWh, highest 55 | 3.43 kWh, highest 33 |
| meter at 0 kW for 6 minutes | 7.68 kWh, highest 55 | 7.18 kWh, highest 54 |

Three days, starts / kWh / highest set-point:

| house | main | this change |
|---|---|---|
| reporting, 1 K step, mild | 6 / 39.07 / 38 | 6 / 34.69 / 37 |
| reporting, 1 K step, cold | 0 / 94.26 / 51 | 0 / 87.49 / 51 |
| reporting, 0.5 K step, mild | 6 / 38.98 / 40.5 | 6 / 36.54 / 38 |
| reporting, 0.5 K step, cold | 0 / 95.33 / 53.5 | 0 / 90.28 / 51.5 |
| #3380, 0.5 K step, mild | 12 / 53.42 / 40 | 14 / 53.37 / 39.5 |
| #3380, 0.5 K step, cold | 9 / 96.58 / 40 | 10 / 95.57 / 40 |
| #3380, 1 K step, mild | 15 / 65.90 / 40 | 17 / 64.64 / 40 |
| #3380, 1 K step, cold | 9 / 108.37 / 40 | 12 / 108.16 / 40 |

The #3380 rows are with the hysteresis not read. With it read, all four equal main. Its 0.1 K step never reaches the rule.

The attack grid, 780 cells of 4 or 27 hours with a noisy, late or slow meter, changing plans, outside stops and restarts: 1070 starts on main and 961 here, 7187 and 7017 kWh. 30 cells start more often and 33 less often. No cell has more than one start more than main in any one hour.

## Known and carried

None of these is repaired here. Each one: `Carry: R13-HOTFIX-LIVE-1`.

1. **A power meter 5 minutes late, #3380's house, hysteresis not read.** Starts in three days, cold: 9 on main and 31 here on a 0.5 K step, 9 and 44 on a 1 K step. Mild on a 1 K step: 22 and 28 starts, 44.33 and 45.61 kWh. With the hysteresis read, all four rows equal main. `docs/configuration.md` names that setting for it. `Carry: R13-HOTFIX-LIVE-1`
2. **A pump that starts 2 K under and stops 0.5 K over, cold.** 9 and 22 starts in three days on a 1 K step, 25 and 36 on a 0.5 K step. Reading the hysteresis does not remove this (22 and 31), since the pump stops nearer than it starts. `Carry: R13-HOTFIX-LIVE-1`
3. **A pump that cannot go lower than 0.45 kW over its plan, 3 kW load.** In three hours 14 and 11 starts, 2.57 and 2.65 kWh, highest 50 and 50.5. `Carry: R13-HOTFIX-LIVE-1`
4. **A draw over the plan where the set-point does not climb.** Unchanged from main: the reporting house with a right sensor draws 5.69 kWh in three hours against 1.5 planned. `Carry: R13-HOTFIX-LIVE-1`

The attack grid adds two more:

5. **A higher set-point in 24 of the 780 cells.** In each of them a stop on a kept value, or a 0 kW reading taken for one, came first, and main's own climb took over from there. All 24 are more than half a step over main. Worst: 52 against 45, with a plan that changes between 0 and 0.5 kW each half hour, a 1 K step, and a pump that starts 2 K under and stops 0.5 K over (3.23 against 2.51 kWh, 5 starts against 4, in four hours). `Carry: R13-HOTFIX-LIVE-1`
6. **A meter with 0.4 kW of noise, 0.5 K step, 6 kW load:** 5.69 against 3.54 to 5.44 kWh in four hours, with no higher set-point. Without noise both use 5.69 there: this is item 4, which the noise broke up on main. `Carry: R13-HOTFIX-LIVE-1`

The other side of item 5, from the same 780 cells:

| highest set-point | main | this change |
|---|---|---|
| lower than the other's | 24 cells | 208 cells |
| 50 or more | 220 cells | 152 cells |
| 55, the ceiling | 26 cells | 9 cells |

The design of round 13 owns what is left.

## Dropped on the way

- **A step under the water, with a 0.5 kW threshold.** It brought the draw nearer the plan but made pumps stop: in the same attack grid 1586 starts against main's 1070, and 40 cells with over two starts more in one hour.
- **A rule that read a stop from two minutes without a draw.** It was needed only for that step.
- **Two more signs of a stop:** a draw under 0.8 of the lowest seen changed no row; water that falls 1 K in 3 minutes brought the climb back from a cold start (3.43 to 8.75 kWh).

Kept: the 8 minutes before a higher value. Without them the reporting house, mild, 1 K step, uses 38.99 kWh instead of 34.69.

## Mutation proof

The 18 checks of "R13-HOTFIX-LIVE-1" in `tests/features_actuation.py` hold the law. Three mutants of the new lines:

- `FeedbackRun.placed` returns the rounded value always (main's rounding): 12 of 18 red, among them "the reporting house (1 K step and sensor, stops 5 K over, hysteresis not read) with its sensor 0.8 K over the pump's: three hours stay at 46 (was 55)".
- A stop on a kept value is not recorded: 2 red, "a stop on a kept value is kept with its instant at the first pass without a draw" and "a pump that stops 0.5 K over its set-point ... stops once on a kept value and not again that day".
- The 8 minutes never end: 2 red.

On main's code the same plant reaches 55 in the first case. On `9e06b7bb`, the previous shape, the stop case gives 5 and 4 starts (0.5 and 1 K step) against 1 where the hysteresis is read; here 2 and 2.

## Null control

On a 0.1 K step, and on any step where the hysteresis read leaves no room, the writes are main's. `tests/features.py` pins main's set-points cell for cell. Its one stated exception is a flow unit that heats on a step planned at 0 kW, which is never written higher than main.

- the block: `python3 tests/features_actuation.py`
- one case: `python3 dev/audit/harnesses/r13_setpoint_climb.py plan=0.5 step=1 sensor=1 stop_k=5 start_k=2 lift=5 hyst=0 low=0.5 pmin=0.5 load=8 hours=3 bias=0.8`, and `--tree` for another checkout
- no budget raised: `python3 tests/structure.py`

One existing check is narrowed: the 0.5 K step check in `tests/features.py` (one start) now runs with the pump's hysteresis of 0.5 K read. A new one beside it allows one more start without it.

Run on this head's code: the 18 checks above and `tests/structure.py`, green. `tests/features_actuation.py` in full is still running. The rest of the gate runs on GitHub.

## Architecture score

Being measured on this head; the result replaces this line. `tests/structure.py` passes with no budget raised.

## Root cause

Process state (c): the process was followed and did not give the intended result. `1397b4ebcb` came with closed-loop checks, but all but one ran on a 0.1 K step, and that one asked for a single start and a falling speed, not for a draw near the plan. Countermeasure: the houses grid stays as a harness, and the actuation tests run eight of its houses, with and without the hysteresis.

## Unpinned sites

The pin run over the 32 new sites is not through. Its pins follow as one commit on this head, and its result replaces this line.

## Red checks

`mutation` is expected red until the pin commit lands. None other is known.

## Forward-carry

`dev/programme/rosters/wave-r13-groups.json` on `handoff/audit-r13-roster`, group `R13-HOTFIX-LIVE-1`: the six items under "Known and carried", for the designed change of this law.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
