Fix review: merge 1a9285d3d9af805f185e58afab0afbb2e6dfa2af

bus-nonce: 7d5696067d151154605866a9171e7e60
pending-ci: gate

Carried from a12036a4 (`probe/pre-4908-a12036a4-local`). This head is one merge: a12036a4 with 0437a8e4, which is #4845 at 60257e50 plus main 29be5a78 and holds #4907 and #4855. "Here" and "this head" in the sections on the change mean 5d8cfe4d, where it was read.

## The merge

- This pull request's changed lines under `custom_components/` are byte for byte those at a12036a4. So the outlet clamp, the coupling and #4859's plant laws stand as read.
- 44 of 46 files carry exactly the lines read before (`ev/own_diff.txt`). The other two are `tests/features_model.py`, by one blank line, and `tests/structure_budgets.json`.
- `tests/features_model.py` was resolved by hand. Every line either side added is in it, and it has nothing from neither side but a blank line and a brace. Six lines of one side are absent because the other side edited them, each seen in the diffs: the reader set `_tr_buf_readers`, the 45 C buffer beside the 60 C wood tank, its expected 60 C, `_kb_st`, and the `hybrid_owns_dhw` row and its label.
- `tests/structure.py` passes at this head. It measures `class_excess_loc` 16169 and `module_excess_loc` 21315, the sums the ledger driver wrote (`ev/structure.txt`).
- The group's own section of `tests/features_model.py` passes 19 of 19 at this head, on top of the stack.
- It merges cleanly with main 29be5a78.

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

- Note: body: `## Head` names an older head and one line says runs are in progress; both are to be brought to this head. Carry: dismissed: the body is updated at the push
- Note: budgets: `class_excess_loc` 16169 and `module_excess_loc` 21315, both below #4845 and main. Carry: dismissed: nothing raised
- Note: merge-order: this head contains #4907, #4855 and #4845 and merges after them. Carry: #4845
- Note: merge-order: a12036a4 conflicts with #4871 at 1d8f7cf7 in `optimizer.py`; whichever lands second merges main in, and its verdict is read again there. Carry: #4871
- Note: speed: `tests / replay`, which is not required, was red at a12036a4: `install-away` read `loop_cpu_ratio` 0.2724 over 0.2503. Twelve other jobs of 23 to 24 December on runners of that speed read 0.228 to 0.243. On the synthetic fixture the counted loop-thread calls move by 0.16 % from 3333c944 to this head, so no added work shows there. The count for `install-away` itself is still running. Carry: dismissed: a speed reading does not hold this pull request; a rise the count confirms gets its own follow-up

## Not run

- `tests/features_model.py` as a whole ran at 5d8cfe4d on a Mac: 437 of 438. The failure is the physics oracle subprocess, whose one failing check fails with the same numbers on main b669484a there. The Linux result is owed.
- `tests/class_ratchet.py`: two attempts at 35745f0f ended at the time limit.
- `tests/features_plan.py`, `tests/features.py`, `tests/entities.py`, `tests/stress.py`, the closures, the mutation proofs, the golden drift run and the architecture score, at this head or at 5d8cfe4d. pending-ci
