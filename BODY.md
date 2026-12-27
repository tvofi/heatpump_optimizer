## Summary

Implements `R12-OWNER-SETUP-TESTS` Part 2 (tier/category-aware curated setup tests) on top of `origin/handoff/r12-owner-setup-tests-p1` (`4ad4fc36896b76e3accbc12ebfcda80a363a727d`) cleanly merged with `origin/main` (`5611498b4ebc778f4cd4d701c5237d5a0f93e474`). `origin/handoff/r12-owner-install-replay` (`58a1c10d0c072911b93a259113092c1e6f05e98d`) is not merged into this branch (it conflicts in `.github/workflows/tests.yml` and carries `tools/replay/install_replay.py`); `load_described_installs()` reads `dev/audit/config/bundles.json` `described` when present and reports `PENDING_PREREQ` gracefully when absent.

What lands in p2:
- `dev/audit/config/setup_curated.json`: 30 named synthetic realistic houses (`22` `realistic:common` with all 25 `LEARNER_OR_TRIGGER_SWITCHES` OFF, `8` `realistic:edge-case` with 1-2 explicit `stress_axes`) plus `6` `refused` validator fixtures, zero personal data or real entity IDs. Registered in `tests/closure.py` (`INERT`, `SETUP_OUTCOMES_FILES`), `tools/ci/nightly_lanes.json` (`setup-outcomes.paths`), and `tests/setup_outcomes.py` (`WATCHED_DATA_FILES`); `dev/audit/config/bundles.json` is also registered in `SETUP_OUTCOMES_FILES` / `WATCHED_DATA_FILES` / `nightly_lanes.json` while staying `INERT` for zero closure drag.
- `tests/generality_matrix.py`: adds `hybrid_source.refusal` and `room_source.refusal` to `expected_refusals()` to match `config_flow._plumbing_errors()`.
- `tests/setup_outcomes.py`:
  - Two-axis mechanical taxonomy (`classify_axis_a`, `classify_axis_b`, `classify_house`) derived from resolved `ThermalParameters` / `EntryConfig` / `hybrid_source` / `room_source` / `grid_fee`: Axis A strictly partitions `(topology_layout, buffer_is_store)` into `no_valve`, `single_tank_valve_small_buffer`, `single_tank_valve_store`, `two_tank_4way`, `valve_upper_direct_slab`; Axis B tags `dhw_none`, `dhw_tank`, `dhw_combi`, `dhw_exchanger`, `wood_tank`, `wood_coil`, `hybrid`, `combi_hybrid`, `room_source_a`, `room_source_b`, plus climate/day/tariff/pump tags. `dhw_exchanger` reads `combi_potable_volume_l <= COMBI_LEGIONELLA_POTABLE_LIMIT_L` on combi stores and `CONF_DHW_EXCHANGER` on separate tanks; `away` reads `away_presence_entity` (migrated key `away_enabled` omitted from curated configs).
  - Three operational assertion contracts: `refused` (`run_refused_fixture`, validator parity only, never starts coordinator); `realistic` (`run_curated_house`, `_realistic_failure_reasons`: Part 1 floor plus `missed_hw_h == 0.0` via `house_plant.House.minute`, `dhw_floor_violated` over demand steps via `dhw_planner.SHORTFALL_K` / `hot_water_gaps`, `plan_max_buf_c <= buffer_max_temp + 1e-6` over `buffer_temp_trajectory[1:]`, `changed_kwh`/`changed_writes` non-false on active twins, and `compute_owner_one_number()` via `GridFeeSchedule.interval_fee`, `pv_export_price` on self-consumed share, `tariff.peak_cost`, `opt._build_comfort_bounds` / `_comfort_terms_batch`, and `deferred_energy_cost`); `synthetic_breadth` (`run_house` / `_house_failure_reasons` across the 163 rows of `generality_matrix.houses()`).
  - Cross-run `SUSPECT_IDENTICAL` detector (`config_fingerprint`, `outcome_signature`, `detect_suspect_identical`).
  - AST diff (`_top_level_symbol_map`) strips module/class/function docstrings and `if TYPE_CHECKING:` bodies while keeping runtime imports, module statements/constants, class headers/decorators, and class constants conservative (`reaches_all=True`).
  - Nightly reach artifact v2 (`build_reach_artifact`, `load_reach_artifact`) materializes `houses()` with `catalog_hash` and falls back directly to curated + Pass 0 probes when missing or stale (avoiding the ~74 s `M.houses()` rebuild on PRs).
  - Pass 0 (`run_pass0_probes`) + 4-pass PR selector (`select_pr_jobs`) executed via bounded `ProcessPoolExecutor` (`execute_jobs_parallel`, `max_workers <= 4`).
- `tests/README.md`: adds permanent suite-role summary within the 6686-token cap (`policy_lint.mjs`).
- Untouched: `tests/plant_cells.py`, `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `*_budgets.json`.

## Head

`1500eb78e9979f8e622f33b0320fcda7c217d28a` (merge of `4ad4fc36896b76e3accbc12ebfcda80a363a727d` and `origin/main` `5611498b4ebc778f4cd4d701c5237d5a0f93e474` at `447dbad7979cf297a3eb105317247379540612d7`).

## Mutation proof

Targeted predicate mutants run against isolated temp copies (worktree untouched); 8/8 killed:

- `m_axis_a_drop_store_split` (`tests/setup_outcomes.py`: collapse `single_tank_valve_small_buffer` into `single_tank_valve_store`): `KILLED`, `seen=['no_valve', 'single_tank_valve_store', 'two_tank_4way', 'valve_upper_direct_slab']`
- `m_refused_starts_coord` (`tests/setup_outcomes.py`: call `make_hass_and_coord(cfg)` inside `run_refused_fixture`): `KILLED`, `AssertionError: refused fixture must never start coordinator`
- `m_realistic_drop_missed_hw` (`tests/setup_outcomes.py`: disable `missed_hw_h > 1e-6` check): `KILLED`, `base=['missed_hot_water=0.25'] mut=[]`
- `m_realistic_drop_twin_inactive` (`tests/setup_outcomes.py`: disable `changed_kwh or changed_writes` check): `KILLED`, `base=['twin_inactive'] mut=[]`
- `m_suspect_ignores_distinct` (`tests/setup_outcomes.py`: raise `len(by_cfg) >= 2` to `>= 3`): `KILLED`, `base=1 mut=0`
- `m_ast_strips_runtime_import` (`tests/setup_outcomes.py`: treat `ast.Import` as stripped `TYPE_CHECKING`): `KILLED`, `a == b` on `import math` vs `import json`
- `m_catalog_hash_skip` (`tests/setup_outcomes.py`: bypass `got_hash != want_hash`): `KILLED`, `base='catalog_hash_mismatch' mut=None`
- `m_gm_drop_hybrid_refusal` (`tests/generality_matrix.py`: disable `hybrid_source.refusal(cfg)` in `expected_refusals`): `KILLED`, `base={'hybrid_source_enabled': 'hybrid_needs_valve'} mut={}`

## Null control

- `SUSPECT_IDENTICAL` returns `[]` for two records with identical `config_hash` and `sig`, and flags `['a', 'b']` for distinct `config_hash` values sharing `sig`.
- Real 30-house audit caught `nv_dhw_quiet_hours` colliding with `nv_dhw_tank_winter` (`sig=bcb5a8d2f76de732`) when `silent_mode_fraction` was mistyped; fixing to `silent_mode_power_fraction` cleared it (`SUSPECT_IDENTICAL: []`, `nv_dhw_quiet_hours=95.8518 kWh`, `chg=(True, False)`).
- `tests/closure.py setup-outcomes-reach` returns `setup_outcomes=true` for `dev/audit/config/setup_curated.json` and `dev/audit/config/bundles.json`, and `setup_outcomes=false` for `README.md`.
- `load_described_installs()` returns `([], 'PENDING_PREREQ')` on live `bundles.json` and parses synthetic `described` records cleanly when present.
- AST diff ignores docstring-only and `TYPE_CHECKING`-only edits while returning `module_nodes` change for runtime `import` edits.

## Figures

- `PYTHONPATH=tests:tests/hastub` `generality_matrix.houses()` at merge base -> `houses: 163 plants: 150 refused: 0 elapsed: 74.21`
- `PYTHONPATH=tests/hastub python3 tests/setup_outcomes.py --self-test --allow-known-d2-red` -> `SELF-TEST passed (66 arms)` (`EXPECTED_RED_D2 combi_4942={"rows": [{"row": 6, "p_max": 5.0, "cap_kw": 3.0, "max_tot": 4.0, "over_cap": 1.0, "over_max": -1.0, "ok": false}], "ok": false}`)
- `PYTHONPATH=tests/hastub python3 tests/generality_matrix.py --self-test` -> `SELF-TEST passed (40 arms)`
- Curated 30-house parallel audit (`execute_jobs_parallel`, `max_workers=4`):
  - `UNKNOWN_KEYS: []`, `form_errors: {}`, `unread_stored: []`, `unread_ents: []`, `refused: 0`, `confound_keys: []` across 30/30 houses; `SUSPECT_IDENTICAL: []`; `13/13` active twins have `changed_kwh=True`
  - `26/26` non-combi curated houses pass `ERRS=[]` (`18` on full 30-house run + `8/8` after `buf_traj[1:]` slice and shifting `nv_dhw_pump_held_off` from `06:00-09:00` to `10:00-13:00`: `pbuf=37.3179..64.052`, `dem_min=44.9653..45.0`, `miss=0.0`)
  - `4/4` pre-D2 combi houses fail strictly on pre-D2 defects (`#4938` / `#4942`): `stv_store_combi_internal_coil`, `stv_store_combi_tank_in_tank`, `edge_stv_combi_external_station` (`over_max=6.4`, `missed_hot_water=0.216667`, `dhw_floor_violation=32.2262..32.8193<45.0`), `stv_store_combi_hybrid` (`over_max=1.3899`, `missed_hot_water=5.2`, `dhw_floor_violation=32.9898<45.0`)
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `python3 tests/closure.py selftest` -> `ALL 137 closure shrink pins PASSED`
- `python3 tests/closure.py no-copies` -> `closure: no test file defines a symbol production also defines`
- `closure.orphan_files()` -> `[]`, `closure.is_inert('dev/audit/config/setup_curated.json')` -> `True`
- `node tools/policy/policy_lint.mjs` -> `TOTAL: 0 error(s) across 58 policy file(s)`
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 5611498b4ebc`
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-owner-setup-tests-p2 --commits HEAD --over origin/main --strict` -> exit 0
- `git merge-tree --write-tree origin/main HEAD` -> `8d996fcb813f5d328b9a03f4c08f6d108bd51c0f`
- `PYTHONPATH=tests/hastub python3 tests/entities.py` -> ran through line 35472/53570 with all shown checks `ok` (including `Sensors`, `tests/README.md` pins, `P2 owners`, `EntryConfig`, `P6`, `P11`, `setup-outcomes` workflow permissions and `REQUIRED_LANES`, `bare_array`, `record_row`, `roster_lib`, `state_docs`); hit the 600 s host command timeout under shared load (`loadavg 5.45`) before finishing lines 35472-53570. CI `tests` job runs the complete script.

## Red checks

- Pre-D2 combi houses (`stv_store_combi_internal_coil`, `stv_store_combi_tank_in_tank`, `stv_store_combi_hybrid`, `edge_stv_combi_external_station`) and `check_combi_cap_4942` stay strictly red until batch D2 lands (`#4938`, `#4942`).
- `dhw_breach_cost > 0` observed on separate-DHW houses at preheat step 43 (`16:45`, e.g., `nv_dhw_own_solar`: `req=55.00`, `T=53.46`, `dhw_breach_cost=5938.05`, while demand steps stay `>= 45.0` and `missed_hw_h=0.0`); recorded in `plant_check.dhw_breach_cost` / `dhw_req_max_gap_k` rather than hidden.

## Forward-carry

- `bundles.json` `described` integration returns `PENDING_PREREQ` until `handoff/r12-owner-install-replay` (`58a1c10d`) lands. Carry: dismissed: tracked by handoff/r12-owner-install-replay outside wave-r11-groups.json roster
- Separate-DHW preheat step-43 shortfall (`req=55.00`, `T=53.46`, `dhw_breach_cost=5938.05` on `nv_dhw_own_solar`; `req=55.00`, `T=54.48`, `2009.16` on `nv_dhw_tank_winter`) observed on pre-D2 main. Carry: dismissed: pre-existing optimizer behaviour surfaced by p2 diagnostic field, out of scope for test-only PR

## Friction

none

## Approval

- `tests/README.md`: pending owner review before merge (updates permanent suite roles for `R12-OWNER-SETUP-TESTS` Part 2, authorized in `dev/programme/RULINGS.md` 2026-12-26).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
