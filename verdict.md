Fix review: merge 39aa1f390602e6e5540bc6e2ac4917821837a937

pending-ci: gate

Tank credit's last head, tests only on 4566a0cc (verdict 29eefde5): `git diff 4566a0cc 39aa1f39` touches `tests/features.py` and `tests/features_model.py`, nothing under `custom_components/`. The body was read at 784a37c7.

- **The red in `features.py` is explained.** "combi flux exchange null control" wanted the store more than 1 K short with no exchange round. At the batch's head that was met by a repair round that made the plan worse; the best round ships now. The shipped plan of that day is the same on both trees.
- **The new control measures the exchange itself.** It solves the day with the serving arm off, once with no exchange round and once with the usual ones. Run alone on 72bbd506 and on this head: 28.13 K short without the exchange, 0.79 K above the requirement with it, the same on both, and both checks pass; the day ships one and the same plan (ev/exchange-control.txt). The companion check on the shipped plan is unchanged.
- **The planner stand-in in `features_model.py`** now carries `builds`, which the real planner has.

From the verdict on 4566a0cc, unchanged because the production code is the same:

- **The limit is 3.8, and is called what it is.** Comment and body say it is a backstop, past what the measured houses spend, and credit it with no time. In the slow house it stops nothing: 67 builds, 166,650 tank steps and 3,023 evaluations, the same with the limit taken away. One check still pins it: with no limit that check fails (ev/section-checks.txt).
- **My notes on 10f56f57 are in the comment.** The plan does not depend on the machine's speed, and the count is of everything the solve made before the repair.
- **`_beside_key`** keys a kept room-heat search by the flux and the requirement that `_at_exo` binds. It says what the inline tuple said before, and has its own check.
- **Five stand-ins of a multi-start now carry `evaluations`**, which the real result has.
- **The ten checks of the group's section that concern this part pass**, run at 4566a0cc.
- **What a long solve does to a running house, checked against the code.** The body is right now. One sentence was wrong and is corrected: the old plan keeps steering step by step while a new solve runs, because the minute tick (`pump_arbiter.supply_tick`) asks about the lock, the mode and a stale plan, never about a running solve. The worker process, the three fallbacks on a thread without a time limit, the single re-run, the kill at 1800 s and the repair notice at the third failure are as the body says. That the next interval counts from the end of the cycle is Home Assistant's own rule and was not read in this repository.

**Notes**
- **A known weakness, stated in the body:** house 16 ships an objective of 187.6 where a plan of 138.7 exists that also serves the hot water. The loss is 0.07 C of room heat; the bill is no higher. Both trees have the weakness, and given the same 28 room-heat plans this head shipped the better plan each time. Carry: R12-SEAM-solver-objective
- **Time.** At 3.8 most of what the limit saved is given back: about 37 s is projected for house 3. By the orchestrator's decision this lands in batch D, and no release is stamped until every house reads 30 s or less with lockstep in the batch, on the same kind of machine. Carry: R12-SEAM-solver-objective
- **Published solve time.** `solve_time_ms` is stamped when the shipped sub-solve ended. The best repair round ships now, so rounds after it are no longer in the published figure. Carry: R12-SEAM-solver-objective
- **Three cloud results are owed and named in the body:** the table at this head, the rows where 3.8 stops something, and the suites. `features_plan.py` has not run whole on this code: on 10f56f57's family it stopped at a stand-in. A red there is not covered by this verdict. Carry: dismissed: pending in the body, and part of the gate
- **In the join with lockstep** only the runs that are kept may be counted, or the limit moves. Carry: R12-NZONE-SOLVER

Not run: any test file as a whole, the goldens, `tests/structure.py`, the mutants, the cloud table.
