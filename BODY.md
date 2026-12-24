The starts of a multi-start descend side by side and their gradient batches are evaluated as one. Same plans and same prices. For batch D, on handoff/r12-fix-solver-eval-cost at 2206bc36.

Why. A batch's cost is mostly per call, not per row: seven starts' batches of 97 rows take 13.8 ms in one simulation and 31.5 ms apart. A row does not read the other rows, so its value is the same to the bit.

Why threads and not a plain loop. `scipy.optimize.minimize` does not return between evaluations, and its callback can end a run but not resume it with its history. Stepping a run means calling scipy's private `_lbfgsb.setulb`. Its argument list has changed: scipy 1.18.1 keeps the old list as a comment above the new call. The manifest accepts any scipy from 1.10, so an own loop would be a second copy of the descent per release. Here each start has a thread used as a coroutine: one runs at a time, in a fixed order, and every batch runs in the caller's thread.

Rules it keeps.
- The first start runs alone, because a run that ends on refused heat puts every later start under the supply ceiling's law. A start that a later refusal overtakes runs again under the law. Such a solve makes the evaluations of one start after the other, except where a start other than the first is the one that turns: it then also spends the overtaken runs. None of the 54 stress scenarios does.
- One BLAS limit stands around the whole multi-start. scipy's runs each save and give back the thread count, and runs that overlap gave back each other's.
- An interrupted caller stops every run with an exception no `except Exception` holds, and joins its thread. Threads are daemons. One start uses no thread.
- The 2 ms pause between starts, which lets Home Assistant's loop run, stands each time a run ends beside others.

## Head

c3c7aabb45c962627f9be7728c2287d75ffb5114

The suites and the 54 scenarios ran at c5dff1e8; since then only tests, the ledger, the pragma cap and docs/architecture.md changed.

## Mutation proof

35 mutants by hand over lockstep.py and the changed lines of optimizer.py: 34 red in tests/guard_pins.py, all pins green unmutated. The one that stays green drops the `join` of a run that has ended, which changes when its thread is gone and nothing else.

| code | check in guard_pins.py |
|---|---|
| `run_together`, `_Lane`, `_evaluate`, grouping by objective and arguments | runs side by side share a batch and nothing else |
| `_Lane.stop`, `_Stopped`, the `finally`, the single-work path | runs side by side leave no thread behind: an exit in a batch, an exit set on the solving thread from outside, a run that exits, a third thread that cannot start |
| `run_in_order`, `_turned`, `descend` in `_multi_start_minimize` | the law holds from the first refused end on |
| `_one_blas_thread` around the multi-start | runs side by side hold one BLAS limit |
| `PAUSE_S` and its two places | 1e3d6835 GIL yield between starts, unedited |
| `_ranked_starts` | 9aa50bd3 no usable starting point, and a multi-start keeps every end |

## Null control

All 54 scenarios of tests/stress.py, this head against 2206bc36: evaluations, published price to the last digit and a hash of both schedules identical in 54 of 54. An earlier version of this branch differed in one of them, light_new/winter, 2800 evaluations for 1238, so the comparison can fail; the first start running alone is the cure.

## Figures

One Linux x86_64 box, one BLAS thread. `solve_cpu_ms` over the median reference solve of tests/stress.py, three readings each:

| tree | winter/tariff+cycle (budget 207.3) | winter/tariff+pv+cycle (budget about 212) |
|---|---|---|
| batch B, ac9c9d8b | 294.9 288.3 309.6 | 247.8 251.1 177.6 |
| this head, box otherwise idle | 183.2 170.0 191.9 | 185.4 187.7 204.7 |
| this head, another test running beside it | 188.6 213.2 124.8 | 137.2 193.8 205.9 |

The readings scatter: one of the twelve, taken beside another test, is over its budget; both medians and all six on the idle box are inside. Paired runs, solve against solve in three rounds, put an earlier version of this branch with the same solver at 0.66, 0.67 and 0.74 of batch B's CPU. Evaluations are 2618 in every reading.

Per winter/tariff+cycle solve: 6 threads, 1780 hand-overs between threads (counted at 3820b3da), 884 batches answered by 222 simulations.

Architecture score: dS +0.0000 NULL. Structure ratchet passes; module_excess_loc stands at its budget. The coverage pragma cap falls from 10 to 9, as one mark went with the clause it stood on; no budget is raised.

Suites: features.py 6488 checks, features_plan.py 396, features_model.py 514, features_actuation.py 281, features_dhw.py 34, features_cycle.py 20, guard_pins.py 661, optimality.py 97, backtest.py 25, cycle_lane.py 25, golden.py and env_drift.py with no stale fixture, class_ratchet.py, deployment_shape.py and structure.py pass. entities.py: 7 of 3332 checks are red: three say lockstep.py is in no measured closure (see Red checks), and four are red at the base ff18f69f as well, among them the handover commit this shallow clone cannot read. The full tests/stress.py was not run, and the red history was not read in this box.

Two test harnesses are repaired, not loosened. features.py's census of scalar calls charged every open run and dropped a run's record by equality, which lost a start once runs overlap; it now charges the calling thread's own. Its positive control still counts 642 calls. replay.py's route meter (P10) used thread-local flags, so a solver thread started inside the worker read as the event loop; it now reads the context. All six arms pass on this head and on 2206bc36, and a worker left untagged turns the arm red.

## Red checks

- tests / closures UNDER-SCOPED and tests / fast UNCLASSIFIED, `lockstep.py`: a new module that 38 scripts import through optimizer.py. The closures job measures and adds it; it is not entered by hand.

## Forward-carry

- The solving thread's share of the process's CPU falls from 1.00 to about 0.94, because scipy's own arithmetic runs in the starts' threads. tests/stress.py compares that share with its reference's; the full script was not run here. Carry: R12-CLASS-CLOSE-PRODUCT

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.

Third-party: none
