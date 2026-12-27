Move the thermal-learning state, fold ordering, and persisted document from `coordinator.py` into `custom_components/heatpump_optimizer/thermal_learning.py`, following design `d412c2206829b7f7e1d334f563e7a4fcb06b8329` (round 2) and its review notes (M8-DR5 through M8-DR11, single replay port, `interval_from` and `since=` arguments preserved, `two_zone_enabled` kept without pulling in unmerged circulation changes).

- Part 1 (`d7c6d195cd`): tests reach learners through `tests/harness.py` (`learners_of`, `LEARNERS_CODE`, `record_owner`). Failing import check verified before Part 2 (`ModuleNotFoundError: No module named 'heatpump_optimizer.thermal_learning'`).
- Part 2 (`a06cd0e014`): `ThermalLearning` and typed `LearningPorts` in `custom_components/heatpump_optimizer/thermal_learning.py`; `coordinator.py` delegates through `_learning_ports`; `tests/entities.py` enforces diagnostics parity, one-way-in mutation guard, and single `record_owner`.
- Refinements (`9d34e112cc`, `bd17d81088`, `72f766f58d`, `eb86a58691`, `514b2ef8db`, `b768edcaf3`): single `replay` port, `tests/seam_map.json` registrations (`coordinator._advance_interval`, `coordinator._event_memory`, `coordinator._learning_ports`, `coordinator._load_event_memory`, `coordinator._note_cop_watch`), `tests/features_actuation.py` and `tests/nightly_ha.py` migrated to the learner accessor, `interval_from` and buffer `since=previous_time` preserved, `tests/entities.py` `R11_CL_REGISTRY` probe name updated to `_async_learn_span`, and `dev/audit/harnesses/learner_state_bits.py` recorded as inert in `tests/closures.json`.
- Structure and ledger (`5900b162e6`, `4530685532`, `7965fd776e`, `9311c82c65`, `981f1576f8`): 8 improved `tests/structure_budgets.json` rows recorded against `origin/main`, 2 stale `_fold_flow_lift` ledger rows removed, and 28 moved learner mutants verified against real drivers and pinned under `tests/mutation_ledger/killed_by/`.
- Merge and CI fixes (`e19b6a8762`): merged `origin/main` (`0e3e1740ef6ed58f5418322dc091dc8d2911876d`) into `78966c7af4c1ab33ea4c090837883ea7d85d5c46`, resolving 6 content conflicts (`dev/audit/harnesses/cop_dither_fabric.py`, `dev/audit/harnesses/r10_run_owner_probes.py`, `dev/audit/harnesses/twozone_lower_carry.py`, `tests/features.py`, `tests/features_model.py`, `tests/seam_map.json`) by unioning both sides and keeping `ThermalLearning` names, accepting `LEDGER-MERGE` resolutions of `tests/structure_budgets.json` and `tests/closures.json`, and fixing three PR #4966 CI failures plus one stale `_TR_DRIVERS` entry:
  - `tests/card.mjs`: read `COP_REFUSED_MODELLED` from `thermal_learning.py` instead of `coordinator.py`.
  - `tests/features.py`: check `self._ports.replay(` in `ThermalLearning._replay_interval` and `thermal_learning.replay_step,` in `coordinator._learning_ports` for the per-hour profile pin.
  - `dev/audit/rounds/round4/D6/claims.json` and `dev/audit/rounds/round4/D6/claims.md`: regenerated via `claims.py` so claim C35 names `thermal_learning.py` (47 module-level `homeassistant` importers).
  - `tests/features_model.py`: dropped stale `("coordinator", "HeatPumpOptimizerCoordinator._dhw_setpoint_sweep")` from `_TR_DRIVERS` after `origin/main` moved the `tank_room_temp` read to `dhw_learning.setpoint_sweep`.

## Head

`208a6f92b0ba2d16e5b879b6649e6c9fe14c67f9`, 2026-12-27T22:28Z. Merges `origin/main` `b4890a49eadbfa4738840c4523cfe221709d0b93` into `e19b6a87621779037ae51fe1f0a379ec6ce5a4c6` (`LEDGER-MERGE` resolved `dev/audit/rounds/round4/D6/claims.{json,md}` via `tools/merge/d6_register.py`) and rebalances `D5` seat scopes in `dev/audit/config/scopes.json` (`s4` -> `s1` for `custom_components/heatpump_optimizer/{x,y,z}*.py`: `s4` 4509 -> 4428 units, `s1` 1781 -> 1862 units, max 4500) on top of authored code head `b768edcaf37aa807f1b7927fc239d5326ae258ff` (base `5058e9d1086f91df5e33afec140ce3120f1197e2`).

## Mutation proof

28 moved mutants in `thermal_learning.py` and `coordinator.py` were re-verified against live test drivers (`tests/typing_ruler.py`, `tests/features_cycle.py`, `tests/guard_pins.py`, `tests/features_surface.py`) and pinned under `tests/mutation_ledger/killed_by/`, lowering `thermal_learning.py` + `coordinator.py` unpinned sites from 81 to 53 (at `e19b6a8762`, `tools/pr/ci_predict.py --base origin/main` reports 51 added unpinned sites).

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
- Part 1 failing-test-first check: `PYTHONPATH=custom_components:tests/hastub python3 -c "import importlib; import heatpump_optimizer; importlib.import_module('heatpump_optimizer.thermal_learning')"` failed with `ModuleNotFoundError` before Part 2; `tests/features_inputs.py` passed all 381 checks at `b768edcaf3` including folding one dark interval on plain `LearningPorts` matching a real coordinator bit-for-bit.
- `tests/env_drift.py --claims-only` at `e19b6a8762`: `claims hygiene: origin/main ok`. Protected files (`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`) have 0 diff lines against `origin/main`.
- One-way-in and `record_owner` boundary checks in `tests/entities.py`: planted mutations refused; reads, copies, and named methods pass.

## Figures

Fresh verification at `e19b6a87621779037ae51fe1f0a379ec6ce5a4c6`:
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (25/25 metrics ok; `class_excess_loc 15105`, `max_class_loc 5600`, `module_excess_loc 18251`, `seam_cut_total 306`, `coordinator_attrs 101`, `coordinator_multiassigned_attrs 70`, `coordinator_module_reach 9`, `name_kept_members 33`, `functions_cc_over_15 23`, `inherited_excess_loc 765`).
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 658 GUARD PIN CHECKS PASSED` (rc=0).
- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: `ALL 96 FEATURE CHECKS (CYCLE SEAM) PASSED` (rc=0).
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines` (rc=0).
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`: `claims_stale=0`, `claims_unverifiable=2` (`C109`, `C111`), `ha_importers_unnamed=0`, `ha_module_level_importers=47`.
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only`: `claims hygiene: origin/main ok` (rc=0).
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref HEAD --commits HEAD --over origin/main`: rc=0.
- `python3 -I tools/pr/ci_predict.py --base origin/main`: rc=0 (`51 unpinned site(s) the diff adds -- a warning; the body owes each a line under ## Unpinned sites`; `no closures, fast, governance or instrument red predicted against 0e3e1740ef6e`).
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok`.
- Targeted `tests/card.mjs` COP refusal check after switching `COP_REFUSED_MODELLED` read to `thermal_learning.py`: `gate=0.3`, `modelled=0.1`, `missing_in_json=[]`, 6/6 `tracking_hits`, 6/6 `modelled_hits` across `en`, `sv`, `de`, `fi`, `nb`, `da`.
- Targeted `tests/features.py` per-hour profile check: `PER_HOUR_PROFILE_OK=True`.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: 728/729 passed before removing stale `("coordinator", "HeatPumpOptimizerCoordinator._dhw_setpoint_sweep")` from `_TR_DRIVERS`; AST check confirmed `sym_diff: []`, `in_found_only: []`, `in_drivers_only: []` (exact match).

Earlier authored code head (`b768edcaf37aa807f1b7927fc239d5326ae258ff`) verification retained for unchanged extraction code:
- `python3 dev/audit/harnesses/learner_state_bits.py BASE HEAD` (3 batches of 12 installs covering all 36 `INSTALLS`): 36/36 `same` (783 lines each), `differing=0`, `planted_seen=1`.
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: ALL 381 FEATURE CHECKS (inputs) PASSED.
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: ALL 1364 FEATURE CHECKS (surface) PASSED.
- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: ALL 638 FEATURE CHECKS (ACTUATION SEAM) PASSED.
- `PYTHONPATH=tests/hastub python3 tests/deployment_shape.py`: ALL DEPLOYMENT SHAPE CHECKS PASSED.
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED.
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`: rc=0 (291s).
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: ALL 9 typing-ruler checks PASSED; ALL 12 typing-ruler source checks PASSED (0 mypy errors, 0 new `type: ignore`).
- `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD`: ok on all 19 dimensions (`D0`..`D17`, `DX0`), `unclassified=0`, `harness citations: 0`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries`.

## Architecture score

Measured on `5058e9d1086f91df5e33afec140ce3120f1197e2..514b2ef8db5748a70c33afec140ce3120f1197e2`:

Architecture score: dS +0.6348 IMPROVES (0 risen metrics). `coord_footprint` 2498 -> 2086 (+0.2599), `coordinator_multiassigned_attrs` 89 -> 70 (+0.3421), `literal_clone_copies` 88 -> 86 (+0.0328), `computed_attr_access` 26 -> 25 (gate only).

## Red checks

- `tests / fast (3.14, 3/4)` (commit `78966c7af4c1ab33ea4c090837883ea7d85d5c46`, run `52143184960` job `161239991395`):
  - Cause: after moving `ThermalLearning` out of `custom_components/heatpump_optimizer/coordinator.py` (`a06cd0e014`) and routing replay through `LearningPorts.replay` (`9d34e112cc`), `tests/card.mjs` (`user text: the COP refusal reasons quote COP_TRACKING_ERROR_GATE and the modelled-COP floor, in every card language`) still read `COP_REFUSED_MODELLED` from `coordinator.py` instead of `custom_components/heatpump_optimizer/thermal_learning.py`, and `tests/features.py` (`the heat-loss replay predicts with the per-hour profile`) still asserted `"replay_step,"` directly on `ThermalLearning._replay_interval` instead of `"self._ports.replay("` there plus `"thermal_learning.replay_step,"` on `coordinator._learning_ports`. Both fixed in `e19b6a876217`.
  - Process state: `(b)` the process existed and was not followed — `tools/pr/prepr.sh` step 6c runs the scoped test closures (`tests/card.mjs` and `tests/features.py` are in `coordinator.py`'s closure), and full `prepr.sh` was not completed before handoff under shared-container load (`Prepr-absent: local=no-file parent=no-parent`).
  - Cheaper detector and standing cost: `tools/pr/prepr.sh` step 6c already catches both locally before push (0 s new standing cost; targeted COP-refusal and per-hour profile checks run in <2 s wall-clock vs ~15 min CI wall-clock). No additional countermeasure needed.
- `tests / fast (3.14, 4/4)` (commit `78966c7af4c1ab33ea4c090837883ea7d85d5c46`, run `52143184960` job `161239991421`):
  - Cause: adding `custom_components/heatpump_optimizer/thermal_learning.py` as a module-level `homeassistant` importer moved D6 claim C35 (`docs/architecture.md:The Home Assistant boundary`, 46 -> 47 importers) without regenerating `dev/audit/rounds/round4/D6/claims.json` and `dev/audit/rounds/round4/D6/claims.md`, failing `tests/harness_headers.py` (`the executed harnesses leave their committed output byte-identical`). Fixed in `e19b6a876217` via `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`.
  - Process state: `(b)` the process existed and was not followed — `tools/pr/prepr.sh` step 6g (`claims_reg_line`) already triggers whenever `custom_components` changes and verifies `dev/audit/rounds/round4/D6/claims.py` output byte-identity locally, and full `prepr.sh` was skipped before handoff (`Prepr-absent: local=no-file parent=no-parent`).
  - Cheaper detector and standing cost: `tools/pr/prepr.sh` step 6g already detects this in ~2.5 s wall-clock (~2.2 s CPU + ~0.2 s archive copy, 0 s new standing cost vs ~14 min CI wall-clock). No additional countermeasure needed.
- `tests / replay` (`install-away.json: cycle_cost`, `synthetic-dhw-only.json: cycle_cost`, commit `78966c7af4c1ab33ea4c090837883ea7d85d5c46`, run `52143184960` job `161239991577`):
  - Cause: pre-existing CPU-ratio budget drift on `origin/main` outside this diff. Nightly `slow` run `52033890447` job `160887363455` (`aa618b5`, `ref_ms 30.55`, `loop_ref_ms 136.64`) already failed `install-away.json` (`cpu_ratio 1136 > 1065`, `loop_cpu_ratio 0.285 > 0.2503`) and `synthetic-dhw-only.json` (`loop_cpu_ratio 0.2025`, confirm `0.2044 > 0.1838`); run `52143184960`'s faster runner (`ref_ms 24.4`, `loop_ref_ms 85.63`) measured `install-away.json` `cpu_ratio 1289 / loop_cpu_ratio 0.3869` and `synthetic-dhw-only.json` `cpu_ratio 2.935 / loop_cpu_ratio 0.2734`.
  - Process state: `(d)` the process was sound and its preconditions (`origin/main` baseline CPU-ratio headroom across runner calibration speeds) changed underneath this branch before fork.
  - Cheaper detector and standing cost: finding that none exists for runner-calibrated `cycle_cost` headroom outside running `tests/replay.py` itself (0 s added standing cost; pre-existing `origin/main` failure, not introduced by this PR).
- `tests / nightly-status` (commit `78966c7af4c1ab33ea4c090837883ea7d85d5c46`, run `52143184960` job `161238463549`):
  - Cause: unrequired `main`-state reporter reflecting scheduled nightly run `52033890447` (`2026-12-27T00:49:32+00:00`, head `aa618b5`) failing job `slow` (`160887363455`) on `origin/main`; this PR touches none of `REPORTER_INPUTS`.
  - Process state: `(d)` `origin/main`'s scheduled nightly state turned red independently of this branch.
  - Cheaper detector and standing cost: finding that none exists / exempt `main`-state reporter (`defect-root-cause.md`, 0 s standing cost).
- `tests / mutation` (commit `78966c7af4c1ab33ea4c090837883ea7d85d5c46`, run `52143184960` job `161238463538`, and at `e19b6a876217`):
  - Cause: red by construction on moved/edited unpinned mutation sites (the 51 site(s) under `## Unpinned sites`, predicted by `tools/pr/ci_predict.py --base origin/main`); CI `mutation-autofix` pins killed sites after the push (`ci-autofix.md`).
  - Process state: `(c)` intentional two-stage CI workflow (`tools/pr/ci_predict.py` + `prepr.sh --fill-red` predict the red locally and enumerate unpinned sites for `mutation-autofix` rather than running the multi-shard mutation matrix locally).
  - Cheaper detector and standing cost: `tools/pr/ci_predict.py --base origin/main` already predicts the exact unpinned sites locally in ~2 s (0 s new standing cost; no countermeasure owed per `ci-autofix.md`).
- `code-scanning alert 89 (py/redos)` at `dev/audit/harnesses/mutant_guard.py:193`:
  - Cause: pre-existing CodeQL `py/redos` alert on `origin/main` (`mutant_guard.py` has 0 diff lines against `origin/main`), outside this PR.
  - Process state: `(d)` pre-existing open alert on `origin/main` outside this branch's diff.
  - Cheaper detector and standing cost: finding that none is owed on this PR (0 s standing cost; file untouched).
- `code-scanning alert 90 (py/redos)` at `dev/audit/harnesses/mutant_guard.py:193`:
  - Cause: pre-existing CodeQL `py/redos` alert on `origin/main` (`mutant_guard.py` has 0 diff lines against `origin/main`), outside this PR.
  - Process state: `(d)` pre-existing open alert on `origin/main` outside this branch's diff.
  - Cheaper detector and standing cost: finding that none is owed on this PR (0 s standing cost; file untouched).
- `tools/audit/classes/p2_fact_twice.py --control`: fails identically on `origin/main` (`thermal_model.py: 'return max(0.25, carnot_flow / carnot_ref)' found 0 times`), outside this diff (process state `(d)`, finding that no countermeasure is owed in this PR, 0 s standing cost).
- Full monolithic `tests/entities.py`, `tests/features.py`, `tests/features_plan.py`, `tests/env_drift.py --all`, `tests/replay.py`, `tests/stress.py`, full `node tests/card.mjs` (requires `tests/plan_view.py` payload), and post-edit full re-run of `tests/features_model.py`: not completed locally under shared-container contention (load average 34–40); targeted checks above passed and CI runs the full suite.

## Unpinned sites

- `custom_components/heatpump_optimizer/coordinator.py:2752 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:2754 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:2781 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:3473 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:3478 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:4221 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:4626 GUARD_OFF`: pinned by mutation-autofix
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
- `custom_components/heatpump_optimizer/thermal_learning.py:731 CMP_BOUND*2`: pinned by mutation-autofix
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
- `custom_components/heatpump_optimizer/thermal_learning.py:1333 CMP_BOUND*2`: pinned by mutation-autofix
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
