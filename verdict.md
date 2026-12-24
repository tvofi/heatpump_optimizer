Fix review: merge 10f56f57567df562aef8e80f97d96e4e5e256ce6

pending-ci: gate

Tank credit's work limit, two commits on batch D's solver join 72bbd506. The verdict on 7bb1af11 (commit 25ddafa2) carries for the rest of the group. Read here: `git diff 72bbd506 10f56f57`, production and tests.

**What it does.** A hot-water build is made once per set of inputs. The greedy planner's tank walk stops at the first short step. Of a cap repair's rounds on a plan the serving arm made, the best ships. No such round starts once the repair has spent 1.5 times the evaluations made before it. The second commit only moves this code into `dhw_charges.py`: I compared the old and new text, and the test block reads the same work on both (45 builds, 136,960 tank steps, 2,303 evaluations).

**The two conditions asked for**
- *No worse hot water in any house.* Holds. In the cloud's table (made on 85896546) no row of 20 cells and 31 houses misses hot water. Houses 17, 22 and 27, which missed before the limit, no longer do.
- *A count, never a clock.* Holds. The limit reads the minimiser's own evaluation counts.

**What I ran**
- 20 combi cells: every plan has the same hash as at 72bbd506 (ev/cells.txt). The cloud reads the same.
- 6 further slow houses, with no limit and with 1.5: the same plan each time. The limit cut the slowest from 27.9 to 12.7 s (ev/slow-houses.txt).
- In all of these the requirement the solver holds afterwards is the shipped plan's, also where an earlier round ships.
- The group's own 10 checks for this part pass. I planted 7 faults, and each turns at least one check red (ev/block-and-faults.txt).
- `ci_ratchet.py`'s 25 architecture rows: one is over, `coordinator_private_reach`, 6 against 2. It reads the same at 72bbd506 and at batch D's work head c74c9d8a, so it is not from here. It must be paid before batch D lands. Carry: R12-CLASS-CLOSE-PRODUCT

**Notes**
- **decision: orchestrator, the time bar.** Six houses are still over twice the base's processor time in the cloud's table: 3 (20.8 s against 14.8), 6 (18.2 / 15.3), 7 (5.4 / 5.2), 17 (6.4 / 5.6), 22 (8.4 / 5.8) and 27 (11.8 / 9.6). All have the 55 C outlet limit. Before the limit the worst were 34.2, 24.3 and 23.6 s. The base is quicker and misses the hot water in each of the six. I do not block on it. Carry: R12-CLASS-CLOSE-PRODUCT
- **1.5 is a fair value, but house 3 sits on its edge.** On my machine its first round ends at 1.25 and the second, which pays, still runs: 108.2 to 98.8. On the cloud's machine that round no longer starts, and the plan is 108.1 where it was 99.6. In the other houses I tried, any round starting past 1.3 made the plan worse. A higher limit would buy back this one house and cost time in the slow ones. Carry: dismissed: a trade in one of 51 rows, stated here and owed in the body
- **The comment says too much.** "The plan does not depend on the machine" is right about speed, not about arithmetic: house 3 differs between two processors. Say "not on the machine's speed". Carry: R12-CLASS-CLOSE-PRODUCT
- **The comparison is with all evaluations of the solve so far**, not only the solve being repaired: a pinned day's earlier solves and a valve schedule's trial solve count too, so the limit is wider there. The comment should say so. Carry: R12-CLASS-CLOSE-PRODUCT
- **The cloud table's red line is not this change, and is still open.** It fails houses 16 and 24, neither with an outlet limit, as worse than the base: 187.6 against 139.9, and 297.2 against 286.8. Both read exactly the same at 72bbd506 and in the table made for 7bb1af11, where nothing marked them and I did not see it. On my machine the head is the better one: 187.6 against 390.4, and 194.0 against 310.8. From ten other starts the base once finds 142 in house 16, the head never less than 187.6 (ev/slow-houses.txt). So these houses have several valleys and the machine decides which one is found; whether the head has lost one in house 16 is not settled. The author has a cloud check of it running. It belongs to the group, not to this delta. Carry: R12-CLASS-CLOSE-PRODUCT
- **The join with the side-by-side descents** must decide which runs are counted, since that change throws some runs away. Otherwise the limit moves, and plans with it. Carry: R12-NZONE-SOLVER

Not run: `tests/features_plan.py` as a whole, `tests/features.py`, `tests/entities.py`, `tests/structure.py`, `tests/stress.py`, the goldens, the mutants, and the cloud table on 10f56f57 itself.
