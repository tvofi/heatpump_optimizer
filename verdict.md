Plan review: approve d3822d506570862dfdcc4b0d38113efe5ba74b65

- **Reviewed:** `refs/heads/handoff/audit-r12-plan-nzone-amend`, one commit on 61dfc5f71a: 9 files, ADRS.md, an appended PLAN.md entry, and `nzone-amend/`.
- **Against:** the ruling of 2026-12-24 (mandate 7995383668): the three uncalled N-zone functions are not built, and the boundary is as in b41ce49608 without `step_matrices` and its test.

## The ruling

- ADR-R12-033 and ADR-R12-036, the PLAN.md entry and both N-zone briefs say it, in the same words as the design amendment 78359e6f99. The PHYSICS brief builds from that commit.
- PLAN.md's older Stage-B contract 2 still names the gradient. The new entry says that part is superseded and that the entry is right where the two differ.

## What goes beyond the ruling

The move also makes a new group, R12-SEAM-solver-tank-credit (ADR-R12-052), and lets NZONE-SOLVER wait on it instead of on SEAM-money-settlement. **Approving this move accepts both.** I checked:

- The roster operations, against roster 6bf9db9edc as it stands now: each of the three `set-after` lists differs from the live one only by the new group, and for NZONE-SOLVER by the settlement edge it replaces. Every other name in them exists.
- The five carries it moves exist in the roster.
- The six functions ADR-R12-052 names in `optimizer.py` exist on main.
- The table in the ADR follows from `ev/tank_pricing.txt`: of 18 cells, 8 are above zero at the cap's COP, 2 at the end temperature's and 0 at the span's; the largest are +1.904, +0.741 and -0.534.
- The group's brief makes the fixer show the other direction, that a paying price spread still charges the tank, and stop if it does not.

Not checked by me: I did not run `tank_pricing.py` or `tools/plan/replan.py`, so the readings and the projection are the author's. That no settlement issue touches `_settlement_schedule` is also the author's reading.

## Notes

- Note: the span price reads below zero in every cell, so it may credit stored heat too little; the ADR says so itself. The fixer's priced-day check decides. Carry: R12-SEAM-solver-tank-credit
- Note: if the held state leaves the new group, the settlement edge of NZONE-SOLVER must come back, as the entry says. Carry: R12-SEAM-solver-tank-credit
- Note: PLAN.json, the roster copy and the objective check were not run again, because an unmerged plan move rewrites the same files. Fold this entry in when that one lands. Carry: R12-P3-REPLAN
