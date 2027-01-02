# R13-BACKUP-HEATER result

- Base: `refs/heads/handoff-wip/r13-honest-saving-2` `27852e18712c4f2e0e40818a3e94bd0d82678026`
- Code branch: `refs/heads/handoff-wip/r13-backup-heater-agy` `7e05455b5a0fb51f2cb8502309ea1168e34c0531` (5 commits; `custom_components/` unchanged since `357502ec2b`; `7e05455b5a` updates one regex in `tests/card.mjs`)
- Probe note: `NOTE.md` (10 lines, pushed first on `probe/agy-g10` at `c5d56e04b7c23cb4c0c2b9c0781e2787097c9ae0`)
- Design note: none (built from roster entry `R13-BACKUP-HEATER` and accepted card `backup-heater` in `dev/programme/RULINGS.md`, 2026-12-31, and `CARDS.json`).

## Commits on `handoff-wip/r13-backup-heater-agy`

- `2e42c9b5b8` `feat(savings): electric backup heater summary, heater-free calibration, and mild-weather hook`
- `a246205e75` `fix(ledger): keep existing dt > 0 pins and drop moved wood_free pin`
- `2ac1af7ab5` `test(heater): cover remaining mutant boundaries and simplify heater_on_meter_flag`
- `357502ec2b` `test(heater): check heater_hours: prefix for inactive interval with source`
- `7e05455b5a` `test(card): match rendered 'No heater reading this month.' copy`

Diff stat (`27852e18712c4f2e0e40818a3e94bd0d82678026..7e05455b5a`): 10 files, 976 insertions, 29 deletions.
Untouched: `VERSION`, `RELEASE_NOTES.md`, `tests/golden/*`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, `tests/*_budgets.json`, `notifier.py`, `issues.py`, `blueprints/`.

## What was built

- One interval reader in `custom_components/heatpump_optimizer/pump_signals.py`:
  - `HEATER_MILD_OUTDOOR_C = 5.0` `[choice]`
  - `HEATER_MILD_NOTICE_KEY = "electric_heater_mild_weather"` (hook only; no event emitted)
  - `HEATER_SOURCE_BOTH = "both"`
  - `ElectricHeaterInterval`, `heater_configured`, `heater_on_meter_flag`, `_heater_source`, `_heater_observed`, `_is_mild_weather`, `electric_heat_interval` (reuses `resistive_carve_out` unchanged; returns `carve_out=None` when `heater_on_power_meter == "no"`).
- `custom_components/heatpump_optimizer/payload.py`: `ElectricHeaterMonth` TypedDict and optional `electric_heater: NotRequired[ElectricHeaterMonth]` on `SavingsMonth`.
- `custom_components/heatpump_optimizer/ledger.py` (module-level helpers so `MonthlyLedger` stays under `GOD_CLASS_LOC_LIMIT = 300`):
  - `SAVINGS_HEATER_LINES = ("savings_plan_heater", "savings_actual_heater")`, booked **only** on heater-active intervals so non-heater months gain zero extra lines and stay byte-identical (including raw `receipt["lines"]`). Skips `SAVINGS_WOOD_FREE_LINES` on heater-active intervals.
  - `HEATER_OBSERVED_HOURS_META`, `HEATER_HOURS_PREFIX = "heater_hours:"`, `HEATER_UNMETERED_HOURS_META`, `HEATER_MILD_HOURS_META`.
  - `SettleTerms.heater_active: bool = False`, `_meta_sum`, `_book_calibration_lines`, `record_heater_interval`, `heater_free_calibration`, `_heater_advice`, `_heater_extra_sek`, `_heater_status_values`, `electric_heater_summary`.
  - Updated `applied_calibration` (matrix: clean -> `meter`; wood only -> `wood_free` or `wood_floor`; heater only -> `heater_free` or `heater_cap` = `min(1.0, measured)`, including pre-upgrade months with `RESISTIVE_LINES` only; wood + heater -> clean `wood_free` or `(1.0, "wood_heater_unclear")`).
  - `MonthlyLedger.observe_spot_and_settle_savings` accepts `heater=`; `MonthlyLedger.savings_months` accepts `heater_configured=`.
  - `build_savings_row` applies `heater_free_calibration` and attaches `electric_heater` when `electric_heater_summary` is not `None`.
  - One cost owner: reads existing `RESISTIVE_LINES` (`immersion`, `dhw_booster`, `backup_heater`), never added a second time to `savings_sek` or `total_sek`.
  - `extra_sek = round(sek * (1.0 - 1.0 / cop), 2)` only when `STEADY_COP_META > 1.0`, else `None` `[choice]`.
  - No-reading rule: configured with 0 readable intervals -> `status="no_reading"`, `hours=kwh=sek=extra_sek=None` (never `0`); active with no carve-out -> `not_measured` (or `partial` with `unmetered_hours > 0`); pre-upgrade `RESISTIVE_LINES` without `heater_hours:*` meta -> `partial`, `hours=None` (never `0`).
  - Open months keep actual recorded heater hours/cost un-prorated `[choice]`.
- `custom_components/heatpump_optimizer/coordinator.py` (0 net lines): calls `electric_heat_interval` before `if energy > 0:`, feeds `heater.carve_out or ("", 0.0)` into `Metered(...)`, passes `heater=heater` into `observe_spot_and_settle_savings(...)`.
- `custom_components/heatpump_optimizer/scenario_offer.py`: local import of `heater_configured` in `grid_view_bundle`, passes `heater_configured=heater` to `ledger.savings_months(...)`. (`merge_scenario_rows` already preserves `electric_heater` via `**row`.)
- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`: 15 `savings.heater_*` keys in all 6 languages (`en`, `sv`, `de`, `fi`, `nb`, `da`; 90 entries), `heaterHtml(rows, cur)` reusing `fmtUnit`/`fmtMoney`, called right after `savingsPartsHtml(rows, cur)` in `_savingsPageHtml()`.
- Tests added: `tests/features.py` (+396 lines, 13 checks), `tests/features_surface.py` (+105 lines, 3 checks), `tests/card.mjs` (+48 lines, 6 checks).
- Mutation ledger pin removed: deleted `tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.add_savings_settlement.GUARD_OFF.4c00792e.json` because that line moved into `_book_calibration_lines`. Existing `dt > 0` pins were preserved by keeping the 2-line `if dt > 0:` block in `ledger.py`.

## What was NOT built

- No notification, event, or repair issue: waits for `R13-MESSAGE-PATH`. The sole hook is `electric_heater.notice_key` carrying `pump_signals.HEATER_MILD_NOTICE_KEY` (`"electric_heater_mild_weather"`) once `mild_weather_hours > 0`, and `None` otherwise. `notifier.py`, `issues.py`, and `blueprints/` are untouched.
- No automatic disabling or control of the backup heater (card explicitly leaves stopping the heater out).
- No new entity/sensor in `sensor.py` (published on `MonthlySavingsSensor` via `SavingsMonth.electric_heater`, matching the existing Savings month row path).
- No `killed_by` JSON pins recorded for the 71 newly added mutation sites (see `## Checks` and `## Not run` below; `mutation_table.py --pin-killed` was not feasible in this VM, and no unverified pin files were written).

## Choices made (also marked `[choice]` in `NOTE.md`)

1. Readings rest on existing slots: `heat_pump_backup_heater_entity`, `heat_pump_dhw_booster_entity`, `immersion_feedback_enabled`, `heater_on_power_meter`, `_immersion_active`, `sample.actual_power_kw` vs `immersion_level_kw`, and `pending["outdoor"]`.
2. Open months are not pro-rated for heater hours/cost.
3. `extra_sek = sek * (1 - 1 / steady_cop)` only when mean `steady_cop > 1.0`, else `None`.
4. Calibration isolates heater-active intervals with `SAVINGS_HEATER_LINES` (omitted on clean months for byte-identical null control) and skips `SAVINGS_WOOD_FREE_LINES` on heater-active intervals; fallback is `heater_cap = min(1.0, measured)` or `wood_heater_unclear = 1.0`.
5. Advice codes (`no_reading`, `both_unsplit`, `mild_weather`, `dhw_booster`, `no_meter`, `cold_snap`, `none`) follow observed readings only; `HEATER_MILD_OUTDOOR_C = 5.0`.

## Carry items from `wave-r13-groups.json` (`R13-BACKUP-HEATER`)

1. "The backup heater raises the published saving through meter calibration, on main too." -> **Fixed** on this branch (verified before/after: clean `savings_sek=12.0`, `meter_calibration=1.0`; base with heater inflated to `savings_sek=15.73`, `meter_calibration=1.311`, `baseline_sek=62.93`; after fix, heater intervals are excluded from calibration with `heater_free` / `heater_cap` / `wood_heater_unclear`).
2. "The heater's part of the saving and its message row are handed over and stand in no entry, and the brief is narrower than the idea." -> **Addressed / carried on**: the heater's month-row summary (`electric_heater`), cost (single owner `RESISTIVE_LINES`), estimated `extra_sek`, advice, and mild-weather hook (`electric_heater.notice_key` / `HEATER_MILD_NOTICE_KEY`) are implemented here; emitting the message row itself is carried to `R13-MESSAGE-PATH`.

## Promises: before and after

| Surface | Before (on `27852e1871`) | After |
|---|---|---|
| `features.py` `R13-BACKUP-HEATER` block (12 before / 13 after checks) | `logs/before_features_block.log` (`rc=1`): `10 of 12 R13-BACKUP-HEATER BEFORE (features.py) FAILED` (null control and notifier-untouched passed; heater raised `savings_sek` from `12.0` to `15.73`, `meter_calibration` `1.0` -> `1.311`; all-heater `high` `2.867`; pre-upgrade `2.0`; wood+heater `2.867`; `electric_heater` was `None`) | `logs/final_after_features_block.log` (`@ 357502ec2b`, `rc=0`): `ALL 13 R13-BACKUP-HEATER AFTER (features.py) PASSED` |
| `features_surface.py` `R13-BACKUP-HEATER` block (3 checks) | `logs/before_surface_block.log` (`rc=1`): `2 of 3 R13-BACKUP-HEATER BEFORE (features_surface.py) FAILED` (null control passed; `heater_on_power_meter="no"` carved out `{'backup_heater': {'kwh': 2.0, 'sek': 2.0}}`) | `logs/final_after_surface_block.log` (`@ 357502ec2b`, `rc=0`): `ALL 3 R13-BACKUP-HEATER AFTER (features_surface.py) PASSED` |
| `card.mjs` `R13-BACKUP-HEATER` block (6 checks) | `logs/before_card.log` (full `node tests/card.mjs` after `tests/plan_view.py`; exit code not captured in log): `5 CARD CHECK(S) FAILED` (lines 1333-1337: all 5 heater checks failed; null control `ok` on line 1339) | `logs/final_after_card_block.log` (`@ 7e05455b5a`, `rc=0`, focused block via harness preamble): `ALL 6 R13-BACKUP-HEATER CARD CHECKS PASSED` (plus card dictionary key/placeholder parity checks passed) |

## Checks run

| Check | Commit | `rc` | Log | Verbatim last line |
|---|---|---|---|---|
| Focused `features.py` block (before) | `27852e1871` | `1` | `logs/before_features_block.log` | `10 of 12 R13-BACKUP-HEATER BEFORE (features.py) FAILED` |
| Focused `features_surface.py` block (before) | `27852e1871` | `1` | `logs/before_surface_block.log` | `2 of 3 R13-BACKUP-HEATER BEFORE (features_surface.py) FAILED` |
| `tests/plan_view.py` (fixture for `before_card.log`) | `27852e1871` | not recorded in log | `logs/plan_view.log` | `plan reason codes, price provenance and slot energy OK` |
| `node tests/card.mjs` (before, with new block) | `27852e1871` | not recorded in log | `logs/before_card.log` | `5 CARD CHECK(S) FAILED` |
| Focused `features.py` block (after) | `357502ec2b` | `0` | `logs/final_after_features_block.log` | `ALL 13 R13-BACKUP-HEATER AFTER (features.py) PASSED` |
| Focused `features_surface.py` block (after) | `357502ec2b` | `0` | `logs/final_after_surface_block.log` | `ALL 3 R13-BACKUP-HEATER AFTER (features_surface.py) PASSED` |
| Focused `card.mjs` block (after; preceded by 1 regex fix `/no reading/i` -> `/no heater reading/i` at `7e05455b5a`) | `7e05455b5a` | `0` | `logs/final_after_card_block.log` | `ALL 6 R13-BACKUP-HEATER CARD CHECKS PASSED` |
| Mutant scan (all 71 added unpinned sites via `mutation_table.py`'s `inventory()` / `unpinned_sites()` / `new_unpinned()`, forcing mutated copy to `sys.path[0]` and clearing `sys.modules`) | `357502ec2b` | `0` | `logs/mutant_scan_final.log` | `DONE: killed=71 survived=0 total=71` |
| `tests/mutation_table.py --scope changed --base 27852e18712c4f2e0e40818a3e94bd0d82678026 --max 0` | `357502ec2b` | `1` | `logs/final_mutation_max0.log` | line 67: `MUTATION TABLE REFUSED -- 73 unpinned site(s) against 2 at the ratchet base 27852e18712c4f2e0e40818a3e94bd0d82678026, 71 of them added by this diff.` (last line: `custom_components/heatpump_optimizer/ledger.py:1007 BOOLOP: if not has_sav and has_line:`) |
| `tests/typing_ruler.py` (`tests/typing/` does not exist) | `357502ec2b` | `0` | `logs/final_typing_ruler.log` | `ALL 14 typing-ruler source checks PASSED` (`HPO_TYPING_PYTHON` unset; mypy census not checked here) |
| `tests/features_cycle.py` | `357502ec2b` | `0` | `logs/final_features_cycle.log` | `ALL 107 FEATURE CHECKS (CYCLE SEAM) PASSED` |
| `node tests/card_drift.mjs 27852e18712c4f2e0e40818a3e94bd0d82678026` | `357502ec2b` | `0` | `logs/final_card_drift.log` | `card_drift: identical in all 51 states` |
| `tests/structure.py` | `357502ec2b` | `0` | `logs/final_structure.log` | `STRUCTURE RATCHET PASSED` (all 25 budgets `<=` base) |
| `tests/config_flow_steps.py` | `357502ec2b` | `0` | `logs/final_config_flow_steps.log` | `ALL 1451 checks PASSED` |
| `tests/env_drift.py --claims-only 27852e18712c4f2e0e40818a3e94bd0d82678026` | `7e05455b5a` | `0` | `logs/final_env_drift_claims.log` | `claims hygiene: 27852e18712c4f2e0e40818a3e94bd0d82678026 ok` |
| `tests/env_drift.py 27852e18712c4f2e0e40818a3e94bd0d82678026` (5 sensitive fixtures) | `7e05455b5a` | `0` | `logs/final_env_drift_sensitive.log` | `NO STALE FIXTURE: 5 committed fixture(s) still match what this tree computes` |

Note: `custom_components/` is identical between `357502ec2b` and `7e05455b5a` (the latter changed only 1 regex in `tests/card.mjs`).

## Not run / timed out

Shared 4-core VM load average stayed between 6.3 and 11.2, and shell commands hit a 10m wall timeout. The following were not completed whole at the final head:

- `tests/features.py` (whole; recorded CI time `1316.3 s`): timed out at 10m on base before edits; not re-run whole after edits.
- `tests/features_surface.py` (whole; recorded CI time `151.2 s`): timed out at 10m mid-session with 0 `FAIL` lines printed before cutoff; not re-run whole at final head.
- `tests/doc_claims.py` (whole; recorded CI time `444.9 s`): timed out at 10m at `2e42c9b5b8`; not re-run at final head.
- `tests/features_actuation.py` (recorded CI time `455.8 s`): not run.
- `tests/entities.py` (recorded CI time `1838.1 s`): not run.
- `tests/env_drift.py --all 27852e18712c4f2e0e40818a3e94bd0d82678026` (`GOLDEN_MODE=drift`): cancelled at 8m10s while still capturing `branch.json` (5-fixture `env_drift.py` and `--claims-only` both passed with `rc=0`).
- `node tests/card.mjs` (whole; recorded CI time `291.3 s`): not re-run whole after the final edit (focused block passed `6/6`, `rc=0`).
- `tests/mutation_table.py --pin-killed --base 27852e18712c4f2e0e40818a3e94bd0d82678026`: not run (71 sites across full `tests/features.py` / `tests/features_surface.py` exceeds VM budget). No unverified `killed_by` JSON files were written.
- Mypy census (`HPO_TYPING_PYTHON` unset; `tests/typing_ruler.py` checks source rules only).
