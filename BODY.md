Implements `R12-OWNER-SETUP-TESTS` Part 2 (tier/category-aware curated setup tests) on top of `origin/handoff/r12-owner-setup-tests-p1` (`4ad4fc36896b76e3accbc12ebfcda80a363a727d`) merged cleanly with `origin/main` (`5611498b4ebc778f4cd4d701c5237d5a0f93e474`). Does not merge `origin/handoff/r12-owner-install-replay` (`58a1c10d0c072911b93a259113092c1e6f05e98d`); missing `described` in `dev/audit/config/bundles.json` is handled gracefully with `PENDING_PREREQ`.

Summary of changes:
- `dev/audit/config/setup_curated.json`: 30 named synthetic realistic houses (`18` `realistic:common` with all 25 `LEARNER_OR_TRIGGER_SWITCHES` resolved off — 3 shipped-ON defaults explicitly `false`, 22 default-`False` omitted so short-circuited coordinator guards are not misread as `unread_stored` — and `stress_axes: []`; `12` `realistic:edge-case` with 1-2 explicit `stress_axes`), plus `5` `refused` validator fixtures.
- `tests/closure.py` & `tools/ci/nightly_lanes.json`: registers `dev/audit/config/setup_curated.json` explicitly in `INERT` (beside `dev/audit/` for zero fast-gate closure drag and no directory widening), `SETUP_OUTCOMES_FILES`, and `setup-outcomes.paths`.
- `tests/setup_outcomes.py`: adds `dev/audit/config/setup_curated.json` to `WATCHED_DATA_FILES`; two-axis mechanical taxonomy (`classify_house`: Axis A strict partition of `(topology_layout, buffer_is_store)`; Axis B orthogonal multi-label tags computed from `ThermalParameters`, `EntryConfig`, `hybrid_source`, `room_source`, `grid_fee`, `process_plant`, and `topology`); diagram-key verification against `topology.describe_setup`; DHW demand-window/idle floor check via `dhw_planner.hot_water_gaps` separate from soft preheat target diagnostic (`dhw_req_shortfall_k`); hard-limit checks; owner one-number objective (`compute_one_number` reusing `GridFeeSchedule.interval_fee`, `pv_export_price`, `tariff.peak_cost`, `_comfort_terms_batch`, `_terminal_cost`); three operational contracts (`refused` without coordinator, `realistic`, `synthetic_breadth`); cross-run `SUSPECT_IDENTICAL` signature detector; `bundles.json` `described` / `PENDING_PREREQ` loader; docstring and `if TYPE_CHECKING:` stripping in `_top_level_symbol_map` while keeping imports and runtime constants conservative (`reaches_all=True`); Pass 0 probes + 4-pass bounded `ProcessPoolExecutor` PR selector (`select_pr_plan`, `run_selected_tasks`) with `catalog_hash`, materialized `houses()` rows, and direct curated+probe fallback.
- `tests/README.md`: adds concise permanent suite roles section within its 6686-token cap.
- Untouched: `tests/plant_cells.py`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, and `custom_components/`.

## Head

`bb20d59cd081f390191cfd8bb400272343010854` (merge base with `origin/main` `5611498b4ebc778f4cd4d701c5237d5a0f93e474`; Part 1 base `4ad4fc36896b76e3accbc12ebfcda80a363a727d`).

## Mutation proof

Eight targeted Part 2 predicate mutants run against isolated temp copies (worktree untouched); every mutant killed:

- `m1_axis_a_collapse_small_buffer` (`classify_house`: collapse `single_tank_valve_small_buffer` into `single_tank_valve_store`): `KILLED`
- `m2_skip_active_twin_check` (`_realistic_failure_reasons`: disable `if not (twin.get("changed_kwh") or twin.get("changed_writes")):`): `KILLED`
- `m3_disable_suspect_identical` (`detect_suspect_identical`: disable `if len(group) >= 2 and len(cfg_hashes) >= 2:`): `KILLED`
- `m4_skip_type_checking_strip` (`_top_level_symbol_map`: disable `if _is_type_checking_if(node):`): `KILLED`
- `m5_skip_catalog_hash_binding` (`main --select`: bypass `catalog_hash == compute_catalog_hash(...)`): `KILLED`
- `m6_allow_learner_on_in_common` (`validate_curated_fixture`: disable learner/trigger switch off check): `KILLED`
- `m7_drop_dhw_floor_check` (`_realistic_failure_reasons`: disable `dhw_gap > dhw_planner.SHORTFALL_K`): `KILLED`
- `m8_drop_unknown_key_check` (`validate_curated_fixture`: disable `if unk:`): `KILLED`

## Null control

- `validate_curated_fixture` rejects `cop_learning_enabled: True` in a `realistic:common` house and rejects unknown config keys.
- `detect_suspect_identical` ignores identical outcomes produced by the same `config_hash` rerun (`sus_same_cfg == []`) while flagging distinct configs with identical outcome signatures.
- `_top_level_symbol_map` produces identical symbol maps for docstring-only and `TYPE_CHECKING`-only edits while returning a changed module fingerprint for runtime import edits (`ma != mimp`).
- `run_refused_contract` passes all `5/5` refused fixtures with `HeatPumpOptimizerCoordinator` patched to raise `AssertionError`.
- `load_described_installs` returns `([], 'PENDING_PREREQ')` when `described` is absent and parses cleanly when `described` is present.
- `closure.is_inert("dev/audit/config/setup_curated.json")` is `True`, `closure.setup_outcomes_decision(["dev/audit/config/setup_curated.json"])` returns `True`, and `closure.setup_outcomes_decision(["README.md"])` returns `False`.
- `--select` with missing or mismatched `catalog_hash` triggers direct curated+probe fallback without invoking `M.houses()`.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/setup_outcomes.py --self-test --allow-known-d2-red` -> `SELF-TEST passed (60 arms)` (`EXPECTED_RED_D2 combi_4942={"rows": [{"row": 6, "p_max": 5.0, "cap_kw": 3.0, "max_tot": 4.0, "over_cap": 1.0, "over_max": -1.0, "ok": false}], "ok": false}`)
- Curated fixture validation (`load_curated_fixture` + `classify_house` + `run_config_validators` + `run_refused_contract`) -> `houses: 30 refused: 5`, `Axis A counts: {'no_valve': 14, 'single_tank_valve_small_buffer': 3, 'single_tank_valve_store': 8, 'two_tank_4way': 3, 'valve_upper_direct_slab': 2}`, `Axis B tags: 34`, `validator errors on curated houses: []`, `refused contract: True 5 0 []`, `bundles described: ([], 'PENDING_PREREQ')`
- Batched live execution of all 30 curated realistic houses via `run_curated_house(..., do_twin=True)` -> `24/24` non-combi houses pass cleanly (`errs=[]`, `us=[]`, `ue=[]`, `flr_gap <= 0.05`, all active twins `changed_kwh=True`); `6/6` combi houses (`rc-15`, `rc-16`, `re-02`, `re-06`, `re-09`, `re-12`) report clean validators/taxonomy/`us=[]`/`ue=[]` and active twins changed (`rc-16`, `re-12`) while catching pre-D2 combi bugs (see Red checks).
- `PYTHONPATH=tests/hastub python3 tests/closure.py selftest` -> `ALL 137 closure shrink pins PASSED`; `closure.orphan_files()` -> `[]`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (every metric within `tests/structure_budgets.json`; `git diff --stat origin/main...HEAD -- custom_components/` empty, architecture score unchanged `dS=0`)
- `node tools/policy/policy_lint.mjs` -> `TOTAL: 0 error(s) across 58 policy file(s)`
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 5611498b4ebc`
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/fix-r12-owner-setup-tests-p2 --commits HEAD --over origin/main --strict` -> exit `0`
- `git merge-tree --write-tree origin/main HEAD` -> `cde5c22f809e74e2b4515f4d06f341964ccc755a`

## Red checks

- Pre-D2 combi detectors in `tests/setup_outcomes.py` remain expected red until batch D2 lands: `combi_4942` (`row 6`, `over_cap=1.0 kW`), and the 6 curated combi houses (`rc-15`: `buffer_over_max=74.50`, `dhw_over_max=74.50`, `dhw_shortfall_k=8.139`; `rc-16`: `buffer_over_max=73.31`, `dhw_over_max=73.31`; `re-02`: `over_p_max=1.1183`, `buffer_over_max=74.50`, `dhw_over_max=74.50`, `dhw_shortfall_k=13.078`; `re-06`: `buffer_over_max=78.89`, `dhw_over_max=78.89`; `re-09`: `over_p_max=6.2147`, `dhw_shortfall_k=14.515`; `re-12`: `over_p_max=7.2000`, `buffer_over_max=74.28`, `dhw_over_max=74.28`, `dhw_shortfall_k=10.824`). `_realistic_failure_reasons` keeps those hard-limit/DHW checks strictly red rather than suppressing them.
- `tests/entities.py` ran through line 36797/53570 before hitting the 600 s wall-clock cap under shared VM contention; all `tests/README.md`, `INERT`, `orphan_files()`, and `_NS_OVERRIDES` checks passed (`closure.orphan_files() == []`). One unrelated environment-only failure appeared at line 2615 (`#2835` `BASH_ENV` profile check in `_stub_path_env`).
- `git diff` scope (`closure.py select`) reports `MODE: FULL` due to Part 1's `.github/workflows/nightly.yml` edit.

## Forward-carry

- `dev/audit/config/bundles.json` `described` integration returns `PENDING_PREREQ` until `r12-owner-install-replay` lands. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses R12-OWNER-INSTALL-REPLAY; handed to the orchestrator
- Post-D2 quiet-box measurement of all 163 breadth houses + 30 curated houses (including `re-10` at 421.9 s shared load and `rc-15`/`rc-16`/`re-02`/`re-06`/`re-09`/`re-12` combi strict verification) remains owed after batch D2 lands. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses R12-OWNER-SETUP-TESTS; handed to the orchestrator

## Approval

Pending the approving review of `@tvofi` (`owner_gate`) for `tests/README.md`. No approval is claimed here.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
