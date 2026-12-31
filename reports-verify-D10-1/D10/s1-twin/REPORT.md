# D10-s1-twin — Home Assistant Integration Quality Scale (Bronze, Silver, M3)

- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Seat**: `D10-s1-twin` (scope `D10-s1`: Bronze & Silver rules for `D10.M1` / `D10.M2`, all 160 modules and all 37 `coverage_tree.sh` scripts for `D10.M3`)
- **Model**: `neon-high`
- **HA floor (`hacs.json`)**: `2025.6.0`
- **Exposure**: Read `dev/audit/config/rotation.json` `D10` round-10/11 metadata prefix (truncated before findings) and the 4 known-open baseline items listed in the dispatch prompt (`D10-s1-03`, `D10-s1-05`, `D10-s2-01`, `D10-s3-01`). Did not read `dev/audit/rounds/round13/D10/s1/`, any other `probe/r13-find-*` or `handoff/audit-r13-*` ref, earlier round reports, issues, or PRs; did not run `gh`.

## Findings Summary

All 8 findings (`D10-s1-71`..`D10-s1-78`) are preserved unchanged from the initial pass (no new defects discovered in the 4 remaining Bronze rules or the full 37-script coverage sweep):

| ID | Step | Severity | Stop class | Class guess | Title | Baseline -> Perturbed |
| --- | --- | --- | --- | --- | --- | --- |
| `D10-s1-71` | `D10.M1` | medium | bug | `I5` | `appropriate-polling` reads `done` while UI flows expose `optimization_interval` driving `update_interval` | `2 -> 0` |
| `D10-s1-72` | `D10.M1` | low | hygiene | `I5` | `config-flow` user step prompts for `CONF_NAME` contrary to HA `config-flow` rule | `1 -> 0` |
| `D10-s1-73` | `D10.M1` | low | bug | `N-entry-data-placement` | Required connection setting `price_entity` is stored in `entry.options` instead of `entry.data` | `1 -> 0` |
| `D10-s1-74` | `D10.M1` | medium | bug | `new` | Reauthentication accepts a different Tibber account and rewrites `unique_id`; context fallback picks `entries[0]` | `1 -> 0` |
| `D10-s1-75` | `D10.M1` | low | hygiene | `I5` | `action-setup` uses plain `async_register_services` instead of `@callback async_setup_services` | `3 -> 0` |
| `D10-s1-76` | `D10.M1` | low | hygiene | `I5` | `dependency-transparency` reads `done` while `manifest.json` uses `>=` ranges instead of exact `==` pins | `2 -> 0` |
| `D10-s1-77` | `D10.M1` | low | hygiene | `I5` | Two entity `unique_id`s repeat their platform name (`climate`, `optimizer_switch`) | `2 -> 0` |
| `D10-s1-78` | `D10.M3` | low | bug | `I3` | `typing_ruler.py` accepts `*-stubs` packages shadowing `py.typed` distributions in the live typing env | `1 -> 0` |

### Finding Notes & Nuances
- **`D10-s1-71`**: `config_flow.py:3234` (`thermal` step) and `config_flow.py:1865` (`tuning` options step) expose `CONF_OPTIMIZATION_INTERVAL`; `coordinator.py:2748` and `coordinator.py:1914` apply it directly to `coordinator.update_interval` (`coordinator_update_interval_follows_option=1`).
- **`D10-s1-72`**: `config_flow.py:1259` prompts `vol.Required(CONF_NAME, default=DEFAULT_DEVICE_NAME)`. Nuance: the integration has no hardware device name and uses this value for multi-entry display titles.
- **`D10-s1-73`**: `entry_config.py:629-634` (`DATA_ONLY`) holds `"name"`, `CONF_PRICE_SOURCE`, `CONF_TIBBER_TOKEN`, and `CONF_WEATHER_ENTITY`, omitting `CONF_PRICE_ENTITY`. On `price_source="entity"` setups (`config_flow.py:2842-2869`), required `price_entity` lands in `entry.options`.
- **`D10-s1-74`**: `validate_tibber_token` (`config_flow.py:429`) queries only `{ viewer { name } }` (no stable account ID) and `async_step_reauth_confirm` (`config_flow.py:3412-3433`) never calls `_abort_if_unique_id_mismatch(reason="wrong_account")`, instead overwriting `entry.unique_id` via `identity_update(...)` and returning `reauth_successful` for a different account token. Separately, `_entry_from_context` (`config_flow.py:3410`) returns `entries[0]` when `entry_id` is absent or unmatched on multi-entry installs (`reauth_context_fallback_wrong_entry=1`).
- **`D10-s1-75`**: `services.py:1594` defines plain `def async_register_services(hass)` (no `@callback`, wrong name) and `__init__.py:270,382` awaits `_async_register_services` via `_async_lazy`. Registration does correctly occur in `async_setup` (not `async_setup_entry`), so this is a shape/hygiene violation against HA's Nov 9, 2026 `home-assistant-invalid-setup-services` check.
- **`D10-s1-76`**: `manifest.json` lists `["numpy>=1.24.0", "scipy>=1.10.0"]`. Custom integrations face a real compatibility trade-off because exact-pinning `numpy`/`scipy` can conflict with HA's own bundled pins; either document the deviation or align pins.
- **`D10-s1-77`**: `climate.py:124` (`<entry_id>_climate`) and `switch.py:85` (`<entry_id>_optimizer_switch`) repeat their platform names. `sensor_gap_advisor` is a feature noun phrase (advising on missing sensors), not a redundant platform suffix. Changing existing `unique_id`s requires entity-registry migration.
- **`D10-s1-78`**: `tests/typing_ruler.py:976` checks only static `requirement_lines(budget)` for `homeassistant-stubs`, and `find_suppression_surfaces()` (`lines 360-390`) prunes virtualenvs whole. `check_pins()` (`lines 563-609`) returned `ok=True` in the shadowed typing venv containing `homeassistant-stubs 2026.9.3` beside `homeassistant 2026.12.4`, yielding 29 false mypy errors (`config_flow.py`: 13, `services.py`: 10, `assistant_flow.py`: 4, `repairs.py`: 2; `arg-type`: 25, `assignment`: 1, `misc`: 3). Excluding `homeassistant-stubs` in a temporary symlinked clean venv flipped `tests/typing_ruler.py --mypy` from 29 errors (`rc=1`) to 0 errors (`ALL 10 typing-ruler checks PASSED`, `rc=0`). CI installs from `tests/requirements-typing.txt` (stub-free), so impact is local/unclean typing environments.

## Known-Open Baseline Items & Non-Findings

All 4 known-open items supplied at baseline no longer reproduce:
- **`D10-s1-03`**: `non_connection_settings_in_data=0`, `setup_options_keys_stored=27` (`bronze_silver_checks.py`).
- **`D10-s1-05`**: `RESULT flow_error_triples=104`, `RESULT unrecovered_flow_error_triples=0` (`tests/config_flow_steps.py`, `rc=0`, `ALL 1445 checks PASSED`).
- **`D10-s2-01`**: `d10_s2_01_reconfigure_lost_edit=0` (`bronze_silver_checks.py`).
- **`D10-s3-01`**: `threadpoolctl_in_manifest=0` (`bronze_silver_checks.py`).

Additional non-findings:
- **4 Bronze rules verified in continuation (`bronze_4pages_check.py`, `rc=0`)**: `common-modules` (`coordinator.py` holds the sole `DataUpdateCoordinator` subclass, `entity.py` holds the sole `CoordinatorEntity` base class), `docs-triggers` (`trigger_sites=0`), `docs-conditions` (`condition_sites=0`), and `docs-high-level-description` (`readme_missing_service_mentions=0`; `README.md` links `developer.tibber.com`, `api.open-meteo.com`, `strutsfarm/ecl110`, `ha-nuclear-whatif`, and describes Home Assistant integration).
- **Full 37-script `coverage_tree.sh` union (`D10.M3`)**: `43618/43734 = 99.73%` (`116` missed, `313` excluded), `config_flow.py` `1148/1148 = 100.00%`, lowest module `fd_gradient.py` `163/171 = 95.32%` (`0` below `95.0%`), `125/160` modules at `100.0%`, `pragmas 8 <= 8`, `COVERAGE RATCHET PASSED` (`rc=0`).
- `climate._async_publish_displace_from_current_action` (`climate.py:254-259`) catches `Exception` and logs `WARNING`, but runs inside `publish_then_refresh`'s entry background task (`entity.py:454-488`), off the synchronous action return path (`swallowed_climate_displace_exceptions=1 -> 0` under `--perturb climate-raise`). Synchronous handlers in `services.py` raise `ServiceValidationError` / `HomeAssistantError`.
- `docs-installation-parameters` / `docs-configuration-parameters`: 4 config entries and 16 options entries lack an exact literal UI label or key substring in `docs/setup.md` + `docs/configuration.md` + `README.md`, mostly due to `(optional)`, `(kW)`, or `(kW/°C)` suffixes; all 14 underlying concepts checked in `docs/configuration.md` are documented.
- Clean stub-free `tests/typing_ruler.py`: `rc=0`, `ALL 15 typing-ruler source checks PASSED`; `--mypy`: `rc=0`, `ALL 10 typing-ruler checks PASSED` (0 errors).

## Bronze & Silver Tier Table (`D10.M2`)

Draft file: `dev/audit/rounds/round13/D10/s1-twin/quality_scale.yaml` (54 rules total: 24 Bronze/Silver `done` including 2 vacuous, 6 Bronze/Silver `todo`, 0 Bronze/Silver `exempt`; 24 Gold/Platinum carried untouched from baseline).

| Rule | Tier | Draft status | Min HA release (if `todo`/new API) | Evidence command | Result |
| --- | --- | --- | --- | --- | --- |
| `action-setup` | Bronze | `todo` | pre-2025.6.0 (`@callback`) | `bronze_silver_checks.py` | `action_setup_shape_violations=3` (`D10-s1-75`) |
| `appropriate-polling` | Bronze | `todo` | pre-2025.6.0 | `bronze_silver_checks.py` | `appropriate_polling_flow_fields=2`, `coordinator_update_interval_follows_option=1` (`D10-s1-71`) |
| `brands` | Bronze | `done` | — | `bronze_silver_checks.py` | `brand_png_assets=8` |
| `common-modules` | Bronze | `done` | — | `bronze_4pages_check.py` + `rules/` index, `file-structure/`, #1098 | `data_update_coordinator_in_coordinator_py=1` (outside `0`), `base_entity_in_entity_py=1` (outside `0`) |
| `config-flow` | Bronze | `todo` | pre-2025.6.0 | `bronze_silver_checks.py` | `config_flow_name_field_present=1` (`D10-s1-72`), `required_price_entity_in_options=1` (`D10-s1-73`), `strings_missing_data_description=0`, `non_connection_settings_in_data=0` |
| `config-flow-test-coverage` | Bronze | `done` | — | Full 37-script `coverage_tree.sh` union + `config_flow_steps.py` | `config_flow.py` `1148/1148` (**100.00%**, `0` miss, `17` excl); subset `1142/1148` (`99.48%`); `unrecovered_flow_error_triples=0` |
| `dependency-transparency` | Bronze | `todo` | N/A (manifest) | `bronze_silver_checks.py` | `unpinned_manifest_requirements=2` (`D10-s1-76`), `threadpoolctl_in_manifest=0` |
| `docs-actions` | Bronze | `done` | — | `bronze_silver_checks.py` | `services_total=18`, `services_undocumented=0`, `service_fields_undocumented=0` |
| `docs-triggers` | Bronze | `done` (vacuous) | — | `bronze_4pages_check.py` + `rules/` index, #1413 | `trigger_sites=0`, `trigger_or_condition_files=0` |
| `docs-conditions` | Bronze | `done` (vacuous) | — | `bronze_4pages_check.py` + `rules/` index, #1413 | `condition_sites=0`, `trigger_or_condition_files=0` |
| `docs-high-level-description` | Bronze | `done` | — | `bronze_4pages_check.py` + `rules/` index, #1155 | `readme_missing_service_mentions=0`; purpose and service links present |
| `docs-installation-instructions` | Bronze | `done` | — | `README.md`, `docs/setup.md` inspection | Marketplace/HACS and manual steps present |
| `docs-removal-instructions` | Bronze | `done` | — | `README.md:351` inspection | Entry removal, 24 `.storage/` files, dashboard resource, uninstall steps present |
| `entity-event-setup` | Bronze | `done` | — | `sensor.py:981-984` inspection | `DutyStepSensor` uses `async_added_to_hass` + `self.async_on_remove` (other 21 subscriptions are non-entity modules) |
| `entity-unique-id` | Bronze | `todo` | pre-2025.6.0 | `bronze_silver_checks.py` | `entities_missing_unique_id=0`, `redundant_platform_in_unique_id=2` (`D10-s1-77`) |
| `has-entity-name` | Bronze | `done` | — | `bronze_silver_checks.py` | `entities_missing_has_entity_name=0` across 87 entities |
| `runtime-data` | Bronze | `done` | — | `bronze_silver_checks.py` | `entry_points_typed_config_entry=12`, `entry_points_bare_config_entry=0` |
| `test-before-configure` | Bronze | `done` | — | `config_flow.py:420,468` inspection | `validate_tibber_token` and `price_entity_error` run before entry creation |
| `test-before-setup` | Bronze | `done` | — | `__init__.py:316`, `coordinator.py:8173,8213` | `async_config_entry_first_refresh()` awaited; `ConfigEntryAuthFailed` / `UpdateFailed` raised |
| `unique-config-entry` | Bronze | `done` | — | `config_flow.py:2883-2888` inspection | `async_set_unique_id` + `_abort_if_unique_id_configured` called (nuance: hashes token; see `D10-s1-74`) |
| `action-exceptions` | Silver | `done` | — | `services.py`, `bronze_silver_checks.py` | Sync handlers raise; `climate.py:258` runs in background task (non-finding) |
| `config-entry-unloading` | Silver | `done` | — | `__init__.py`, `coordinator.py` inspection | Unloads platforms, flushes stores, calls `async_shutdown` / `_release_registrations`, `async_on_unload` |
| `docs-configuration-parameters` | Silver | `done` | — | `bronze_silver_checks.py` + `docs/configuration.md` | `options_fields_missing_exact_label_or_key_in_docs=16` (label drift; concepts present) |
| `docs-installation-parameters` | Silver | `done` | — | `bronze_silver_checks.py` + `docs/setup.md` | `config_fields_missing_exact_label_or_key_in_docs=4` (suffix drift; concepts present) |
| `entity-unavailable` | Silver | `done` | — | Platform `available` overrides | All overrides call `super().available` |
| `integration-owner` | Silver | `done` | — | `manifest.json` | `codeowners: ["@tvofi"]` |
| `log-when-unavailable` | Silver | `done` | `2026.12.0` for `UpdateFailedUnreachable` | `coordinator.py`, `log_latch.py:70` | 0 `_LOGGER.error` in `coordinator.py`; latched ERROR/DEBUG/INFO. New HA 2026.12 `UpdateFailedUnreachable` is newer than `hacs.json` floor `2025.6.0` |
| `parallel-updates` | Silver | `done` | — | `bronze_silver_checks.py` | `platforms_missing_parallel_updates=0` (6/6 platforms) |
| `reauthentication-flow` | Silver | `todo` | pre-2025.6.0 (`_get_reauth_entry`, `_abort_if_unique_id_mismatch`) | `bronze_silver_checks.py` | `reauth_accepts_other_account=1`, `reauth_context_fallback_wrong_entry=1` (`D10-s1-74`) |
| `test-coverage` | Silver | `done` | — | Full 37-script `coverage_tree.sh` union + `tests/coverage_ratchet.py` | **`99.73%`** (`43618/43734`), min module **`95.32%`** (`fd_gradient.py`), `0` below `95.0%`, `COVERAGE RATCHET PASSED` (`rc=0`) |

## `D10.M3` Measurements

### Full 37-Script Statement Coverage (`coverage==7.18.0`, `OPENBLAS_CORETYPE=Haswell`)
- **Union (`coverage_37.json`)**: **`43618 / 43734 = 99.73%`** (`99.7348%`, `116` missed, `313` excluded), **`160/160` modules present**, **`125/160` modules at `100.0%`**. (`coverage combine` reported `Combined 34 files, skipped 3`; 4 scripts recorded 0 line rows: `deployment_shape`, `ha_contract`, `structure`, `typing_ruler`.)
- **`config_flow.py`**: **`1148 / 1148 = 100.00%`** (`0` missed, `17` excluded; budget floor `100.0%`).
- **`tests/coverage_ratchet.py --coverage`**: **`rc=0`**, **`COVERAGE RATCHET PASSED`** (`pragmas 8 <= 8`; package `99.73% >= 96.0%`; `config_flow.py 100.00% >= 100.0%`; `0` modules below `95.0%`).
- **Sibling git-archive verification & `run_always` extras**:
  - `coverage_37_git.json` (replacing stripped-export `deployment_shape.py` and `doc_claims.py` with sibling git-initialized archive runs): **`43618 / 43734 = 99.7348%`** (identical).
  - `coverage_40.json` (adding `harness_headers.py` `156/160` modules): **`43618 / 43734 = 99.7348%`** (identical).
  - `closure.py selftest` (git archive): `rc=0`, `7s`, `0/160` line rows, `ALL 137 closure shrink pins PASSED`.
  - `layout.py` (git archive): `rc=0`, `13s`, `0/160` line rows, `layout self-test: ok`.
  - `harness_headers.py` (git archive): `rc=1`, `560s`, `156/160` modules, `13 of 120 HARNESS HEADER CHECKS FAILED` (all 13 from `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` hitting `SIGXCPU` 480 CPU-s bound under coverage tracing).
  - `deployment_shape.py` (git archive): `rc=0`, `0/160` line rows (runs child `-P` against temp copy), `ALL DEPLOYMENT SHAPE CHECKS PASSED`.
  - `doc_claims.py` (git archive): `159/160` modules, `1 of 493 checks FAILED` (`comment_ratchet`: no ratchet base in single-commit archive; exit status uncaptured directly due to watcher timeout).
  - `arch_score.py`, `arch_score_head.py`: excluded by `coverage_tree.sh` (`package_imports=[]` confirmed via AST).
  - `env_drift.py` (symmetric drift alternative to `golden.py`) and `rolling.py` (`SLOW=1` only, not in default gate): excluded by `coverage_tree.sh` and not run.

#### Per-Script Table (all 37 `coverage_tree.sh` scripts, stripped export)

| Script | Exit `rc` | Wall | Modules with line rows | Verbatim last line |
| --- | --- | --- | --- | --- |
| `features.py` | `1` | `3895s` | `159/160` | `1 of 6435 FEATURE CHECKS FAILED` |
| `features_plan.py` | `0` | `3045s` | `153/160` | `ALL 690 FEATURE CHECKS (PLAN SEAM) PASSED` |
| `features_surface.py` | `0` | `239s` | `154/160` | `ALL 1474 FEATURE CHECKS (surface) PASSED` |
| `features_inputs.py` | `0` | `82s` | `152/160` | `ALL 386 FEATURE CHECKS (inputs) PASSED` |
| `features_model.py` | `0` | `1073s` | `153/160` | `ALL 1199 FEATURE CHECKS (MODEL SEAM) PASSED` |
| `features_actuation.py` | `0` | `671s` | `155/160` | `ALL 740 FEATURE CHECKS (ACTUATION SEAM) PASSED` |
| `features_cycle.py` | `0` | `14s` | `137/160` | `ALL 105 FEATURE CHECKS (CYCLE SEAM) PASSED` |
| `features_dhw.py` | `0` | `260s` | `130/160` | `ALL 217 FEATURE CHECKS (DHW SEAM) PASSED` |
| `entities.py` | `1` | `465s` | `159/160` | `    --output <file>       output to a specific file` |
| `setup_check.py` | `0` | `82s` | `148/160` | `ALL 396 SETUP CHECK CHECKS PASSED` |
| `block_duty.py` | `0` | `32s` | `133/160` | `ALL 286 BLOCK DUTY CHECKS PASSED` |
| `boost_duration.py` | `0` | `2s` | `150/160` | `ALL 75 BOOST DURATION CHECKS PASSED` |
| `doc_claims.py` | `1` | `19s` | `155/160` | `subprocess.CalledProcessError: Command '['git', 'ls-files']' returned non-zero exit status 128.` |
| `wood_advisor.py` | `0` | `2s` | `133/160` | `ALL 38 wood-advisor checks PASSED` |
| `config_flow_steps.py` | `0` | `116s` | `160/160` | `ALL 1445 checks PASSED` |
| `assistant.py` | `0` | `25s` | `150/160` | `ALL 217 assistant checks PASSED` |
| `cycle_lane.py` | `0` | `297s` | `130/160` | `ALL 30 checks PASSED` |
| `structure.py` | `0` | `87s` | `0/160` | `STRUCTURE RATCHET PASSED` |
| `typing_ruler.py` | `0` | `55s` | `0/160` | `ALL 15 typing-ruler source checks PASSED` |
| `ha_contract.py` | `0` | `1s` | `0/160` | `ALL 4 convention checks PASSED` |
| `manual_plan.py` | `0` | `37s` | `152/160` | `ALL 187 manual plan checks PASSED` |
| `open_meteo.py` | `0` | `1s` | `4/160` | `ALL OPEN-METEO CHECKS PASSED` |
| `solar_alignment.py` | `0` | `2s` | `130/160` | `ALL SOLAR ALIGNMENT CHECKS PASSED` |
| `guard_pins.py` | `0` | `72s` | `151/160` | `ALL 1198 GUARD PIN CHECKS PASSED` |
| `debug_collect.py` | `0` | `4s` | `150/160` | `ALL 238 DEBUG COLLECT CHECKS PASSED` |
| `finite_boundary.py` | `0` | `456s` | `156/160` | `ALL 167 FINITE BOUNDARY CHECKS PASSED` |
| `class_ratchet.py` | `1` | `282s` | `160/160` | `RESULT classes=27 controls_run=25 void=1 failed=1` |
| `deployment_shape.py` | `1` | `0s` | `0/160` | `subprocess.CalledProcessError: Command '['git', '-C', '<export>', 'ls-files', '-z', '--', 'custom_components/heatpump_optimizer']' returned non-zero exit status 128.` |
| `golden.py` | `1` | `324s` | `150/160` | `commit message; `--record` is meant to be a decision, not a reflex.` |
| `validate.py` | `0` | `54s` | `48/160` | `NO ISSUES` |
| `edge.py` | `0` | `89s` | `48/160` | `ALL EDGE CASES PASS` |
| `backtest.py` | `0` | `170s` | `48/160` | `ALL 25 BACKTEST CHECKS PASSED` |
| `boost_drift_replay.py` | `0` | `465s` | `130/160` | `ALL 46 BOOST DRIFT CHECKS PASSED` |
| `optimality.py` | `0` | `365s` | `48/160` | `ALL 116 OPTIMALITY CHECKS PASSED` |
| `plan_view.py` | `0` | `6s` | `133/160` | `plan reason codes, price provenance and slot energy OK` |
| `frontend.py` | `0` | `0s` | `2/160` | `ALL FRONTEND CHECKS PASSED` |
| `stress.py` | `1` | `702s` | `54/160` | `9 of 130 STRESS CHECKS FAILED` |

*Notes on the 7 non-zero exits in the stripped export*: `features.py` (1/6435 failed: `recorded_at = 'unknown'`, no `.git`), `entities.py` (missing `.git` for baseline worktree tests and missing stripped `dev/programme/HANDOVER.md`; `a3:`/`a4:` lines are self-test probes), `doc_claims.py` (`git ls-files` exit 128, no `.git`; re-run in git archive above), `deployment_shape.py` (`git ls-files` exit 128, no `.git`; passed `rc=0` in git archive above), `golden.py` (`GOLDEN_MODE=strict`, `56 of 57 GOLDEN SCENARIOS CHANGED` vs canonical fixtures), `class_ratchet.py` (1 check failed: `N-instrument-locator` enumerator printed no `mislocated=` line; `void=1 failed=1`), `stress.py` (8 checks failed because `origin/main` does not resolve without `.git`; 1 memory check saw ~1.5x overhead under coverage `tracemalloc`).

#### Lowest 15 Modules (of 160, `coverage_37.json`)

| Module | Covered / Stmts | Missed | Excluded | Coverage |
| --- | --- | --- | --- | --- |
| `fd_gradient.py` | `163/171` | `8` | `8` | `95.32%` |
| `wood_fuel.py` | `293/301` | `8` | `0` | `97.34%` |
| `fabric_learning.py` | `220/224` | `4` | `0` | `98.21%` |
| `lockstep.py` | `189/192` | `3` | `0` | `98.44%` |
| `__init__.py` | `136/138` | `2` | `3` | `98.55%` |
| `sysid.py` | `1060/1075` | `15` | `0` | `98.60%` |
| `replay_doc.py` | `458/464` | `6` | `0` | `98.71%` |
| `published_plan.py` | `82/83` | `1` | `5` | `98.80%` |
| `defrost.py` | `270/273` | `3` | `0` | `98.90%` |
| `drift.py` | `183/185` | `2` | `0` | `98.92%` |
| `zone_flow.py` | `183/185` | `2` | `3` | `98.92%` |
| `accuracy.py` | `645/652` | `7` | `0` | `98.93%` |
| `learning_freeze.py` | `100/101` | `1` | `0` | `99.01%` |
| `tariff.py` | `551/556` | `5` | `0` | `99.10%` |
| `circulation.py` | `128/129` | `1` | `5` | `99.22%` |

### Strict Typing (`mypy 2.4.1`, `homeassistant 2026.12.4`, Python `3.14.7`)
- **Clean stub-free (`tests/typing_ruler.py --mypy`)**: **`rc=0`**, `ALL 10 typing-ruler checks PASSED`, **0 errors**.
- **Clean stub-free source checks (`tests/typing_ruler.py`)**: **`rc=0`**, `ALL 15 typing-ruler source checks PASSED` (`55s`, `0/160` line rows).
- **With `MYPYPATH=tests/hastub` (clean, no `homeassistant-stubs`)**: **`rc=1`**, **`798` error lines** (`custom_components`: `691`, `tests`: `107`). By code: `no-untyped-call`: 364, `attr-defined`: 222, `no-untyped-def`: 73, `misc`: 53, `untyped-decorator`: 24, `no-any-return`: 20, `arg-type`: 17, `assignment`: 6, `operator`: 6, `type-arg`: 5, `return-value`: 4, `name-defined`: 3, `index`: 1.
- **Shadowed typing env (`homeassistant-stubs 2026.9.3` installed beside `homeassistant 2026.12.4`)**: `tests/typing_ruler.py --mypy` returned `rc=1`, **29 false errors** (`config_flow.py`: 13, `services.py`: 10, `assistant_flow.py`: 4, `repairs.py`: 2; `arg-type`: 25, `assignment`: 1, `misc`: 3) while all Guard 2 pins printed `ok` (`D10-s1-78`).

## Denominator & Unfinished Items

| Step | Enumerator | Universe | Examined | Not reached | Redispatched |
| --- | --- | --- | --- | --- | --- |
| `D10.M1` | `grep -E '^  [a-z0-9-]+:' custom_components/heatpump_optimizer/quality_scale.yaml` | 54 | 30 | 24 (Gold/Platinum owned by `D10-s2`/`D10-s3`) | `C1`: `not_reached`, `C2`: `not_reached` |
| `D10.M2` | `grep -E '^  [a-z0-9-]+:' custom_components/heatpump_optimizer/quality_scale.yaml` | 54 | 30 | 24 (Gold/Platinum owned by `D10-s2`/`D10-s3`) | `C3`: `not_reached` |
| `D10.M3` | `ls custom_components/heatpump_optimizer/*.py` | 160 | 160 | 0 | `C4`: `not_reached` |

## Harnesses
- `dev/audit/rounds/round13/D10/s1-twin/bronze_silver_checks.py` (baseline `rc=0`, 8 orthogonal `--perturb` runs all `rc=0`, `thread_factor=1.0000`, `swapins=0`).
- `dev/audit/rounds/round13/D10/s1-twin/bronze_4pages_check.py` (baseline `rc=0`, `thread_factor=1.0000`, `swapins=0`).
- `dev/audit/rounds/round13/D10/s1-twin/typing_ruler_stubs_check.py` (baseline `rc=0`, `--perturb drop-shadow-stubs` `rc=0`, `--perturb reject-shadow-stubs` `rc=0`, `thread_factor=1.0000`, `swapins=0`).

## Leads
- `D10-s2` | `custom_components/heatpump_optimizer/coordinator.py:_raise_update_failed` | HA Core 2026.12 added `UpdateFailedUnreachable` (info-level unreachable logging for `log-when-unavailable`), newer than `hacs.json` floor `2025.6.0`; verify version-guarded adoption or documentation.
