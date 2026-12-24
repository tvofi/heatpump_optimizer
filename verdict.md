Fix review: merge 00adb22ce8979fcbc45216b13846088acdfbb644

pending-ci: gate

Reviewed as a delta from 7c4039cb, which I had read as merge with all 12 mutation sites killed: the merge of the stack 1a9285d3 (#4845, #4855, #4907, #4908 and main 29be5a78) and the two commits after it.

## The merge

- One conflict in production, `optimizer.py` `_relaxed_plans`. The stack gave each multi-start a `free_batch`; this change had moved both multi-starts into `_descend`. The resolution passes `free_batch` once, inside `_descend`, so both descents get it. This change's own production patch is otherwise line for line what it was.
- `tests/features_model.py`: the stack's spy on `_lowest_arm` takes the arm alone, as this change's `through` does.
- Structure budgets go down or stay: class_excess_loc 16110, module_excess_loc 21288, methods_over_150 12, in_function_copies 4.
- `tests/features_plan.py`, #4908's outlet check: the comfort ceiling of its cells goes from 21.3 to 21.5 C, so that the arm without an outlet limit still charges past 55 C. The check is about the outlet, its assertions are unchanged.

## Hot water missed on a combi store

With this change the merge ships some plans that miss hot water where the stack alone does not. The defect is older: the stack alone misses it too. Priced breach of the shipped plan, 300 L combi store, no outlet limit, measured by the fixing seat on Haswell, one BLAS thread:

| comfort ceiling | prices 0.1/6.0, stack / merge | prices 0.5/1.5, stack / merge |
|---|---|---|
| 21.2 C | 0 / 5557.8 | 617.7 / 2075.5 |
| 21.3 C | 0 / 1656.9 | 1785.1 / 2113.6 |
| 21.5 C | 0 / 0 | 2412.4 / 138.9 |
| 23 C | 0 / 0 | 2412.4 / 515.9 |

My own run of the merge on another processor (`ev/cell_scan.py`) moves single cells and gives the same picture: 780 against 0 at 21.2 C and 0.1/6.0, and 0 against 667 at 21.3 C and 0.5/1.5. Ruled: this change may merge, and no release carries it without the repair in R12-SEAM-solver-tank-credit.

- Note: the breach above is to be repaired before a release holds this change, by the group R12-SEAM-solver-tank-credit. Carry: dismissed: carried to that group by the pull request body, which I check before signing

## Solve time

Five of those cells, CPU time, two alternating runs (`ev/cell_cost.py`): 6.58 and 7.20 s on the stack, 7.43 and 7.94 s here, about 12 % more. Counted: 12 descents against 10, and 1813 evaluations against 1651.

- Note: minor, it comes from the extra start this change states. Carry: dismissed: stated in the body, and small.

## Read before and unchanged

- Control for the two fixtures that move with the kernel, objective before and after: `capacity_tariff` 72.976330 to 72.637198 on SkylakeX, 72.976330 at both ends on Haswell; `valve_storage_small_tank` 77.910251 to 78.002736 on SkylakeX, 78.010759 at both ends on Haswell. No may-drift entry is made, so a SkylakeX runner shows `tests/env_drift.py` red on these two.
- Note: on SkylakeX, `valve_storage_small_tank` ships 78.002736 though the plan at 77.910251 exists; started from that plan, the solver stays there. The line search ends without a step in both trees. Accepted by ruling. Carry: dismissed: carried to R12-SEAM-solver-tank-credit by the pull request body, which I check before signing
- Note: not run by me: the suites, the golden drift check, stress, and the mutation sites on this merge. The fixing seat reports its suites green and 9 of 12 mutants killed again, 3 still running. Carry: dismissed: owed by the gate, see `pending-ci`.
- Note: the body must state the hot-water table with its processor, why the ceiling moved to 21.5 C, and the release condition. I check it before signing. Carry: dismissed: a condition of the signature, not of the code.
