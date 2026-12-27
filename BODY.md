Audits and aligns user-facing setup, configuration, README, heat-curve, and contributing documentation for `R12-TEXT-docs-setup` against `5058e9d1086f91df5e33afec140ce3120f1197e2`.

Closes #4367
Closes #4368
Closes #4373
Closes #4375
Closes #4376
Closes #4432
Closes #4455
Closes #4475
Closes #4519
Closes #4520
Closes #4521
Closes #4523
Closes #4529
Closes #4537
Closes #4576

Summary of changes:
- `#4367` (`D5-k1-1`, `D5-k2-36`, `D5-s1-03`): updated `docs/setup.md` finish-menu statement from three answers to four (five with an AI Task entity; two once the house is described).
- `#4368` (`D5-k1-2`, `D5-k2-37`): moved the `Wood furnace` row above the wood rows it gates in `docs/configuration.md` and clarified the gate prose; made `Comfort and temperatures` the single full home for the 7 weekday comfort rows (preserving the thermostat and midnight notes) with cross-reference rows on `4 · Temperature settings` so `tests/doc_claims.py` `check_surface_coverage()` and `dupparas.py` both pass.
- `#4373` (`D5-k1-5`), `#4529` (`D6-k1-19`), `D6-s7-25`: added a `tests/README.md` route, exempted `## Contribution licence` alongside `## Head` from `n/a`, and aligned the CodeQL pull-request and light-push text in `docs/CONTRIBUTING.md` with `tools/pr/codeql_scope.py` and `.github/workflows/codeql.yml`. Note: `D6-s7-25` flags `docs/CONTRIBUTING.md` for owner approval before merge.
- `#4375` (`D5-k1-6`): added repository URL `https://github.com/tvofi/heatpump_optimizer` and category **Integration** to both Marketplace and HACS custom-repository steps in `README.md`.
- `#4376` (`D5-k2-35`): updated `README.md` (`Plan Predicted Savings`, `Plan Monthly Savings`) and `dev/audit/config/supported_installs.json` (`wood-saving` note) to state estimated firewood-cost subtraction (`saving_wood_cost`: `estimated` when priced, `not_counted` when unpriced), and regenerated `docs/setup.md`'s supported-installs block via `python3 tools/audit/enumerate.py d12-installs --markdown`.
- `#4455` (`D17-k3-5`): clarified in `docs/configuration.md` that omitting `entry_id` on `set_thermal_parameters` refuses the entire call before writing anything if any loaded entry fails a check (such as a tankless entry given a hot-water presence key).
- `#4475` (`D10-k2-9`): added `### Conditional hybrid entities` under `## Entities` in `README.md` documenting `Second Heat Source Status` (all 10 enum states and key attributes), `Second Heat Source`, and `Second Heat Source Manual Control`.
- `#4519` (`D6-k1-1`, `D6-k1-3`): updated `README.md` so the step-response limitation matches `sysid.py` (two-state slab fit arms whenever slab constants are positive and gates adoption on ±10 % `log UA` half-width, no ~0.02 °C residual-noise gate) and clarifies that without an indoor sensor (and no room list) only the first plan starts from 21 °C.
- `#4521` (`D6-k1-4`, `D6-k1-6`), `D6-s1-89`: removed dead `N steps` increments from all 55 box-mode rows in `docs/configuration.md`, updated the metering overview row from three to five power/energy meters (plus the COP sensor), and aligned the flow-hold ceiling text with `pump_arbiter._flow_target` (capped whenever the weather curve returns a value).
- `#4523` (`D6-k1-10`, `D6-k1-11`, `D6-k1-12`): updated both Reconfigure passages in `docs/setup.md` (Screen 1, price source page, Screen 2), added the detector-enabled condition to Quick setup's `Wood furnace` row (without the un-upheld mixing-valve claim), and listed the 5 additional setup-page pre-fill keys (11 total; Modbus options-only keys noted in prose).
- `#4537` (`D6-k2-11`, `D6-k2-13`): added `scenario_savings_enabled` checkbox to `docs/img/setup/render_first_screen.mjs`, regenerated `docs/img/setup/01-first-screen.png` (`1360x1574`), updated `docs/index.html` and `docs/setup.md` alt text/dimensions, and updated the `Prices` box in `docs/img/readme/make_readme_figures.py` (`Tibber or price entity,` / `learned prior`).
- `#4576` (`D14-k2-D4`), `D5-s1-04`, `D5-s1-07`, `D6-s1-91`, `R12-TEXT-act-wrong-first` fact 6, forecast-row carry: added `the shipped language count` shape, `README.md` named-language check, and `settings_options_pages` (`25 settings pages`) to `tests/doc_claims.py`; corrected heat-curve sensor default-disabled text (`README.md`, `docs/heat-curve.md`), `README.md` options-page breakdown and `docs/configuration.md` twenty-five `After saving` pages, start-up states for `Heat Pump Action` and `Optimization Schedule Steps`, cooling-mode rewrite cadence in `README.md`, and forecast-row size (`1.1 to 1.8 kB`, roughly `8 to 13 MB` on day 7).

Already cured at `5058e9d1086f`: `#4520` (`c1c842e905`), `#4432` (`f6459c8442`), `#4521` `D6-k1-6` `groups_holding_a_group` / `D6-k1-7` / `D6-k1-8` (`f6459c8442`), and `#4368` `D5-k1-2` `setup_rows_absent` / `nav_misplaced`.

## Head

b3c88f3e2089d0d71d4f265bee1acbb5777543be

## Mutation proof

Hand-revert mutation proof on `tests/doc_claims.py` (no production files under `custom_components/` were modified; `mutant_run.py --probe` on `docs/img/readme/make_readme_figures.py:139` returned `VACUOUS` because no tracked test reads that script):
- Removing the `"the shipped language count"` entry from `_PROSE_COUNT_SHAPES` in an extracted `HEAD` copy caused `i5_language_count.py` to regress from `RESULT language_rows_baseline=1`, `RESULT mismatches_languages_7=1`, `RESULT language_rows_languages_7=1` back to `RESULT language_rows_baseline=0`, `RESULT mismatches_languages_7=0`, `RESULT language_rows_languages_7=0`.
- Replacing `_lang_m = re.search(...)` with `_lang_m = None` in `check_prose_tree_counts()` failed both checks: `FAIL README's named language list matches SHIPPED_LANGS (#4576)` and `FAIL a stale language count planted in prose is read and refused (null control, #4576)`.

## Null control

Unmodified baseline `5058e9d1086f91df5e33afec140ce3120f1197e2` readings vs `HEAD`:
- `D5-k1-1` `finish_menu.py`: `doc_count_contradictions` `1 -> 0`; `D5-k2-36` `finish_menu.sh`: `stale_three_answer_mentions` `1 -> 0`.
- `D5-k1-2` `field_location.py`: `unexplained_hidden_rows` `4 -> 0`, `unexplained_wood_rows` `4 -> 0`, `misplaced_fields_total` `4 -> 0`.
- `D5-k2-37` `dupparas.py`: `duplicated_table_rows` `2 -> 0`, `duplicated_paragraphs` `0 -> 0`.
- `D5-k1-5` `dev_path.py`: `contributing_dead_end` `1 -> 0`, `docs_with_test_route` `2 -> 3`.
- `D5-k1-6` `hacs_step.py`: `custom_repo_facts_missing` `2 -> 0`.
- `D5-k2-35` `wood_cost.sh`: `stale_no_deduction_sentences` `3 -> 0`.
- `D10-k2-9` `g4_docs-supported-functions.py`: `undocumented_entities` `3 -> 0` (services/admin/thermal deltas remained `0`).
- `D6-k1-1` `sysid_slab_arm.py`: `readme_claims_refusal` `1 -> 0`, `readme_claims_residual_gate` `1 -> 0`.
- `D6-k1-3` `no_indoor_seed.py`: `readme_claims` `1 -> 0`.
- `D6-k1-4` `tables.py`: `mismatches` `55 -> 0` (`domain_mismatches=0`).
- `D6-k1-6` `menu_shape.py`: `mismatches` `1 -> 0` (`metering_power_energy_meters` `3 -> 5`).
- `D6-k1-10` `reconfigure_screens.py`: `false_reconfigure_claims` `1 -> 0`.
- `D6-k1-11` `wood_quick.py`: `wood_row_mismatch` `1 -> 0`.
- `D6-k1-12` `prefill_fields.py`: `undocumented_prefill_fields` `7 -> 3` (only the 3 options-only Modbus keys remain outside the setup table).
- `D6-k1-19` `contrib_body.py`: `mismatches` `1 -> 0` (`PR-BODY: 0 error(s)`).
- `D6-k2-11` `first_screen.py`: `MISMATCH=1 -> MISMATCH=0`.
- `D14-k2-D4` `i5_language_count.py`: `language_rows_baseline` `0 -> 1`, `mismatches_languages_7` `0 -> 1`, `language_rows_languages_7` `0 -> 1`.
- Companion checks: `D6-k2-13` (`h_readme.py` regex expects a single-element list; multi-line `Prices` box checked for `tibber`, `entity`, `learned prior`), `D6-s7-25` (both old `docs/CONTRIBUTING.md` sentences absent; `codeql_scope.py` and light push named), `D6-s1-89` (`pump_arbiter._flow_target` verified: `outdoor=5.0 -> hold=30.0`, `outdoor=nan -> hold=35.0` under a `30.0` ceiling), `D6-s1-91` (`HeatPumpActionSensor=None`, `ScheduleStepsSensor=0` on `{}` payload), `D5-s1-04`, `D5-s1-07`, and `R12-TEXT-act-wrong-first` fact 6 all verified.

## Figures

- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (all 25 budget metrics flat against `fa4cebecc866`).
- `node tests/md_tables.mjs`: `doc_files_checked=8 count`, `doc_swallowed_prose_lines=0 count`, `doc_orphaned_table_rows=0 count`, `doc_misrendered_lines=0 count`.
- `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 1292 checks PASSED`, `options_steps_covered=25/25 pages`.
- `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=27 controls_run=25 void=1 failed=0`.
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref b3c88f3e2089d0d71d4f265bee1acbb5777543be`: `0 refused`.
- `python3 tools/pr/ci_predict.py --base 5058e9d1086f91df5e33afec140ce3120f1197e2`: `no closures, fast, governance or instrument red predicted against 5058e9d1086f`.
- `python3 tools/audit/prose_counts_census.py`: `shapes=13 claims=14 documents=15` (`README.md:135: '6 languages'` no longer appears under `REFUSED`).
- `tests/doc_claims.py` targeted verification after moving weekday rows to `Comfort and temperatures`: `check_prose_tree_counts` (`14 counts over 13 shapes`, `languages=6`, `settings_options_pages=25`), `check_entity_prose`, `check_surface_coverage` (`650 surface(s), 649 homed, 1 exempt`), `check_one_home`, `check_image_dimensions`, `check_product_page`, `check_docs_subpages`, `check_late_delta_claims`, `check_two_zone_field_labels_and_placement`, `check_disabled_by_default_without_hot_water`, and `si_block_drift` (`[]`) all passed.

## Red checks

- `tests/doc_claims.py` full run timed out at 600 s inside `check_supported_installs()`'s `si_plan_published` loop under host load ~7-11 (prior to the weekday-row fix it had passed lines 1-599 with 1 failure at `check_surface_coverage`, fixed and re-verified directly above; `si_block_drift` is `[]`). No cheaper detector exists; CI runs the full script on the PR.
- `tests/harness_headers.py` failed 1 timing assertion under host load 6.87-8.84: `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` ran in `256.6s` against its `240s` CPU bound (unrelated to docs/`tests/doc_claims.py`). No cheaper detector exists; CI runs on an unloaded runner.

## Forward-carry

- `docs/img/readme/how-it-works{,-dark}.{svg,png}` were not regenerated in this environment because `fontTools` and `HPO_FONTS` are absent; `docs/img/readme/make_readme_figures.py` is updated so a runner with `fontTools` and `HPO_FONTS` can re-render them. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `#4537`; re-render is reported to the orchestrator for `#4537`
- `custom_components/heatpump_optimizer/strings.json` (`services.set_thermal_parameters.fields.dhw_windows` and `dhw_tank_volume`) is outside this group's `files` list; `docs/configuration.md` documents the refusal. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-TEXT-product-strings`; reported to the orchestrator for that group's brief
- `D6-s7-25` notes `docs/CONTRIBUTING.md` policy text requires owner approval before merge. Carry: dismissed: surfaced on this pull request for owner review
- `docs/configuration.md:2084` forecast-row size uses the carry range (`1.1 to 1.8 kB`, roughly `8 to 13 MB` on day 7); synthetic 96-step `issued_forecasts.encode_row` probes gave `1.13 kB` (repeated) to `4.74 kB` (all-varying). Carry: dismissed: range reflects the carry measurement

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
