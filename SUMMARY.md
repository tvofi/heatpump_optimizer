# R12 Fix Summary: Learned-Setting Edits (#4927, #4928, nominal COP, #4926 follow-ups)

- nonce: `91d8bca3`
- job: `r12-post1500-w3-fix-learned-edits-4927-4928`
- base: `origin/handoff/r12-pr4966-r6` (`7051b43ecab93fcd6ffe15c7e007198eaad0f837`)
- code_ref: `refs/heads/handoff/r12-fix-learned-edits-4927-4928`
- code_sha: `7338107c49da84ff6dc1c2c82b98281a74313b07`
- summary_ref: `refs/heads/probe/fix-learned-edits-91d8bca3`

## Scope and Changes (26 files, +737 / -204)

- `#4927` (`house_heat_loss_coefficient`, `upper_floor_heat_loss`, `lower_floor_heat_loss`): aligned options reload and `set_thermal_parameters` on the `#86` re-anchor rule via `ThermalLearning.sync_settings(prior_params)` -> `_sync_learned_settings` and `_reanchor`. Replaced `ThermalLearning.reset_house` with `reset_cop`, `reset_solar_aperture`, and `sync_settings`.
- `#4928` (`window_area`, `solar_heat_gain_coefficient`, `solar_orientation_factor`): added `solar_aperture_anchor` (`window_area * solar_heat_gain_coefficient * solar_orientation_factor`, rounded to 6 decimals) in `thermal_learning.py` and `store_schema.py`, invalidating and republishing `solar_aperture_scale=1.0` when the product changes on reload, `set_thermal_parameters`, snapshot rollback, or zero-sample pre-fix store load.
- `heat_pump_cop_nominal`: added `cop_nominal_anchor` in `thermal_learning.py` and `store_schema.py`, resetting `cop_scale` and `cop_samples` when nominal COP changes without a COP map (`params.cop_map is None`).
- `#4926` follow-ups:
  - Added `cooling_tank_volume` in `dhw_learning.py` and `store_schema.py` so editing `dhw_tank_volume` invalidates the learned DHW standby cooling rate on reload, `set_thermal_parameters`, rollback, and zero-sample pre-fix store load.
  - Added `settings_index.LEARNED_PAGES` and `settings_index.learned_note(hass, entry, step_id)` (reading public `entry.runtime_data.data` only, omitting COP when `cop_basis == "map"`, requiring `SOLAR_APERTURE_MIN_SAMPLES` for solar aperture and `>= 1` for other learners) wired into `config_flow.py` (`description_placeholders["learned_note"]`) for `hot_water_tank`, `thermal_model`, `thermal_model_zones`, and `building_preset`.
  - Updated `strings.json`, all 6 `translations/{da,de,en,fi,nb,sv}.json`, and `docs/configuration.md` help text.
  - Pre-upgrade stores/snapshots written before `cooling_configured`, `cooling_tank_volume`, `cop_nominal_anchor`, or `solar_aperture_anchor` existed cannot distinguish a prior edit from no edit when samples > 0; they keep learned data and adopt the live anchor on one gated save at first boot.
- P2 options-edit census:
  - Added `R12-OWNER-LEARNED-EDITS` in `tests/features_model.py` (7 checks) covering the census across 1-zone and 2-zone houses, unchanged-option 0-save check, 0-sample null control, `#4927` 0/10/25/300 table + sub-5% edit + disk persistence, `#4928` edit/same-product/action/pre-fix/rollback, `heat_pump_cop_nominal` edit/action/rollback/pre-fix/map, `#4926` `dhw_tank_volume` edit/same/action/disk persistence/pre-fix/rollback, and options-page `learned_note`.
  - Registered `options_edit_learned_settings` in `tests/entities.py` `_P2_CENSUSES`.
  - Updated `tests/features.py` `_FR_FACTS` (`cop_nominal_anchor`, `solar_aperture_anchor`), `_RACES` and line 16318 (`#86` re-anchor expectations), and `_P5_DISPOSED` (`reset_house` -> `reset_cop`, `reset_solar_aperture`, `sync_settings`).
  - Updated `tests/entities.py` `_R11_CL_REGISTRY` and `_ow_reads` for the replaced `ThermalLearning` methods.
  - Deleted 8 stale mutation ledger pins under `tests/mutation_ledger/killed_by/`.
- Methodological notes:
  - The raw RCA script sets `"two_zone_enabled": True`, which `ThermalParameters.from_config` ignores until a zone option is edited; the wired census uses `"two_zone_mode": "on"` for a genuine two-zone house.
  - Per the recorded `#86` re-anchor decision (`dev/archive/backlog.md`) and task instructions, `#4927` edits are compared against the `#86` re-anchor formula (and page == action == reloaded action), while `#4928`, `heat_pump_cop_nominal`, `dhw_cooling_rate`, and `dhw_tank_volume` reset to their configured values. At 0 samples all edited settings land on the exact configured value.
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` were not modified.

## Failing-Test-First

- Baseline RCA script on `7051b43eca` (adapted to `_learned`): both `one zone` and `two zones` reported `40 settings reach the model, 10 readings are learned, 7 edits do not land: heat_pump_cop_nominal, house_heat_loss_coefficient, lower_floor_heat_loss, solar_heat_gain_coefficient, solar_orientation_factor, upper_floor_heat_loss, window_area`.
- New `R12-OWNER-LEARNED-EDITS` checks in `tests/features_model.py` ran before production edits on `7051b43eca` and all 7 failed.

## Verification

- `PYTHONPATH=tests/hastub python3 tests/features_model.py` at `7338107c49`: `ALL 758 FEATURE CHECKS (MODEL SEAM) PASSED` (exit 0).
  - Census slice output: `('one zone', 40, 10, [], [])`, `('two zones', 40, 10, [], [])`, `unchanged_saves=[('one zone', 0, 0), ('two zones', 0, 0)]`.
- `PYTHONPATH=tests/hastub python3 tests/features_dhw.py` (same production code prior to test-only assertion strengthening in `tests/features_model.py`): `ALL 104 FEATURE CHECKS (DHW SEAM) PASSED` (exit 0).
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` (same production code prior to test-only assertion strengthening in `tests/features_model.py`): `ALL 1292 checks PASSED` (exit 0).
- `node tests/md_tables.mjs docs/configuration.md`: 0 defects (exit 0).
- All 7 JSON files (`strings.json` and `translations/{da,de,en,fi,nb,sv}.json`) validated with `{learned_note}` present on all 4 pages.
- `python3 tests/structure.py --record` (recorded on `recorded_at 0a62438dcd9d`, 0 violations; 3 improved rows committed):
  - `class_excess_loc`: `15105 -> 15102` (-3)
  - `max_class_loc`: `5600 -> 5596` (-4)
  - `module_excess_loc`: `18230 -> 18229` (-1)
  - `functions_cc_over_15`: `23 <= 23`, `dead_methods`: `0 <= 0`, `coordinator_private_reach`: `0 <= 0`, `seam_cut_total`: `306 <= 306`.
- `python3 -I tools/audit/seat/tmp_paths.py --check` at `7338107c49`: `0 refused, 0 stale allow entries`.
- `python3 -I tools/audit/seat/ref_privacy.py --check` at `7338107c49`: `0 refused`.
- Targeted checks confirmed: `_P2_CENSUSES["options_edit_learned_settings"]` matches `tests/features_model.py` verbatim; `reset_house` absent from `tests/entities.py`; `_FR_FACTS["thermal_learning"]` covers all `ThermalLearning.payload()` keys; `tests/features.py` `_RACES` passed and coordinator hub check in `tests/entities.py` passed (`ok coordinator methods read those hubs through _ctx, not raw self`).
- Environment/timeout limits (not reported as passed):
  - Full `tests/features.py` exceeded the 600s shell cap (prior run caught `_FR_FACTS` and line 16318, both fixed).
  - Full `tests/entities.py` exceeded the 600s shell cap (earlier run also hit pre-existing environment failure at line 2732: `a stand-in on PATH wins in a bash -c under a BASH_ENV that re-prepends a toolchain (#2835)`).
  - Full `tests/doc_claims.py` exceeded the 600s shell cap under shared-VM CPU load.

## Mutation Proof

`tools/audit/seat/mutant_run.py --probe --diff origin/handoff/r12-pr4966-r6...HEAD` against the `tests/features_model.py` `#4926` + `R12-OWNER-LEARNED-EDITS` slice at `7338107c49` (first probe caught 4 survivors — `coordinator.py:4413`, `coordinator.py:4415`, `thermal_learning.py:163`, `thermal_learning.py:179` — which were killed by adding disk-persistence and pre-seeded rollback assertions in `tests/features_model.py`):

```
PROOF custom_components/heatpump_optimizer/config_flow.py:3523 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/settings_index.py:403 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/settings_index.py:423 CMP_BOUND: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:4400 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:4408 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:4413 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:4415 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/dhw_learning.py:308 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/dhw_learning.py:312 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/dhw_learning.py:315 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/dhw_learning.py:317 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_learning.py:110 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_learning.py:113 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_learning.py:146 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_learning.py:147 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_learning.py:150 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_learning.py:161 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_learning.py:163 CALL_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_learning.py:179 CALL_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_learning.py:180 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
```

## Mutation Table (`--max 0`)

`python3 tests/mutation_table.py --scope changed --base origin/handoff/r12-pr4966-r6 --max 0` reported 0 stale pins (8 deleted) and `278 unpinned site(s) against 247 at the ratchet base 7051b43ecab93fcd6ffe15c7e007198eaad0f837, 31 of them added by this diff`. Local `--pin-killed` across full `tests/features_model.py` (254s recorded per run) was stopped because it exceeds the 600s command cap; per `dev/governance/roles/fixer.md` (`--pin-killed` is `ci-autofix.md`'s), CI `mutation-autofix` pins `custom_components/` sites:

- `custom_components/heatpump_optimizer/config_flow.py:3523 GUARD_OFF`
- `custom_components/heatpump_optimizer/coordinator.py:4390 GUARD_OFF`
- `custom_components/heatpump_optimizer/coordinator.py:4392 GUARD_OFF`
- `custom_components/heatpump_optimizer/coordinator.py:4408 BOOLOP`
- `custom_components/heatpump_optimizer/coordinator.py:4408 GUARD_OFF`
- `custom_components/heatpump_optimizer/coordinator.py:4413 GUARD_OFF`
- `custom_components/heatpump_optimizer/coordinator.py:4415 GUARD_OFF`
- `custom_components/heatpump_optimizer/dhw_learning.py:298 BOOLOP`
- `custom_components/heatpump_optimizer/dhw_learning.py:308 GUARD_OFF`
- `custom_components/heatpump_optimizer/dhw_learning.py:312 BOOLOP`
- `custom_components/heatpump_optimizer/dhw_learning.py:312 GUARD_OFF`
- `custom_components/heatpump_optimizer/dhw_learning.py:315 BOOLOP`
- `custom_components/heatpump_optimizer/dhw_learning.py:315 GUARD_OFF`
- `custom_components/heatpump_optimizer/dhw_learning.py:317 BOOLOP`
- `custom_components/heatpump_optimizer/dhw_learning.py:317 RETURN_DEL`
- `custom_components/heatpump_optimizer/dhw_learning.py:318 RETURN_DEL`
- `custom_components/heatpump_optimizer/settings_index.py:403 GUARD_OFF`
- `custom_components/heatpump_optimizer/settings_index.py:423 CMP_BOUND`
- `custom_components/heatpump_optimizer/thermal_learning.py:110 GUARD_OFF`
- `custom_components/heatpump_optimizer/thermal_learning.py:113 BOOLOP`
- `custom_components/heatpump_optimizer/thermal_learning.py:113 RETURN_DEL`
- `custom_components/heatpump_optimizer/thermal_learning.py:147 GUARD_OFF`
- `custom_components/heatpump_optimizer/thermal_learning.py:150 BOOLOP`
- `custom_components/heatpump_optimizer/thermal_learning.py:150 GUARD_OFF`
- `custom_components/heatpump_optimizer/thermal_learning.py:153 RETURN_DEL`
- `custom_components/heatpump_optimizer/thermal_learning.py:159 GUARD_OFF`
- `custom_components/heatpump_optimizer/thermal_learning.py:161 GUARD_OFF`
- `custom_components/heatpump_optimizer/thermal_learning.py:167 CLAMP_DROP`
- `custom_components/heatpump_optimizer/thermal_learning.py:172 GUARD_OFF`
- `custom_components/heatpump_optimizer/thermal_learning.py:180 RETURN_DEL`
- `custom_components/heatpump_optimizer/thermal_learning.py:181 RETURN_DEL`
