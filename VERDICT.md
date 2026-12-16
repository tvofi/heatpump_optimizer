Fix review: merge dfd5e05be5bce59dff1d836bc997bf2e67757324

bus-nonce: 435d851842c40820e541d3b02b9843e8

## Evidence

Round 2. The prior verdict was `Fix review: blocked 8c157394cf40 class-open`. I reviewed the full diff from detached worktrees at head `dfd5e05be5bce59dff1d836bc997bf2e67757324`, merge base `ed8258cbcfa9aec655f749244a0d218d11e0afd2`. The body's head line names this SHA (step 7).

- CI: `merge_train.py classify dfd5e05be5bce59dff1d836bc997bf2e67757324 --pr 4308` printed `GREEN dfd5e05be5bce59dff1d836bc997bf2e67757324 pending: none red: none` (ev/classify.log). The `tests / replay` and `tests / nightly-status` reds in the render-time digest are outside the owed set. The body answers the owed reds from the earlier head (`tests / fast (3.14, 1/4)`, `gate`), and both are repaired at this head.
- Roles: `git diff <base>...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- Merge: `git merge-tree --write-tree origin/main <head>` exited 0 against origin/main `cf6702ac89`, with no conflict.
- VERSION, the manifest, RELEASE_NOTES.md and both claim files are untouched in the three-dot diff. No golden fixture moved, so there is no claim to match (step 4).
- Mutation proof (step 1), my own mutants (ev/mutants_driver.py, ev/mutants_features_model.txt). Every one turns `tests/features_model.py` red (rc=1), restoring the head leaves the tree clean, and the head reads `ALL 223 FEATURE CHECKS (MODEL SEAM) PASSED`:
  - M1: `interval_space_heat_kw` unplanned guard off.
  - M2: `slab_space_split` unplanned term dropped.
  - M3, M4, M5: `_fold_flow_lift` evidence, attribution or floor read from the next plan (each one a revert to the defect).
  - M6: `DELIVERED_RATIO` dropped from `REASON_UNPLANNED_CHARGE`.
  - M7: `_settle_defrost` evidence `unplanned_charge=False`.
  - M8: accuracy sample ignores unplanned.
  - M9: `booked_dhw_share` without the unplanned arm.
  - M10: `pending_unplanned_charge` always False.
  - M11: `_settle_defrost` call drops `unplanned`.
  - M12: diag share computed by the old plan attribution.
- `vacuous_probe.py` (proto/vacuous-probe) at the head: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (9 line revert(s), 0 hand-owed)`.
- Kernels: `cloud-setup.sh --kernels python3 tests/features_model.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- Equivalence checks for the reworded gates, read in the code:
  - `_commanded_power()` returns `sum(_commanded_split())`, and `pending["split"]` is `_commanded_split()` taken when the interval opened. So `split[0] + split[1]` is the closed interval's commanded power.
  - `1 - booked_dhw_share(split)` equals the old `space_share(a.space, a.dhw)` on every non-unplanned split, including the zero-ask split (both give 1.0 under the same 1e-6 threshold). Only the unplanned case changes.
- Class barrier (step 6) re-derived with the body's own rule (ev/census_head.txt): `seams 298 consumers 137 mutators 109 trip 119`, refusals `[]`. The disposition counts 44/13/28/19/194 match the body. The barrier moves under perturbation:
  - Dropping `unplanned_charge=unplanned` from `_settle_defrost` gives `guard-missing: ...._settle_defrost decides on no 'unplanned_charge=unplanned'`.
  - Removing `interval_space_heat_kw`'s guard gives `guard-missing: ...interval_space_heat_kw decides on no 'unplanned_charge'`.
  - The rule returns seams beyond the diff, and the body dispositions each one, so the class is enumerated.
- D12 (step 6): the matrix in the body covers unplanned charge x mode entity x defrost band, plus the floor boundary rows, and I find it adequate. The no-tank-thermometer install takes the null rows. The disclosed behaviour change is that `_fold_flow_lift` folds only on paired intervals and on the closed split, which the matrix rows pin. The mixing-valve throttling gate is unchanged. I accept the two-zone exclusion (the seams read the whole meter and the plan split).
- Structure (step 14): `tests/structure.py` printed `STRUCTURE RATCHET PASSED`. The re-record only lowers budgets: `class_excess_loc` 16588->16585, `max_class_loc` 7488->7487, `module_excess_loc` 21573->21570. No budget was raised. The `tests/features.py` line-count fix moves a comment and leaves its freeze budget untouched. `arch-score` and `budget-raise-gate` are green.
- Step 16: the diff adds no actuator-write refusal. Its gates are on learner folds only.
- `tests/entities.py`: my local full run timed out at 900 s under contention with the mutant and kernel runs (ev/entities_head_tail.txt, rc=124), so I am not claiming its count. For that script I cite CI's green `tests / fast (3.14, 1/4..4/4)` at this head, and I re-ran the census block myself, as above.
- Replay cycle-cost figures in `## Figures`: I did not re-derive them. The check is outside the owed set and its class is carried to `R11-REPLAY-COST-CLASS-RULE`.
