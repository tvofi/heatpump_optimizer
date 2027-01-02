Show electric backup heater running time, spot cost, estimated extra cost over the heat pump, advice, and a mild-weather notice hook on the Savings month row and card, while excluding heater-active intervals from meter calibration so the heater no longer inflates published savings. Homes without a heater reading are told `no_reading` / `not_measured` (never `0`). Heater configuration reads go through typed `EntryConfig` fields, and the new feature checks live in `tests/features_surface.py` so frozen `tests/features.py` stays byte-identical. Message delivery waits for `R13-MESSAGE-PATH`.

## Head

`de4f179cacce944d0b9befce6761129cb510ec2e` (on top of `27852e18712c4f2e0e40818a3e94bd0d82678026`).

## Mutation proof

- Before fix on `27852e1871`: `logs/before_features_block.log` (`rc=1`, `10 of 12 R13-BACKUP-HEATER BEFORE (features.py) FAILED`; heater inflated `savings_sek` from `12.0` to `15.73` and `meter_calibration` from `1.0` to `1.311`), `logs/before_surface_block.log` (`rc=1`, `2 of 3 R13-BACKUP-HEATER BEFORE (features_surface.py) FAILED`), `logs/before_card.log` (`5 CARD CHECK(S) FAILED`).
- After fix at `de4f179cac`:
  - `tests/features_surface.py` (`rc=0`, `ALL 1509 FEATURE CHECKS PASSED`) includes all 13 accounting/calibration/boundary checks and all 3 surface checks.
  - `node tests/card.mjs` (`rc=0`, `ALL CARD CHECKS PASSED`) includes all 6 heater card checks.
  - All 71 added mutation sites were driven and pinned via `tests/mutation_table.py --pin-killed --base 27852e18712c4f2e0e40818a3e94bd0d82678026 --scripts tests/features_surface.py --shard K/3` (`23 + 22 + 26 = 71 pinned, 0 left unpinned`, `rc=0` on all three shards; 66 canonical `killed_by` JSON files committed in `de4f179cac`).
  - `tests/mutation_table.py --scope changed --base 27852e18712c4f2e0e40818a3e94bd0d82678026 --max 0` (`rc=0`, `MUTATION TABLE PASSED (empty pool)`).

## Null control

Homes without `heat_pump_backup_heater_entity`, `heat_pump_dhw_booster_entity`, or `immersion_feedback_enabled` and without a resistive event write no `heater_*` meta, no `savings_*_heater` receipt lines, and no `electric_heater` key on `SavingsMonth`:

- `tests/features_surface.py`: `R13-BACKUP-HEATER null control` and `R13-BACKUP-HEATER surface null control` both `ok`.
- `tests/card.mjs`: `R13-BACKUP-HEATER null control: rows without electric_heater draw no heater block` `ok`.
- `tests/card_drift.mjs 27852e18712c4f2e0e40818a3e94bd0d82678026`: `card_drift: identical in all 51 states` (`rc=0`).
- `GOLDEN_MODE=drift GOLDEN_REF=27852e18712c4f2e0e40818a3e94bd0d82678026 tests/golden.py`: `NO UNCLAIMED DRIFT: 57 scenario(s) checked against 27852e18712c4f2e0e40818a3e94bd0d82678026` / `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes` (`rc=0`).

## Figures

none

## Red checks

none

## Forward-carry

- Mild-weather phone/repair message delivery: `pump_signals.HEATER_MILD_NOTICE_KEY` (`"electric_heater_mild_weather"`) and `SavingsMonth.electric_heater.notice_key` Carry: `R13-MESSAGE-PATH`

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: `none`
