Fix review: merge c665e02aafdf2dd536d6f431110dd89b40d3f809
bus-nonce: 743e712b

Round: 1
PR: #4805 (`fix/r12-seam-card-data`, group `R12-SEAM-card-data`, ADR-R12-012)
Base: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
Head: `c665e02aafdf2dd536d6f431110dd89b40d3f809` (matches PR body `## Head` and live `headRefOid`)

Note: root-cause-unanswered: `tests / nightly-status` failed (check-run `157029395281`) because the last scheduled `nightly.yml` run (`50704142578`, `fd64c3bec283a15e07e40ca1995738d8a547979f`, `2026-12-21T00:56:34Z`) failed on `main`; this check is non-required and runs from base, and the PR body does not mention it.
Note: docs-stale: `docs/dashboard-card.md:1244` still reads `1. The id you configured, if that entity exists.` and lines `1266-1269` omit `currency` from the invalid-configuration summary.
Note: test-gap: in sliced `tests/card.mjs` mutation runs, `revert_4418_solar_warn_noplan`, `revert_4418_non_sensor_guard`, `revert_4418_diag_wrong_entity_branch` (`prefix` still emits mismatch text), and `revert_4528_bare_F` survived.
Note: seam-edge: `isPlanEntityForKind` falls back to `forecast` when `plan_kind` is null/absent, accepting a third-party `forecast` sensor or a pre-`plan_kind` cross-kind sensor (all current integration sensors emit `plan_kind` per `sensor.py:873,1594,1643`, and only those three sensors in `sensor.py` emit `forecast`); `tempToCelsius` handles `"°F"`, `"F"`, and `"K"` (not Unicode `"℉"`) and does not gate on `device_class === "temperature"` (benign for `ADVISOR_SUFFIXES`: `gap` uses `coordinator.currency`, `restart` ignores `value`).
Note: ci-pending: `tests / coverage` (`157030434440`) was `in_progress` at verdict time; PR modifies no Python files (`.js`, `.md`, `.mjs` only). `tests / mutation` (`157029395428`) succeeded on a diff with no Python `changed_lines`, so targeted JS mutation proofs below cover the production edits.

## Independent verification (steps 1-16)

1. **Mutation proof** (`evidence/mutations_head.log`, read-only sliced `tests/card.mjs` `R12-SEAM-card-data` block against `HEAD` blob; null control `rc=0`, `ok=34`):
   - `KILLED revert_4556_step_any` (`fails=1`)
   - `KILLED revert_4426_currency_check` (`fails=12`)
   - `KILLED revert_4426_normalize_upper` (`fails=1`)
   - `KILLED revert_4418_plan_entity_guard` (`fails=5`)
   - `KILLED revert_4418_editor_include_entities` (`fails=3`)
   - `KILLED revert_4418_mismatch_alert_banner` (`fails=4`)
   - `KILLED revert_4528_advisor_unit_convert` (`fails=7`)
   - `KILLED revert_4528_kelvin` (`fails=1`)
   - `tests/card_drift.mjs` `maxBuffer` revert: exits 1 (`FAIL: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 (8178ae9f363a) has no custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`).
   - `N-step-grid/detect.py` reintroduction mutant (`wi-quiet-frac` `min="0.62"` on temp copy): `RESULT seams=171 instances=1`.

2. **Finder harnesses at baseline and head** (`evidence/harnesses_base.log`, `evidence/harnesses_head.log`, matching sha1s in `evidence/summary.txt`):
   - `N-step-grid/detect.py` (`refs/heads/r12pre/find/D14-k1`): base `seams=171 instances=1` -> head `seams=171 instances=0`; clean fixture `seams=3 instances=0`.
   - `harnesses/C/card_config.mjs` (`refs/heads/r12pre/find/D4-k2`): base `malformed_accepted=3`, `malformed_rejected_named=13`, `wrong_entity_silent=3` (`space=3`, `dhw=3`, `solar=1`) -> head `malformed_accepted=0`, `malformed_rejected_named=16`, `malformed_rejected_unnamed=0`, `wrong_entity_silent=0`, `default_series_with_data=9`, `cfg_error_probes=72`, `cfg_error_untranslated=0`, `cfg_error_unquoted=0`, `editor_roundtrip_rejects=0`, `stub_ok=1`, `console_errors=0`.
   - `parts/E/h/valve_unit.mjs` (`refs/heads/r12pre/find/D6-k1`): base `valve_celsius_mislabels_imperial=4 null_metric=0` -> head `valve_celsius_mislabels_imperial=0 null_metric=0`.

3. **Null controls & both-ends checks**: verified in items 1-2 above and `tests/card_drift.mjs 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (`card_drift: identical in all 50 states`).

4. **Drift & claims**: `tests/env_drift.py --all 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` -> `NO UNCLAIMED DRIFT: 57 scenario(s)`, `NO STALE FIXTURE: 57 committed fixture(s)` (`evidence/fast_checks_head.log`).

5. **Version / notes / role currency**: `VERSION`, `manifest.json`, `RELEASE_NOTES.md` untouched; `dev/governance/roles/` diff vs `origin/main` empty.

6. **Enumeration & attack surface**:
   - `#4556`: all 5 numeric `<input>` elements in `heatpump-optimizer-card.js` plus `config_flow._OPTION_FIELDS` and `services.yaml` covered by `N-step-grid/detect.py` (`171` seams, `0` instances); `SetupPage` save handler sends `Number(box.value)` without rounding (`config_flow.py:1740`, `services.py:240-241`).
   - `#4426`: all 11 keys in `_onValueChanged` plus `series` now throw `cfg_*` in `parseConfig`; `currency` rejects non-string/non-3-letter values, trims and uppercases on a shallow copy without mutating frozen input, and translates `errors.cfg_currency` in all 6 languages (`en`, `sv`, `de`, `fi`, `nb`, `da`).
   - `#4418`: all 3 kinds (`space`, `dhw`, `solar`) share `planEntityIds`, `isPlanEntityForKind`, `PLAN_KIND_SUFFIXES`, `PLAN_KIND_LABELS`; `entityMismatchAlertsHtml()` runs in `_renderChart`, and `noPlanHtml()` covers `space`, `dhw`, and `solar`.
   - `#4528`: `advisorRow` converts `"°F"`/`"F"` and `"K"` to `"°C"` (0.1 °C precision) before `dhw` and `valve` builders compare, interpolate, clamp, label, and apply.

7. **Head match**: `c665e02aafdf2dd536d6f431110dd89b40d3f809` verified in PR body, detached worktree, and live `gh pr view`.

8. **Re-derived figures** (`evidence/clean_verify_head.log`, `evidence/card_mjs_head.log`, `evidence/fast_checks_head.log`, `evidence/summary.txt`):
   - Baseline `heatpump-optimizer-card.js`: `1114050` bytes.
   - `tests/card.mjs`: `ALL CARD CHECKS PASSED` (13 new `check()` sites yielding 29 assertions).
   - `tests/structure.py`: `STRUCTURE RATCHET PASSED`.
   - `tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +0.0000 NULL`.
   - `tests/closure.py no-copies`: passed; `select --diff`: `MODE: SCOPED -- 10 script(s) run, 34 scoped out.`
   - `tools/audit/seat/ref_privacy.py --check --ref HEAD`: `228 line(s) added since 8178ae9f363a judged, 0 refused`.
   - `tests/doc_claims.py`: `ALL 476 checks PASSED`.
   - `tests/md_tables.mjs`: `doc_swallowed_prose_lines=0`, `doc_orphaned_table_rows=0`, `doc_misrendered_lines=0`.

9. **Committed harnesses**: all three finder harnesses exist on `refs/heads/r12pre/find/{D14-k1,D4-k2,D6-k1}` with matching sha1s.

10. **Forward-carry**: `none` in PR body; no own-group carry required.

11. **Live CI check-runs**: 24 `success` (including `fast 1..4/4`, `browser`, `closures`, `closure-scope`, `typing`, `mutation`, `arch-score`, `hassfest`, `validate-hacs`, `CodeQL`), 9 `skipped`, 1 `in_progress` (`tests / coverage`), 1 non-required `failure` (`tests / nightly-status`, pre-existing red on `main`, noted above).

12. **Head re-read before push**: `c665e02aafdf2dd536d6f431110dd89b40d3f809` unchanged.

13. **Mergeability**: `git merge-tree --write-tree origin/main c665e02aafdf2dd536d6f431110dd89b40d3f809` exited `0` (`c996d55017248db5bd8539bd748fbc594a7ea5a4`).

14. **Metric integrity**: no budgets, ledgers, `closures.json`, `INERT`, or goldens touched; `dS +0.0000 NULL` and `50/50` identical `card_drift` states reproduced cleanly.

15. **Architecture**: shared helpers (`planEntityIds`, `isPlanEntityForKind`, `tempToCelsius` in `advisorRow`) match `ADR-R12-012` without duplication.

16. **Actuator write refusals**: none added (card unit conversion, input step, config validation, and entity-mismatch warning only).

RESULT decision=merge
RESULT pr=4805
RESULT head=c665e02aafdf2dd536d6f431110dd89b40d3f809
RESULT base=8178ae9f363ace2c6a66a59ee2322d0c08012cb7
RESULT round=1
RESULT n_step_grid_instances_base=1
RESULT n_step_grid_instances_head=0
RESULT malformed_accepted_base=3
RESULT malformed_accepted_head=0
RESULT wrong_entity_silent_base=3
RESULT wrong_entity_silent_head=0
RESULT valve_celsius_mislabels_imperial_base=4
RESULT valve_celsius_mislabels_imperial_head=0
RESULT archscore_ds=0.0000
RESULT card_drift_states_identical=50
RESULT mutants_killed=8
RESULT mutants_survived_extra=4
