Fix review: merge a12036a4965d6cb2f15d2b089ba67ef10de42259

pending-ci: gate

Carried from 5d8cfe4d (`probe/pre-plant-shape-f-p2-5d8cfe4d-local`), the reviewed handoff of this change. This head adds one automatic merge of main 0ad00ad3, with no hand-resolved line, and this pull request's delivery row. The changed lines are the same in all 45 files (`ev/own_diff.txt`); the row is the only other file. "Here" and "this head" below mean 5d8cfe4d.

Part 2 of R12-SEAM-plant-shape-F. The change was read at f75908e1 with one blocking finding, then the merge of main b669484a at 35745f0f, then this head. No verdict was published at the two earlier heads.

## The blocking finding: resolved

At f75908e1 the outlet clamp counted the pump's whole heat, though with joined tanks a part had already crossed to the wood tank. A buffer over the outlet then paid for the crossing.

- Both twins now hand the crossing to `tank_charge_rate`. It is `None` for a plant without a wood tank, set before the branch in both.
- The pump cools the buffer in 5 of 15 starts, as at the base, where the crossing is larger than the pump's heat. It was 13 of 15 (`ev/measurements.txt`).
- The new joined-tanks checks fail with the fix taken out of either twin (`ev/mutants.txt`). The group's own section of `tests/features_model.py` passes 19 of 19 here.
- Plan and simulation stay together: the batch twin's gradient equals the scalar walk's difference in 40 of 40 cases.

## The merge with main

- #4859's plant laws survive. Every line #4859 and #4878 added to `battery.py`, `dhw_planner.py`, `optimizer.py` and `valve_store.py` is still there. In `thermal_model.py` the import list and `combi_dhw_net_kw` were rewritten; that function keeps main's cold-water floor, `level_kw` and `dt_hours`.
- Null control: 91 of 93 plants without an outlet limit or joined tanks walk bit for bit as on main, scalar and batch. The other two are the floor-area share and the solar orientation on Automatic, which the change intends and the release notes state first. Measured at 35745f0f; the fix after it acts only where an outlet is entered.
- D2-s1-04 is cured on main by `dhw_coil_debit`. The branch's own copy is gone from code and tests, and there is no second clamp.

## Findings from the first reading

- D2-s1-02, D2-s1-03, D2-s2-04 and D17-s1-03: each metric reads fixed at this head on a reviewer-built probe. D2-s2-03 was already cured at the base.
- The sentence in `services.py` about which model reads the zone fields is corrected. Carry: dismissed: resolved at this head

## Notes

- Note: body: the line on the runs at this head still says they are in progress; it is to be replaced when they finish. Carry: dismissed: the author replaces it before the merge
- Note: budgets: both changed entries are below main, `class_excess_loc` 16227 to 16215 and `module_excess_loc` 21371 to 21358. Carry: dismissed: nothing raised
- Note: merge-order: this head conflicts with #4907 at f57c2603 in `tests/features_model.py`; whichever lands second merges main in. Carry: #4907
- Note: merge-order: this head conflicts with #4871 at 1d8f7cf7 in `optimizer.py`; whichever lands second merges main in, and its verdict is read again there. Carry: #4871

## Not run

- `tests/features_model.py` as a whole ran at 5d8cfe4d on a Mac: 437 of 438. The failure is the physics oracle subprocess, whose one failing check fails with the same numbers on main b669484a there. The Linux result is owed.
- `tests/class_ratchet.py`: two attempts at 35745f0f ended at the time limit.
- `tests/structure.py`, `tests/features_plan.py`, `tests/features.py`, `tests/entities.py`, `tests/stress.py`, the closures, the mutation proofs, the golden drift run and the architecture score, at either head. pending-ci

5d8cfe4d merged cleanly with main 78ae7f5d; this head holds main 0ad00ad3.
