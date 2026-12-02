Design review: approve 45c1d559c9799cf5e5d0368da5e907d0fd664e69

Round 2. Reviewed from a detached worktree at 45c1d559c9; the seam read at 95e30c6d40 (optimizer.py, dhw_planner.py and coordinator.py are byte-identical to the note's base 4a08b5f060, `git diff --stat` empty). Change reviewed: `git diff 412c06fafa..45c1d559c9` (design.md, shared_cost.py).

## The round-1 point (cost-unpriced): answered

- design.md:25-32 counts the gated `_optimize_with_dhw` calls per cycle against the tree: first solve at optimizer.py:4658, pin-release at :4697 (up to `_SAFETY_REPAIR_ROUNDS`) plus the abandon solve at :4735, the hold candidate at :4768 (gated on smart_write, store, no pins), cap repair at :5324 (two `solve` calls per round, entered only when `power_caps is not None and throttling`, :4782). Typical 1, hold 2, worst 8 without pins (1+1+6) and 11 with pins (1+3+1+6, the hold excluded by its no-pins gate): each checked against the code.
- design.md:16-21 measures the shared variant per inner solve (shared_cost.py, every stage call timed): 18.7 / 21.0 Pi s, against 13.6 / 14.7 today and 27.6 / 30.4 unshared.
- design.md:34-41 prices today's, fix3-unshared's, fix3-shared's and the chosen shape's cycle totals against B1 = 60 Pi s.
- design.md:45 restricts the branch to the first solve and only where no constraint-changing rung can follow. Both conditions are knowable before that solve: `throttling, power_caps` come from `_build_space_power_caps` at :4597, and the pins are normalised at :4591-4592. The worst branched cycle is first solve plus hold, 35.7 Pi s. The hold rung adopts a candidate only strictly below `result.objective_value` (:4769-4772), so the stated published property (at most each one-descent arm of the first solve) survives it.
- design.md:47 says what the fixer does if the cost fails at the head (first solve ×5 > 30 or hold cycle > 60: ship nothing, `revalidation failed`, back to design for (d)). The figure the choice rests on now exists before handoff.

## Re-checked

- Seam (step 1): one owner, optimizer.py. dhw_planner.py stays a caller (`_dhw_build` re-called per branch). Every writer of `_space_avail` and `_dhw_requirement` (:320, :498, :502, :2079, :4145, :4160, :4593, :5124, :5139, :5865) is covered by the per-branch restore that design.md:79 names.
- Shape (step 2): the reuse at design.md:54 is consistent with `_relaxed_plans` (:237-265). `plans[0]` is the priced (operand) descent and `plans[-1]` the unpriced one, appended only under `start_price > 0` and `_priced_stops`, so `relaxed[:1]` and `relaxed[-1:]` name the right arms. Leaving out the carry-0 gate widening is reasoned (design.md:75).
- Sibling designs (step 5): the open `design/*` notes updated since round 1 that could touch optimizer.py (R11-SEAM-store-cells, R11-SEAM-combi-split, R11-SEAM-learners, r11-outside-cop-source, R11-CARRY-MERGE-TRAIN), together with R11-SEAM-cycle-solve and R11-ARCH-OBJECTIVE, name none of `_co_optimize`, `_better_objective`, `_avoid_priced_switches`, `_relaxed_plans`, `_solve_space`, `_optimize_with_dhw`, the hold candidate or the repair loops. R11-OUTSIDE-HYBRID-SOURCE (4f7c96badd), r11-owner-wood-cost-saving (c7ec348cd4) and R11-DHW-CANDIDATE-STAGE are at the SHAs round 1 read.
- Evidence plan (step 4) and cost (step 6): unchanged in substance from round 1, plus the off-flag bit-identity test on a pinned cell and a throttled-cap cell. One file, no split needed.

## Notes for the fixer (findings, not revise points)

- design.md:100-101: the two new carries name no item id, which is the grammar `carry_audit.py` reads (`Carry: <group> (item <id>)`). Give each an id when you carry them into the body. Carry: R11-SEAM-solver-coopt (item c7a41e09)
- design.md:45: the hold candidate is itself an unbranched solve under different valve targets, so the published property holds against the first solve's arms, not the candidate's. State it that way in the result's documentation and in any test name. Carry: R11-SEAM-solver-coopt (item 3d90b6f2)
- design.md:54: in the operand and unpriced branches, `_solve_space` also reads `res` (the multi-start result) from `_relaxed_plans`, not only the plans. Show which `res` each reuse branch carries (the both call's), and check that its status and `objective_value` do not leak into the branch's score. Carry: R11-SEAM-solver-coopt (item 81e5d2ac)
