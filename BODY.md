With "Follow the planned power on the measured draw" on and a flow set-point in whole degrees, a low-power run climbed far above its plan. The law rounded every target up onto the entity's step. On a step coarser than its 0.3 K depth a target under the water lands back on it or over it, so the pump was never asked for less and the written set-point followed the supply up.

On such a step the loop now keeps its own last value of the run, or takes the step under the water where that value is not under it. How deep it may go:

- **The pump's heating start hysteresis is read:** that hysteresis less 0.5 K. Nothing, and the old rounding, where it is no larger than the step or 1 K.
- **It is not read:** 1 K. One stop on such a value puts the old rounding back for 24 hours, over a restart too.

A higher value waits until it has been wanted for 8 minutes, unless the draw is over 0.3 kW under the plan. The first three minutes of a run and steps of 0.3 K or finer are written as before.

Two neighbours are repaired too. An unavailable set-point entity no longer moves the learned sensor offset (1.0 K in 20 minutes before, 0 now). And heating that runs on a step with 0 kW of planned heating keeps the last value a planned level gave; it went to the ceiling (the second effect of #5079; the rest of that issue stays open).

Closes #5064

## Head

`37189b668be2f4740db09331922e66b3302cb4f9`

## Mutation proof

The 18 checks of "R13-HOTFIX-LIVE-1" in `tests/features_actuation.py` hold the law. 52 hand mutants of the new lines are all killed, among them the old rounding, the depth, the day after a stop, the two minutes that make a stop, the 8 minutes, the hard limits and the outage condition.

With the line that puts the value under the water taken out of `FeedbackRun.placed`, 12 of the 18 go red:

- #5064: on a step of 0.1, 0.5, 1 or 2 K a draw well over the plan is written under the water, and one under the plan over it
- #5064: a pump over its plan keeps the loop's last value and the water does not pull it up, as deep as its hysteresis of 5 K less 0.5, then the step under the water; 0.4 kW under its plan it 
- #5064: the target rounds up as before where the hysteresis read is no larger than the step or a whole-degree sensor, on a run's first write and in the three minutes of a start; 10% over the 
- #5064: a higher value on a coarse step is written once it has been wanted for eight minutes in a row, or at once where the draw is over 0.3 kW under the plan; where the law writes the releas
- #5064: with the hysteresis not read a target stands at most 1 K under the water, else it rounds up; and for a day after a stop on one, not before and not after, it always rounds up
- #5064: neither a step under the water nor a held value passes a controller cut, its low limit, the gate or the high limit, and one stopped at the water is no low target
- #5064: the side is the pump's own reading's, the sensor's moved by the learned offset, and so is the depth
- #5064 closed loop, plan 0.5 kW, whole-degree step and sensor: two hours' mean draw stays under 0.95 kW and the set-point does not climb (was 3.3 kW and 55), nor from a cold start at 33 (was 
- #5064 closed loop: a minute of 0 kW on the meter, which is no stop of the set-point's, brings no climb back
- #5064 closed loop: over eight houses, steps, sensors and histories the law never uses more energy, never starts more often and never writes higher than the released version, and saves over 2
- #5064 closed loop: nor with the hysteresis not read where the pump stops 2 K or more over the set-point; the reporting house (1 K step and sensor, 5 K, sensor right or 0.8 K over) draws unde
- #5064 closed loop: a sensor 0.8 K over the pump's own is still corrected on a whole-degree step: three hours draw under 1 kW (1.8 when a coarse step taught the offset nothing)
-  18 FEATURES BLOCK FAILED

## Null control

On the unmodified tree the closed loop (0.5 kW plan, 1 K step and sensor, sensor 0.5 K over the pump's own) reaches 55 °C and means 3.3 kW over two hours. A held supply reading and a 0.1 K step do not climb there.

`tests/features.py` pins main's set-points cell for cell. Its one stated exception is now a flow unit that heats on a step planned at 0 kW, which is never written higher than main.

## Figures

All from a model, `_sc_loop` in `tests/plants.py`: a pump, its water, a supply sensor and the production arbiter. No real pump was used.

The reporting house: 1 K step and sensors, the pump stops 5 K over, no hysteresis read, 0.5 kW planned.

| sensor offset | this change, first hour | main | v11.3.2 | this change, 3 h | main, 3 h | writes an hour, this change and main |
|---|---|---|---|---|---|---|
| 0 | 0.59 kWh | 1.75 | 3.33 | 1.65 kWh | 5.70 | 12 and 1 |
| 0.8 K | 1.22 kWh | 3.68 | 3.76 | 2.31 kWh | 8.37 | 8 and 11 |

The issue gives 0.89 to 0.93 kWh for the law of v11.3.2. That was not reproduced on this plant, where v11.3.2 climbs too.

9216 houses, two hours each, against main: steps 0.1 to 2 K, sensors 0.1 and 1 K, offsets -0.5 to 1.4 K, stops 0.5 to 8 K over the set-point, minimum 0.5 and 1 kW, plans 0 to 3 kW, each after heating, hot water, a stop, a restart and a meter at 0 kW for 1 and 6 minutes.

| | hysteresis not read, stops at 2 K or more (6912) | not read, stops at 0.5 K (2304) | read, 2 K or more | read, 0.5 K |
|---|---|---|---|---|
| more energy than main | 12 | 108 | 6 | 12 |
| one more start | 2 | 711 | 0 | 1 |
| two or more more starts | 0 | 103, at most 7 | 0 | 0 |
| at the ceiling where main is not | 6 | 17 | 0 | 0 |
| energy in all, this change and main, kWh | 27518 and 30570 | 9574 and 10093 | 26853 and 30570 | 10096 and 10093 |

- reporting house: `python3 dev/audit/harnesses/r13_setpoint_climb.py plan=0.5 step=1 sensor=1 stop_k=5 start_k=2 lift=5 hyst=0 low=0.5 pmin=0.5 load=8 hours=1`, with `bias=0.8`, `hours=3` and `--tree`
- houses: `python3 dev/audit/harnesses/r13_setpoint_climb.py --grid houses --out base.json --tree DIR`, then `--unread=0 --out here.json --against base.json`
- the block: `python3 tests/features_actuation.py`
- no budget raised: `python3 tests/structure.py`

What the reviewer should weigh:

- **14 of the 6912 cells break a rule without the hysteresis.** Six: a stop the set-point did not cause, on a 0.5 K step, after which the old rounding settles a step higher (5.07 kWh against 3.87, 55 °C against 53). Six: a meter at 0 kW for 6 minutes with the sensor 0.5 K under (4.45 against 3.68 kWh); these also break it with the hysteresis read. Two: a 2 K step on a pump that stops at exactly 2 K, one start more. The broken cells come and go with the length of the wait on raises: in a sample of 745 cells 0 at 3 minutes, 3 at 5, 3 at 7, 0 at 8, 2 at 10 and 0 at 12.
- **A pump that stops 0.5 K over its set-point can start and stop more often without the entity.** One stop is this law's; the ones after it come from main's rounding, which cycles on such a pump once it has stopped. `docs/configuration.md` says so and names the setting that avoids it.
- **A step as coarse as the pump's hysteresis is not repaired** where that hysteresis is read.
- **One existing check is narrowed.** The 0.5 K step check in `tests/features.py` (one start) now runs with the pump's hysteresis of 0.5 K read. A new one beside it allows one more start without it.

## Architecture score

dS +0.0000 NULL: no metric rises.

## Root cause

Process state (c): the process was followed and did not give the intended result. `1397b4ebcb` came with closed-loop checks, but all but one ran on a 0.1 K step, and that one asked for a single start and a falling speed, not for a draw near the plan. Countermeasure: the houses grid stays as a harness, and the actuation tests run eight of its houses, with and without the hysteresis.

## Unpinned sites

The pin run over the 48 new sites is not through yet; its result replaces this line.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
