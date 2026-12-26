# BLOCKED: R12-ONE-ENGINE part 2

The code is whole and measured at 97df6db202d8407eccdf1c917e0003940bc45a38, the parent of this commit. It is not handed off: the brief has the repaired predecessor merged in first, and there is none.

1. R12-SIMPLIFY-P08 is blocked at 9e7ba119 (setup-worse) and its second round has no handoff yet. It changes how zone groups are solved, so the closed plans and followed days here are taken again on its repaired head. Part 1 is approved.
2. Question: does "no setup worse" count a plant that loses more than planned, for this change? As planned: 25 houses, 19 equal, 6 better, none worse, and no followed day worse. At 1.1 times the loss, planned every 30 min, 7 of 9 valved houses are worse (3.7 of 161.6 in the one with three draws). In part that is the old step's error, which happened to keep rooms some mK warmer; in part it is unexplained. BODY.md holds the tables.
   - If it counts, the exact step cannot land alone. The next thing to try is the draw through the valve solved with the step, which the design left explicit.
   - If it does not, only point 1 remains.
3. 32 groups behind a valve solve in 45 s here and in 36 s with the old step. The design review has part 2 wait for R12-ONE-ENGINE-CPU past 30 s.

Next seat: merge the repaired P08 into the parent of this commit, run `r12_exact_zone_step.py run` and `follow` again, and hand off with BODY.md.
