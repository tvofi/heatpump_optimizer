Design review: approve ba2e807090f9d403c4aad30f9fc6647e69dd685a

- **Reviewed:** revision 3 as the difference from revision 2 (04128174f12d) and the verdict at 544e81a35a. Measured on main b3809bfe1a, which is newer than the note's 29be5a7849; the spike applies there without conflict. Paths without a directory are under `custom_components/heatpump_optimizer/`.
- **Token count:** not reported by the harness.

## The revise point is closed

- A second command follows an age through results, arguments and attributes. It finds the four sites the last verdict named, and 15 more comparisons. At 29be5a7849 it lists 19 and the first command 57, as the note says.
- Each of the 19 is placed by name: 13 without fault and with a reason, 1 carried to R12-SEAM-inputs-freshness-F, 5 to R12-CLASS-CLOSE-PRODUCT. The sums hold, also 45 + 5 + 1 = 51.
- The note says what neither command sees, and the plain text search is read beside them.
- `proto/step_back.py` gives the note's figures on main, the plan's staleness (91, 151 and 1531 min) and the heat counter among them.

## coordinator.py

Left out as ruled: the spike touches nine files and not that one. D7-s3-05 reads 1 of 4 on the spike and says so; `_fold_away` goes by name to R12-SEAM-inputs-freshness-F.

## Main then spike, at b3809bfe1a

| finding | main | spike |
|---|---|---|
| D1-s2-10, confidence after a 60 min step back | 1.6667 | 1.0 |
| D1-s2-79, summed error, min | 120 | 0 |
| D1-s3-84, booleans kept of two | 2 | 0 |
| D7-s3-05, checks that take a boolean, of 4 | 4 | 1 |
| `allow_on`, set back 0 / 60 min / a day, min | 10 / 70 / 1450 | 10 / 10 / 10 |
| the two experiment clocks, the same, min | 10080 / 10140 / 11520 | 10080 / 0 / 0 |

The null pairs, the numeric text and the numpy scalars read the same at both ends. `tests/structure.py` on the spike has no budget over, and one improved row to record. D14-s3-93 was measured at the last verdict and its code is unchanged; not repeated here. No suite was run in this review.

## Notes for the fixer

- The two commands list more at b3809bfe1a: 59 and 20. New there: `_write_persistent_target` against `NOT_HELD_RETRY_S` (its comment says the wall clock is meant), `_decide` against the same constant, and a second bound in `classify` of `dhw_learning.py`, whose first is already carried. `_is_falling` is a rate, not a window. `_dhw_inlet_c` is gone from the list. Read both again at the build's base and correct the counts. Carry: R12-CLASS-CLOSE-PRODUCT (item m1-counts-at-new-main)
- Whichever of this group and `design/learners-sysid-f` merges second runs both harnesses again; the order is the orchestrator's. Carry: R12-MOVE-M1-INPUT-BOUNDARY (item m1-sysid-f-overlap)
- The four findings without a text stay open carries, named as unbuilt in the body. Carry: R12-MOVE-M1-INPUT-BOUNDARY (item m1-unbuilt-four)
