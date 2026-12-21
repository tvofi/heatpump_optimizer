Aligns dashboard card data handling with owner units and option contracts per `ADR-R12-012` (`R12-SEAM-card-data`).

Closes #4556
Closes #4426
Closes #4418
Closes #4528

- **#4556 (`D14-k1-13`, `N-step-grid`)**: Set `input.sp-setpoint` `step="any"` in `setpointHtml` to match `config_flow.py` (`mixing_valve_target`: `0..30`, `step: "any"`, `mode: "box"`) and `services.py` (`manual_setpoint`: `vol.Range(min=0, max=30)`).
- **#4426 (`D4-k2-C2`, `P1`)**: Validate `cfg.currency` in `parseConfig` as a 3-letter ISO-4217 code (case-insensitive, trimmed and normalized to uppercase; matching `currency.py:declared_currency`), throwing localized `errors.cfg_currency` (quoting `'currency'`) in all six dictionaries (`en`, `sv`, `de`, `fi`, `nb`, `da`). Documented in `docs/dashboard-card.md`.
- **#4418 (`D4-k2-C1`, `P2`)**: Share `planEntityIds` and `isPlanEntityForKind` across `PlanSource._resolve` and `HeatpumpOptimizerCardEditor._schema`. When an explicitly configured `space_entity`, `dhw_entity`, or `solar_entity` exists in `hass.states` but is not a valid sensor for that kind (`plan_kind` mismatch, or absent `plan_kind` with neither the kind's suffix nor a `forecast` attribute), fall back to discovery when available and emit a localized warning (`errors.diag_wrong_entity` / `errors.diag_wrong_entity_fallback`, reusing `PLAN_KIND_LABELS`) naming `<kind>_entity` and the configured id (above the chart in `_renderChart`, and in `diagnose` / `noPlanHtml`). Narrow editor `space_entity`, `dhw_entity`, and `solar_entity` selectors with `include_entities` to matching `plan_kind` sensors when present, falling back to `{ integration: "heatpump_optimizer", domain: "sensor" }` when none exist.
- **#4528 (`D6-k1-18`, `P8`)**: Convert `"°F"` / `"F"` and `"K"` temperature states to `"°C"` (0.1 °C precision, leaving `"°C"` and non-temperature units unchanged) in `advisorRow` via `tempToCelsius` before `dhw` and `valve` advisor builders compare, interpolate, clamp, label, and apply.
- **Merge with `origin/main` (`954510d617df987f472eaa025d18f43b611bc9a9`, after #4806)**: Merged `origin/main` into `c665e02aafdf2dd536d6f431110dd89b40d3f809`. Resolved the `tests/card.mjs` conflict by unioning the `R12-SEAM-card-data` and `R12-SEAM-card-visual` test blocks. `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` auto-merged with identical diff hunks, and `tests/card_drift.mjs`'s `maxBuffer: 64 << 20` raise already landed on `origin/main` via #4806 (`git diff --stat origin/main...HEAD` covers `heatpump-optimizer-card.js`, `docs/dashboard-card.md`, and `tests/card.mjs`).

Alternatives considered:
- Per-builder `tempToCelsius` calls inside `dhw` and `valve` were rejected after `archscore --diff` flagged `card_clone_copies 100 -> 102`; moving the conversion into `advisorRow` owns it once and returns `dS +0.0000 NULL`.
- Rejecting `currency` with any non-empty string instead of `/^[A-Za-z]{3}$/` was rejected because `currency.py:declared_currency` uses `[A-Za-z]{3}` and Home Assistant's currency selector uses 3-letter ISO-4217 codes.
- `services.py` and `sensor.py` needed no changes: `services.py:SERVICE_SCHEMA_ASSIGN_ENTITY` already admits any float `0..30`, and `ValveTargetRecommendationSensor` / `DHWSetpointAdvisorSensor` already declare `UnitOfTemperature.CELSIUS` and `SensorDeviceClass.TEMPERATURE`.

## Head

b1546f3567d892bcc905499004a0111e6e8ad6de

## Mutation proof

Failing tests first in `tests/card.mjs` failed before editing `heatpump-optimizer-card.js` (18 FAILs covering `#4426` and `#4418`, `#4556` `step="0.5"`, and `#4528` via `valve_unit.mjs` reporting `valve_celsius_mislabels_imperial=4`).

Revert mutants run via `python3 tools/audit/seat/mutant_run.py --spec <spec> --in-place --cmd "node <probe>"` (prior to merge at `c665e02aafdf2dd536d6f431110dd89b40d3f809`; production hunks in `heatpump-optimizer-card.js` are identical across the merge):
- `SURVIVED NULL`
- `KILLED revert_4556_step_any` (`step="any"` -> `step="0.5"`)
- `KILLED revert_4426_currency_check` (`if (cfg.currency !== undefined)` -> `if (false)`)
- `KILLED revert_4418_plan_entity_guard` (`if (cfgState && isPlanEntityForKind(...))` -> `if (cfgState)`)
- `KILLED revert_4418_editor_include_entities` (`const ids = planEntityIds(states, kind);` -> `const ids = [];`)
- `KILLED revert_4528_advisor_unit_convert` (`build(tempToCelsius(...), attrs)` -> `build(Number(st.state), attrs)`)

`tests/card_drift.mjs` `maxBuffer` revert (measured at `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`; fix is now also on `origin/main`): without `maxBuffer: 64 << 20`, `node tests/card_drift.mjs 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` exited 1 with `FAIL: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 (8178ae9f363a) has no custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`ENOBUFS` on 1,114,050 bytes).

## Null control

Measured at baseline `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` before edits:
- `N-step-grid/detect.py` (`refs/heads/r12pre/find/D14-k1`): repo `RESULT seams=171 instances=1` (`input.sp-setpoint` on `step="0.5"`); clean fixture `RESULT seams=3 instances=0`.
- `card_config.mjs` (`refs/heads/r12pre/find/D4-k2`): `malformed_accepted=3` (`currency=5`, `{}`, `["EUR"]`), `malformed_rejected_named=13`, `malformed_rejected_unnamed=0`, `wrong_entity_silent=3` (`wrong_space_series_lost=3`, `wrong_dhw_series_lost=3`, `wrong_solar_series_lost=1`, `default_series_with_data=9`).
- `valve_unit.mjs` (`refs/heads/r12pre/find/D6-k1`): `RESULT valve_celsius_mislabels_imperial=4 null_metric=0` (all four served `°F` states rendered `"Valve target 30 °C"` with `apply_target=30`).
- Valid config null control in `tests/card.mjs`: default config emits no entity mismatch warning; `node tests/card_drift.mjs origin/main` reports `card_drift: identical in all 50 states`.

## Figures

Post-merge at `b1546f3567d892bcc905499004a0111e6e8ad6de` vs `origin/main` (`954510d617df987f472eaa025d18f43b611bc9a9`):
- `git merge-tree --write-tree origin/main HEAD`: `6d2bb33dda0e38b1ec8fa9d6ea1847e1c734526a` (exit 0).
- `tests/card.mjs`: `ALL CARD CHECKS PASSED` (exit 0; verified on the merged tree prior to commit, byte-identical to `b1546f3567d8`, covering both `R12-SEAM-card-data` and `R12-SEAM-card-visual`).
- `node tests/card_drift.mjs origin/main`: `card_drift: identical in all 50 states` (exit 0; `origin/main = 954510d617df, tree = b1546f3567d8`).
- `Architecture score: dS +0.0000 NULL` from `python3 tools/audit/archscore/score.py --diff origin/main`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/closure.py select --diff origin/main`: `MODE: SCOPED -- 10 script(s) run, 34 scoped out.`
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: `34 file(s) with a push site, 13 guarded, 227 line(s) added since 954510d617df judged, 0 refused`.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 954510d617df (a data-file read is not seen)`.

Pre-merge measurements at `c665e02aafdf2dd536d6f431110dd89b40d3f809` vs `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (production hunks in `heatpump-optimizer-card.js` are identical across the merge):
- `python3 $EXPORT/harnesses/N-step-grid/detect.py --repo .` (sha1 `de74d13867db88236007876e95ea6aac7b719aa8`, `refs/heads/r12pre/find/D14-k1`): `RESULT seams=171 instances=0` (was `instances=1`).
- `node $EXPORT/harnesses/C/card_config.mjs` (sha1 `aaeef731e31d6780806af267e2e3ae2e441e8a1f`, `refs/heads/r12pre/find/D4-k2`, import path pointed at worktree `tests/card_rig.mjs`): `RESULT malformed_accepted=0 count`, `RESULT malformed_rejected_named=16 count`, `RESULT malformed_rejected_unnamed=0 count`, `RESULT wrong_entity_silent=0 count`, `RESULT wrong_space_series_lost=0 count`, `RESULT wrong_dhw_series_lost=0 count`, `RESULT wrong_solar_series_lost=0 count`, `RESULT stub_ok=1 count`, `RESULT console_errors=0 count`.
- `node $EXPORT/parts/E/h/valve_unit.mjs` (sha1 `0daf68cb4797ae61571acf3ca2c3a4c0dad082a4`, `refs/heads/r12pre/find/D6-k1`): `RESULT valve_celsius_mislabels_imperial=0 null_metric=0` (was `4`).
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`.
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `PYTHONPATH=tests/hastub python3 tests/deployment_shape.py`: `ALL DEPLOYMENT SHAPE CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 476 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: `ALL 112 HARNESS HEADER CHECKS PASSED`.
- `node tests/md_tables.mjs`: `doc_swallowed_prose_lines=0`, `doc_orphaned_table_rows=0`, `doc_misrendered_lines=0`.
- Input domain enumerated for `parseConfig` `currency`: `undefined`, `5`, `{}`, `["EUR"]`, `true`, `null`, `""`, `"   "`, `"EURO"`, `"123"`, `"€"`, `"eur"`, `"EUR"`, `"SEK"` (all invalid rejected quoting `'currency'`; `"eur"` normalized to `"EUR"`).
- Input domain enumerated for `isPlanEntityForKind`: `plan_kind === kind` (accepted), `plan_kind !== kind` (rejected), absent `plan_kind` with matching suffix (accepted), absent `plan_kind` with `forecast` (accepted), absent `plan_kind` with neither (rejected), non-`sensor.` id (rejected).

## Red checks

- `tests/card_drift.mjs` was red at `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` on any card edit because `showAt` used `execFileSync` default 1 MiB `maxBuffer` on a 1,114,050-byte file, swallowing `ENOBUFS` as `null`. Already repaired on `origin/main` by #4806 (`maxBuffer: 64 << 20`).
- Note: `tests/card_browser.mjs` is left to CI (no Playwright Chromium probe required for non-visual data-seam edits; markup drift is identical in all 50 states).

## Forward-carry

none

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
