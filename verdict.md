Fix review: merge 4566a0cc5117a90418fb386bff93552df0409589

pending-ci: gate

Tank credit's last head. A delta on 10f56f57 (verdict 1cc6a8c3), which carries on from 7bb1af11 (25ddafa2). Read: `git diff 10f56f57 4566a0cc`, production and tests, and the body at f6b936d5.

- **The limit is 3.8, and is called what it is.** Comment and body say it is a backstop, past what the measured houses spend, and credit it with no time. In the slow house it stops nothing: 67 builds, 166,650 tank steps and 3,023 evaluations, the same with the limit taken away. One check still pins it: with no limit that check fails (ev/section-checks.txt).
- **My notes on 10f56f57 are in the comment.** The plan does not depend on the machine's speed, and the count is of everything the solve made before the repair.
- **`_beside_key`** keys a kept room-heat search by the flux and the requirement that `_at_exo` binds. It says what the inline tuple said before, and has its own check.
- **Five stand-ins of a multi-start now carry `evaluations`**, which the real result has.
- **The ten checks of the group's section that concern this part pass** on this head.
- **What a long solve does to a running house, checked against the code.** The body is right now. One sentence was wrong and is corrected: the old plan keeps steering step by step while a new solve runs, because the minute tick (`pump_arbiter.supply_tick`) asks about the lock, the mode and a stale plan, never about a running solve. The worker process, the three fallbacks on a thread without a time limit, the single re-run, the kill at 1800 s and the repair notice at the third failure are as the body says. That the next interval counts from the end of the cycle is Home Assistant's own rule and was not read in this repository.

**Notes**
- **A known weakness, stated in the body:** house 16 ships an objective of 187.6 where a plan of 138.7 exists that also serves the hot water. The loss is 0.07 C of room heat; the bill is no higher. Both trees have the weakness, and given the same 28 room-heat plans this head shipped the better plan each time. Carry: R12-SEAM-solver-objective
- **Time.** At 3.8 most of what the limit saved is given back: about 37 s is projected for house 3. By the orchestrator's decision this lands in batch D, and no release is stamped until every house reads 30 s or less with lockstep in the batch, on the same kind of machine. Carry: R12-SEAM-solver-objective
- **Three cloud results are owed and named in the body:** the table at this head, the rows where 3.8 stops something, and the suites. `features_plan.py` has not run whole on this code: on 10f56f57's family it stopped at a stand-in. A red there is not covered by this verdict. Carry: dismissed: pending in the body, and part of the gate
- **In the join with lockstep** only the runs that are kept may be counted, or the limit moves. Carry: R12-NZONE-SOLVER

Not run: any test file as a whole, the goldens, `tests/structure.py`, the mutants, the cloud table.
