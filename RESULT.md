Fix review: merge aa24efccfdfe6ebc84bedca15d3d89e182d42c05

Round 4: the difference from 25537fa7 only. Simulated pump control and real solves, no real pump, all trees on one machine. Nothing blocks. Round 3's N1 is settled. Harnesses are the reviewer's, in `ev/`.

## 1. N1 again

Minutes the control has the pump on after 17:15, where the plan is idle from 17:15:

| Why idle | Entered | Merge base | 25537fa7 | Here |
|---|---|---|---|---|
| Main fuse 25 A, one phase, house 5.7 kW | 17:14 | 0 | 9 | **0** |
| Off window | 17:10 / 17:14 | 0 / 0 | 5 / 9 | **0 / 0** |
| Off window, shortest run 15 | 17:14 | 0 | 14 | **0** |
| Off window, no hot-water window, tank 38 °C | 17:12 | 0 | 7 | **0** |
| Hand-set off | 17:10 / 17:14 | 0 / 0 | 5 / 9 | **0 / 0** |
| Shortest run 0; hand-set on to 17:30, minutes after 17:30 (nulls) | 17:14 | 0 | 0 | 0 |

With no limit the charge still runs its 10 minutes (`ev/quiet.py`, `ev/fuse.py`, `ev/pins.py`).

## 2. Limits and orders not driven before (`ev/limits.py`, `ev/limits2.py`)

Charge of 4 kW entered 17:14, house needs no heating, 9 minutes carried without a limit.

| Limit or order | 25537fa7 | Here |
|---|---|---|
| One phase 25 A, house 3.0 / 4.2 kW | 9 min at 4 kW | 9 min at 2.75 / 1.55 kW |
| One phase 25 A, house 4.8 to 5.6 kW (room under the pump's 1 kW floor) | 9 min at 4 kW | 0 |
| Two phases 16 A, house 5.0 / 7.3 kW | 9 min at 4 kW | 9 min at 2.36 kW / 0 |
| Three phases 16 A, house 8.0 / 11.0 kW | 9 min at 4 kW | 9 min at 3.04 kW / 0 |
| Silent window, cap in force 3 kW, charge planned at 3 kW | 9 min at 3 kW | 9 min at 3 kW |
| Hot water blocked 17:16, with and without a new plan | 9 min | off at once |
| Everything blocked, mode off, hot water off in the settings with a new plan | off at once | off at once |
| Boost alone, switched off 17:16 | off at once | off at once |
| Boost over a planned charge, switched off 17:17 | charge ends after its 10 min | the same |

A safe mode or a latched pump fault was not driven: the difference does not touch them.

## 3. New harm

- **#5079, first hot water in minutes**, shortest run 10: solves of 18 s, cold at minute 2 and 13: base 16 and 6, here 6 and 11. Solves of 5 min: base 65 and 55, here 5 and 1. All 12 rows, shortest run 0, 10 and 15, equal 25537fa7.
- **#5065**: 8-minute solves with a 9.13 A fuse: 18 min under 45 °C, 20.9 K min, 4 starts, the same as 25537fa7 and the merge base. Solves of 18 s, with and without the fuse: every printed figure equal to both.
- Compressor stops in the floor-held house: 7 and 14 in the two sets, no minute booked under the floor, as at 25537fa7.
- **A fuse limit that comes and goes** at each new plan can start an ended charge again inside its 10 minutes. New plan every 1, 2 and 5 min: 4, 2 and 1 extra starts, where 25537fa7 and the merge base have none. A charge the plan itself holds does the same on the merge base and here (6, 3 and 1). With one new plan at 17:15 and the next 30 minutes later, the default interval, there was none. See the first note.

## 4. Where the reason comes from

One place. `forced_off_steps` is moved out of the planner and both the plan and the room use it; the floor comes from the planner's own `run_levels`, the caps from the solve's own array. A person's block is read where the control reads it. No second rule was found.

## 5. Tests

Eleven wrong values: ten in `ev/mut4.py`, and the stamp in `optimizer.py` removed. Ten fail `guard_pins.py` or the new check in `features_plan.py` (run up to the last `_ml_` check). One survives, see the second note.

Merges clean with main 371bff4f1b40, buffer-rate 9ab077303b3c, emitter-jump 51faa806ace7, floor-reason 788116a2e0b9 and setpoint-climb 37189b668be2.

## Notes

- Note: behaviour: a charge that a limit or a block ended goes on again if the limit is gone before the 10 minutes are over. Hot water blocked at 17:16 and released at 17:18 gives runs of 2 and 6 minutes. An ended charge should stay ended.
  Carry: #5079
- Note: test: passing `False` instead of `dhw_blocked` to `room_kw` in `optimizer.py` fails no check run here. The function's own test covers the argument, not the call.
  Carry: #5079
- Note: round 3's record: at 25537fa7 two gate scripts failed on the review machine under heavy load, which round 3 did not say. `entities.py`: the release ZIP check, which fails the same way on the merge base there. `stress.py`: one scenario read as far cheaper than recorded (winter/tariff+cycle, 60.8x against 229.2x); the merge base passed. That one is not explained. The gate was not repeated at this head, so the fixer's run of `stress.py` has to show it passing.
  Carry: #5079
