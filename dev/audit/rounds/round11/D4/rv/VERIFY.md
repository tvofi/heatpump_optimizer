# RV-D4 verify, round 11 schema re-intake (main c6e70c0b9ca71d907797db0bc0810bc0f5a48e22, baseline 92d38ecb640bd462f2e19c0814d0f0b7df1ee692)

Environment: Claude Code cloud container, 4 vCPU, playwright 1.63.0 with Chromium rev 1243 from /opt/pw-browsers (the finder used 1.65.0 / rev 1254). Both harnesses copied into the baseline worktree from main, because the baseline has no dev/audit/rounds/round11/D4/s1.

**D4-s1-02 — fixed-at-main, vote verify, low.** The finder's m1_tooltip.mjs at main gives tip_spill_renders=0 of 72 (null 0, load1 1.59). At 375/fine fitWhy now drops both `.tt-reason` and `.tt-shared` (tooltip 132.7 px in a 189.3 px chart). Commit 123db89390 (2026-11-19) made that change after the baseline. At the baseline the same harness gives 4 of 72, max 8.6 px: all de × 375/fine, over both themes and both motion settings. en and sv fit at 177.9 px here, against the finder's 12 renders / 20.6 px. The likely cause is the different Chromium build and fonts. The finder's perturbation takes the baseline from 4 to 0; at main it cannot move from 0. My V2 harness moves a real mouse over every shared step (en): main 0 of 24, baseline 0 of 24. Reverting the fix at main in memory brings back 4 of 24 at 3.9 px, all 375/fine, so main's 0 comes from the fix. The same reversion fails two UX-1 checks in tests/card.mjs, so the suite now guards it. Attack results:
- Contention: none; this is a geometry count.
- Grid: the 4 renders are one tooltip repeated over theme and motion.
- Null control: present and passing.
- Reach: the production pointer-move path in a real browser.
- Severity: low (a transient overlap on hover).

**D4-s1-04 — not-reproduced as stated, vote weaken, low.** The finder's m1_slots.mjs gives the same result at main and at the baseline (slotHitExtents is unchanged between them): slot_under_floor=45, slot_wcag_fail=0, slot_min_px=41, over 1476 slot-hit rects. The finder recorded 147 / 99 / 17.7 px over 2700 rects. Every one of my 45 is a dhw target 41.0–41.2 px wide under the 44 px coarse floor. Nothing is under 24 px, and 768/1280 count 0. The finder's perturbation takes 45 to 0 at both trees, so the boxed-in mechanism is real. The magnitude is not. The finder's run held 3.3 slot-hits per render against 1.8 here, so their plan payload had more slot runs. Here plan_view.py's payload is the same under all four BLAS kernel classes (md5 83cfa42e), so a kernel difference does not explain the gap; the judge should re-take the number with the finder's payload. My V2 harness (two states, en, all widths × pointers) gives 2 of 66 under the floor, both 41 px coarse dhw targets, 0 WCAG failures, 0 at 768/1280, and 0 under the perturbation. Attack results:
- Grid: the 45 are one boxed-in target repeated over 15 states × 3 languages.
- Null control: 768 and 1280 give 0.
- Reach: real.
- Severity: medium is not earned here. No target is under the WCAG 24 px floor, the spacing exception holds, and the shortfall is 3 px under the coarse extra. tests/card_browser.mjs:1338-1341 exempts the boxed-in case by rule, so the F1-versus-rule question is a design call.
