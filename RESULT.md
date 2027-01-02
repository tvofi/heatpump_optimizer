INCOMPLETE

# Delta review of D16-s2-01 (#5209), stopped: the change moves to v12.1

The reading "merge" of b1d616ff9c is withdrawn. There is a blocker in code at 38e8ece3d670dcb26a6155bd89bf3eff0a321a4c and at the
joined head 6b117bc4d6bab2d1e49d14c79e00610ed807afd7. The patch here is a draft and not fit to build in as it stands: it closes the
blocker's cells, fails two of the three new #5209 checks and opens three wrong minutes in the finder's harness.

## The blocker

`plan_split` no longer cuts the split by a mode marked as the optimizer's (`pump_arbiter.own`), and `barred` compares the step with the
mode the arbiter would write (`_mode_for`), never with the mode the slot shows. A pump that refuses the mode, takes it late, or has a
read-only `sensor` with `options` in the mode slot is sent the frequency of a duty it is not in. v12.0.0 cut by the mode read at the
last cycle.

`stuck_mode.py`, 90 minutes, steps heat, hot water, heat, hot water, hot water, heat; the select shows the mode the pump is in. Each
cell: frequency writes for a duty the pump is not in / minutes they stand / minutes of the step's own duty at another Hz. 0d53f2b9b139
gives the figures of the joined head.

| pump | v12.0.0 | joined head | with the draft patch |
|---|---|---|---|
| takes the mode at once (null) | 0 / 0 / 58 | 0 / 0 / 5 | 0 / 0 / 5 |
| call fails or is ignored for good, pump in heating | 0 / 0 / 5 | 2 / 45 / 5 | 0 / 0 / 5 |
| the same, pump in hot water | 0 / 0 / 0 | 3 / 40 / 0 | 0 / 0 / 0 |
| call fails or is ignored from minute 20 to 50 | 0 / 15 / 35 | 1 / 15 / 5 | 0 / 0 / 5 |
| 1 minute late | 0 / 1 / 55 | 4 / 4 / 5 | 0 / 0 / 5 |
| 3 minutes late | 0 / 4 / 46 | 4 / 16 / 5 | 0 / 0 / 5 |
| 6 minutes late | 0 / 7 / 37 | 4 / 28 / 5 | 0 / 0 / 5 |
| 3 minutes late, a cycle every 10 minutes | 0 / 0 / 36 | 4 / 16 / 5 | 0 / 0 / 5 |

Up to 6 minutes late the joined head has fewer wrong minutes in sum than v12.0.0; for a mode refused for good it has more (50 or 40
against 5 or 0). The probe's "10 min late" cell never changes mode, since each repeated call restarts its delay: read it as "ignored".

`sensor_mode.py`, a read-only enum sensor in the mode slot, same measure:

| house | v12.0.0 | joined head | with the draft patch |
|---|---|---|---|
| the pump keeps to hot water | 1 / 10 / 0 | 3 / 40 / 0 | 0 / 0 / 0 |
| told to stay in heating | 0 / 0 / 5 | 2 / 45 / 5 | 0 / 0 / 5 |
| shared steps | 1 / 10 / 0 | 2 / 25 / 0 | 0 / 0 / 0 |
| idle steps between | 1 / 10 / 0 | 2 / 25 / 0 | 0 / 0 / 0 |
| a full tank | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 |

In this house the cells named "follows its set-points" do not test a pump that follows: the arbiter finds the mode among the sensor's
options, leaves the hot-water set-point at 50, and the modelled pump stays in hot water. A plain sensor without `options` that says
"Heating" is not accepted as a mode; v12.0.0, 0d53f2b9b139 and the joined head give the same figures there.

The body's sentence that a mode the optimizer did not write still blocks as before is false for the read-only sensor.

## The draft patch, `barred_live_mode.patch` (on 6b117bc4d6)

`barred` also answers yes when the mode the slot shows now is the other single duty. My kept-duty cells (`kept_leg.py`, on this ref
at b1d616ff9c) are identical to the joined head's, line by line. The finder's harness is not clean: both heads give 0 wrong minutes,
the patched tree gives

```
CELL plan=tour phase=0 wrong=1/450 min gap=0.03 kWh null_gchv=0 null_no_select=0
CELL plan=tour phase=10 wrong=2/450 min gap=0.07 kWh null_gchv=0 null_no_select=0
RESULT wrong_minutes_control=3 min
RESULT booked_minutes=1410 min
RESULT gap_kwh=0.11 kWh
RESULT null_wrong_minutes=0 min
```

The fixer's seat ran the three new #5209 checks of tests/features_actuation.py on the patched tree: two fail, the null control among
them. Where the pump takes its mode at once, the frequency goes out one minute later at each change of duty (minute 15 to 16, and at the
end of a kept leg 18 to 19, 29 to 30, 10 to 11, 20 to 21): the step tick asks before the arbiter's pass has changed the select, so the
slot still shows the old mode. My "takes the mode at once" cell does not show this; why not is open. The harness's three minutes may be
the same lateness; I have not traced them.

I told the coordinator and the fixer that the patch works, and that a pump taking its mode at once sees no change, before these runs
were in. Both statements were wrong. Not run with the patch: the random houses, any whole suite, mutants.

## Taken on the head's product since b1d616ff9c

- Correction: b1d616ff9c says that a shared step whose action books one duty is no real state outside a sweep. It is one: a block that
  has run out leaves it until the next step or cycle.
- 150 random runs with a space or hot-water block (`rand_block.py`): writes for the other duty v12.0.0 2, 0d53f2b9b139 11, joined head
  0. 1390 minutes of a shared step whose action books one duty, 143 of them with the pump in the other duty: nothing is sent or shown.
  All my random pumps take the mode at once, so none of these runs could show the blocker.
- Two mutants survive the whole of tests/features_actuation.py (run at a205e0a20c34, same product code): `_command_frequency` always
  owes its tail, and `barred` compares the duty instead of the mode. Cells that would stop them: an idle step owes nothing; a held
  disinfection on a select that offers only the combined mode is let through.
- I built every probe named here; the finder's harness is the finder's.

Left: a repair that reads the shown mode without the minute's lateness (for instance only once the arbiter's pass of that step has run, or its mode write was refused or is overdue); the cause of the harness's three minutes; a check with a select that ignores the mode and then takes it; random houses whose pump refuses or lags; the #5209 checks, the finder's harness and the whole suites on a new head.
