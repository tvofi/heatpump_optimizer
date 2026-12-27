Fix all 4 review blockers, selector/hygiene notes, and the two `nightly_gate` entity-check pins on `R12-OWNER-SETUP-TESTS` Part 2 (`1500eb78e9979f8e622f33b0320fcda7c217d28a`, verdict `probe/pre-setup-tests-p2-1500eb78-local` `5b70d24e52b7`), merge-clean against `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`).

Summary of changes since `70164aca95907e035ddb3b8833a61cf341d77e11` (commit `4c52b12ce72a2683ab2cec3a28f8b0ee41395b74`, `tests/entities.py` only, +11/-6):
- Update `_ng_runs(_NG_REC, changed=["tests/mutation_table.py"])` expectation to include `setup-outcomes` (reached statically via `tests/generality_matrix.py` -> `tools/audit/enumerate.py` -> `tests/mutation_table.py`, followed by `job_reads`).
- Update the forced `nightly_gate.main(["decide", ...])` output dict check and the partial `_ng.outputs(_ng_half, ...)` dict and summary string checks to include `setup_outcomes: "true"` and `setup-outcomes=run`.

Summary of changes in `70164aca95907e035ddb3b8833a61cf341d77e11` (4 files since `1500eb78e9979f8e622f33b0320fcda7c217d28a` + merge `4d8937c04a`):
- Blocker 1 (`stv_store_combi_hybrid` and curated coverage beyond `[0]`/`[1]`):
  - Diagnosed `missed_hot_water=5.2` on `stv_store_combi_hybrid` as a replay bug in `check_plant_and_dhw_floor` (`house_plant.Plant.step` ignores `q_dhw` when `self.combi` is true, and `extra=0.0` dropped `source_kw_schedule`). Routing `q_el = pw + dq` for combi stores and applying series-flow `source_kw` to the emitter/slab drops `missed_hw_h` from `5.2` to `0.0` across all 4 combi curated houses (`stv_store_combi_hybrid`, `stv_store_combi_internal_coil`, `stv_store_combi_tank_in_tank`, `edge_stv_combi_external_station`).
  - Remaining failures on all 4 combi houses are strictly pre-D2 combi defects `#4938` (`over_max=`) and `#4939`/`#4941` (`dhw_floor_violation=`), isolated strictly to `combi_tank_active` houses under `--allow-known-d2-red` via `KNOWN_D2_COMBI_ERR_PREFIXES` and `_is_known_d2_combi_only`.
  - Expanded `run_self_test` section 13 to check unique IDs, known keys, and `run_config_validators` across all 30 curated fixtures, and expanded section 18 to execute 7 curated houses covering all 5 Axis A cells plus hybrid, combi, and away (`nv_direct_nordic_winter`, `nv_dhw_away_mild`, `stv_small_dhw_tank`, `stv_store_hybrid_dhw_tank`, `stv_store_combi_hybrid`, `two_tank_wood_store`, `vuds_two_zone_dhw_tank`).
- Blocker 2 (`compute_owner_one_number` fuel cost):
  - Includes planned second-source fuel cost (`result.fuel_cost` and `result.source_fuel_cost`, preferring `source_fuel_cost` for `C.HYBRID_SOURCE` without double-counting) in `bill`, `total`, `finite`, and returned breakdown (`source_fuel_cost`, `fuel_cost`, `fuel_cost_by_source`).
  - Reconciles `bill` against `grid_energy_cost + pv_opp_cost + peak_cost + fuel_cost` in `_realistic_failure_reasons`.
  - Also aligned `c_band` floor from `0.25` to `1.0` to match `optimizer.py:5556` (`np.maximum(comfort_targets - temp_min_bounds, 1.0)`), removing the 16x away-mode amplification on `comfort_pull` (`nv_dhw_away_mild`).
- Blocker 3 (`check_plant_and_dhw_floor` and `settled_states` fidelity):
  - Wires `result.source_kw_schedule` (routed as series emitter heat on store houses per `valve_store.single_valve_rates`), actual slot step duration (`opt.config.time_step_minutes` and `timestamps` delta), `away_active` target temperature and zeroed DHW draw, combi `q_el = pw + dq` routing, and aligned start via `initial_state=getattr(last_inputs, "state", None)` (`_align_house_to_state`).
  - Moves the `top_max` cutoff inside the 1-minute loop of `house_plant.settled_states` (checking `max(x[0] for x in s.S) >= s.top_max`) and the fallback warmup so buffer tanks no longer start above `buffer_max_temp` (`75.21` C / `71.2` C).
- Blocker 4 (`compute_catalog_hash` and `load_reach_artifact` integrity):
  - Hashes curated `climate`, `price_shape`, `day`, `house_size`, and `stress_axes` alongside `id`, `tier`, and `config`.
  - Validates exact integer `schema_version == REACH_SCHEMA_VERSION`, list `houses`, and non-empty list `curated` in `load_reach_artifact`.
- Hygiene notes:
  - `diff_changed_symbols`: resolves `git merge-base base_ref HEAD` once and uses `merge_base` for both `git diff --no-renames --name-only` and `git show`.
  - `select_pr_jobs` Pass 2: excludes `GENERIC_AXIS_B_TAGS` (`climate:winter_cold`, `day:ordinary`, `grid_fee:none`, `pump_mod:inverter`, `pump_duty:off`) from `target_b`.
  - `run_self_test` section 14: adds `REFUSED_TIER` skip arm for `detect_suspect_identical` (kills M5).
  - `tests/closure.py`: removes redundant `dev/audit/config/setup_curated.json` entry above `dev/audit/` in `INERT`.
  - `.github/workflows/tests.yml`: updates stale p1 fallback comment on `setup-outcomes` to p2 curated fallback and 4-pass selector.
- Untouched: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, and `custom_components/`.

## Head

`4c52b12ce72a2683ab2cec3a28f8b0ee41395b74` (delta on `tests/entities.py` atop `70164aca95907e035ddb3b8833a61cf341d77e11`, itself a merge of `1500eb78e9979f8e622f33b0320fcda7c217d28a` and `origin/main` `5058e9d1086f91df5e33afec140ce3120f1197e2` at `4d8937c04a` followed by `70164aca95`).

## Mutation proof

Delta pin check (`70164aca95907e035ddb3b8833a61cf341d77e11..4c52b12ce72a2683ab2cec3a28f8b0ee41395b74`):
- At `70164aca95907e035ddb3b8833a61cf341d77e11`, the two `nightly_gate` checks in `tests/entities.py` omitted `setup-outcomes` from the `tests/mutation_table.py` lane list and from the forced/partial `outputs()` dicts and summary string, failing against `tools/ci/nightly_gate.py`.
- At `4c52b12ce72a2683ab2cec3a28f8b0ee41395b74`, all 6 targeted `tests/entities.py` checks (`_NS_OVERRIDES` plus `_NG_GOT`, `_NG_IO`, `_NG_REPORT`, `_NG_ENUM`, `_NG_DERIVE`) pass, with `tests/mutation_table.py` confirmed in `job_reads("setup-outcomes")` (`206` files read, `0` unreached).

15/15 targeted in-memory predicate mutants killed against `tests/setup_outcomes.py` at `70164aca95907e035ddb3b8833a61cf341d77e11` (unchanged by `4c52b12ce72a2683ab2cec3a28f8b0ee41395b74`, which edits `tests/entities.py` only):
- `M_drop_source_fuel_cost`: `orig=True mut=False killed=True`
- `M_revert_c_band_025`: `orig=True mut=False killed=True`
- `M_plant_drop_source_kw`: `orig=True mut=False killed=True`
- `M_plant_hardcode_15m`: `orig=True mut=False killed=True`
- `M_plant_drop_away_target`: `orig=True mut=False killed=True`
- `M_catalog_drop_climate`: `orig=True mut=False killed=True`
- `M_catalog_drop_price_shape`: `orig=True mut=False killed=True`
- `M_catalog_drop_day`: `orig=True mut=False killed=True`
- `M_catalog_drop_house_size`: `orig=True mut=False killed=True`
- `M_catalog_drop_stress_axes`: `orig=True mut=False killed=True`
- `M_drop_schema_version`: `orig=True mut=False killed=True`
- `M_drop_empty_curated`: `orig=True mut=False killed=True`
- `M_drop_generic_tag_filter`: `orig=True mut=False killed=True`
- `M5_drop_refused_tier_skip`: `orig=True mut=False killed=True`
- `M_diff_two_dot_show`: `orig=True mut=False killed=True`

## Null control

- At `4c52b12ce72a2683ab2cec3a28f8b0ee41395b74`, `nightly_gate.decide` returns `['mutation-ledger', 'mutation-nightly', 'setup-outcomes', 'slow']` when `tests/mutation_table.py` changes, `setup-outcomes` has `0` unreached files across `206` statically derived reads, and `git merge-tree --write-tree origin/main HEAD` merges cleanly (`32799b04e7541b9f3ab94c325c74c46d496e57f1`) with `origin/main` `9b4f4fb45d4dd7417371791391c03f9001b3b253`.
- At `70164aca95907e035ddb3b8833a61cf341d77e11` (unchanged in `4c52b12ce72a2683ab2cec3a28f8b0ee41395b74`):
  - `compute_owner_one_number` returns `fuel_cost=0.0`, `source_fuel_cost=0.0` when `fuel_cost={}` and `source_fuel_cost=None`, adds `50.0` when `source_fuel_cost=50.0`, and sums to `62.0` (not `112.0`) when `source_fuel_cost=50.0` and `fuel_cost={"hybrid": 50.0, "wood": 12.0}`.
  - `detect_suspect_identical` flags distinct `config_hash` non-refused records sharing `outcome_sig`, ignores duplicate `config_hash` records, and skips `REFUSED_TIER` records.
  - `diff_changed_symbols` returns `reaches_all=False` and `changed_funcs={mod.py:f}` when `base_ref` moves forward editing module constant `X` while the branch only edits `f()`.
  - `select_pr_jobs` Pass 2 skips generic tags so a breadth-only hit carrying only `GENERIC_AXIS_B_TAGS` does not pull `mini_cur[1]`.
  - `load_reach_artifact` accepts valid v2 artifact and rejects `schema_version=999`, `schema_version="2"`, missing/non-list/empty `curated`, and mutations to any of `climate`, `price_shape`, `day`, `house_size`, or `stress_axes`.

## Figures

Verified at `4c52b12ce72a2683ab2cec3a28f8b0ee41395b74`:
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `python3 tests/closure.py no-copies` -> `closure: no test file defines a symbol production also defines`
- `python3 tests/env_drift.py --claims-only origin/main` -> `claims hygiene: origin/main ok`
- `python3 -m py_compile tests/entities.py` -> exit `0`
- Targeted `tests/entities.py` `nightly_gate` and `tests.yml` override checks (lines `33385-33398`, `33508-33540`, `41762-42012`) -> `SUMMARY: passed=6 failed=0` (`_NG_ALL = ['mutation-ledger', 'mutation-nightly', 'nightly-ha (floor)', 'nightly-ha (stable)', 'setup-outcomes', 'slow']`, `setup-outcomes` reads `206`, `tests/mutation_table.py` in `job_reads("setup-outcomes")`, unreached `[]`)
- `git merge-tree --write-tree origin/main HEAD` -> `32799b04e7541b9f3ab94c325c74c46d496e57f1` (`LEDGER-MERGE: resolved tests/closures.json`, vs `origin/main` `9b4f4fb45d4dd7417371791391c03f9001b3b253`)

Carried from `70164aca95907e035ddb3b8833a61cf341d77e11` (unchanged files; `4c52b12ce72a2683ab2cec3a28f8b0ee41395b74` touches `tests/entities.py` only):
- `PYTHONPATH=tests/hastub python3 tests/setup_outcomes.py --self-test --allow-known-d2-red` -> `SELF-TEST passed (87 arms)` (`EXPECTED_RED_D2 combi_4942`, `EXPECTED_RED_D2 curated=stv_store_combi_hybrid errs=["over_max=1.238", "dhw_floor_violation=33.5294<45.0"]`)
- `PYTHONPATH=tests/hastub python3 tests/house_plant.py --self-test` -> `SELF-TEST passed (9 arms)`
- `python3 tests/closure.py selftest` -> `ALL 137 closure shrink pins PASSED`
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/features_freeze.py --check` -> `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `python3 -I tools/audit/seat/ref_privacy.py --check` -> `38 file(s) with a push site, 14 guarded, 5935 line(s) added since 5058e9d1086f judged, 0 refused`
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 5058e9d1086f`
- `node tools/policy/policy_lint.mjs` -> `TOTAL: 0 error(s) across 58 policy file(s)`
- 6-house combi+hybrid verification (`execute_jobs_parallel`, `max_workers=4`, `ELAPSED=144.19s`):
  - `stv_store_combi_hybrid`: `missed_hw_h=0.0`, `errs=['over_max=1.238', 'dhw_floor_violation=33.5294<45.0']`, `d2_only=True`, `bill=222.600004` (`grid_energy_cost=114.515688` + `source_fuel_cost=108.084316`), `source_kw_sum=360.2811`, `aligned_start=True`
  - `stv_store_combi_internal_coil`: `missed_hw_h=0.0`, `errs=['over_max=6.4', 'dhw_floor_violation=32.9435<45.0']`, `d2_only=True`
  - `stv_store_combi_tank_in_tank`: `missed_hw_h=0.0`, `errs=['over_max=6.4', 'dhw_floor_violation=33.0574<45.0']`, `d2_only=True`
  - `edge_stv_combi_external_station`: `missed_hw_h=0.0`, `errs=['over_max=6.4', 'dhw_floor_violation=32.3416<45.0']`, `d2_only=True`
  - `stv_store_hybrid_dhw_tank`: `errs=[]`, `missed_hw_h=0.0`, `bill=204.753702` (`grid_energy_cost=61.582035` + `source_fuel_cost=143.171667`), `source_kw_sum=477.2389`, `aligned_start=True`
  - `edge_stv_hybrid_low_cap_peak`: `errs=[]`, `missed_hw_h=0.0`, `bill=496.641264` (`grid_energy_cost=260.244686` + `peak_cost=140.0` + `source_fuel_cost=96.396578`), `source_kw_sum=275.4188`, `aligned_start=True`

## Red checks

- Pre-D2 combi houses (`stv_store_combi_internal_coil`, `stv_store_combi_tank_in_tank`, `stv_store_combi_hybrid`, `edge_stv_combi_external_station`) and `check_combi_cap_4942` stay strictly red without `--allow-known-d2-red` on `#4938` (`over_max=`) and `#4939`/`#4941` (`dhw_floor_violation=`), and are isolated strictly to `combi_tank_active` houses when `--allow-known-d2-red` is passed.
- Open-loop `house_plant.House` replay still hits the 95.0 C boiling clamp on high-charge store houses (`plant_max_buf_c=95.0`) because `Plant.step` has no `buffer_max_temp` outlet cap during open-loop replay; `settled_states` now starts stores `<= buffer_max_temp` and `_realistic_failure_reasons` checks `plan_max_buf_c <= buffer_max_temp`.

## Forward-carry

- `bundles.json` `described` integration returns `PENDING_PREREQ` until `handoff/r12-owner-install-replay` lands. Carry: dismissed: tracked outside this group.
- Fallback PR cost estimate (`2.0` s per curated house) can exceed a 300 s PR wall budget when all 30 curated houses run on 4 shared cores without a reach map. Carry: dismissed: follow-up calibration after post-D2 quiet-box measurement.
- `setup_curated.json` has 0 `cooling_ncc` houses; cooling stays covered by Pass 0 `check_cooling_all()`. Carry: dismissed: covered by Pass 0.

## Friction

none

## Approval

- `tests/README.md`: pending owner review before merge (updates permanent suite roles for `R12-OWNER-SETUP-TESTS` Part 2, authorized in `dev/programme/RULINGS.md` 2026-12-26).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
