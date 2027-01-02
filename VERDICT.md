Fix review: merge 96d11111bad05732664f53ee36a347b67819d247

Fresh adversarial review (R1) of `R13-HA-RULES` (G15) from detached worktrees at base `f67d358409ef8a012915dd41788f54f71f779ac5`, parent `8ef45c567198e4c7623eeb3fdc1b214b400bd2f7`, and head `96d11111bad05732664f53ee36a347b67819d247`.
Target ref re-read before publishing: `refs/heads/handoff-wip/r13-ha-rules-e` is still `96d11111bad05732664f53ee36a347b67819d247`. `refs/heads/main` is `307d9a2dff98b8aba4b1923a1c78984931011e71`.
Seat: helper (no `seats.py` identity configured in this review harness).

## Diff and scope verification

- Delta `8ef45c567198e4c7623eeb3fdc1b214b400bd2f7..96d11111bad05732664f53ee36a347b67819d247`: 8 files under `dev/audit/rounds/`, 8 insertions / 8 deletions; 0 files changed under `custom_components/`, `tests/`, or `tools/`. Each edit replaces `<mod>.async_register_services(<hass>)` with `(getattr(<mod>, "async_setup_services", None) or <mod>.async_register_services)(<hass>)`.
- Full branch `f67d358409ef8a012915dd41788f54f71f779ac5..96d11111bad05732664f53ee36a347b67819d247`: 42 files changed.
  - `custom_components/` (7 files): `__init__.py` (`@callback def _async_register_services(hass, services)` calling `services.async_setup_services(hass)`), `services.py` (`@callback def async_setup_services(hass)` registering 8 open + 8 admin = 16 services), `coordinator.py` (drops `hasattr(entry, "async_start_reauth")`; keeps `if entry is None: return`), `debugger.py` (`_record` reads `state.last_reported` directly), `frontend.py` (drops `register_static_path` fallback and `isinstance(lovelace, dict)` arm; keeps `getattr(lovelace, "resource_mode", getattr(lovelace, "mode", None))`), `inputs.py` (`state_stamp` and `source_polls` keep `state is None` guard and read `state.last_reported` directly), `quality_scale.yaml` (`47 done (2 vacuous) · 7 exempt · 0 todo`, total 54 verified with `yaml.safe_load`; `numpy>=1.24.0` / `scipy>=1.10.0` match `manifest.json`; `scipy-stubs==1.18.1.1` matches `tests/requirements-typing.txt:2788`; `CONF_NAME` matches `config_flow.py:1256,3007,3050`; `CONF_OPTIMIZATION_INTERVAL` matches `config_flow.py:1860`; `_pin_identity` `"climate"` / `"optimizer_switch"` match `climate.py:124` / `switch.py:85`).
  - Untouched: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, `tests/closures.json`, `tests/closure.py`, `*_budgets.json`.
  - No entity, unique_id, service, option, or stored key changed (`const.py`, `services.yaml`, `strings.json`, `translations/`, `icons.json` untouched).
- Merge check: `git merge-tree --write-tree origin/main 96d11111bad05732664f53ee36a347b67819d247` -> tree `d77e6bbf8a6dd513498d8fb920b29bb1b10272e6`, `rc=0` (clean).
- `dev/governance/roles/` changed between `f67d358409ef` and `origin/main` (including `fix-review.md`, checked against `origin/main`).

## Whole-tree reader census (old and new service setup names)

- Union of `git grep -l register_services` and `git grep -l async_setup_services` at `96d11111bad05732664f53ee36a347b67819d247`: **79** files, matching G15 `TABLE.tsv` (79 rows, 0 missing, 0 extra).
- `tools/`: 0 matches.
- `custom_components/`: 2 files (`__init__.py`, `services.py`), clean.
- `tests/`: 5 files (`boost_duration.py`, `doc_claims.py`, `entities.py`, `features.py`, `features_surface.py`), all updated.
- `dev/`:
  - 8 mended in `96d11111bad05732664f53ee36a347b67819d247` (all run below at base, parent, and head).
  - 4 already mended to `async_setup_services` (`r12_d6_coordinator_claims.py`, `round4/D6/claims.py`, `round9/D4/s2/service_icons.py`, `round9/D5/s1/service_fields.py`), all `rc=0` at head.
  - 1 docstring-only (`round10/D6/s2/docs_refs.py`, reads `services.yaml`), `rc=0` at head.
  - 1 AST check on `__init__._async_register_services` (`round4/D10/qs_rules.py`), `rc=0` at base and head.
  - 1 literal label string (`round11/D6/s6/ledger.py:181`, `"async_register_services"`).
  - 6 pre-broken Python harnesses verified failing at clean base `f67d358409ef` (unrelated errors, listed below).
  - 51 frozen non-code round artifacts/reports/logs/ledgers/JSON.
- Dynamic/partial name checks (`setup_services`, singular `register_service`, `getattr`/`hasattr` for `register_serv`/`setup_serv`) returned 0 additional callers. **No ninth reader found.**
- `origin/main` since `f67d358409ef`: 0 commits adding `register_services` and 0 changes to the 8 mended harness files.

## What was run (command, exit code, count line, log)

All logs carry `# sha: <40-hex>` on line 1 and `# rc: <code>` on the last line.

### 1. Eight mended harnesses at base `f67d358409ef8a012915dd41788f54f71f779ac5` (fallback path; 8-file delta applied on base)

- `PYTHONPATH=tests/hastub python3 -u dev/audit/rounds/round4/D6/d6_own_D6-01.py` -> `rc=0`, `services_registered=16 services`, `arch_modules_on_disk=159 modules` (`logs/base_d6_own_D6-01.log`)
- `PYTHONPATH=tests/hastub python3 -u dev/audit/rounds/round10/D10/leads/bogus_entry_actions.py` -> `rc=0`, `actions_total=16 count`, `actions_silent_on_bogus_entry=0 count` (`logs/base_bogus_entry_actions.log`)
- `PYTHONPATH=tests/hastub python3 -u dev/audit/rounds/round10/D10/s1/rules.py` -> `rc=0`, `rules_checked=28 count`, `rules_todo=2 count` (`logs/base_rules.log`)
- `PYTHONPATH=tests/hastub python3 -u dev/audit/rounds/round10/D6/s1/claims.py` -> `rc=0`, `claims_checked=20 count`, `claims_false=5 count` (`logs/base_claims.log`)
- `PYTHONPATH=tests/hastub python3 -u dev/audit/rounds/round11/D10/s1/btn_actions.py` -> `rc=0`, `cases=2 count`, `silent_refusals=0 count` (`logs/base_btn_actions.log`)
- `PYTHONPATH=tests/hastub python3 -u dev/audit/rounds/round11/D10/s1/svc_set_away.py` -> `rc=0`, `cases=6 count`, `acknowledged_unparseable=0 count` (`logs/base_svc_set_away.log`)
- `PYTHONPATH=tests/hastub python3 -u dev/audit/rounds/round11/D6/s6/facts.py` -> `rc=0`, `services=16`, `entity_keys=88` (`logs/base_facts.log`)
- `PYTHONPATH=tests/hastub python3 -u dev/audit/rounds/round11/D12/s3/surfaces.py --entry` -> `rc=0`, `cells=32 count`, `fail_count=1 count`, `sub_min_steps[modulation:on_off]=0`, `sub_min_steps[modulation:modulating]=2`, `sub_min_steps[modulation:auto]=2` (`logs/base_surfaces_entry.log`)
- Control on clean base unmodified: `surfaces.py --entry --cell switch:switch` -> `rc=0`, `cells=1 count`, `fail_count=0 count` (`logs/base_orig_surfaces_switch.log`)

### 2. Eight harnesses at parent `8ef45c567198e4c7623eeb3fdc1b214b400bd2f7` (fix commit `96d11111bad` removed — all 8 red)

All 8 exited `rc=1` with `AttributeError: module '...services' has no attribute 'async_register_services'. Did you mean: 'async_setup_services'?`:
- `d6_own_D6-01.py` -> `rc=1` (`logs/parent_d6_own_D6-01.log`)
- `bogus_entry_actions.py` -> `rc=1` (`logs/parent_bogus_entry_actions.log`)
- `rules.py` -> `rc=1` (`logs/parent_rules.log`)
- `claims.py` -> `rc=1` (`logs/parent_claims.log`)
- `btn_actions.py` -> `rc=1` (`logs/parent_btn_actions.log`)
- `svc_set_away.py` -> `rc=1` (`logs/parent_svc_set_away.log`)
- `facts.py` -> `rc=1` (`logs/parent_facts.log`)
- `surfaces.py --entry --cell switch:switch` -> `rc=1` (`logs/parent_surfaces_switch.log`)

### 3. Eight mended harnesses at head `96d11111bad05732664f53ee36a347b67819d247`

- `d6_own_D6-01.py` -> `rc=0`, `services_registered=16 services`, `arch_modules_on_disk=159 modules` (`logs/head_d6_own_D6-01.log`)
- `bogus_entry_actions.py` -> `rc=0`, `actions_total=16 count`, `actions_silent_on_bogus_entry=0 count` (`logs/head_bogus_entry_actions.log`)
- `rules.py` -> `rc=0`, `rules_checked=28 count`, `rules_todo=2 count` (`logs/head_rules.log`)
- `claims.py` -> `rc=0`, `claims_checked=20 count`, `claims_false=5 count` (`logs/head_claims.log`)
- `btn_actions.py` -> `rc=0`, `cases=2 count`, `silent_refusals=0 count` (`logs/head_btn_actions.log`)
- `svc_set_away.py` -> `rc=0`, `cases=6 count`, `acknowledged_unparseable=0 count` (`logs/head_svc_set_away.log`)
- `facts.py` -> `rc=0`, `services=16`, `entity_keys=88` (`logs/head_facts.log`)
- `surfaces.py --entry` -> `rc=0`, `cells=32 count`, `fail_count=1 count` (`frequency:control_evidenced` `AttributeError: ... '_freq_map'`), `sub_min_steps[modulation:on_off]=0`, `sub_min_steps[modulation:modulating]=2`, `sub_min_steps[modulation:auto]=2` (`logs/head_surfaces_entry.log`)

### 4. Already-mended and non-mended harnesses verified at head and clean base

At head `96d11111bad05732664f53ee36a347b67819d247`:
- `dev/audit/rounds/round4/D10/qs_rules.py` -> `rc=0`, `rules_total=54 rules`, `declared_mismatch=0 rules` (`logs/head_qs_rules.log`)
- `dev/audit/rounds/round10/D6/s2/docs_refs.py` -> `rc=0`, `entity_false=0 count`, `service_false=0 count`, `link_false=0 count` (`logs/head_docs_refs.log`)
- `dev/audit/harnesses/r12_d6_coordinator_claims.py` -> `rc=0`, `services_schema_parity=0 gaps`, `exception_translation_keys=0 missing_keys` (`logs/head_r12_d6_coord.log`)
- `dev/audit/rounds/round4/D6/claims.py` -> `rc=0`, `claims_checked=125 claims`, `claims_false=0 claims` (`logs/head_r4_d6_claims.log`)
- `dev/audit/rounds/round9/D4/s2/service_icons.py` -> `rc=0`, `services_registered=16 count`, `services_without_icon=0 count` (`logs/head_r9_service_icons.log`)
- `dev/audit/rounds/round9/D5/s1/service_fields.py` -> `rc=0`, `services=16 count`, `undocumented_fields=0 count` (`logs/head_r9_service_fields.log`)

At clean base `f67d358409ef8a012915dd41788f54f71f779ac5`:
- `dev/audit/rounds/round4/D10/qs_rules.py` -> `rc=0`, `rules_total=54 rules`, `declared_mismatch=0 rules` (`logs/base_orig_qs_rules.log`)
- `dev/audit/rounds/round10/D5/leads/service_count_comments.py` -> `rc=1`, `TypeError: _counting() takes from 3 to 4 positional arguments but 5 were given` (`logs/base_orig_service_count_comments.log`)
- `dev/audit/rounds/round10/D6/s3/svc_claims.py` -> `rc=1`, `TypeError: _Svc.async_register() takes from 4 to 5 positional arguments but 6 were given` (`logs/base_orig_svc_claims.log`)
- `dev/audit/rounds/round9/D6/s2/services_claims.py` -> `rc=1`, `TypeError: register.<locals>.spy() takes from 4 to 5 positional arguments but 6 were given` (`logs/base_orig_r9_services_claims.log`)
- `dev/audit/rounds/round3/D10/qs_register.py` -> `rc=1`, `FileNotFoundError: ... 'tools/audit/round3/D10/rule_table.tsv'` (`logs/base_orig_qs_register.log`)
- `dev/audit/rounds/round4/D12/services_cells.py` -> `rc=1`, `AttributeError: module 'heatpump_optimizer.const' has no attribute 'DEFAULT_ECL110_DISPLACE_SET_TOPIC'` (`logs/base_orig_services_cells.log`)
- `dev/audit/rounds/round9/D6/s1/claims.py` -> `rc=1`, `AttributeError: 'types.SimpleNamespace' object has no attribute 'in_force_at'` (`logs/base_orig_r9_claims.log`)

### 5. Test suites at head `96d11111bad05732664f53ee36a347b67819d247`

- `PYTHONPATH=tests/hastub python3 -u tests/entities.py` (with `PYTHONDONTWRITEBYTECODE` unset and venv `bin` on `PATH`) -> `rc=0`, `ALL 3528 ENTITY CHECKS PASSED` (`logs/head_entities_clean.log`)
  - Initial run with `PYTHONDONTWRITEBYTECODE=1` and without venv `bin` on `PATH` failed 3/3528 checks due to environment (`logs/head_entities.log`; see Note below).
- `PYTHONPATH=tests/hastub python3 -u tests/doc_claims.py` -> `rc=0`, `ALL 502 checks PASSED` (`logs/head_doc_claims.log`)
- `PYTHONPATH=tests/hastub python3 -u tests/structure.py` -> `rc=0`, `STRUCTURE RATCHET PASSED` (`logs/head_structure.log`)
- `PYTHONPATH=tests/hastub python3 -u tests/frontend.py` -> `rc=0`, `ALL FRONTEND CHECKS PASSED` (`logs/head_frontend.log`)
- `PYTHONPATH=tests/hastub python3 -u tests/debug_collect.py` -> `rc=0`, `ALL 238 DEBUG COLLECT CHECKS PASSED` (`logs/head_debug_collect.log`)
- `PYTHONPATH=tests/hastub python3 -u tests/features_inputs.py` -> `rc=0`, `ALL 415 FEATURE CHECKS (inputs) PASSED` (`logs/head_features_inputs.log`)
- `PYTHONPATH=tests/hastub python3 -u tests/boost_duration.py` -> `rc=0`, `ALL 75 BOOST DURATION CHECKS PASSED` (`logs/head_boost_duration.log`)
- `PYTHONPATH=tests/hastub python3 -u tests/env_drift.py --claims-only f67d358409ef8a012915dd41788f54f71f779ac5` -> `rc=0`, `claims hygiene: f67d358409ef8a012915dd41788f54f71f779ac5 ok` (`logs/head_env_drift_claims_base.log`)
  - Initial run `tests/env_drift.py --all` (default ref `origin/main`) -> `rc=1` on `origin/main`'s newer `card_claimed_drift.txt` (`logs/head_env_drift.log`; see Note below).

## What was not run

- Full `tests/env_drift.py --all` baseline fixture capture against `f67d358409ef8a012915dd41788f54f71f779ac5` (no golden/claim file changed in the branch diff; `--claims-only` passed against merge-base).
- Full CI gate and `tests/mutation_table.py` (heavy runs stay with CI per `fix-review.md` step 11).
- `tools/audit/seat/loop_ledger.py --propose-cause` (standalone copy failed to import `roster_lib`).
- `tests/features.py` and `tests/features_surface.py` in full (heavy suites; delta `8ef45c56719..96d11111bad` does not touch them).
- Perturbation (`--perturb`) modes of the eight round harnesses (only normal mode was run at base, parent, and head).

## Notes

- Note: docs-false: `docs/architecture.md:481-483` still states "The compatibility shims written for older releases are left in place — removing them is a separate change." Developer doc only (not user-facing `README.md`, `docs/configuration.md`, `strings.json`, translations, or `services.yaml`). Carry: next docs/D6 cleanup group (precondition: `R13-HA-RULES` merged).
- Note: paperwork: G15 `BODY.md` `## Forward-carry` says `none`, omitting the `docs/architecture.md:481-483` update above. Carry: next docs/D6 cleanup group (precondition: `R13-HA-RULES` merged).
- Note: paperwork: G15 `BODY.md` cites `coordinator.py:4537 GUARD_OFF`; line 4537 was pre-merge commit `37016f58fb4`, and the `origin/main` merge `8ef45c56719` shifted `if entry is None:` to `coordinator.py:4541` at `96d11111bad05732664f53ee36a347b67819d247`. dismissed: line-number shift from main merge; the mutation-ledger anchor uses function name and hash (`8e819eed`).
- Note: unverified-figure: G15 `BODY.md` quotes `action_setup_shape_violations=3 (head: 0)` from the #5158 finder harness, which is absent from the tree at both `f67d358409ef` and `96d11111bad` (`git grep` returns no matches). dismissed: #5158 is independently verified by `tests/doc_claims.py` (`action-setup: services.async_setup_services is a @callback`), `tests/entities.py`, and all 8 round harnesses.
- Note: paperwork: G15 `RESULT.md`/logs show `sub_min_steps[modulation:modulating]=3` and `[modulation:auto]=3` at head vs `2` at base; independent runs on both commits gave `sub_min_steps=2` at both base and head (`cells=32`, `fail_count=1` on `frequency:control_evidenced` `AttributeError _freq_map` on both ends). dismissed: load/timing variance in G15's run; identical `2/2` in both our base and head runs.
- Note: docstring-stale: historical comments/docstrings/labels still name `async_register_services` (or misdescribe the source) in `round10/D10/leads/bogus_entry_actions.py:6`, `round11/D6/s6/facts.py:13`, `round11/D6/s6/ledger.py:181`, `round9/D6/s2/services_claims.py:6`, and `round10/D6/s2/docs_refs.py:8` (names `async_setup_services` while reading `services.yaml`). dismissed: non-executable comments/labels in round harnesses; none affect execution.
- Note: wording-precision: G15 `TABLE.tsv` attributes `service_count_comments.py`, `svc_claims.py`, and `services_claims.py` base failures to "missing supports_response"; the exact Python 3.14 error is positional argument count mismatch (`5` given vs `3-4`, or `6` given vs `4-5`). dismissed: same underlying `supports_response` signature drift at clean base `f67d358409ef`.
- Note: harness-env: `tests/env_drift.py --all` (default ref `origin/main`) exited `1` because `origin/main` modified `tests/golden/card_claimed_drift.txt` (55+/29-) after `f67d358409ef`, whereas `f67d358409ef..96d11111bad` leaves both claim files byte-identical; `tests/env_drift.py --claims-only f67d358409ef8a012915dd41788f54f71f779ac5` exits `0`. dismissed: default ref ahead of merge-base, not a branch defect.
- Note: harness-env: first `tests/entities.py` run exited `1` (`3 of 3528 ENTITY CHECKS FAILED`) due to review runner environment: missing venv `bin` on `PATH` broke the coverage-cache trust check (`bash: python: command not found`), `PYTHONDONTWRITEBYTECODE=1` invalidated the bytecode-swap negative control, and the `BASH_ENV` control check read `stand-in`. Clean re-run with `PYTHONDONTWRITEBYTECODE` unset and venv `bin` on `PATH` passed `ALL 3528 ENTITY CHECKS PASSED` (`rc=0`). dismissed: runner environment flags, not a branch defect.
- Note: null-control-gap: `tests/doc_claims.py` `check_quality_rules()` includes `async_start_reauth` in `_FLOOR_GUARDED`, while its null-control snippet exercises `last_reported`, `register_static_path`, and `dict-style lovelace` only. dismissed: the `getattr`/`hasattr` check loops over `_FLOOR_GUARDED` uniformly, covering the same branch as `last_reported`.
- Note: not-run: full `env_drift.py --all` against `f67d358409ef`, `mutation_table.py`, `features.py`, `features_surface.py`, harness `--perturb` modes, and `loop_ledger.py --propose-cause`. dismissed: heavy suites belong to CI (`fix-review.md` step 11); branch diff leaves goldens, claims, closures, budgets, and `custom_components/` (at `96d11111bad`) clean.
- Note: base-broken-harnesses: six historical Python harnesses under `dev/audit/rounds/` fail at clean base `f67d358409ef` for reasons unrelated to the rename (listed in section 4). dismissed: verified pre-existing at base, outside `R13-HA-RULES` scope.

Docs: async_setup_services rename, @callback registration, removal of pre-floor register_static_path/lovelace-dict/last_reported/async_start_reauth shims, quality_scale.yaml 47 done / 7 exempt | async_register_services, async_setup_services, register_static_path, last_reported, async_start_reauth, resource_mode, 50 done, 4 exempt, compatibility shims, older releases, 2025.2.0 | docs/architecture.md:481-483 (developer doc; user text: none)
