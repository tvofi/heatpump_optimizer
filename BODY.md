Aligns dashboard card data handling with owner units and option contracts per `ADR-R12-012` (`R12-SEAM-card-data`).

Closes #4556
Closes #4426
Closes #4418
Closes #4528

- **#4556 (`D14-k1-13`, `N-step-grid`)**: Set `input.sp-setpoint` `step="any"` in `setpointHtml` to match `config_flow.py` (`mixing_valve_target`: `0..30`, `step: "any"`, `mode: "box"`) and `services.py` (`manual_setpoint`: `vol.Range(min=0, max=30)`).
- **#4426 (`D4-k2-C2`, `P1`)**: Validate `cfg.currency` in `parseConfig` as a 3-letter ISO-4217 code (case-insensitive, trimmed and normalized to uppercase; matching `currency.py:declared_currency`), throwing localized `errors.cfg_currency` (quoting `'currency'`) in all six dictionaries (`en`, `sv`, `de`, `fi`, `nb`, `da`). Documented in `docs/dashboard-card.md`.
- **#4418 (`D4-k2-C1`, `P2`)**: Share `planEntityIds` and `isPlanEntityForKind` across `PlanSource._resolve` and `HeatpumpOptimizerCardEditor._schema`. When an explicitly configured `space_entity`, `dhw_entity`, or `solar_entity` exists in `hass.states` but is not a valid sensor for that kind (`plan_kind` mismatch, or absent `plan_kind` with neither the kind's suffix nor a `forecast` attribute), fall back to discovery when available and emit a localized warning (`errors.diag_wrong_entity` / `errors.diag_wrong_entity_fallback`, reusing `PLAN_KIND_LABELS`) naming `<kind>_entity` and the configured id (above the chart in `_renderChart`, and in `diagnose` / `noPlanHtml`). Narrow editor `space_entity`, `dhw_entity`, and `solar_entity` selectors with `include_entities` to matching `plan_kind` sensors when present, falling back to `{ integration: "heatpump_optimizer", domain: "sensor" }` when none exist.
- **#4528 (`D6-k1-18`, `P8`)**: Convert `"°F"` / `"F"` and `"K"` temperature states to `"°C"` (0.1 °C precision, leaving `"°C"` and non-temperature units unchanged) in `advisorRow` via `tempToCelsius` before `dhw` and `valve` advisor builders compare, interpolate, clamp, label, and apply.
- **`tests/card_drift.mjs`**: Raise `showAt`'s `git show` `maxBuffer` to `64 << 20` (matching `tests/card_browser.mjs`) because `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` is 1,114,050 bytes at `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, exceeding Node's 1 MiB default and failing with `ENOBUFS`.

Alternatives considered:
- Per-builder `tempToCelsius` calls inside `dhw` and `valve` were rejected after `archscore --diff` flagged `card_clone_copies 100 -> 102`; moving the conversion into `advisorRow` owns it once and returns `dS +0.0000 NULL`.
- Rejecting `currency` with any non-empty string instead of `/^[A-Za-z]{3}$/` was rejected because `currency.py:declared_currency` uses `[A-Za-z]{3}` and Home Assistant's currency selector uses 3-letter ISO-4217 codes.
- `services.py` and `sensor.py` needed no changes: `services.py:SERVICE_SCHEMA_ASSIGN_ENTITY` already admits any float `0..30`, and `ValveTargetRecommendationSensor` / `DHWSetpointAdvisorSensor` already declare `UnitOfTemperature.CELSIUS` and `SensorDeviceClass.TEMPERATURE`.

## Head

c665e02aafdf2dd536d6f431110dd89b40d3f809

## Mutation proof

Failing tests first in `tests/card.mjs` failed before editing `heatpump-optimizer-card.js` (18 FAILs covering `#4426` and `#4418`, `#4556` `step="0.5"`, and `#4528` via `valve_unit.mjs` reporting `valve_celsius_mislabels_imperial=4`).

Revert mutants run via `python3 tools/audit/seat/mutant_run.py --spec <spec> --in-place --cmd "node <probe>"`:
- `SURVIVED NULL`
- `KILLED revert_4556_step_any` (`step="any"` -> `step="0.5"`)
- `KILLED revert_4426_currency_check` (`if (cfg.currency !== undefined)` -> `if (false)`)
- `KILLED revert_4418_plan_entity_guard` (`if (cfgState && isPlanEntityForKind(...))` -> `if (cfgState)`)
- `KILLED revert_4418_editor_include_entities` (`const ids = planEntityIds(states, kind);` -> `const ids = [];`)
- `KILLED revert_4528_advisor_unit_convert` (`build(tempToCelsius(...), attrs)` -> `build(Number(st.state), attrs)`)

`tests/card_drift.mjs` `maxBuffer` revert: without `maxBuffer: 64 << 20`, `node tests/card_drift.mjs 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` exited 1 with `FAIL: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 (8178ae9f363a) has no custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`ENOBUFS` on 1,114,050 bytes).

## Null control

Measured at baseline `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` before edits:
- `N-step-grid/detect.py` (`refs/heads/r12pre/find/D14-k1`): repo `RESULT seams=171 instances=1` (`input.sp-setpoint` on `step="0.5"`); clean fixture `RESULT seams=3 instances=0`.
- `card_config.mjs` (`refs/heads/r12pre/find/D4-k2`): `malformed_accepted=3` (`currency=5`, `{}`, `["EUR"]`), `malformed_rejected_named=13`, `malformed_rejected_unnamed=0`, `wrong_entity_silent=3` (`wrong_space_series_lost=3`, `wrong_dhw_series_lost=3`, `wrong_solar_series_lost=1`, `default_series_with_data=9`).
- `valve_unit.mjs` (`refs/heads/r12pre/find/D6-k1`): `RESULT valve_celsius_mislabels_imperial=4 null_metric=0` (all four served `°F` states rendered `"Valve target 30 °C"` with `apply_target=30`).
- Valid config null control in `tests/card.mjs`: default config emits no entity mismatch warning; `node tests/card_drift.mjs 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` reports `card_drift: identical in all 50 states`.

## Figures

- `Architecture score: dS +0.0000 NULL` from `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (baseline after first draft was `-0.0283` due to `card_clone_copies 100->102` and `card_rule_copies 67->68`; resolved by unifying `planEntityIds`, using `!= null`, and moving `tempToCelsius` into `advisorRow`).
- `python3 $EXPORT/harnesses/N-step-grid/detect.py --repo .` (sha1 `de74d13867db88236007876e95ea6aac7b719aa8`, `refs/heads/r12pre/find/D14-k1`): `RESULT seams=171 instances=0` (was `instances=1`).
- `node $EXPORT/harnesses/C/card_config.mjs` (sha1 `aaeef731e31d6780806af267e2e3ae2e441e8a1f`, `refs/heads/r12pre/find/D4-k2`, import path pointed at worktree `tests/card_rig.mjs`): `RESULT malformed_accepted=0 count`, `RESULT malformed_rejected_named=16 count`, `RESULT malformed_rejected_unnamed=0 count`, `RESULT wrong_entity_silent=0 count`, `RESULT wrong_space_series_lost=0 count`, `RESULT wrong_dhw_series_lost=0 count`, `RESULT wrong_solar_series_lost=0 count`, `RESULT stub_ok=1 count`, `RESULT console_errors=0 count`.
- `node $EXPORT/parts/E/h/valve_unit.mjs` (sha1 `0daf68cb4797ae61571acf3ca2c3a4c0dad082a4`, `refs/heads/r12pre/find/D6-k1`): `RESULT valve_celsius_mislabels_imperial=0 null_metric=0` (was `4`).
- `tests/card.mjs`: `ALL CARD CHECKS PASSED` (exit 0), including 29 new checks for `#4556`, `#4426`, `#4418`, `#4528`.
- `tests/card_drift.mjs 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `card_drift: identical in all 50 states`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`.
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `PYTHONPATH=tests/hastub python3 tests/deployment_shape.py`: `ALL DEPLOYMENT SHAPE CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 476 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: `ALL 112 HARNESS HEADER CHECKS PASSED`.
- `node tests/md_tables.mjs`: `doc_swallowed_prose_lines=0`, `doc_orphaned_table_rows=0`, `doc_misrendered_lines=0`.
- `python3 tests/closure.py select --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `MODE: SCOPED -- 10 script(s) run, 34 scoped out.`
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: `228 line(s) added since 8178ae9f363a judged, 0 refused`.
- Input domain enumerated for `parseConfig` `currency`: `undefined`, `5`, `{}`, `["EUR"]`, `true`, `null`, `""`, `"   "`, `"EURO"`, `"123"`, `"€"`, `"eur"`, `"EUR"`, `"SEK"` (all invalid rejected quoting `'currency'`; `"eur"` normalized to `"EUR"`).
- Input domain enumerated for `isPlanEntityForKind`: `plan_kind === kind` (accepted), `plan_kind !== kind` (rejected), absent `plan_kind` with matching suffix (accepted), absent `plan_kind` with `forecast` (accepted), absent `plan_kind` with neither (rejected), non-`sensor.` id (rejected).

## Red checks

- `tests/card_drift.mjs` was red at `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` on any card edit because `showAt` used `execFileSync` default 1 MiB `maxBuffer` on a 1,114,050-byte file, swallowing `ENOBUFS` as `null`. Repaired in this diff by setting `maxBuffer: 64 << 20`, matching `tests/card_browser.mjs`.
- Note: `tests/card_browser.mjs` is left to CI (no Playwright Chromium probe required for non-visual data-seam edits; markup drift is identical in all 50 states).

## Forward-carry

none

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
