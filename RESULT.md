Design done: 6183ae2ae68b169a2b6e7ed6ec82ad8caed17fc6

Round 2 of R13-HOT-WATER-WISH, note `design.md` on design/r13-hot-water-wish. The review's six points:

1. Second source, peak guard: proven on hot-water-step f7668c0a8009. 45 C by 19:00: 40.7/37.0 before, 45.1/45.6 now (200/300 l); 1.5 h ahead 45.1/45.0. Same plan, bit for bit, as without source or guard.
2. Own tank, low outlet: proven. New `dhw_reach_c`; the entry refuses 54 C at an outlet of 48 and names 48.0; the plan never pays for more than the reach.
3. Block: the wish no longer releases it; proven through the entry with the tank at 38, 42, 47 C.
4. Manual Off: none of its steps lifted for a wish (own tank); layered and mixed are lifted for the everyday minimum, with or without a wish, as today.
5. A new ask, the dial too, replaces the old one: the action's answer names it (proven); after the dial a notice (designed only).
6. Matrix redone, asked at 07:00 and 17:30, the cold house shown first: 1.5 h ahead 38 of 43 rows cold, 37 met, the large tank at full power reaches 42.9 of 45. At 07:00 only 6 of 42 are cold, all met.
Null: 36 of 36 houses same bits without a wish.

Designed, not proven on the prototype: the notices (missed, replaced by the dial), the expected temperature under a block (today's curve promises 50.2 while the tank is at 37.2), the answer that waits for the new plan (it read the old one), the start line in `met`, the dial turned down, a bare time, the 7 days.
Not covered by the new matrix: disinfection due, no schedule, everything on (warm without a wish). Not measured: the month's peak fee when a wish goes before the guard; structure rows after round 2's lines; the suite, stress, golden lane, a real Home Assistant.
Order of files: the review's (after R13-TIMED-WISH and R13-HOT-WATER-STEP, before R13-HYBRID-SOURCE). No question for the owner.
