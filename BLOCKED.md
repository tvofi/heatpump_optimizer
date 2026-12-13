Question: may R11-D12-TWOZONE-LEARNER-P2 raise class_excess_loc by 22, module_excess_loc by 23 and seam_cut_total by 1 (tests/structure_budgets.json)? No payment that improves the code was found (listed below). CLAUDE.md rule 2 requires the owner's confirmation before the branch is pushed, so nothing went to handoff/r11-d12-twozone-learner-p2 and no body was pushed. The alternative ruling: route the whole delta to a group that can pay for it.

Seat fixer-r11-d12-twozone-learner-p2, base 2757ee47d5, code at this ref's parent 15b2439986.

Refusing command: `python3 tests/structure.py` at 15b2439986, last lines:
    FAIL class_excess_loc 16781 > 16759 (+22)
    FAIL module_excess_loc 21620 > 21597 (+23)
    FAIL seam_cut_total 416 > 415 (+1)
    3 STRUCTURE BUDGET(S) BREACHED

## What the code does (tests/features_model.py: ALL 190 FEATURE CHECKS (MODEL SEAM) PASSED at 15b2439986)
1. Carry 0 at the base, measured with `lower_floor_no_indoor.py` (indoor_no_lower arm). house_scale reads 1.0099 / 0.9937 / 0.9815 at P = 1.15 / 1.29 / 1.43 over 96 cycles. At 384 cycles it reads 1.0000 / 0.9999, so #4252's carry removed the drift. What remains is a setup transient. `_last_house_sample` is not persisted, so every setup reopens the carry on the room stand-in: 0.9085 / 0.8904 / 0.9278 / 0.9815 / 0.9990 at 12 / 24 / 48 / 96 / 192 cycles (P = 1.43). The null control, the indoor arm (lower sensor), reads 1.0000 at 12 / 24 / 48 cycles. Fix: `ThermalModel.lower_zone_at_rest` solves `_two_zone_rates`'s lower-zone rate for zero (the rate is affine in that zone, so two evaluations are exact and no second copy of the balance is written). `_closed_carrying_lower_zone` opens the interval there until a replay has carried it, tracked in `fabric_learning.LOWER_ZONE_CARRIED`, a per-coordinator WeakSet. At the head the finder's harness reads 1.0000 at 24 and 96 cycles at all three powers.
2. A sibling instance, not dispositioned correctly by #4252. `_propagated_slab` replayed from the cycle's state, whose lower zone is the stand-in. With a power entity and no oracle slab (`dev/audit/harnesses/twozone_lower_carry.py --cycles 192 --no-oracle-slab --power-entity`) the base reads no_lower house_scale 0.9005, slab 26.397 against a true 27.347; the lower arm reads 1.0000. The head reads 1.0002, slab 27.414. Fix: the slab replay opens at the interval's opening lower zone, the one the learners replay from. With the slab line reverted, the new check reads 0.9006 and fails.
3. The D12 matrix rows are in tests/features_model.py: the carry matrix at a setup, the slab-opening matrix, and closed loops with and without the oracle slab. The companion harness gains `--restart-every`, `--warmup-from`, `--no-oracle-slab` and `--power-entity`.

## Payments considered (none taken)
- Dead code: none. A word count over tracked files listed 3 names in thermal_model.py and coordinator.py at 2 occurrences or fewer, and all 3 are read. No production def has 1 or fewer references.
- A coordinator flag cost coordinator_attrs +1, coordinator_multiassigned_attrs +1 and max_class_loc +3. It was replaced by the fabric_learning side table, the owner of the carry. Three coordinator attributes have zero reads (`_unsub_*`), but all are read by name at coordinator.py's unload loop.
- Recognising an un-carried opening by its lower zone equalling the room: refuted. The baseline is snapshotted before the cycle's last-resort write, and the check went red at 0.8904.
- Spent prose in ThermalModel: 2 lines (the wind and rain comments in effective_heat_loss_coefficient).
- Joining multi-line statements in ThermalModel: about 45 lines available. Not taken, because fixer.md step 17 refuses moving a metric by a change that does not improve the code.
- seam_cut_total +1 is the learning seam's xattr 94 -> 95, from handing the interval's opening to the slab replay. Moving that into the `_propagated_slab` helper left it at +1.

## Measured, outside this group's seam (for routing; not built)
The slab first-seed transient confounds the house learner on every unsensed-slab install. One zone, power entity, no floor return (scratch variant of the companion harness with `--one-zone`): house_scale 0.8838 at 24 cycles and 0.9948 at 192, against truth 1.0. On two zones with no lower sensor, the head reads 0.8234 at 24 cycles, and 0.7888 with a restart every 48 cycles (base 0.7942). The harness's restart does not restore slab_keep. The cause: the slab's last-resort seed (room + 1 K, `slab_keep.async_first_seed`) starts about 2.8 K cold, and the house replay reads it. That is the slab-seed seam (#4239's), and an instance of class N-confounded-learner (#3760). Carry: pending orchestrator ruling: a new group for the slab first-seed seam.

Carry 1 (#3760): the sweep and probe scripts are not reachable. handoff/audit-r11-register is gone, and neither sweep_N_confounded_learner.py nor probe_N_unobserved_dhw.py is in any fetched ref; the round-11 write-up is in the tree. This group's in-seam instance from the issue's list, `_async_learn_lower_floor_loss` via `_interval_measured_heat_kw` on an unobserved DHW interval: `_interval_space_power` returns None on an unplanned charge (#3760's own guard) or on a dwell that saw hot water, so no fabric interval closes and both learners skip. No tank thermometer is residue, since the charge is unobservable.
