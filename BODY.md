Implements Part 1 (p1) of the approved `R12-OWNER-SETUP-TESTS` design (`refs/heads/design/r12-owner-setup-tests` at `40810414ff427966bb50d2bd6d5de59c5a650f43`, approved in `refs/heads/design-verdict/r12-owner-setup-tests` at `55079a21fbc8396a25cb22ac947e2c5f82ea24ee`) on `origin/main` (`60032bc8ebd4111caea1bf870c59f3c9be7a737d`).

No production file under `custom_components/` is modified. Versions, `manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, and golden claim files are untouched. Part 2 (followed day, 3 arms at 30 min + 1 baseline arm at 2 h = 156 cycles/house, `(house, arm, interval)` shard cap lock, `house 23` investigation) and sibling imports of `tests/house_plant.py` await post-D2 quiet-box measurement; code-owned files `.github/workflows/nightly.yml`, `.github/workflows/tests.yml`, and `tests/closure.py` require `@tvofi` review at merge.

What lands in p1:
- `tests/house_plant.py`: shared independent thermal plant (`Plant`, `House`, `household_draw_profile`, `measured`, `settled_states`) taken from `853350e6f2b362047bb14d9a3379c612daa2a6e6:proto/loop.py` with the `House` repairs of `r12_slow_device_cycles.py` (`019f403f`) and wood-coil / direct-slab / `equal_back` options of `r12_circulation_tank_stop.py` (`430315d2`; verdict cited `c1ed98e9` before merge of `60032bc8`). Imports `valve_store.two_zone_uas`, `valve_store.valve_ua`, and `TM.DHW_WOOD_COIL_EFFECTIVENESS`; replaces fixed `2.2 kW` draws with `ThermalModel(p).dhw_draw_rates`. Designed to be imported, not copied, by `R12-OWNER-SLOW-DEVICE-FALLBACK` and `dev/audit/harnesses/r12_circulation_tank_stop.py`.
- `tests/generality_matrix.py`: upgrades `validate_optimizer_result` to check the combined sum `power_schedule + dhw_power_schedule <= max_power_kw` (plus DHW schedule length), and adds `houses()` with `grid_fee_mode` removed from `base_axes` and owned exclusively by `day`, derived `DEFAULT_*_ENABLED` switches from `const.py` (30 shipped-off, 5 shipped-on, 31 binary axes), `SWITCH_COMPANIONS` applied after the switch loop, `gate_switches_by_forms` enabled, and combi option ON. Note 4 accuracy: after `gate_switches_by_forms` drops `dhw_wood_coil_enabled` on `i=114`, 3 gated `combi + wood_coil + wood_tank + mode` rows remain (`i=37, 51, 93`); all 13/13 install combinations from `handoff/r12-owner-install-replay` (`58a1c10d`) remain present.
- `tests/setup_outcomes.py`: copy-free read proof (`CopyFilter` + `TrackedRaw` suppressing `dict`/`{**m}`/`items`/`values`/`iter`), list-valued entity keys (`_entity`, `_entities`, `_sensor`, excluding `CONF_TIBBER_TOKEN`), refusal on non-empty `unread_ents`/`unread_stored`, derived field checks including `price_risk_lambda` and configured `comfort_weight`/`cycling_cost` when learners are off (Note 1), aligned `exp_peak_thresh = float("inf")` fresh-month comment (Note 2), `fault_hold` `CONF_HEAT_PUMP_FAULT_ENTITY` verification (Note 3), outer-boundary HTTP/service/state feeds (`price_source="tibber"`, `weather.get_forecasts`, `solar_source="open_meteo"`), seeded monthly `peak_tracker` peaks for `power_tariff`, `own_solar` on sunny climates, coordinator-driven `quiet_windows.py` caps, 3 cycles + pre-cold own-climate + cold rerun + unconfounded twin (`twin -> day` format, Note 5) + let-go, 55-row combi 24 h lane + `#4942` coordinator-driven cap + `#4939`/`#4941` step-size check, cooling house across all 8 `pump_mode.cooling_spellings()` and both `no_cooling_circuit` values, `sys.monitoring` `PY_START` reach recorder (restarting events across houses), PR selector executing selected/fallback houses with module-constant and class-constant AST rules + setup-outcomes input files, and `--nightly` / `--select` failure enforcement via `_house_failure_reasons` (`finite`, `over_max`, `over_cap`, `settle_src`, `cold_rerun`, `twin_res`).
- Closure and CI wiring: classifies `house_plant.py` and `setup_outcomes.py` as `NOT_A_TEST` in `tests/closure.py` and `tests/run.sh`, adds `setup-outcomes-reach` to `tests/closure.py` (including `tests/harness.py`, `tests/profiles.py`, and `tests/hastub/`), records Linux closure for `tests/class_ratchet.py` in `tests/closures.json` via `derive_closures.sh --single`, wires `setup-outcomes` in `.github/workflows/nightly.yml` (inheriting `contents: read` floor, uploading `setup-outcomes-reach` artifact, registered in `nightly_status.REQUIRED_LANES`, `nightly_gate.py`, `nightly_lanes.json`), and adds the unrequired PR selector job `setup-outcomes` in `.github/workflows/tests.yml` with job-level `permissions: { contents: read, actions: read }` (`fast` job permissions unchanged; `tests/entities.py` `_NS_OVERRIDES` and `_NS_LIVE` updated; artifact query filters `expired == false`).

Round 2 repairs (after blocked review `2716079660c0e06e8383e9b07562408ce0e04c26`):
- `--select` now executes `run_house` on every selected or fallback house and returns non-zero on failure; `diff_changed_symbols` treats `tests/setup_outcomes.py`, `tests/house_plant.py`, `tests/generality_matrix.py`, `tests/harness.py`, `tests/profiles.py`, and `tests/hastub/` as `reaches_all=True`; `tests/closure.py` `SETUP_OUTCOMES_FILES` / `setup_outcomes_reach` aligned with `nightly_lanes.json`; `.github/workflows/tests.yml` filters non-expired `setup-outcomes-reach` artifacts.
- `ReachRecorder.__enter__` and `__exit__` call `sys.monitoring.restart_events()` so `PY_START` remains active across consecutive houses.
- `TrackedRaw.items()` and `TrackedRaw.values()` return `self._data.items()` / `self._data.values()` so views never leak unread keys through `__getitem__`.
- `_top_level_symbol_map` fixes its return type annotation to `tuple[dict[str, str], bool, str]` and includes class headers/decorators and class-body constants/attributes in `module_nodes`.
- `--nightly` and `--select` enforce `_house_failure_reasons` across `out`, `cold_rerun`, and `twin` (`refused`, `form_errors`, `finite is not True`, `over_max > 1e-6`, `over_cap > 1e-6`, `settle_src != "plant"`, `twin.confound_keys`), and `tr_fm` restores the prior `tracking["on"]` value.

## Head

`4ad4fc36896b76e3accbc12ebfcda80a363a727d` (base `origin/main` `60032bc8ebd4111caea1bf870c59f3c9be7a737d`).

## Mutation proof

Targeted predicate mutants run against isolated temp copies (worktree untouched); every mutant killed:

- `gm_drop_sum_check` (`tests/generality_matrix.py`: disable `if float(tot.max()) > max_power_kw + 1e-6:`): `rc=1`, `FAIL null control: heating+DHW sum over max caught:`
- `gm_drop_companion_after_loop` (`tests/generality_matrix.py`: empty `companions_needed` post-loop dict): `rc=1`, `FAIL SWITCH_COMPANIONS applied after switch loop:`
- `gm_keep_grid_fee_mode_in_base` (`tests/generality_matrix.py`: remove `grid_fee_mode` from `BASE_AXES_OWNED_BY_DAY`): `rc=1`, `FAIL grid_fee_mode moved from base_axes to day:`
- `so_disable_copy_filter` (`tests/setup_outcomes.py`: bypass `CopyFilter.on_getitem` buffer): `rc=1`, `after_copies=['dhw_tank_volume', 'totally_unused_fake_key']`
- `so_drop_list_entity_keys` (`tests/setup_outcomes.py`: remove `"_entities"` from `ENTITY_KEYS` suffix match): `rc=1`, `unread_ents=[]`
- `so_skip_price_risk_lambda` (`tests/setup_outcomes.py`: re-add `price_risk_lambda` to `SKIP_OC_RUNTIME` and drop update): `rc=1`, `oc_diff=[]`
- `so_drop_module_constant_rule` (`tests/setup_outcomes.py`: skip non-def/class AST nodes in `_top_level_symbol_map`): `rc=1`, `'' ''`
- `tools/ci/nightly_gate.py:50 LINE_REVERT` (revert `LANES` removing `"setup-outcomes"` in isolated temp copy): `rc=1`, `KeyError: 'setup-outcomes'` in `outputs(...)`
- `m1_select_no_exec` (`tests/setup_outcomes.py`: early `return 0` before running `chosen` in `--select`): killed (`called=[]`, expected `[0]`)
- `m2_reach_no_restart` (`tests/setup_outcomes.py`: omit `sys.monitoring.restart_events()` in `ReachRecorder`): killed (`r1=36`, `r2=0`, expected `r2==r1`)
- `m3_tracked_raw_items_values` (`tests/setup_outcomes.py`: remove `TrackedRaw.items`/`values`): killed (`ok=False`, `after_raw_copies=['unused_a', 'unused_b', 'used_c']`)
- `m4_class_constant_ast_gap` (`tests/setup_outcomes.py`: restore `elif not prefix:` in `_top_level_symbol_map`): killed (`c1 == c2`, expected `c1 != c2`)
- `m5_nightly_ignores_limits` (`tests/setup_outcomes.py`: revert `--nightly` failure check to ignore `over_max`/`finite`/`settle_src`): killed (`rc=0` on `over_max=1.0, finite=False`, expected `rc=1`)

## Null control

Failing-first observations on unmodified base `60032bc8ebd4111caea1bf870c59f3c9be7a737d`:
- `validate_optimizer_result` accepted heating `3.0` + DHW `3.0` on a `5.0 kW` pump: `BASE validate_optimizer_result sum (3.0+3.0 on 5.0 kW): True status=ok sav=5.0`.
- Naive `EntryConfig.__getitem__` tracking without `CopyFilter` falsely credited an unused key after `dict(ec)`: `BASE naive copy tracking after dict(ec): ['dhw_tank_volume', 'totally_unused_fake_key']`.
- Base `generality_matrix.py` had `73` rows and `combi_enabled_rows: 0`.

Null control at head `4ad4fc36896b76e3accbc12ebfcda80a363a727d`:
- Same minimal house run twice in `tests/setup_outcomes.py --self-test` yields identical `(kwh, dhw_kwh, max_tot)`.
- `tests/house_plant.py --self-test` confirms `settled_states` determinism across identical seeds.
- `tests/closure.py setup-outcomes-reach` returns `setup_outcomes=false` on `README.md` and `setup_outcomes=true` on `dev/audit/config/objective.json`, `custom_components/heatpump_optimizer/tariff.py`, `tests/house_plant.py`, `tests/harness.py`, `tests/profiles.py`, and `tests/hastub/foo.py`.

Expected-red D2 combi detectors on `60032bc8ebd4` (prior to batch D2 landing):
- `check_combi_cap_4942((6,))` driven through `HeatPumpOptimizerCoordinator` + `quiet_windows.py` fires on `#4942`: `row 6`, `p_max=5.0`, `cap_kw=3.0`, `max_tot=4.0`, `over_cap=1.0`, `over_max=-1.0`, `ok=false`.
- `check_combi_24h_lane(max_rows=5)` fires on `#4938`: `row 6`, `over_max_total_power=7.6164>6.0000`, `p_max=6.0`, `ok=false`.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/house_plant.py --self-test` -> `SELF-TEST passed (9 arms)` (at ancestor `1db04a23401`, unchanged in r2)
- `PYTHONPATH=tests/hastub python3 tests/generality_matrix.py --self-test` -> `SELF-TEST passed (40 arms)` (at ancestor `1db04a23401`, unchanged in r2)
- `PYTHONPATH=tests/hastub python3 tests/setup_outcomes.py --self-test --allow-known-d2-red` -> `EXPECTED_RED_D2 combi_4942={"rows": [{"row": 6, "p_max": 5.0, "cap_kw": 3.0, "max_tot": 4.0, "over_cap": 1.0, "over_max": -1.0, "ok": false}], "ok": false}` and `SELF-TEST passed (39 arms)`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (every metric within `tests/structure_budgets.json`)
- `node tools/policy/policy_lint.mjs` -> `TOTAL: 0 error(s) across 58 policy file(s)`
- `python3 tests/closure.py selftest` -> `ALL 137 closure shrink pins PASSED`
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-owner-setup-tests-p1 --commits HEAD --over origin/main --strict` -> exit 0
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 60032bc8ebd4`
- `git merge-tree --write-tree origin/main HEAD` -> `00b5be1ffe5f2b569ee3d6e74f76ad7a759afb0e`

## Red checks

- `tests/setup_outcomes.py` combi detectors (`#4942` row 6 `over_cap=1.0 kW`, `#4938` row 6 `over_max_total_power=7.6164>6.0000`) are expected red on pre-D2 base `60032bc8ebd4`; batch D2 owns the production fix, and `nightly.yml` invokes `tests/setup_outcomes.py --nightly` strictly (without `--allow-known-d2-red`).

## Forward-carry

none

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
