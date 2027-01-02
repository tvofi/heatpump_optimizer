Fix review: request-changes de4f179cacce944d0b9befce6761129cb510ec2e

Round: 1 (fresh adversarial review G45-F; branch range `27852e18712c4f2e0e40818a3e94bd0d82678026..de4f179cacce944d0b9befce6761129cb510ec2e`, stacked on `r13-honest-saving` `1e42f8dc956bf58cf39e480305227a9adaa75676`; `origin/main` `5d4513b465e22e06619aaa85cc5be2b5debe917a`, merge-base `15423b9ab7a3cabb560d1fcc6de6d5e1b0bc1eb1`).
Scope diff (`27852e1871..de4f179cac`, excluding `tests/mutation_ledger/killed_by/`): 9 files changed, 985 insertions, 27 deletions; `tests/mutation_ledger/killed_by/`: 66 files (53 `ledger.py`, 13 `pump_signals.py`, 0 `coordinator.py`, 0 `scenario_offer.py`, 0 `entry_config.py`).

## Instruments and commands run

- `python3 tests/structure.py`: `rc=0` | `STRUCTURE RATCHET PASSED` (`logs/structure.log`)
- `PYTHONPATH="$PWD/tests:$PWD/tests/hastub" python3 tests/env_drift.py --claims-only origin/main`: `rc=0` | `claims hygiene: origin/main ok` (`logs/env_drift_claims.log`)
- `PYTHONPATH="$PWD/tests:$PWD/tests/hastub" python3 tests/env_drift.py --claims-only 27852e1871`: `rc=0` | `claims hygiene: 27852e1871 ok` (`logs/env_drift_claims_base.log`)
- `PYTHONPATH="$PWD/tests:$PWD/tests/hastub" python3 tests/plan_view.py`: `rc=0` | `plan reason codes, price provenance and slot energy OK` (`logs/plan_view_card.log`)
- `PYTHONPATH="$PWD/tests:$PWD/tests/hastub" python3 tests/features_surface.py`: command timed out `rc=-1` at 600s under parallel load after writing `ALL 1509 FEATURE CHECKS PASSED` (exited at premature line 16585 with banner `FEATURE CHECKS`, not `FEATURE CHECKS (surface)`) (`logs/features_surface_ha.log`)
- Extracted `tests/features_surface.py` live (`16189..16584`) and dead (`16589..16692`) R13-BACKUP-HEATER sections: `rc=0` | `ALL 16 R13-BACKUP-HEATER SECTIONS PASSED` (`logs/fs_bh_sections.log`)
- `node tests/card.mjs` (parallel after `plan_view.py`): timed out `rc=-1` at 600s (1 `FAIL layoutArrange...` CPU-contention flake at line 767; all 6 `R13-BACKUP-HEATER` checks printed `ok` at lines 1360-1365) (`logs/plan_view_card.log`)
- `timeout 180 node tests/card.mjs` (solo): `rc=124` (timed out at 180s; `layoutArrange` passed `ok` at line 741; all 6 `R13-BACKUP-HEATER` checks printed `ok` at lines 1334-1339) (`logs/card_mjs_solo.log`)
- `python3 tests/doc_claims.py`: cancelled after >420s (`logs/doc_claims.log`)
- `git merge-tree --write-tree origin/main HEAD`: `rc=1` | `MERGE-CLAIM: refused tests/golden/claimed_drift.txt` plus conflicts on `www/heatpump-optimizer-card.js`, `docs/dashboard-card.md`, `tests/features_cycle.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py` (`logs/merge-tree.log`)
- Independent adversarial probe script (`logs/adversarial_probe.py.txt`) at head `de4f179cacce944d0b9befce6761129cb510ec2e`: `rc=0` (`logs/adversarial_probe.log`)
- Baseline comparison script (`logs/probe1_base.py.txt`) at `27852e18712c4f2e0e40818a3e94bd0d82678026`: `rc=0` (`logs/probe1_base.log`)
- Targeted hand mutations (`logs/mutation_vs_pr_checks.py.txt`) run against live `tests/features_surface.py:16189-16584` (stage loaded after `harness` import, `__file__` asserted): `rc=0` | `M0` unmutated `rc=0` `ALL 13 MUT PASSED`; `M1`-`M7` (`ledger.py`/`pump_signals.py`) all `rc=1` KILLED; `M8`-`M10` (`coordinator.py` drop `heater=heater`, `coordinator.py` drop `outdoor_c=pending.get("outdoor")`, `scenario_offer.py` drop `heater_configured=heater`) all `rc=0` SURVIVED (`logs/mutation_vs_pr_checks.log`)
- Standalone hand mutation check (`mutation_probe.py`, against adversarial assertions): `rc=0` | `M1`-`M5` all `rc=1` KILLED (`logs/mutation_probe.log`)
- `python3 -I tools/audit/seat/loop_ledger.py --propose-cause 27852e1871 HEAD --files ...`: `rc=0` | `{"cause": null, ...}`

Note: no committed finder harness exists for `R13-BACKUP-HEATER` in this tree; the adversarial probe scripts above are the reviewer's own instruments.

## Blocking findings

1. **Unconfigured house without a backup heater is NOT bit-for-bit as before (false heater accounting, calibration shift, mild-weather notice, contradicts `docs/configuration.md:1760`).**
   - `custom_components/heatpump_optimizer/coordinator.py:4304,7272-7299` and `pump_signals.py:377-396`.
   - `_detect_immersion()` runs unconditionally even when `heat_pump_backup_heater_entity`, `heat_pump_dhw_booster_entity`, and `immersion_feedback_enabled` are all off/unset, latching `_immersion_active = True` after 2 polls over `nameplate * IMMERSION_FACTOR`.
   - `electric_heat_interval()` sets `active = heat.resistive_heat or (bool(latched) and meter_ok)`, `observed = ... or (latched and meter_ok)`, `source = "immersion"`, and `unmetered = True` on that unconfigured house.
   - Base `27852e18712c4f2e0e40818a3e94bd0d82678026` (`logs/probe1_base.log`): zero `heater_*` meta keys, zero `savings_*_heater` lines, `meter_calibration=1.167`, `calibration_basis='meter'`, `baseline_sek=9.33`, `savings_sek=2.33`, no `electric_heater` key.
   - Head `de4f179cacce944d0b9befce6761129cb510ec2e` (`logs/adversarial_probe.log`, Probe 1): adds `heater_observed_hours`, `heater_hours:immersion`, `heater_unmetered_hours`, `heater_mild_hours`, `savings_plan_heater`, `savings_actual_heater`; changes `meter_calibration=1.0`, `calibration_basis='heater_free'`, `baseline_sek=8.0`, `savings_sek=1.0`; publishes `electric_heater={'status': 'not_measured', 'hours': 1.0, 'kwh': None, 'sek': None, 'extra_sek': None, 'unmetered_hours': 1.0, 'mild_weather_hours': 1.0, 'sources': {'immersion': 1.0}, 'advice': 'mild_weather', 'notice_key': 'electric_heater_mild_weather'}`.
   - Contradicts `docs/configuration.md:1760` ("With this off and neither pump heater flag on, nothing books as resistive heat, because the meter alone cannot tell an element from a compressor over its configured nameplate.").
   - Gate latch-only `active`/`observed` on `imm_cfg` (or explicit heater/immersion configuration).

2. **Missing outdoor temperature defaults to `5.0` °C and triggers false mild-weather notices.**
   - `custom_components/heatpump_optimizer/thermal_model.py:2011`, `coordinator.py:7124,7276`, `pump_signals.py:288,353-359`.
   - `ThermalState.outdoor_temperature` defaults to `5.0` °C (as noted at `coordinator.py:623,5522`), which matches `HEATER_MILD_OUTDOOR_C = 5.0` (`>=`).
   - `logs/adversarial_probe.log` Probe 11 (house with no outdoor sensor, `AccuracySample.outdoor_temp=None`): `mild_weather_hours=1.0`, `advice='mild_weather'`, `notice_key='electric_heater_mild_weather'`.
   - Pass `None` when outdoor temperature was not read from a sensor or forecast.

3. **`heater_free_calibration` leaks heater kWh into `meter_calibration` and inflates `savings_sek`.**
   - `custom_components/heatpump_optimizer/ledger.py:494-515,742-745,998-1013`.
   - (a) `planned_kw=None` (or non-finite) on a heater-active interval while `calibrated=True` books `actual_kwh` into `savings_actual` without booking `SAVINGS_HEATER_LINES[1]`. Probe 2: 3 clean hours (1.5 vs 1.5 kW) + 1 heater hour (5.0 kW, `planned_kw=None`) gives `meter_calibration=2.111`, `calibration_basis='heater_free'`, `baseline_sek=16.89`, `savings_sek=7.39` (uncalibrated: `actual=9.5 > baseline=8.0`).
   - (b) A pre-upgrade month carrying `RESISTIVE_LINES` (`has_line=True`) followed by one post-upgrade heater-active interval (`has_sav=True`) bypasses `if not has_sav and has_line:` (`ledger.py:1007`). Probe 3: `meter_calibration=1.778`, `calibration_basis='heater_free'`, `savings_sek=1.92` (uncalibrated: `actual=12.3 > baseline=8.0`).
   - (c) `wood_configured=True` with pre-upgrade `RESISTIVE_LINES` (`has_sav=False`, `has_line=True`) returns `(wood_free, 'wood_free')` at `ledger.py:512` even though `SAVINGS_WOOD_FREE_LINES` includes pre-upgrade heater kWh. Probe 4: `meter_calibration=1.583`, `calibration_basis='wood_free'`, `savings_sek=3.17` instead of `(1.0, 'wood_heater_unclear')`.
   - Use an additive heater-free calibration pair (matching `SAVINGS_WOOD_FREE_LINES`) and refuse contaminated pre-upgrade `savings_actual` and `savings_wood_free`.

4. **Dead test code in `tests/features_surface.py:16589-16693` behind premature `sys.exit(R.close("FEATURE CHECKS"))` at line 16585; zero mutation coverage on `coordinator.py`, `scenario_offer.py`, and `entry_config.py`.**
   - `tests/features_surface.py` terminates at line 16585 (wrong banner `FEATURE CHECKS` instead of `FEATURE CHECKS (surface)`). The entire coordinator `_accumulate_energy -> grid_view_bundle -> receipt -> null control` section (`16589..16693`) never runs.
   - Line 16644 also writes `MonthlySavingsSensor(...) if "_ss_fake_coord" in globals() else None`, and `_ss_fake_coord` does not exist in `tests/features_surface.py`.
   - `logs/mutation_vs_pr_checks.log`: `M8` (drop `heater=heater` in `coordinator.py:7299`), `M9` (drop `outdoor_c=pending.get("outdoor")` in `coordinator.py:7276`), and `M10` (drop `heater_configured=heater` in `scenario_offer.py:404`) all survived (`rc=0`, `ALL 13 MUT PASSED`) against live lines `16189..16584`.
   - `tests/mutation_ledger/killed_by/` adds 53 `ledger.py` pins, 13 `pump_signals.py` pins, and 0 pins in `coordinator.py`, `scenario_offer.py`, or `entry_config.py`.

5. **`heater_on_power_meter='no'` contradicts documented/UI meaning, suppresses carve-out for signalled heaters, and emits false `advice='no_meter'` copy.**
   - `custom_components/heatpump_optimizer/pump_signals.py:377-385`, `docs/configuration.md:837`, `translations/en.json:1852`, `www/heatpump-optimizer-card.js:490`.
   - `docs/configuration.md:837` and `translations/en.json:1852` ask: *"Is an electric heater without a signal of its own on this meter?"*
   - `electric_heat_interval()` applies `meter_ok = heater_on_meter_flag(config) is not False` even when a signalled `backup_heater` / `dhw_booster` is `True` and `actual_kw > threshold_kw` (Probe 9: `4.3 kW > 2.3 kW` -> `carve_out=None`, `unmetered=True`, `status='not_measured'`, `advice='no_meter'`).
   - `savings.heater_advice_no_meter` renders *"No pump power meter reading above the heater threshold; cost is not measured."*, which is false when the meter did read above the threshold and the user selected `"no"`.

6. **Unpriced spot interval (`spot=None`) during a metered backup heater run reports `status='measured', hours=1.0, kwh=0.0, sek=0.0`.**
   - `custom_components/heatpump_optimizer/coordinator.py:7272-7306`, `ledger.py:630-634,954-955,984-995`.
   - `book_metered` calls `ledger.add(when, "backup_heater", kwh=2.0, sek=NaN)`, which `add()` drops silently, while `record_heater_interval` marks `unmetered=False` and adds `1.0 h`.
   - Probe 6 (`logs/adversarial_probe.log`): `backup_heater` line absent, `electric_heater={'status': 'measured', 'hours': 1.0, 'kwh': 0.0, 'sek': 0.0, 'extra_sek': None, 'unmetered_hours': 0.0, 'sources': {'backup_heater': 1.0}, 'advice': 'cold_snap'}`.
   - Mark intervals with missing/non-finite `part.spot` as unmetered or unpriced so cost never renders as `0.00 SEK`.

## Notes

- Note: non-finite-power-carve-out: `resistive_carve_out` returns `('backup_heater', nan)` when `actual_kw=NaN` (Probe 7; `NaN <= threshold_kw` is `False`), setting `unmetered=False` while `ledger.add` drops `NaN`. Carry: add `math.isfinite` checks on `actual_kw` and `threshold_kw` alongside finding 6.
- Note: dt-zero-calibration-flag: With `dt=0` and `heater.active=True` (Probe 5), `observe_spot_and_settle_savings` guards `record_heater_interval` on `dt > 0` (`ledger.py:680`) but passes `terms.heater_active=True` unconditionally (`ledger.py:685`), creating `0.0`-kWh `SAVINGS_HEATER_LINES` and flipping `calibration_basis` to `'heater_free'` while `electric_heater` reads `'no_reading'`. Carry: guard `terms.heater_active` on `dt > 0` alongside finding 3.
- Note: partial-sensor-outage: 1 h readable `False` followed by 719 h dead/unavailable (`None`) reports `status='measured', hours=0.0, kwh=0.0, sek=0.0, advice='none'` (Probe 8). Carry: expose `observed_hours` coverage or mark partial when a configured heater entity drops out for most of the month.
- Note: merge-conflict-vs-origin-main: `git merge-tree --write-tree origin/main HEAD` exits `1` with `MERGE-CLAIM: refused tests/golden/claimed_drift.txt` (`coord_dhw`, `coord_all_features`) and content conflicts in `www/heatpump-optimizer-card.js`, `docs/dashboard-card.md`, `tests/features_cycle.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py` (inherited from the stacked `r13-honest-saving` base, not introduced by the 7 backup-heater commits). Carry: rebase onto post-merge `origin/main` and hand-resolve `tests/golden/claimed_drift.txt` per `claim-files.md`.
- Note: docs-omission-card: `docs/dashboard-card.md` has no paragraph documenting the new Electric heater block on the Savings tab. Carry: document it in the fix PR resolving findings 1, 2, and 5.
- Note: docs-step-19: `Docs: docs/configuration.md:837,1760; docs/dashboard-card.md:579 | heater_on_power_meter, immersion_feedback_enabled, backup heater, electric_heater | docs/configuration.md:837 and docs/configuration.md:1760 contradict head behaviour (findings 5 and 1).` Carry: update alongside findings 1 and 5.
- Note: negative-spot: Negative spot price (`spot=-0.5`, Probe 10) produces `kwh=2.0, sek=-1.0, extra_sek=None`. dismissed: honest accounting for negative spot price (`extra_sek` is `None` in Probe 10 because `steady_cop` was not folded without `stored_kw_th`).
- Note: card-layout-arrange-flake: `layoutArrange stays bounded, deterministic, and non-worsening for 5, 8, and 32 zone groups` failed once under parallel load in `logs/plan_view_card.log:767` and passed `ok` in solo `logs/card_mjs_solo.log:741`. dismissed: parallel CPU contention flake.
- Note: version-and-claims-hygiene: `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/closures.json`, `tests/structure_budgets.json`, and `tests/golden/` are untouched across `27852e1871..de4f179cac`; `env_drift.py --claims-only` exits `0` against both `origin/main` and `27852e1871`. dismissed: clean.
- Note: loop-ledger-cause: `loop_ledger.py --propose-cause 27852e1871 HEAD` returned `{"cause": null, ...}`. dismissed: stacked feature group with no single causal prior PR.

## NOT RUN

- Full `tests/run.sh`, full `tests/replay.py`, `tests/stress.py`, `tests/env_drift.py --all`, `tests/mutation_table.py`, `tests/entities.py`, `tests/setup_check.py`, `tests/block_duty.py`, `tests/card_browser.mjs` / Chromium screenshots (visual check for new card block; `fix-review.md` step 17), `tests/card_drift.mjs`, and `prepr.sh` (unscoped suites forbidden or heavy runs delegated to CI per role contract).
- Complete exit of `tests/features_surface.py` (timed out `rc=-1` at 600s after printing `ALL 1509 FEATURE CHECKS PASSED`).
- Complete exit of `tests/card.mjs` (timed out `rc=-1` at 600s parallel and `rc=124` at 180s solo; R13-BACKUP-HEATER checks all printed `ok` in both partial logs).
- `tests/doc_claims.py` (cancelled after >420s).
- `tests/features.py`, `tests/features_actuation.py`, `tests/features_dhw.py`, `tests/features_model.py`, `tests/features_plan.py`.
- `tools/audit/archscore/` before/after pair.
