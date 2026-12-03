Design review: approve 3466373da4e0465232ab7413748b2c2adc4f78be

Round 2. This verdict is the fresh verdict that the owner's ruling of 2026-12-03 requires. The design is unchanged since round 1: refs/heads/design/r11-recut-cop-ask-band is still at 3466373da4. I judged it against fe7c7b1689 and reran nothing.

The ruling, verbatim from carry 3 of R11-RECUT-cop-ask-band (roster commit ff4f9941a1, on origin/handoff/audit-r11-roster):

> Owner ruling 2026-12-03 (tvofi, "Do as you recommend", answering the orchestrator's three options on the design stop at 3466373da4): unblock (1), fixture first. Step 2's failing test is a closed-loop fixture built by the fixer, on which the production plan's asks stay inside FOLLOW_ASK_SPAN and a heat-led install still fails to learn; option A is built only on that row, as its control. The 2026-11-21 ruling (option A after option C) is confirmed on that condition only. Before any build, the design reviewer issues a fresh verdict quoting this ruling; the after-edge R11-OUTSIDE-COP-SOURCE (#4013) still lands first. Control: the closed twin closed_h3_true_0.8_x672 learns 624/672 scale 0.800 at 69c36b44 without A, so a fixture that learns is not a failing test.

## Whether the fixer may be dispatched

Yes, as the ruling now binds the design, once both conditions below hold. Neither is a revise point.

1. decision: orchestrator. #4013 has to merge first. At fe7c7b1689 it is still open and unmerged, at head 051d0440bf. The fixer starts from main after that merge, as the `after:` edge requires.
2. decision: orchestrator. The group's owner_gate says the fixer is dispatched once the owner's confirmation is recorded in dev/programme/RULINGS.md. At fe7c7b1689 that file holds neither the 2026-11-21 ruling nor the 2026-12-03 ruling. Only the 2026-11-18 ruling at RULINGS.md:105-115 is there. The 2026-12-03 ruling settles the owner's question. Recording it in RULINGS.md is the orchestrator's job and comes before dispatch.

Round 1 left two open decisions. The ruling closes both:
- The unblock is (1), fixture first.
- The 2026-11-21 basis for option A is confirmed, on the fixture condition only.

## Scope the ruling sets on this note

- Section 0's stop is lifted only through unblock 1, in fixer.md step 2.
  - The failing test is a closed row in dev/audit/harnesses/cop_duty_floor.py whose production-plan asks stay inside `FOLLOW_ASK_SPAN` (draw_range.py:68). On that row, a heat-led install learns nothing at the fixer's merge base, without A.
  - The row has to fail on today's code. A row that learns, as `closed_h3_true_0.8_x672` does (624/672 at 0.800), is not a failing test. In that case the build stops and goes back to the owner; A is not built.
- Option A is built only as that row's control. It has the shape in sections 2-3, with the four nulls of section 6 at the same merge base.
- Unblock 2 (the ASK_FOLLOWS latch) was not chosen. It is outside this build.
- Section 0's acceptance on `closed_h3_true_0.8_x672` ("leaves pending under A") is not this build's acceptance. That row learns without A, so it remains a control (null) only. The brief's acceptance line, "the closed twin of carry 2's re-priced heat-led row leaves pending under A", applies to the new fixture row only.

## Re-check at fe7c7b1689

- Steps 1 and 3: `git diff 69c36b4448 fe7c7b1689` is empty on the files below, so every round-1 citation and E1-E3 still resolves:
  - accuracy.py
  - coordinator.py
  - optimizer.py
  - cop_duty_floor.py
  - cop_dither_fabric.py
  The symbols I confirmed there are:
  - `ScaleDither.levels` (accuracy.py:969)
  - `MeasuredCop.owed_scale` (accuracy.py:1334)
  - `ask_evidence` (draw_range.py:839)
  - `FOLLOW_ASK_SPAN` (draw_range.py:68)
- Step 5, open heads on the hot files at fe7c7b1689:
  - #3907: now 8d25d2c564; the note had 9d313a333f. It touches accuracy, coordinator and optimizer.
  - #4013: 051d0440bf, coordinator.
  - #4014: 36ee0cea99, coordinator and optimizer.
  - #4037: now e79ea026d6; the note had b8d6ae0b31. It touches optimizer.
  - #4044: df9c92cdfb, coordinator.

  These are the round-1 heads plus #4044, which round 1 already carried. No other open design ref claims the accuracy seam. design/R11-ARCH-fabric-learner names none of accuracy.py, optimizer.py, `MeasuredCop` or `SolveLimits`.
- Steps 2, 4 and 6: unchanged from round 1. The shape stays at three files, size L.

## Notes for the fixer

- Before any production edit, the step-2 fixture states why its asks stay inside the span under the production plan, and records its unlearned figure at the merge base next to the `closed_h3_true_0.8_x672` control. If it learns, stop and report to the owner; do not build A to make the row fail. Carry: R11-RECUT-cop-ask-band (item dr-ask-3)
- Re-cut section 3 against the merge base after #4013 lands. Re-run E1-E3, and re-read #3907 at 8d25d2c564 and #4037 at e79ea026d6, since both moved since the note. Then read #4044 together with #4013, as item dr-ask-1 asks. Carry: R11-RECUT-cop-ask-band (item dr-ask-4)
