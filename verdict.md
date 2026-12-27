Fix review: blocked 40e45671a7a39ff10eaee96ea52c24385e548681 class-open: docs/configuration.md:274,473,1406 carry the exact stale claims banned in strings.json/translations by this PR (20 or more, Priced the same way relocated onto line 473, and 0.17 for a 4-5 kW pump)
bus-nonce: 07fabdfe16584deb2a1b72d0dd46bf5a

Round: 1 (independent adversarial review of joined Docs Batch 8 head `40e45671a7a39ff10eaee96ea52c24385e548681`, code head `7f5b17f44d14dc412624cfecff882c76c95bef7d`, merge base `4d5b96bb01332597d49d4138b425ee278c4b6766`)

## Blocking findings

1. `class-open` — `docs/configuration.md:473` (introduced/relocated by PR #4965 diff):
   PR #4965 replaced the setup table row at line 200 (`Priced the same way; free solar gain can still carry a room past it.`) with a cross-reference and added that exact false sentence onto line 473 under `Warmest acceptable temperature`.
   Code truth (`custom_components/heatpump_optimizer/optimizer.py:3829-3855`): `undershoot` pays `10.0 * u**2 + _COMFORT_FLOOR_L1 * u` (scaled in two-zone), whereas `overshoot` pays only `5.0 * o**2`. This PR's own `strings.json`, all six translations, and `tests/entities.py` (`_R12_EQUAL_PRICE_BAD`) explicitly ban `Priced the same way` for `max_temperature` (`ev/r12_mutation_probes.txt`).

2. `class-open` — `docs/configuration.md:274` (modified line in PR #4965 diff):
   PR #4965 edited the range cell on line 274 from `0.1–20, 0.1 steps` to `0.1–20` and left `20 or more behaves like an ordinary thermostat.` on the same line.
   Code truth (`custom_components/heatpump_optimizer/config_flow.py:1819`): `comfort_weight` is bounded `_number(0.1, 20, 0.1)` (max `20`). This PR's own `strings.json`, all six translations, and `tests/entities.py` (`_R12_TWENTY_MORE_BAD`) explicitly ban `20 or more` (`ev/r12_mutation_probes.txt`).

3. `class-open` — `docs/configuration.md:1406` (modified line in PR #4965 diff):
   PR #4965 edited the range cell on line 1406 from `0–0.5, 0.01 steps` to `0–0.5` and left `(0.44 for a 1–5 kW pump, 0.17 for a 4–5 kW one)`.
   Code truth (`custom_components/heatpump_optimizer/thermal_model.py:2353-2363`, `config_flow.py:922-925`): `partload_derate_limit(4.0, 5.0) = 0.166667` (`1 / 6`), and `derate >= limit` is refused, so `0.17` is refused (`ev/code_parity_checks.txt`). This PR's own `strings.json`, all six translations, and `tests/entities.py` changed `0.17` to `0.16`.

4. `red-check` (live CI at `40e45671a7a39ff10eaee96ea52c24385e548681`, `ev/ci_check_runs.json`):
   At verdict capture, `tests / fast (3.14, 4/4)` and `gate` had completed with `conclusion: failure` (and `tests / nightly-status` was `failure`; `tests / fast (1-3/4)`, `coverage`, `closures`, and `governance / instrument-self-tests` were still running). GitHub withheld job logs while the workflow run remained in progress. Per C8, `merge` is barred while required checks are red.

## RESULT summary (fix-review steps 1-17)

- RESULT step-1 mutation-proof: Targeted R12 regex probes (`ev/r12_mutation_probes.txt`) confirm `_r12_single_quote_hits`, `_r12_foreign_hits`, `_R12_EQUAL_PRICE_BAD`, `_R12_THIRD_BAD`, and `_R12_TWENTY_MORE_BAD` catch planted defects and pass clean controls; all 7 catalogues have `sq=0`, `fg=0`, `strings.json == translations/en.json`, and all 7 `windows_selector_without_range` examples parse with `dhw_schedule.parse_windows`. However, those checks cover only `strings.json` + translations and do not inspect `docs/configuration.md`, where the three banned claims above sit live. Full `tests/doc_claims.py` and `tests/entities.py` runs were not completed locally due to heavy CPU/gate-lock contention on the review VM (see step 11 for live CI).
- RESULT step-2-3 finder-harness/null-control: `tests/doc_claims.py` adds `languages` (`SHIPPED_LANGS`), `settings_options_pages` (`editable_options_pages - {"find_setting", "factory_reset"}`), README named language-list check, and a stale-language-count `probe.md` null control.
- RESULT step-4 claims: `tests/env_drift.py --claims-only origin/main` -> `claims hygiene: origin/main ok`.
- RESULT step-5 protected-files: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and all `*_budgets.json` untouched.
- RESULT step-6 class-open: BLOCKED — `docs/configuration.md:274,473,1406` (detailed above). Non-blocking residual seams recorded in Notes.
- RESULT step-7 head-sha: Re-read PR #4965 live; head remains `40e45671a7a39ff10eaee96ea52c24385e548681` (merge base `4d5b96bb01332597d49d4138b425ee278c4b6766`).
- RESULT step-8 figures: Re-derived `partload_derate_limit(1.0, 5.0) = 0.444444`, `partload_derate_limit(4.0, 5.0) = 0.166667`, `01-first-screen.png` dimensions `(1360, 1574)` matching `docs/index.html`, forecast row day-7 size (`24 * 312 * 1.1..1.8 kB` ≈ `8.2..13.5 MB`, matching `8 to 13 MB`), all 12 setup pre-fill keys (`device_prefill.py` + `name_match.py`), all 5 Options-only Modbus keys (`modbus_prefill.py`), `sysid.py:seed_from_plant()` `zone_groups` refusal and `log(1.10)` half-width, `pump_arbiter.py:1176` idle-step hot-water mode under space block alone, `sensor.py:1063-1065` `ScheduleStepsSensor`, `entity.py:116-131` `action_mode`, `hybrid_source.py:77-92` `STATES`, `thermal_model.py:395-431` `two_tank_modelled`, `config_flow.py:610-625` box selector `step="any"` (and remaining `steps` lines in `docs/configuration.md` correspond to `slider=True`), `tools/pr/codeql_scope.py` scope description, and `dev/governance/rules/writing-for-agents.md` scope/compliance.
- RESULT step-11 ci-checks: `tests / fast (3.14, 4/4)` and `gate` failed, `tests / nightly-status` failed (non-blocking main nightly routing check); completed passing checks include `arch-score`, `budget-raise-gate`, `CodeQL` (all 3 legs), `governance / env-matrix`, `governance / policy-docs`, `governance / wave-script`, `hassfest`, `validate-hacs`, `tests / arch-instrument`, `tests / briefs`, `tests / browser`, `tests / closure-scope`, `tests / mutation`, `tests / typing`.
- RESULT step-13 merge-tree: `git merge-tree --write-tree origin/main HEAD` exited 0 (`372e96a845c4033f554787b6f1b284f7c6a7ec2d`).
- RESULT step-14 metric-earning: `settings_options_pages` split (`27 - 2 = 25` excluding `find_setting`, `factory_reset`) is anchored by `editable_options_pages - settings_options_pages == len(_NON_SETTINGS_PAGES)` and reflects real page roles. `tests/closure.py no-copies` passed.
- RESULT step-17 visual-check: Inspected `docs/img/setup/01-first-screen.png` (`1360x1574`); checkbox label and help text match `strings.json` `config.step.user` `scenario_savings_enabled` verbatim and match `render_first_screen.mjs`.
- RESULT role-drift: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- RESULT ref-privacy: `ref_privacy.py --check --base origin/main --head HEAD` -> 4987 added lines judged, 0 refused.

## Notes (non-blocking)

- Note: currency-copy: `docs/configuration.md:1299` still writes `SEK/kWh` for the cheaper-than-pump sensor (same currency-naming class fixed in `services.simulate_plan.fields.wood_price_sek_m3` across all 7 catalogues).
- Note: translation-grammar: `custom_components/heatpump_optimizer/translations/de.json` `outage_recovery_enabled` (lines 1914, 2163) omits a comma after `erfasste Spitze hat` before `ernst genommen wird`.
- Note: test-coverage: `tests/entities.py` R12 block adds no checks for `internal_gains_learning_enabled`, `outage_recovery_enabled`, `wood_buffer_tank`, or `space_setpoint_low_limit_entity`; `_R12_THIRD_BAD` misses nominative German `ein Drittel`; `_R12_TWENTY_MORE_BAD` misses Swedish `20 eller fler`; `_R12_CONSTRAINED_LEAVES` counts `". "` which can be satisfied by abbreviations (e.g. `z. B. `).
- Note: doc-claims-scope: `tests/doc_claims.py` checks the named language list only in `README.md` (not `docs/dashboard-card.md:367`), and adds a null control for `languages` but not for `settings_options_pages`.
- Note: wood-cost-precondition: `dev/audit/config/supported_installs.json` and `docs/setup.md:111` say `saving_wood_cost` is `estimated` when the firewood price is known; `wood_fuel.py:124-135` also requires `valve_outlet_temp_entity`, `wood_tank_top_entity`, and `external_heat_detection_enabled`.
- Note: writing-for-agents: `README.md`, `docs/*.md`, and translation catalogues are user-facing product text outside `dev/governance/rules/writing-for-agents.md`. Within the development record, `dev/programme/delivery/4965.md` names only `(R12-TEXT-product-strings)` and omits `R12-TEXT-docs-setup` from its parenthetical group tag; PR body lists 19 files/650 insertions (matching `7f5b17f44d`, with `40e45671a7a3` adding `delivery/4965.md`, explained in `## Head`), omits the `docs/configuration.md` parity gap, and lists `## Red checks: none` despite non-blocking `tests / nightly-status` failure (and subsequent `tests / fast (3.14, 4/4)` / `gate` failures).
- Note: pre-existing-typo: `sv.json` `dhw_windows_by_day` and `dhw_windows_{mon..sun}` contain pre-existing `lovtkalendern` (unchanged by this PR).
- Note: ci-nightly-status: `tests / nightly-status` is a non-blocking repo-level nightly routing failure unrelated to PR #4965.
