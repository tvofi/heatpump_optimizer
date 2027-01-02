# R13-BACKUP-HEATER result

- Base: `refs/heads/handoff-wip/r13-honest-saving-2` `27852e18712c4f2e0e40818a3e94bd0d82678026`
- Code branch: `refs/heads/handoff-wip/r13-backup-heater-agy` `de4f179cacce944d0b9befce6761129cb510ec2e`
- Probe note: `NOTE.md` (10 lines, preserved unchanged from the initial probe commit)
- Design note: none (built from roster entry `R13-BACKUP-HEATER` and accepted card `backup-heater` in `dev/programme/RULINGS.md`, 2026-12-31, and `CARDS.json`).
- Log hygiene note: runner path prefixes and hostnames in `logs/final_*.log` and `logs/pin_shard_*.log` were replaced with placeholders (`<tmp>/`, `<typing-venv>/`, `<runner>`); commands, output lines, counts, timestamps, and exit codes are otherwise verbatim.

## Commits on `handoff-wip/r13-backup-heater-agy`

- `2e42c9b5b8` `feat(savings): electric backup heater summary, heater-free calibration, and mild-weather hook`
- `a246205e75` `fix(ledger): keep existing dt > 0 pins and drop moved wood_free pin`
- `2ac1af7ab5` `test(heater): cover remaining mutant boundaries and simplify heater_on_meter_flag`
- `357502ec2b` `test(heater): check heater_hours: prefix for inactive interval with source`
- `7e05455b5a` `test(card): match rendered 'No heater reading this month.' copy`
- `7b0de2704e` `fix(heater): read typed EntryConfig fields and move tests out of frozen features.py`
- `de4f179cac` `test(mutation): pin 71 killed backup heater sites via features_surface.py`

Untouched: `VERSION`, `RELEASE_NOTES.md`, `tests/features.py` (byte-identical to `27852e1871`), `tests/golden/*`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, `tests/*_budgets.json`, `notifier.py`, `issues.py`, `blueprints/`.
No new file was added under `custom_components/heatpump_optimizer/` (all 7 touched files are modified), so `dev/audit/rounds/round4/D6/claims.py` does not apply.

## What was built

- One interval reader in `custom_components/heatpump_optimizer/pump_signals.py`:
  - `HEATER_MILD_OUTDOOR_C = 5.0` `[choice]`
  - `HEATER_MILD_NOTICE_KEY = "electric_heater_mild_weather"` (hook only; no event emitted)
  - `HEATER_SOURCE_BOTH = "both"`
  - `ElectricHeaterInterval`, `heater_configured`, `heater_on_meter_flag`, `_heater_source`, `_heater_observed`, `_is_mild_weather`, `electric_heat_interval` (reads typed `EntryConfig` fields, reuses `resistive_carve_out` unchanged, returns `carve_out=None` when `heater_on_power_meter == "no"`).
- `custom_components/heatpump_optimizer/entry_config.py`: declared typed `heat_pump_backup_heater_entity` and `heater_on_power_meter` (`_HEATER_ON_METER = _OneOf(...)`), hoisting `_DHW_DISINFECTION_MODES` and `_VALVE_TARGET_KINDS` beside `_ZONE_NAME` so `class_excess_loc` stays flat at `13930 <= 13930`.
- `custom_components/heatpump_optimizer/payload.py`: `ElectricHeaterMonth` TypedDict and optional field on `SavingsMonth`.
- `custom_components/heatpump_optimizer/ledger.py`:
  - `SettleTerms.heater_active: bool = False`, `_meta_sum`, `_book_calibration_lines`, `record_heater_interval`, `heater_free_calibration`, `_heater_advice`, `_heater_extra_sek`, `_heater_status_values`, `electric_heater_summary`.
  - Updated `applied_calibration` (`meter`, `wood_free`, `wood_floor`, `heater_free`, `heater_cap`, `wood_heater_unclear`).
  - `MonthlyLedger.observe_spot_and_settle_savings` accepts `heater=`; `MonthlyLedger.savings_months` accepts `heater_configured=`.
  - `build_savings_row` applies `heater_free_calibration` and attaches `electric_heater` when `electric_heater_summary` is not `None`.
  - One cost owner: reads existing `RESISTIVE_LINES` (`immersion`, `dhw_booster`, `backup_heater`), never added a second time to `savings_sek` or `total_sek`.
  - `extra_sek = round(sek * (1.0 - 1.0 / cop), 2)` only when `STEADY_COP_META > 1.0`, else `None` `[choice]`.
  - No-reading rule: configured with 0 readable intervals -> `status="no_reading"`, `hours=kwh=sek=extra_sek=None` (never `0`); active with no carve-out -> `not_measured` (or `partial` with `unmetered_hours > 0`); pre-upgrade `RESISTIVE_LINES` without `heater_hours:*` meta -> `partial`, `hours=None` (never `0`).
  - Open months keep actual recorded heater hours/cost un-prorated `[choice]`.
- `custom_components/heatpump_optimizer/coordinator.py`: calls `electric_heat_interval` with typed `ctx._config` before `if energy > 0:`, feeds `heater.carve_out or ("", 0.0)` into `Metered(...)`, passes `heater=heater` into `observe_spot_and_settle_savings(...)`.
- `custom_components/heatpump_optimizer/scenario_offer.py`: passes typed `cfg` to `heater_configured(cfg, cfg.immersion_feedback_enabled)` and forwards `heater_configured=heater` to `ledger.savings_months(...)`.
- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`: 15 `savings.heater_*` keys in all 6 languages (`en`, `sv`, `de`, `fi`, `nb`, `da`; 90 entries), `heaterHtml(rows, cur)` reusing `fmtUnit`/`fmtMoney`, called right after `savingsPartsHtml(rows, cur)` in `_savingsPageHtml()`.
- Tests added in `tests/features_surface.py` (13 moved accounting/calibration/boundary checks + 3 surface checks; `tests/features.py` restored byte-identical to `27852e1871` for the freeze) and `tests/card.mjs` (6 checks).
- Mutation ledger: deleted moved `tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.add_savings_settlement.GUARD_OFF.4c00792e.json` and recorded 66 canonical `killed_by` JSON files covering all 71 newly added sites (all killed by `tests/features_surface.py`, 0 survivors).

## Fixes made after `7e05455b5a`

1. `tests/entities.py` flagged 5 stray mapping reads in `pump_signals.py` (`CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY`, `CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY`, `CONF_HEATER_ON_POWER_METER`). Fixed by declaring `heat_pump_backup_heater_entity` and `heater_on_power_meter` on `EntryConfig` and switching `pump_signals.py`, `coordinator.py`, `scenario_offer.py`, and the heater tests to typed `EntryConfig` reads; removed the unused `Mapping` import.
2. `tests/entities.py` flagged `tests/features.py` as frozen (`105747 > 105351`, new span `electric backup heater accounting and calibration (R13-BACKUP-HEATER)`). Restored `tests/features.py` byte-identical to `27852e1871` and moved the 397-line block into `tests/features_surface.py` (its seam home per `dev/audit/harnesses/features_freeze.py`).
3. `tests/structure.py` flagged `class_excess_loc 13933 > 13930 (+3)` after adding the two `EntryConfig` fields. Hoisted `_DHW_DISINFECTION_MODES`, `_HEATER_ON_METER`, and `_VALVE_TARGET_KINDS` beside `_ZONE_NAME` in `entry_config.py`, bringing `class_excess_loc` back to `13930 <= 13930` with `structure_budgets.json` untouched.
4. Pinned all 71 added mutation sites cleanly via `tests/mutation_table.py --pin-killed --base 27852e18712c4f2e0e40818a3e94bd0d82678026 --scripts tests/features_surface.py --shard K/3` (23 + 22 + 26 = 71 pinned, 0 left unpinned, 0 survivors).

## What was NOT built

- No notification, event, or repair issue: waits for `R13-MESSAGE-PATH`. The sole hook is `electric_heater.notice_key` carrying `pump_signals.HEATER_MILD_NOTICE_KEY` (`"electric_heater_mild_weather"`) once `mild_weather_hours > 0`, and `None` otherwise. `notifier.py`, `issues.py`, and `blueprints/` are untouched.
- No automatic disabling or control of the backup heater.
- No new entity/sensor in `sensor.py` (published on `MonthlySavingsSensor` via `SavingsMonth.electric_heater`).

## Choices made (also marked `[choice]` in `NOTE.md`)

1. Readings rest on existing slots: `heat_pump_backup_heater_entity`, `heat_pump_dhw_booster_entity`, `immersion_feedback_enabled`, `heater_on_power_meter`, `_immersion_active`, `sample.actual_power_kw` vs `immersion_level_kw`, and `pending["outdoor"]`.
2. Open months are not pro-rated for heater hours/cost.
3. `extra_sek = sek * (1 - 1 / steady_cop)` only when mean `steady_cop > 1.0`, else `None`.
4. Calibration isolates heater-active intervals with `SAVINGS_HEATER_LINES` (omitted on clean months for byte-identical null control) and skips `SAVINGS_WOOD_FREE_LINES` on heater-active intervals; fallback is `heater_cap = min(1.0, measured)` or `wood_heater_unclear = 1.0`.
5. Advice codes (`no_reading`, `both_unsplit`, `mild_weather`, `dhw_booster`, `no_meter`, `cold_snap`, `none`) follow observed readings only; `HEATER_MILD_OUTDOOR_C = 5.0`.

## Carry items from `wave-r13-groups.json` (`R13-BACKUP-HEATER`)

1. "The backup heater raises the published saving through meter calibration, on main too." -> **Fixed** on this branch (clean `savings_sek=12.0`, `meter_calibration=1.0`; base with heater inflated to `savings_sek=15.73`, `meter_calibration=1.311`, `baseline_sek=62.93`; after fix, heater intervals are excluded from calibration with `heater_free` / `heater_cap` / `wood_heater_unclear`).
2. "The heater's part of the saving and its message row are handed over and stand in no entry, and the brief is narrower than the idea." -> **Addressed / carried on**: the heater's month-row summary (`electric_heater`), cost (single owner `RESISTIVE_LINES`), estimated `extra_sek`, advice, and mild-weather hook (`electric_heater.notice_key` / `HEATER_MILD_NOTICE_KEY`) are implemented here; emitting the message row itself is carried to `R13-MESSAGE-PATH`.

## Promises: before and after

| Surface | Before (on `27852e1871`) | After (at `de4f179cac`) |
|---|---|---|
| Accounting/calibration checks (12 before / 13 after, now in `tests/features_surface.py`) | `logs/before_features_block.log` (`rc=1`): `10 of 12 R13-BACKUP-HEATER BEFORE (features.py) FAILED` | `logs/final_features_surface.log` (`rc=0`, whole script): all 13 `R13-BACKUP-HEATER` checks `ok` inside `ALL 1509 FEATURE CHECKS PASSED` |
| Surface checks (3 checks in `tests/features_surface.py`) | `logs/before_surface_block.log` (`rc=1`): `2 of 3 R13-BACKUP-HEATER BEFORE (features_surface.py) FAILED` | `logs/final_features_surface.log` (`rc=0`, whole script): all 3 `R13-BACKUP-HEATER surface` checks `ok` inside `ALL 1509 FEATURE CHECKS PASSED` |
| Card checks (6 checks in `tests/card.mjs`) | `logs/before_card.log`: `5 CARD CHECK(S) FAILED` | `logs/final_card.log` (`rc=0`, whole script): `ALL CARD CHECKS PASSED` |

## Checks at final head `de4f179cacce944d0b9befce6761129cb510ec2e` (and pin shards at `7b0de2704e97801bc992c4432105146f80639437`)

| Check | Command | `rc` | Log | Verbatim count / verdict line |
|---|---|---|---|---|
| Pin shard 1/3 (`7b0de2704e`) | `python3 tests/mutation_table.py --pin-killed --base 27852e18712c4f2e0e40818a3e94bd0d82678026 --scripts tests/features_surface.py --shard 1/3 --jobs 4 --timeout 1200` | `0` | `logs/pin_shard_1.log` | `PIN KILLED: 23 pinned, 0 left unpinned` |
| Pin shard 2/3 (`7b0de2704e`) | `python3 tests/mutation_table.py --pin-killed --base 27852e18712c4f2e0e40818a3e94bd0d82678026 --scripts tests/features_surface.py --shard 2/3 --jobs 4 --timeout 1200` | `0` | `logs/pin_shard_2.log` | `PIN KILLED: 22 pinned, 0 left unpinned` |
| Pin shard 3/3 (`7b0de2704e`) | `python3 tests/mutation_table.py --pin-killed --base 27852e18712c4f2e0e40818a3e94bd0d82678026 --scripts tests/features_surface.py --shard 3/3 --jobs 4 --timeout 1200` | `0` | `logs/pin_shard_3.log` | `PIN KILLED: 26 pinned, 0 left unpinned` |
| Mutation ratchet | `python3 tests/mutation_table.py --scope changed --base 27852e18712c4f2e0e40818a3e94bd0d82678026 --max 0` | `0` | `logs/final_mutation_max0.log` | `MUTATION TABLE PASSED (empty pool)` |
| `tests/features.py` (whole) | `PYTHONPATH=tests:tests/hastub python3 tests/features.py` | `0` | `logs/final_features.log` | `ALL 6456 FEATURE CHECKS PASSED` |
| `tests/features_surface.py` (whole) | `python3 tests/features_surface.py` | `0` | `logs/final_features_surface.log` | `ALL 1509 FEATURE CHECKS PASSED` |
| `tests/features_actuation.py` (whole) | `python3 tests/features_actuation.py` | `0` | `logs/final_features_actuation.log` | `ALL 767 FEATURE CHECKS (ACTUATION SEAM) PASSED` |
| `tests/features_cycle.py` (whole) | `python3 tests/features_cycle.py` | `0` | `logs/final_features_cycle.log` | `ALL 107 FEATURE CHECKS (CYCLE SEAM) PASSED` |
| `tests/config_flow_steps.py` (whole) | `python3 tests/config_flow_steps.py` | `0` | `logs/final_config_flow_steps.log` | `ALL 1451 checks PASSED` |
| `tests/entities.py` (whole) | `python3 tests/entities.py` | `0` | `logs/final_entities.log` | `ALL 3533 ENTITY CHECKS PASSED` |
| `tests/doc_claims.py` (whole) | `python3 tests/doc_claims.py` | `0` | `logs/final_doc_claims.log` | `ALL 493 checks PASSED` |
| `tests/structure.py` (whole) | `python3 tests/structure.py` | `0` | `logs/final_structure.log` | `STRUCTURE RATCHET PASSED` |
| `tests/typing_ruler.py` (whole) | `HPO_TYPING_PYTHON=<typing-venv>/python python3 tests/typing_ruler.py` | `0` | `logs/final_typing_ruler.log` | `ALL 15 typing-ruler source checks PASSED` |
| `tests/typing_ruler.py --mypy` | `<typing-venv>/python tests/typing_ruler.py --mypy` | `0` | `logs/final_typing_mypy.log` | `ALL 10 typing-ruler checks PASSED` |
| Golden drift (`env_drift.py --all`) | `GOLDEN_MODE=drift GOLDEN_REF=27852e18712c4f2e0e40818a3e94bd0d82678026 python3 tests/golden.py` | `0` | `logs/final_golden_drift.log` | `NO UNCLAIMED DRIFT: 57 scenario(s) checked against 27852e18712c4f2e0e40818a3e94bd0d82678026` / `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes` |
| Claims hygiene | `python3 tests/env_drift.py --claims-only 27852e18712c4f2e0e40818a3e94bd0d82678026` | `0` | `logs/final_env_drift_claims.log` | `claims hygiene: 27852e18712c4f2e0e40818a3e94bd0d82678026 ok` |
| `tests/plan_view.py` (whole) | `python3 tests/plan_view.py` | `0` | `logs/final_plan_view.log` | `plan reason codes, price provenance and slot energy OK` |
| `tests/card.mjs` (whole) | `node tests/card.mjs <tmp>/plandata.json` | `0` | `logs/final_card.log` | `ALL CARD CHECKS PASSED` |
| `tests/card_drift.mjs` (whole) | `node tests/card_drift.mjs 27852e18712c4f2e0e40818a3e94bd0d82678026` | `0` | `logs/final_card_drift.log` | `card_drift: identical in all 51 states` |

Note: `tests/typing/` does not exist in this repository; `tests/typing_ruler.py` (both source checks and pinned `--mypy` census with `mypy 2.4.1`, `homeassistant 2026.12.4`) was run instead.

## Not run

none
