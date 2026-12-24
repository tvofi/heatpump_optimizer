Design review: approve 78359e6f99eb15b8c45f1fbd36a3d6d74a04d687

- **Reviewed:** `refs/heads/design/r12-nzone-physics-reconcile`, amendment 1 only: b41ce49608..78359e6f99, `design.md`, 9 lines added and 25 removed. The approval of b41ce49608 (`design-verdict/r12-nzone-physics-r2` a1f56321c9) stands for the rest; I did not review it again.
- **Against:** the ruling of 2026-12-24 (03:46Z, mandate 7995383668): `adjoint_q_gradients`, `allocate_group_heat_qp` and `StepOperators.step_matrices` are not built, the first caller builds them, and everything else of the approved design stands.

## Checked

1. The amendment says that, in its header and in Section 3. `StepOperators` keeps its eight fields, unchanged, and has no method.
2. Nothing still counts on the three: they appear only in the amendment's own statement. The test `step_matrices(...) match` is gone from the PHYSICS row, the finite-difference test and the `lam[n]` mutant from the SOLVER row, the hooks from the ownership table, and item `dr2-3` is withdrawn. No budget line named them.
3. Round 13 item 1 now builds whatever gradient or allocation function it calls.
4. The SOLVER design (d0490521c1) names none of them as existing. It argues for leaving them out.

## Notes

- Note: one changed line is not in the ruling. In the `after` table of Section 7, `R12-NZONE-SOLVER` waits on `R12-SEAM-solver-tank-credit` instead of `R12-SEAM-money-settlement`. That is the plan move d3822d50, approved separately at `plan-verdict/r12-nzone-amend`. It does not touch what the PHYSICS fixer builds. If the plan move is not taken, this row goes back. Carry: R12-NZONE-SOLVER
- Note: the SOLVER design says in its Section 4 that both functions "land in Round 13 with their caller" and that it departs from the umbrella. After this amendment they are owed to no round and it no longer departs. Correct both sentences at its next revision. Carry: R12-NZONE-SOLVER
