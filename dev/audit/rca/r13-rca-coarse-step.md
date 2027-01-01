# r13-rca-coarse-step: the power loop rounds its set-point up (#5064)

**Cause.** `pump_arbiter._feedback_running` passes its own target as the lower limit of the rounding (`_bounded(..., lo=rec.w_c)`). The value then goes up to the entity's next step. The target may lie at most 0.3 K under the supply (`FEEDBACK_DOWN_K`), so on a step coarser than 0.3 K it lands on the supply or over it, and a pump over its plan is never asked for less.
**Process state.** (c).
**Countermeasure.** None new. The fix brought the closed-loop check; the rest is R13-SEAM-POWER-LOOP's, and the grid is R13-SEAM-WRITE-DOOR's. One line for D16's brief is proposed.

Probe scripts and logs named here are on `refs/heads/probe/pre-t-rca-r13-hotfixes`, folder `probes/`.

## Reproduction

`python3 dev/audit/harnesses/r13_setpoint_climb.py --tree <tree> plan=0.5 step=1 sensor=1 bias=0.8 stop_k=5 start_k=2 lift=5 low=0.5 pmin=0.5 load=8 hours=3 hyst=2`

| tree | step 1 K: first hour, mean | step 0.1 K, sensor 0.1, hysteresis not read: first hour, mean |
|---|---|---|
| v11.3.2 | 3.76 kWh, 2.79 kW | 3.76 kWh, 2.79 kW |
| v11.3.3 | 3.68 kWh, 2.79 kW | 1.76 kWh, 1.04 kW |
| v12.0.0 | 3.68 kWh, 2.79 kW | 1.76 kWh, 1.04 kW |
| fix, 4989674191 | 2.11 kWh, 2.05 kW | 1.76 kWh, 1.04 kW |

**Null control.** On the 0.1 K step the fix and v12.0.0 are equal. **The defect still fires at the fix where no start hysteresis is read** (`hyst=0`: 3.68 kWh, as v12.0.0). #5792 says so; it is a limit of the repair, not of the reproduction.

## Which change brought it

The rounding came with `1397b4ebcb` (#4972, first in v11.3.3). **That #4972 made houses worse is not confirmed here.** On 240 cells of the harness's `houses` grid, two hours each:

| entity step | cells | kWh v11.3.2 | kWh v11.3.3 | kWh fix | cells where v11.3.3 uses more than v11.3.2 |
|---|---|---|---|---|---|
| 0.1 K | 57 | 282.7 | 199.6 | 199.6 | 2 |
| 0.5 K | 57 | 289.9 | 254.5 | 232.3 | 1 |
| 1 K | 55 | 283.0 | 273.6 | 248.6 | 3 |
| 2 K | 71 | 347.1 | 326.9 | 326.9 | 2 |

The law before it, from #3405 (v7.1.11), also ran far over a low plan in this plant, for a cause this analysis did not trace. The issue gives 0.89 to 0.93 kWh for v11.3.2's law; its plant is not this one, and the difference was not resolved. What holds: #4972's gain is 83 kWh at 0.1 K and 9 kWh at 1 K, because the rounding takes it away.

## Process state: (c)

D16 was in force. Its step 4 asks that "under a pump model with an integrating speed loop and a start hysteresis, measured power and started runs equal the plan's", with the cell "`partial`, the water set-point (3405)". #4972 brought checks of its own. Its diff of `features_actuation.py` and `features.py` names `step=0.1` 12 times, `step=0.5` 9 times and `step=1` never. The harness of #3405 also defaults to 0.1. An entity that states no step is taken as 1 K (`inputs.DEFAULT_SETPOINT_STEP`), so the untested value is the product's own default.

Not (a), since closed-loop checks existed. Not (b), since D16 names no entity step to cover.

Found by: a live installation, and by the round's D16 finder (D16-s2-71) on its own. Owner: D16. Its step 4 lacks the entity's step as an axis.

## Reach

Every `_bounded` and `on_step` call in the package was read. Gate writes and the valve round down, which is their safe side. `_heating_floor_c` and the start lift round up on purpose, to stay above the gate. The loop was the one place where "up" works against the direction asked for. What is left on a coarse step is the same loop without a hysteresis, listed in #5792.

## Cost test

Unit: minutes of wall-clock per release. The defect was open 19.6 h from report to fix. Its chance is one escape in the 82 releases since the loop exists (v7.1.11 to v12.0.0), an estimate from one event: 19.6 h / 82 = 14 min. One house over three hours costs 1.7 s, so eight houses in about 42 runs a release (21 merges between v11.3.3 and v11.3.4, each on its branch and on `main`) cost 9.7 min. The shipped check pays, narrowly. A second detector on top would not.
