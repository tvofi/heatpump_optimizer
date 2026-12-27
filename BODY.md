Fix the `tests/generality_matrix.py` comment-ratchet sentence and repair the 4 combi curated fixtures in `dev/audit/config/setup_curated.json` atop `R12-OWNER-SETUP-TESTS` Part 2 (`5b10b8fcfe38cad8d3a152554838ccafe992655c`), merge-clean against `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) and ready to stack directly behind #4952 (`bdbe41165b34677956d01a6ac5430a862238d08e`).

Summary of changes since `5b10b8fcfe38cad8d3a152554838ccafe992655c` (commit `c028605eaff5b35e68ce01552b83acd03c8935cd`, 2 files, +9/-1):
- `tests/generality_matrix.py`: splits the 47-word `Note (verdict 55079a21 Note 4)` comment into two `<= 26`-word sentences so `tests/comment_ratchet.py` and `tests/doc_claims.py` record `0` gained long units (`1914 -> 1914`).
- `dev/audit/config/setup_curated.json`: adds `"floor_return_temp_entity": "sensor.curated_floor_return"` and `"mixing_valve_target": 21.0` to `stv_store_combi_internal_coil`, `stv_store_combi_tank_in_tank`, `stv_store_combi_hybrid`, and `edge_stv_combi_external_station` so `house_plant.settled_states`'s settled `29.18 C` winter slab is wired (instead of cold-booting `slab_temperature=21.12 C` at `-15.5 C` outdoor) and the manual valve regulates to `21.0 C` (instead of `comfort_ceiling=23.0 C`). Assertions in `tests/setup_outcomes.py` stay unweakened; #4967 stacks behind #4952.

Summary of earlier changes (`70164aca95907e035ddb3b8833a61cf341d77e11` and `4c52b12ce72a2683ab2cec3a28f8b0ee41395b74`):
- Updates `tests/entities.py` `nightly_gate` checks to include `setup-outcomes` when `tests/mutation_table.py` changes and in forced/partial `outputs()` checks.
- Routes `q_el = pw + dq` on combi stores and series-flow `source_kw_schedule` in `check_plant_and_dhw_floor`, includes planned second-source fuel cost in `compute_owner_one_number` (with `c_band` floor `1.0`), bounds `house_plant.settled_states` by `top_max`, hashes full curated scenario fields in `compute_catalog_hash`, and enforces v2 schema checks in `load_reach_artifact`.
- Untouched: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, and `custom_components/`.

## Head

`c028605eaff5b35e68ce01552b83acd03c8935cd` atop `5b10b8fcfe38cad8d3a152554838ccafe992655c` (delivery row `dev/programme/delivery/4967.md`), `c6871c10978ee1b4457471f8ef4ee94b345afd3e` (merge of `origin/main` `9b4f4fb45d4dd7417371791391c03f9001b3b253`), and `4c52b12ce72a2683ab2cec3a28f8b0ee41395b74` / `70164aca95907e035ddb3b8833a61cf341d77e11`.

## Mutation proof

Delta pin check (`5b10b8fcfe38cad8d3a152554838ccafe992655c..c028605eaff5b35e68ce01552b83acd03c8935cd`):
- At `5b10b8fcfe38cad8d3a152554838ccafe992655c`, `tests/comment_ratchet.py` refused `tests/generality_matrix.py` (`long units 0 -> 1`, `scope total 1914 -> 1915`), and against #4952 (`bdbe41165b34677956d01a6ac5430a862238d08e`) all 4 combi curated fixtures still failed `dhw_floor_violation=36.6969..39.2774<45.0` due to cold-booted `slab_temperature=21.12 C` and `mixing_valve_target=0.0` (`23.0 C` ceiling).
- At `c028605eaff5b35e68ce01552b83acd03c8935cd`, `tests/comment_ratchet.py` passes (`1914 -> 1914`), `tests/doc_claims.py` passes (`ALL 486 checks PASSED`), and against #4952 (`bdbe41165b34677956d01a6ac5430a862238d08e`) `check_combi_cap_4942((6,))` passes (`ok=True`, `max_tot=3.0`, `over_cap=0.0`) and all 4 combi curated houses pass with `errs=[]` (`over_max=0.0`, `dhw_floor_min_c=46.8421..47.9785 >= 45.0`, `missed_hw_h=0.0`). Dropping either `floor_return_temp_entity` (`dhw_floor_min_c=40.3772 < 45.0`) or `mixing_valve_target=21.0` (`dhw_floor_min_c=41.0077 < 45.0`) re-triggers `dhw_floor_violation` under #4952.

Carried delta and 15/15 predicate mutants (`tests/entities.py` and `tests/setup_outcomes.py`, unchanged at `c028605eaff5b35e68ce01552b83acd03c8935cd`):
- All 6 targeted `tests/entities.py` `nightly_gate` checks pass (`tests/mutation_table.py` in `job_reads("setup-outcomes")`, `206` reads, `0` unreached).
- 15/15 in-memory predicate mutants killed on `tests/setup_outcomes.py` (`M_drop_source_fuel_cost`, `M_revert_c_band_025`, `M_plant_drop_source_kw`, `M_plant_hardcode_15m`, `M_plant_drop_away_target`, `M_catalog_drop_climate`, `M_catalog_drop_price_shape`, `M_catalog_drop_day`, `M_catalog_drop_house_size`, `M_catalog_drop_stress_axes`, `M_drop_schema_version`, `M_drop_empty_curated`, `M_drop_generic_tag_filter`, `M5_drop_refused_tier_skip`, `M_diff_two_dot_show`).

## Null control

- Two-sided combi control at `c028605eaff5b35e68ce01552b83acd03c8935cd`:
  - Against pre-D2 `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`), all 5 combi checks still fail on the unmerged D2 combi physics defects (`combi_4942`: `over_cap=1.0`; `stv_store_combi_internal_coil`: `over_max=5.4863, dhw_floor_violation=41.5169<45.0`; `stv_store_combi_tank_in_tank`: `over_max=6.2705, dhw_floor_violation=41.9903<45.0`; `stv_store_combi_hybrid`: `over_max=3.5857, dhw_floor_violation=31.6797<45.0`; `edge_stv_combi_external_station`: `over_max=5.4509, dhw_floor_violation=31.4014<45.0`, all `_is_known_d2_combi_only == True`).
  - Against #4952 (`bdbe41165b34677956d01a6ac5430a862238d08e`), all 5 combi checks pass with `0` errors (`combi_4942`: `ok=True, max_tot=3.0, over_cap=0.0`; `stv_store_combi_internal_coil`: `errs=[], dhw_min=47.7628`; `stv_store_combi_tank_in_tank`: `errs=[], dhw_min=46.8421`; `stv_store_combi_hybrid`: `errs=[], dhw_min=47.7628, source_fuel_cost=12.543629`; `edge_stv_combi_external_station`: `errs=[], dhw_min=47.9785`), and all 30 curated fixtures pass `run_config_validators` with `form_errs={}`.
- Carried `tests/setup_outcomes.py` and `tests/entities.py` controls hold unchanged (`compute_owner_one_number` fuel reconciliation, `detect_suspect_identical` `REFUSED_TIER` skip, three-dot `diff_changed_symbols`, `GENERIC_AXIS_B_TAGS` filter, `load_reach_artifact` v2 schema validation).

## Figures

Verified at `c028605eaff5b35e68ce01552b83acd03c8935cd`:
- `python3 tests/comment_ratchet.py` -> `RESULT base=9b4f4fb45d4d files=264 long_units_base=1914 long_units_head=1914` (`comment_ratchet: OK`)
- `python3 tests/doc_claims.py` -> `ALL 486 checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/setup_outcomes.py --self-test --allow-known-d2-red` -> `SELF-TEST passed (87 arms)`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `python3 tests/closure.py no-copies` -> `closure: no test file defines a symbol production also defines`
- `python3 tests/env_drift.py --claims-only origin/main` -> `claims hygiene: origin/main ok`
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` -> `CI PREDICT: no closures, fast, governance or instrument red predicted against 9b4f4fb45d4d`
- `python3 -I tools/audit/seat/ref_privacy.py --check` -> `38 file(s) with a push site, 14 guarded, 5955 line(s) added since 9b4f4fb45d4d judged, 0 refused`
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 9b4f4fb45d4d`

Carried from `70164aca95907e035ddb3b8833a61cf341d77e11` / `4c52b12ce72a2683ab2cec3a28f8b0ee41395b74` (unchanged files):
- `PYTHONPATH=tests/hastub python3 tests/house_plant.py --self-test` -> `SELF-TEST passed (9 arms)`
- `python3 tests/closure.py selftest` -> `ALL 137 closure shrink pins PASSED`
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/features_freeze.py --check` -> `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `node tools/policy/policy_lint.mjs` -> `TOTAL: 0 error(s) across 58 policy file(s)`

## Red checks

- `tests / fast (3.14, 4/4)` (red at `5b10b8fcfe38` in run `52152908892`): `tests/doc_claims.py` comment-length ratchet refused one 47-word sentence in `tests/generality_matrix.py` (`long units 0 -> 1`, `scope total 1914 -> 1915`). Process state: **(b)** — `python3 tests/comment_ratchet.py` already exists (`~3.5 s` local run vs `~480 s` CI shard) and was not re-run after adding the verdict note. Cost test: `cost(existing detector) = 0 s` additional standing cost; running `comment_ratchet.py` on every edit hook would add `~3.5 s/edit` (`>35 s/session` recurring) against `<10 s/PR` expected defect cost. Countermeasure: split the sentence at `c028605eaff5b35e68ce01552b83acd03c8935cd` (`comment_ratchet.py` `1914 -> 1914`, `doc_claims.py` `ALL 486 checks PASSED`); no new detector built.
- `tests / setup-outcomes` (red at `5b10b8fcfe38` in run `52152908892`): failed on `pass0: combi_4942` and the 4 combi curated cells (`stv_store_combi_internal_coil`, `stv_store_combi_tank_in_tank`, `stv_store_combi_hybrid`, `edge_stv_combi_external_station`). Two joint causes: (1) `origin/main` predates #4952 (`R12-D2-COMBI-V1133`, `bdbe41165b34677956d01a6ac5430a862238d08e`), so `#4942` (`combi_4942` `over_cap=1.0`) and `#4938` (`over_max>0`) genuinely fail on `origin/main` until #4952 lands; and (2) the 4 new combi curated fixtures in `dev/audit/config/setup_curated.json` omitted `floor_return_temp_entity` (cold-booting `slab_temperature=21.12 C` instead of `settled_states`'s `29.18 C`) and `mixing_valve_target` (defaulting `0.0` to `comfort_ceiling=23.0 C`), leaving `dhw_floor_violation=36.70..39.28<45.0` even under #4952. Process state: **(c)** — `--self-test --allow-known-d2-red` masked `dhw_floor_violation=` under `KNOWN_D2_COMBI_ERR_PREFIXES` without probing the new curated combi cells against #4952's tree. Cost test: a standing cross-PR solver probe adds `>120 s/run` recurring cost for a one-off pre-#4952 stacking dependency (`P(recurrence) -> 0` once #4952 merges), failing the cost test. Countermeasure: wired `floor_return_temp_entity` and `mixing_valve_target: 21.0` on the 4 combi curated fixtures at `c028605eaff5b35e68ce01552b83acd03c8935cd` (verified `0` errors across all 5 combi checks against `bdbe41165b34677956d01a6ac5430a862238d08e` while keeping assertions unweakened so #4967 stacks behind #4952); no new detector built.
- `tests / nightly-status` (red at `5b10b8fcfe38` in run `52152908892`): grades `main`'s last scheduled Nightly workflow state; named here because this PR touches `REPORTER_INPUTS` (`.github/workflows/nightly.yml`, `tests/nightly_status.py`, `tools/ci/nightly_lanes.json`), whose local `tests/entities.py` pins pass (`6/6`). Owned by `main`'s scheduled Nightly lane; no branch-local countermeasure (`0 s`).
- `gate` (red at `5b10b8fcfe38` in run `52152908892`): required rollup check reflecting `tests / fast (3.14, 4/4)` and `tests / setup-outcomes` answered above; no separate defect or cheaper detector.
- `code-scanning alert 89 (py/redos)` and `code-scanning alert 90 (py/redos)`: pre-existing open CodeQL alerts on `origin/main` at `dev/audit/harnesses/mutant_guard.py:193`, untouched by this PR's diff; outside this PR's scope, no branch-local countermeasure.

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
