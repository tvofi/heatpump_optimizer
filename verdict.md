Design review: approve d1b3d1c2fcffb1d4bbb3fce051118c80d7e82d2d

Round 2, a delta review of ad67aa85..d1b3d1c2 against the two revise points and the order in 2b7ab13f. The rest of the note stands as reviewed there. Readings: `ev/readings.txt`, taken here on main d46b45d3 and on that tree with the new SPIKE.patch.

## The points

1. **Hot water question: resolved.** The page suggests what the model runs, and `dhw_enabled` is written only when that answer changes. A house with no hot water that changes only its heated area, or only its wood furnace, went from no hot water to a planned tank on main; on the spike it stays without. Answering yes now stores it. A house with a tank keeps it, and one stored off stays off. The rule now names the building values as its one exception, which is what the page's help text promises.
2. **Other source on Reconfigure: resolved.** The unused source's stored field is shown on the source's own page, optional and pre-filled. In all three directions a field left alone is kept and a cleared one is removed, and the stored keys and the identity are those main gives. After clearing, the identity equals that of a fresh setup. A fresh setup never shows the field.
3. **Order: as ruled.** R12-SEAM-config-validation goes first and this group starts from main after it merges. The checks and tests that move are named one by one. The two functions and the tests named exist in that fixer's snapshot 04a33592; it is not a handoff, and the note says to read the merged diff again before dispatch.

Both tests the note adds can fail: the hot-water one on main today, and the Reconfigure one on the first revision's carry.

No decision is open. The fixer is dispatched only after R12-SEAM-config-validation has merged and the note has been checked against its merged diff.

## Notes for the fixer

- The unpaid spike now costs more: `class_excess_loc` +14 and `module_excess_loc` +23, against +8 and +17. The payment is still unmeasured, so measure it first. Carry: R12-SEAM-config-flow-input (item dr-4)
- Items dr-2, dr-3 and dr-5 of 2b7ab13f are unchanged, and the note takes them over for the fixer. Carry: R12-SEAM-config-flow-input (item dr-6)
