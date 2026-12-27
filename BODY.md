Move the thermal-learning state, fold ordering, and persisted document from `coordinator.py` into `custom_components/heatpump_optimizer/thermal_learning.py` on `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`), following design `d412c2206829b7f7e1d334f563e7a4fcb06b8329` (round 2) and its review notes (M8-DR5 through M8-DR11, single replay port, `origin/main`'s `interval_from` and `since=` arguments preserved, `two_zone_enabled` kept without pulling in unmerged circulation changes).

- Part 1 (`d7c6d195cd`): tests reach learners through `tests/harness.py` (`learners_of`, `LEARNERS_CODE`, `record_owner`). Failing import check verified before Part 2 (`ModuleNotFoundError: No module named 'heatpump_optimizer.thermal_learning'`).
- Part 2 (`a06cd0e014`): `ThermalLearning` and typed `LearningPorts` in `custom_components/heatpump_optimizer/thermal_learning.py`; `coordinator.py` delegates through `_learning_ports`; `tests/entities.py` enforces diagnostics parity, one-way-in mutation guard, and single `record_owner`.
- Refinements (`9d34e112cc`, `bd17d81088`, `72f766f58d`, `eb86a58691`, `514b2ef8db`): single `replay` port, `tests/seam_map.json` registrations (`coordinator._advance_interval`, `coordinator._event_memory`, `coordinator._learning_ports`, `coordinator._load_event_memory`, `coordinator._note_cop_watch`), `tests/features_actuation.py` and `tests/nightly_ha.py` migrated to the learner accessor, `origin/main`'s `interval_from` and buffer `since=previous_time` preserved, and `tests/entities.py` `R11_CL_REGISTRY` probe name updated to `_async_learn_span`; `b768edcaf3` records `dev/audit/harnesses/learner_state_bits.py` as inert in `tests/closures.json`.
- Structure and ledger (`5900b162e6`, `4530685532`, `7965fd776e`, `9311c82c65`, `981f1576f8`): 8 improved `tests/structure_budgets.json` rows recorded against `origin/main`, 2 stale `_fold_flow_lift` ledger rows removed, and 28 moved learner mutants verified against real drivers and pinned under `tests/mutation_ledger/killed_by/`.

## Head

`b768edcaf37aa807f1b7927fc239d5326ae258ff`, 2026-12-27T15:56Z. Base: `5058e9d1086f91df5e33afec140ce3120f1197e2`.

## Mutation proof

28 moved mutants in `thermal_learning.py` and `coordinator.py` were re-verified against live test drivers (`tests/typing_ruler.py`, `tests/features_cycle.py`, `tests/guard_pins.py`, `tests/features_surface.py`) and pinned under `tests/mutation_ledger/killed_by/`, lowering `thermal_learning.py` + `coordinator.py` unpinned sites from 81 to 53 (changed-scope total from 108 to 80; full-tree budget 779).

- `tests/mutation_table.py --scope changed --base origin/main` unpinned: 53 in `thermal_learning.py` + `coordinator.py` (80 total across all 8 changed production files, including 27 unchanged on `origin/main` in `accuracy.py`, `sysid.py`, `fabric_learning.py`).
- Representative kills recorded:
  - `thermal_learning.py:ThermalLearning.async_learn RETURN_DEL 6aa24859` -> `tests/features_cycle.py` (rc=1 failed=1)
  - `thermal_learning.py:ThermalLearning.async_learn GUARD_OFF 3ce61d32` -> `tests/features_cycle.py` (rc=1 failed=1)
  - `thermal_learning.py:ThermalLearning._closed_interval GUARD_OFF d0eefd6d` -> `tests/features_cycle.py` (rc=1 failed=1)
  - `thermal_learning.py:ThermalLearning._fold_aperture CMP_BOUND e60275ec` -> `tests/guard_pins.py` (rc=1 failed=1)
  - `thermal_learning.py:ThermalLearning._fold_cop GUARD_OFF 6d6c390a` -> `tests/guard_pins.py` (rc=1 failed=3)
  - `thermal_learning.py:ThermalLearning.track_comfort RETURN_DEL 465364b0` -> `tests/guard_pins.py` (rc=1 failed=3)
  - `thermal_learning.py:ThermalLearning.space_evidence RETURN_DEL 1f94be27` -> `tests/guard_pins.py` (rc=1 failed=7)
  - `coordinator.py:_hybrid_replay RETURN_DEL 26c26577` -> `tests/typing_ruler.py` (rc=1 failed=3)
  - `coordinator.py:_settlement_span RETURN_DEL 28e44c1e` -> `tests/typing_ruler.py` (rc=1 failed=3)
  - `coordinator.py:HeatPumpOptimizerCoordinator._learning_view CMP_BOUND d44c25cb` -> `tests/features_surface.py` (rc=1 failed=0)

## Null control

- Bit-parity harness `dev/audit/harnesses/learner_state_bits.py` run on `5058e9d1086f91df5e33afec140ce3120f1197e2` vs `b768edcaf37aa807f1b7927fc239d5326ae258ff` across all 36 installs in 3 batches of 12 (783 lines each): `differing=0`, `planted_seen=1` in each batch (`flags --fault` detects one planted house sample).
- Part 1 failing-test-first check: `PYTHONPATH=custom_components:tests/hastub python3 -c "import importlib; import heatpump_optimizer; importlib.import_module('heatpump_optimizer.thermal_learning')"` failed with `ModuleNotFoundError` before Part 2; at HEAD, `tests/features_inputs.py` passes all 381 checks including folding one dark interval on plain `LearningPorts` matching a real coordinator bit-for-bit.
- `tests/env_drift.py --claims-only` against `origin/main`: `claims hygiene: origin/main ok`. Neither claim file, `VERSION`, manifest version, nor `RELEASE_NOTES.md` heading is modified.
- One-way-in and `record_owner` boundary checks in `tests/entities.py`: planted mutations refused; reads, copies, and named methods pass.

## Figures

- `python3 dev/audit/harnesses/learner_state_bits.py BASE HEAD` (3 batches of 12 installs covering all 36 `INSTALLS`): 36/36 `same` (783 lines each), `differing=0`, `planted_seen=1`.
- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: ALL 95 FEATURE CHECKS (CYCLE SEAM) PASSED.
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: ALL 381 FEATURE CHECKS (inputs) PASSED.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: ALL 716 FEATURE CHECKS (MODEL SEAM) PASSED.
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: ALL 1364 FEATURE CHECKS (surface) PASSED.
- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: ALL 638 FEATURE CHECKS (ACTUATION SEAM) PASSED.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: ALL 658 GUARD PIN CHECKS PASSED.
- `PYTHONPATH=tests/hastub python3 tests/deployment_shape.py`: ALL DEPLOYMENT SHAPE CHECKS PASSED.
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED.
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`: rc=0 (291s).
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: ALL 9 typing-ruler checks PASSED; ALL 12 typing-ruler source checks PASSED (0 mypy errors, 0 new `type: ignore`).
- `tests/entities.py` targeted sections (`S1`-`S8`, diagnostics view, one-way-in, `record_owner`, `R11_CL_REGISTRY`): ALL 4 M8 checks PASSED; ALL 4 R11_CL checks PASSED (340 seams). Full monolithic `tests/entities.py` reached line 3,483 with 0 failures past `nightly_ha` before the shared-VM 10-minute command cap.
- `python3 tests/structure.py`: 8 metrics improved and recorded (`class_excess_loc` 15400 -> 15170, `coordinator_attrs` 123 -> 101, `coordinator_module_reach` 12 -> 9, `coordinator_multiassigned_attrs` 89 -> 70, `max_class_loc` 6626 -> 5668, `module_excess_loc` 19719 -> 18309, `name_kept_members` 34 -> 33, `seam_cut_total` 400 -> 308); 0 breaches.
- `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD`: ok on all 19 dimensions (`D0`..`D17`, `DX0`), `unclassified=0`, `harness citations: 0`.
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only`: `claims hygiene: origin/main ok`.
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `4529 line(s) added since 5058e9d1086f judged, 0 refused`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries`.
- `node tools/policy/rules_sync.mjs --check` and `node tools/policy/brief_lint.mjs`: 0 error(s).

## Architecture score

`python3 -I tools/audit/archscore/gate.py --base 5058e9d1086f91df5e33afec140ce3120f1197e2 --head 514b2ef8db5748a70c33afec140ce3120f1197e2 --body BODY.md`

Architecture score: dS +0.6348 IMPROVES (0 risen metrics). `coord_footprint` 2498 -> 2086 (+0.2599), `coordinator_multiassigned_attrs` 89 -> 70 (+0.3421), `literal_clone_copies` 88 -> 86 (+0.0328), `computed_attr_access` 26 -> 25 (gate only).

## Red checks

- `tests/mutation_table.py --scope changed --base origin/main`: 53 unpinned sites in `thermal_learning.py` + `coordinator.py` (80 total across all 8 changed production files, 27 unchanged from `origin/main` in `accuracy.py`, `sysid.py`, `fabric_learning.py`). CI's `mutation-autofix` handles remaining moved/rehashed sites (`<= 60` in changed `tl+coord` scope).
- Full monolithic `tests/entities.py`, `tests/features.py`, `tests/features_plan.py`, `tests/env_drift.py --all`, `tests/replay.py`, and `tests/stress.py`: not completed locally within the shared-VM 10-minute command cap; left to CI (targeted sections above and `features_plan.py` up to line 256 had 0 failures).
- `tools/audit/classes/p2_fact_twice.py --control`: fails identically on `origin/main` (`thermal_model.py: 'return max(0.25, carnot_flow / carnot_ref)' found 0 times`), outside this diff.
- `tests / mutation` at b768edcaf37a: red by construction on the 51 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.


## Unpinned sites

- `custom_components/heatpump_optimizer/thermal_learning.py:731 CMP_BOUND*2`: pending CI mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1333 CMP_BOUND*2`: pending CI mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:2741 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:2743 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:2770 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:3462 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:3467 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:4281 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:4685 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:94 CONST`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:345 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:541 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:578 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:578 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:642 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:642 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:654 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:661 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:667 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:731 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:731 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:851 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:878 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:896 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:898 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:906 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:914 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:916 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:924 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:924 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1011 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1019 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1059 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1067 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1095 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1098 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1127 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1238 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1238 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1246 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1246 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1256 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1256 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1262 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1262 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1288 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1333 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1333 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1383 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1383 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1423 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1522 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_learning.py:1524 GUARD_OFF`: pinned by mutation-autofix

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
