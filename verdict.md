Design review: approve 3466373da4e0465232ab7413748b2c2adc4f78be

Approved as a stop. No fixer is dispatched on this note (design.md section 0). The approval covers the stop and its routing, and the shape held for an unblock (sections 2-6). It does not cover a build.

Read at base 69c36b44489d7f647ab64725fc361f0b33a6f4a2. Nothing was rerun; the figures are the designer's, and each names its enumerator (`## Figures`, including the spike).

1. Owning seam (step 1): the citations resolve at the base.
   - dev/audit/harnesses/cop_duty_floor.py:201-213: `ClosedLoop.ask` passes no limits.
   - cop_duty_floor.py:464: the `closed_h*_x672` rows.
   - optimizer.py:557-570: `_run_bounds` re-pins through `_apply_pins_to_bounds`.
   - optimizer.py:569, :600 and :5640 are the pin sites, and :4597 and :4924 are the caps.
   - optimizer.py:4607 states that comfort is "soft".
   - coordinator.py:4935 (`_commanded_power`), :5276 (the fold), :6167 and :11071 (the two `SolveLimits(` sites).
   - accuracy.py:969 (`ScaleDither.levels`) and :1334 (`MeasuredCop.owed_scale`).
   accuracy.py keeps one owner, and optimizer.py reads an optional field. The note adds no write path into another module's state.
2. Shape against the finding (step 2): the stop is sound. Finding c25b53cc is "the re-priced install learns nothing". Its closed twin `closed_h3_true_0.8_x672` reads 624/672 at 0.800, so the scale is learned without A. A built on that row would change plan steps with no reproducing finding behind it, which is `product-tradeoff-regression` by this contract.
   The probe's pending verdict alone does not reopen the finding. `ScaleProbe.reset` (accuracy.py, reset) clears the probe while the window's evidence governs. Per the note's spike, that evidence reads `follows` on 1059 of 1312 reads, so no fold waits on the probe.
3. Sibling sites (step 3): E1-E3 cover every reader of the dither, the pin sites and the solve sites. Nothing is missed for the held shape.
4. Evidence plan (step 4): there is no failing test at the base, and the note names that as the stop. The four nulls each move under their perturbation. Null 1 collapses the band, and null 3 is the self-setting pump.
5. Consistency (step 5): optimizer.py is touched at the base by open heads #3907, #4014 and #4037. All three are named in section 7, and I found no other open head on optimizer.py.
   `design/r11-outside-cop-source` and #4013 touch only coordinator.py hunks that this note does not read. No open design ref claims the accuracy seam.
6. Cost (step 6): the note makes no build at L. The held shape touches three files, which fits L once it is unblocked.

Open decisions, each named here, with no fixer dispatched before its ruling is quoted on a later verdict:
- decision: owner. Choose an unblock. Either (1) a closed fixture whose production-plan asks stay inside `FOLLOW_ASK_SPAN` and stay unlearned at the base, built as the failing test; or (2) a ruling that the probe's verdict itself must leave pending, with an ASK_FOLLOWS latch as the acceptance.
- decision: owner. The 2026-11-21 ruling that option A rests on is not in dev/programme/RULINGS.md at the base: pending owner confirmation.

Notes for the fixer:
- Open head #4044 (fix/r11-outside-duty-ledger-kept) also touches coordinator.py and is not in section 7. Re-read it with #3907 and #4013 when §3 is re-cut. Carry: R11-RECUT-cop-ask-band (item dr-ask-1)
- An unblock-1 fixture must state why its asks stay inside the span under a production plan on a heat-led install, not only in the harness. Otherwise it reproduces the open-loop drive that §0 shows to be the finding's cause. Carry: R11-RECUT-cop-ask-band (item dr-ask-2)
