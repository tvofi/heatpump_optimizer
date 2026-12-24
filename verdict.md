Fix review: merge 33b5aef4a5f59c4789d22f2b5dbbe62073a31f55

pending-ci: gate

R12-SEAM-actuation-lifecycle, stacked on batch C at 18316ac1 and actuation-release-F at 15307de9 (its own verdict: probe/pre-actuation-release-f-15307de9-local). Reviewed here: the join c1df0f88, the merge 8708dda4 and the group's one commit 33b5aef4.

**What was checked**

- #4464: `lost` is stored beside `owned` and read each cycle. A switch that reads off ends its record; one that reads on is owned again and turned off once. The repair goes in both cases, also after a restart. A repeated loss gives one record and one repair, and the save comes after the repair is up. With no hot-water timestamp nothing is saved, as before.
- #4485: the duty-switch record is read once; a failed or newer document leaves the file untouched and the weekly snapshot empty-handed, so a restore cannot replace the good record. A cancelled read is still tried again.
- #3796, the fee notices: an inactive layer audits `None`, reads no fee entity and answers empty. `_price_series` is the only caller of the vector, and its result for an inactive layer is the empty array it was before.
- The version warning latches on hass and is released by a read that lands; the room history, which reads each cycle, tells it once.
- Each changed older check follows the behaviour the issue asks for; none was loosened to pass.

**Run here at this head**

- `tests/features_dhw.py`: 81 of 81. `tests/features_inputs.py`: exit 0.
- Own mutants of `disinfection.py`, one at a time against `tests/features_dhw.py`: owning again a switch that reads off, never owning one that reads on, not reading the lost ones, not storing them. All four go red (2, 10, 13 and 17 lines). `ev/results.txt`.
- All 10084 mutation rows of the tree still find their pinned line.

**Not run here:** entities.py, features.py, features_plan.py, finite_boundary.py, solar_alignment.py, structure.py, the goldens and the mutation lane.

**Notes, none blocking**

1. With no disinfection switch configured, a lost one is published as a failing input for as long as it has no state ("entity not found"), so a switch deleted from Home Assistant stays an input problem for good. Before this change that ended after the half hour. With another switch configured it does not show, because that reading replaces it. Measured in `ev/results.txt`. The repair already tells the user; the lost reading should stay out of the input health. Carry: R12-CLASS-CLOSE-PRODUCT
2. The join with batch D conflicts in `tests/features_inputs.py` only, where both add a section at the end; both sections stay. The join with batch C's current head is clean. Carry: dismissed: the batch builder resolves it at the join
3. A repair raised by an earlier release has no stored record and stays until the user ignores it; the body says so. Carry: dismissed: stated as a limit, and it could not be cleared before either
4. The red checks the body lists as inherited (the module map, `_apply_split`, the scalar learners' seam, the freeze's two sections) belong to batch C and must be green there before this merges. Carry: dismissed: the body names each and batch C's own gate decides
