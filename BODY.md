An outlet thermometer that reads 2 K or more low made the program believe that the mixing valve sends cooler water than it does. The learnt curve shift went to about -8 K, the plan got dearer and the rooms colder. In v12.0.0.

Closes #@ISSUE@

With the valve fully open the outlet carries the tank's own water. A thermometer that reads 2 K low shows that water 2 K under the tank, and `ValveCurveShift.observe` took every such gap for a valve that mixes. The curve went down to the tank's present temperature, the plan kept the tank there, and the next reading confirmed it.

An open valve shows the same gap at any tank temperature. A mixing valve holds the outlet, so its gap grows as the tank warms. The gap now proves mixing in two cases:

- the tank stands 2 K over the planned curve, so that curve would itself mix (as before), or
- the gap is 2 K wider than the least gap seen since the start.

One number in memory, `least_gap_k`; nothing is stored and there is no setting. What is learnt once mixing is proven, the limits and the one-hour lapse are as they were.

Two other rules were measured and left out. The first condition alone is simpler, but under the planned curve it does not learn a valve that really is set lower. Correcting every reading by the offset of the open valve needs that offset to be right; here it is only an upper bound, used to judge and never to correct.

## Head

`@HEAD@`

Measured against main at `33fe6194ce6a`.

## Mutation proof

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --spec <revert> --cmd 'python3 tests/guard_pins.py'`, where the spec puts main's line `regulating = outlet <= tank - VALVE_REGULATING_MARGIN_K` back:

```
PROOF revert: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
```

On main's code two of the new checks in `tests/features_model.py` are red: "a probe that reads low behind an open valve never moves the curve by more than its own error" (-15 K after twelve hours for 2, 3 and 5 K low) and "a tank that warms tells a valve set lower from an open one". The third, the null control, is green on both.

`mutant_run.py --diff` with the same command: none of the 8 mutants drawn on the changed lines survives.

## Null control

A right thermometer, and a valve that really sends 6 K cooler water, read the same on main and here to the last printed digit: cost, kWh, coldest room, hours under 20 C and the shift, in three houses. They are the rows "0 K" and "valve -6 K" below. The same held in one zone and in two, and with a valve 3 K lower and a pipe thermometer that lags by half a reading.

The two-zone house has two like floors, so its rooms stay together; which rooms may teach the shift is pinned over every layout in `tests/features_model.py` and is unchanged.

## Figures

`PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r13_outlet_offset.py --loop --house H --off E --true S`, run from the root of each tree: a whole entry over a simulated house, 30 hours, a cycle each half hour, target 21 C. "Cold" is -5 C outdoors with a pump short of power, "mild" +1 C, "hot curve" -5 C with a curve near 40 C and power to spare.

@TABLE@

In mild weather the fault happened to heat a little earlier: 1 Kh less under 20 C for 5 % more money. The repaired house is the house with a right thermometer.

Without `--loop` the harness prints twelve hours of the learner alone for 18 pairs of valve and thermometer. With a thermometer 2, 3 or 5 K low, main ends at -15 K for every valve. Here the shift never goes below the valve's own shift plus the thermometer's error.

Combinations reached: `manual` and `smart_read` valves (both in the checks; other modes return before the changed lines), one and two zones, both outlet slots (the same reading). A house without such a valve, or with zone groups, never gets here.

Budgets: `python3 tests/structure.py` passes with no re-record. No golden file moves.

## Architecture score

Architecture score: dS +0.0000 NULL

## Red checks

`none`

## Root cause

Process state (c): the learner had checks, and they passed. They fed it an exact thermometer, and one pinned the faulty reading itself (outlet 38, tank 40, curve 42 taken as a mixing valve). No check let the tank follow the curve the learner had just moved, and that loop is what turned an error of 2 K into 8. Countermeasure: the new checks close that loop with errors from -5 to +2 K. They take no measurable time in a script the gate already runs.

Three older checks pinned a shift with the tank under the planned curve on a first reading. They are restated with the tank over it: `_r3_vcs` in `tests/features_model.py`, `sh_lo` and `sh_reg_edge` in `tests/guard_pins.py`.

## Known limits

- After a start a valve set lower is learnt only once the tank has warmed by 2 K or stands 2 K over the planned curve. Main learns it at the first reading.
- The thermometer's own error still enters the shift while the valve mixes: 3 K low is learnt as 3 K lower, for at most an hour after the last such reading.
- A single reading with outlet and tank level (a tank thermometer that lags behind a charge) sets the least gap to zero until the next start. The old rule then holds again.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
