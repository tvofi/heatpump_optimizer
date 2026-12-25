# Input for fix-r12-class-close-product-p2: the loop work of the no-plan repair

No code is written for this. The counts are the solver-half seat's, `tests/cycle_lane.py`, `winter/1z/space`; the sums are mine, and I did not run the script.

| calls per cycle | count |
|---|---|
| main's recorded limit | 12,932 |
| tree without the repair | 12,382 |
| publication before the pump's write (`solve_gate.async_publish_solved`) | 4,800 |
| publication before the what-if (`solve_gate.async_what_if`, its `await publish()`) | 3,840 |
| sum | 21,022 |
| measured with the repair | 21,007 |

**Does the first publication alone fit the old record? No.** Without the what-if's publication it is about 17,180, 33 % over. For the label with 22,397 against 13,606 only the total is known (13,213 without the repair); its split was not measured.

## What gets under the old limit

The payload is built three times in a cycle with a what-if: before the write, before the what-if, at the end. It has to be built about once.

- The publication before the write is the repair and stays: a solved plan is published before a pump write or another solve can hold it.
- The one before the what-if shows what the cycle's later steps changed (accuracy, learning, the advisor). It is wanted only when a what-if really runs. On most turns none may be due; `async_what_if` cannot see that today, because the fuse advisor and the price tile decide it inside their own steps.
- The cycle's end rebuilds the whole payload. Reusing the first one with only the changed parts replaced is where the rest of the saving is; which keys those are has not been established.

## Must keep passing

`tests/features_plan.py`, section "R12 hotfix: a finished plan is published before anything else solves" (9 checks). With the old re-run inside `async_run_optimization` restored, that section hangs instead of failing: run it with a time limit.

## Carried here by the coordinator, same function

The what-if now stops when the next cycle is due. On a slow machine a price tile can need longer than the interval (33 minutes against 15 on one install), so it may never finish and is computed for nothing each cycle. An unfinished what-if must be remembered: not tried again before a long pause (a day), or not at all where the last solve's time says it cannot fit, and the price tiles then say why.
