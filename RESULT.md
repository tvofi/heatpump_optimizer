Design ready: 368d98a2775affd38e235b8c4cc511418edd40be
R13-SAVING-HOUSE, second round: a design that may be built. Note `design.md` on refs/heads/design/r13-saving-house, scripts and outputs in its `harness/`. Prototype: refs/heads/design/r13-saving-house-wip 851de85b61ac415d7f384e60689f89af6e1ebe50. SEK; "off" is shown less true.

1. **Second heat source.** The step is told the source that ran (`hybrid_source.ran`, from the snapshot its fuel is booked on). Whole update cycle, a day: one zone off -26.1, now +1.4; two zones -32.9, now -0.1. Fixed schedule, 30 days: -976 and -1045, now +0.4 and -0.7. Availability not read: its heat stays in the real house, as a fire's does, and the month states no saving, as today. `harness/test_second_source.py` fails on round 1's prototype, one zone and two, and passes now.
2. **Saving shown too large.** Two simple rules do better. A room that loses over 0.3 K more than foreseen in an interval, in the warmer house, keeps that loss. And a room that answers quicker than its model (one learned number per room) does so in both houses. 239 shown for 166 is now 190; April 28 for -40 is -46. A plain thermostat still reads 0 in the reviewer's house, at most 1.4 % of the bill over 16 kinds.
   The straight form of "share what does not depend on warmth" was tried: -184 to +29 in January, -170 in April. Eight rules are tabled side by side, with wrong mass, slow wall and windows in a house heated ahead.
3. **Notes.** Written valve: -23 a month, now +0.4 (one zone) and -0.6 (two). Combi store, run for the first time: -4.2 to +4.3 on a true 364 to 416.
4. **Which side it errs on: high,** at worst 49 on a true 166 with the COP right, 62 on 125 where the pump gives a quarter more than learned. Lowest -199 on 1151, where it gives a fifth less. The sentence for `docs/dashboard-card.md` is in the note.
5. **Basis:** one step to 8 with R13-SEAM-OBJECTIVE, in one release; whichever lands second leaves the 8.

Today's row is nearer the truth in two places, where its errors cancel: the solver's eight days (+5, +4; now +8, +5) and the two-floor independent week (-3.9 a day; now +5.9).

Open:
- The COP is what is left of the excess. Carry: R13-COP-LEARNER
- An open month scales "heat left in the house" to a whole month. Carry: R13-HONEST-SAVING
- Not run: a restart through the real store, a detected fire in the whole cycle, windows at cycles other than 30 minutes, the scoped gate, the changed test expectations on this prototype. Carry: R13-SAVING-HOUSE
- `class_excess_loc`, `max_class_loc` and `coord_footprint` (dS -0.0014) are over and to be paid, no raise asked. Carry: R13-SAVING-HOUSE
