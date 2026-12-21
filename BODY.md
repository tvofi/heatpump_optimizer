Unifies option parsing, migrated choice repair, `DATA_ONLY` placement, factory reset wiring preservation, coordinator live-reader construction, and on/off boolean parsing across `R12-SEAM-entry-config` per ADR-R12-002.

Closes #4710
Closes #4689
Closes #4484
Closes #4505
Closes #4443
Closes #4704

- `#4710` (`D7-k3-15`): Route `price_model.pull_prices`, `hybrid_source` (`setup_summary`, `cost_per_kwh`, `_available_step`; deletes `_finite`), `wood_fuel` (`wood_fuel_sek_per_kwh`, `wood_fuel_ready`, `_wood_override_fuel`, `build_wood_fuel_view`), `grid_fee.GridFeeSchedule.from_config`, and `quiet_windows` (`measured_ceiling_kw`, `silent_cap_kw`) through `EntryConfig.from_mapping`; encode `_nonzero_number` on `price_vat` and `hybrid_source_design_spread`; remove `CONF_WOOD_FURNACE_EFFICIENCY` from `config_flow._ABSENT_IS_NOT_DEFAULT` (`EntryConfig` supplies `75.0`).
- `#4689` (`D7-k1-35`): Add `coordinator._live_reader(coord)` beside `_ctx_of` (mapped as `core` in `tests/seam_map.json`), replace all nine inline `entry_reader(...)` coordinator-method sites, and pass `now_fn` (callable, not `now_fn()`) in `hybrid_source.step_price_field`. Module-level `_live_sensor_fields` (`coordinator.py:3009`) keeps its `entry_reader(hass, config, now=dt_util.utcnow)` call (no coordinator instance), and `coordinator.py:4948` passes the `entry_reader` factory to `step_price_field`.
- `#4484` (`D1-k2-5`): Guard `entry_config._one_of` with `isinstance(value, str)`, tag choice parsers, add `choice_repairs`, and apply it alongside numeric repairs in `__init__.async_migrate_entry`.
- `#4505` (`D10-k1-8`): Move `price_source`, `tibber_token`, and `weather_entity` into `entry_config.DATA_ONLY`; remove them from `config_flow._OPTION_FIELDS`, `_ABSENT_IS_NOT_DEFAULT`, `options.step.entities.sections.credentials` in `strings.json` and `translations/*.json`, and `docs/configuration.md`; add `_FIRST_SCREEN_WIDGETS`; simplify `_entities_errors`; bump `CONFIG_ENTRY_MINOR_VERSION` `2 -> 3` to migrate existing entries; regenerate `dev/audit/rounds/round4/D6/claims.{json,md}` (`57 selects -> 56 selects`).
- `#4443` (`D17-k1-E2`): Keep `room_source_{a,b}_{kind,zone}`, `dhw_combi_tank_enabled`, `dhw_combi_tank_type`, and `buffer_tank_volume` in `entry_config._WIRING`; update `docs/configuration.md` and `tests/features.py`.
- `#4704` (`D7-k3-9`): Replace private on/off vocabularies in `supply_hold.{_held_for,switch_reads_on}`, `pump_arbiter.{_observed,_pump_off}`, and `away.interpret_presence` with `inputs.parse_bool`.
- Mutation ledger: remove 25 stale pin files under `tests/mutation_ledger/` (23 `killed_by/`, 2 `survivor_triage/`).
- Structure budgets lowered (`tests/structure.py --record`, zero raises): `class_excess_loc` `16437 -> 16416` (`-21`), `functions_cc_over_15` `25 -> 24` (`-1`), `max_class_loc` `7443 -> 7437` (`-6`), `module_excess_loc` `21584 -> 21565` (`-19`).
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched.
- Re-verification pass (`r12-seam-entry-config-r2`): `d45e14d0c003691711b740fdef84410ed46d8def` is unchanged; `git merge-tree --write-tree refs/remotes/origin/main HEAD` exits `0` cleanly against `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`, and `0` of 55 changed files overlap `POLICY_DIRS`.

## Head

d45e14d0c003691711b740fdef84410ed46d8def

## Mutation proof

Run with `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD`:

- `PROOF custom_components/heatpump_optimizer/entry_config.py:340 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/hybrid_source.py:524 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/supply_hold.py:162 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`

`entry_config.py:322`, `__init__.py:250`, and `const.py:28` are covered by assertions added to `tests/entities.py` (pre-fix failures confirmed directly; full 50k-line `tests/entities.py` exceeded the local 10-minute command timeout and runs in CI mutation).

## Null control

Baseline `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` vs head `d45e14d0c003691711b740fdef84410ed46d8def`:

- `#4484` `entry_choice.py` (`sha1 0169183e6fc98815b7bd42b8583e01882ab227d1`): baseline `unhashable_fields=10`, `migrated_true=132`, `failed_setups=120`, `control_failed_setups=0`; head v1+v6 subset (4m58s) `choice=11`, `migrated_true=44/44`, `failed_setups=0`, `control_failed_setups=0`; direct sweep over 6 versions x 11 fields x 4 probes (`["x", 1]`, `{"d": 1}`, `None`, `"garbage"`): 264/264 passed.
- `#4689` `m7_prototype.py` (`sha1 78b7a1a62d75123c2525a07e00f0266f7d204fc2`, `m7_p1_live_reader.patch` `sha1 1a7019d1b597e96151967780883738e35a36d290`): baseline `duplication_copies 9->8`, `literal_clone_copies 107->107`, `shape_copies 29->29`, `coord_footprint 2520->2520`; head `duplication_copies 9 -> 8` (`dS +1.3570`); direct probe on `hybrid_source.step_price_field`: `now` passed is callable (`True`; baseline passed `now_fn()`).
- `#4704` `M8-B_parse_agreement.py` (`sha1 38dd86d4f64ce6d38a68cc2bc4dbcae40261ad60`) and companion `m8b_companion.py` (`sha1 1e9d7b261bf4c9e019bc9da881db59008427e712`, because `hybrid_source._finite` was deleted): baseline `disagreements=40 cells` (`flag=14`, `hybrid_cost=2`, `num_only=2`), `enumerated_seams=220`; head `disagreements_flag=0`, `disagreements_hybrid_cost=0`, `hybrid_source_has__finite=False`.
- `#4710` `M8-D_config_reads.py` (`sha1 c190993ebb2281b5b3a15e1b9cc283547a11c492`): baseline `disagreements=23 probes` (`disagreements_json_storable=15`, `hybrid_design_spread=8`, `hybrid_capacity=1`, `wood_efficiency=7`, `price_vat`+`price_surcharge=7`), `seams_enumerated=49 reads`, `null_disagreements=0`; head `disagreements=0 probes`, `disagreements_json_storable=0`, `null_disagreements=0`, `seams_enumerated=32 reads` (`13` `finite_float`, `10` `bool`/`bool+or`, `9` `or-default`; `0` raw `float()`/`int()` remaining).
- `#4505` `B_data_options.py` (`sha1 eeff7100c36dee056a31784db91a52a60bd816a0`): baseline `required_universe=3`, `required_in_options=3`, `data_keys=1` (`['name']`); head `required_in_options=0`, `data_keys=4` (`['name', 'price_source', 'tibber_token', 'weather_entity']`).
- `#4443` `factory_reset_e2e.py` (`sha1 bf734e8825ff931736114d05c519c093416a7b83`): baseline `wiring_lost=3` (`room_source_a_flag_entity`, `room_source_a_surface_entity`, `dhw_combi_tank_enabled True -> False`; `combi active True -> False`), `null_wiring_lost=0`, `unticked_changed=0`, `learned_survivors=1`; head `wiring_lost=0`, `dhw_combi_tank_enabled True -> True`, `combi active True -> True`, `null_wiring_lost=0`, `unticked_changed=0`, `learned_survivors=1` (separate issue outside `#4443`).

## Figures

- `python3 tests/block_duty.py` -> 283/283 passed
- `python3 tests/features_model.py` -> 323/323 passed
- `python3 tests/config_flow_steps.py` -> 1031/1031 passed
- `python3 tests/doc_claims.py` -> 476/476 passed
- `node tests/md_tables.mjs` -> `doc_swallowed_prose_lines=0`, `doc_orphaned_table_rows=0`, `doc_misrendered_lines=0`
- `python3 tests/validate.py` -> no issues
- `python3 tests/harness_headers.py` -> 112/112 passed
- `python3 tests/features_inputs.py` -> 166/166 passed
- `python3 tests/features_actuation.py` -> 207/207 passed
- `python3 tests/features_cycle.py` -> 3/3 passed
- `python3 tests/features_surface.py` -> 842/842 passed
- `python3 tests/structure.py` -> 0 violations (4 metrics lowered in `tests/structure_budgets.json`)
- `python3 tests/env_drift.py --claims-only 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` -> `claims hygiene: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 ok`
- `python3 tests/closure.py no-copies` -> pass (`closure: no test file defines a symbol production also defines`)
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` -> `Architecture score: dS +1.3570 IMPROVES` (`duplication_copies 9 -> 8`)
- `python3 tools/audit/seat/tmp_paths.py --check` -> `0 refused, 0 stale allow entries`
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD` -> `34 file(s) with a push site, 13 guarded, 322 line(s) added since 8178ae9f363a judged, 0 refused`
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r12-seam-entry-config-r2 --commits HEAD --over refs/remotes/origin/main -C .` -> rc 0
- `node tools/policy/policy_lint.mjs` -> `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/`
- `node tools/policy/policy_lint_mutants.mjs` -> `MUTANTS ok` (rc 0; corpus `[checkIndex, checkDuplicates, checkBudgets, coverageOverTree, namedDocsOverTree, citationPresenceOverTree, orphanCapsOverTree, requiredContextsOverTree, checkProvenance, rowFreezeOverPlan, ruleBindingOverTree]`; record `[record-known-bad, checkRecord, checkTableSplit, checkRender, enumSkipLine, badRefLine, checkCounts, CAP_RES, checkPrBody, figureBlockProblems, frictionEntries, frictionKey, recordClassPaths, sunsetMarkerLine]`)
- `python3 -I tools/policy/agreement_py.py --run` -> `RESULT divergent=0 unregistered=0 dead=0 refused=0 seconds=24.6` (`AGREEMENT ok`; `28 closure file(s), 28 covered by the wave-script restore list, 0 missing`)
- `node tools/policy/rules_sync.mjs --check` -> `RULES-SYNC ok`
- `node tools/policy/fragments_sync.mjs` -> `FRAGMENTS ok`
- `node tools/policy/policy_lint.mjs --hooks` -> `HOOKS ok: 4 wired hook(s) exist and pass their own --self-test`
- `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check` -> rc 0
- `node tools/policy/brief_lint.mjs` -> rc 0
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base refs/remotes/origin/main` -> rc 0 (`17 unpinned site(s)`, `no closures, fast, governance or instrument red predicted against 8178ae9f363a`)
- `python3 -I tools/audit/machinery_ratchet.py --check --base refs/remotes/origin/main --head HEAD` -> rc 0
- `python3 -I tools/audit/seat/review_packet.py handoff --topic r12-seam-entry-config-r2 --body BODY.md` -> `0 live, 0 dispatched carries, 0 refused` (rc 0)
- `python3 -I tools/audit/carry_audit.py --roster-ref refs/remotes/origin/main landed --body BODY.md --topic r12-seam-entry-config-r2` -> `CARRY-LANDED: 0 missing` (rc 0)

## Unpinned sites

- custom_components/heatpump_optimizer/__init__.py:242 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/away.py:199 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/away.py:207 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3666 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3666 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:2813 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:9558 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/entry_config.py:117 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/entry_config.py:119 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/hybrid_source.py:219 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pump_arbiter.py:2232 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/quiet_windows.py:444 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/quiet_windows.py:444 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/supply_hold.py:154 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/supply_hold.py:162 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/wood_fuel.py:186 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/wood_fuel.py:187 CMP_BOUND*2: pinned by mutation-autofix

## Red checks

- `prepr-r12-seam-entry-config` `mutants` step (`MUTANTS: the entry point exited 1 on the corpus as it stands`): did not reproduce on `d45e14d0c003691711b740fdef84410ed46d8def`. `node tools/policy/policy_lint.mjs` exits `0` (`TOTAL: 0 error(s) across 58 policy file(s)`), `node tools/policy/policy_lint_mutants.mjs` exits `0` (`MUTANTS ok`), and `0` of 55 diff files overlap `POLICY_DIRS`. Live ruleset `23698884` (`main-protect-checks`, `updated_at` `2026-12-21T22:11:16.113Z`) currently matches `tools/policy/fixtures/required-contexts.json` (`contexts: ['gate']`, `rulesets: [23698884]`); `liveRequiredContexts()` is mocked in `policy_lint_mutants.mjs`'s in-process null control and queried live only by the `driveEntry([])` subprocess (`policy_lint_envmatrix.mjs:115` records this failure shape). The earlier runner's `First refusal:` line was not provided, so whether pre-`22:11:16Z` ruleset drift caused that run is unverified.
- `governance / wave-script` (`agreement` arm): cleared when tag `v6.5.0` is present (`python3 -I tools/policy/agreement_py.py --run` returned `AGREEMENT ok`, `RESULT divergent=0 unregistered=0 dead=0 refused=0`; `ci_predict.py` predicts no `governance / wave-script` red).
- `tests/entities.py` (50k lines) and `tests/features.py` (106k lines): not run to completion locally (10-minute command timeout); targeted direct probes for `#4484`, `#4505`, `#4443`, `#4710`, and `#4704` passed, and CI runs the full scripts.
- `tests / mutation` at d45e14d0c003: red by construction on the 17 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
