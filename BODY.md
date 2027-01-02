Show electric backup heater running time, spot cost, estimated extra cost over the heat pump, advice, and a mild-weather notice hook on the Savings month row and card, while excluding heater-active intervals from meter calibration so the heater no longer inflates published savings. Homes without a heater reading are told `no_reading` / `not_measured` (never `0`). Message delivery waits for `R13-MESSAGE-PATH`.

## Head

`7e05455b5a0fb51f2cb8502309ea1168e34c0531` (on top of `27852e18712c4f2e0e40818a3e94bd0d82678026`). `custom_components/` is unchanged since `357502ec2b`; `7e05455b5a` adjusts one regex in `tests/card.mjs`.

## Mutation proof

- Before fix on `27852e1871`: `logs/before_features_block.log` (`rc=1`, `10 of 12 R13-BACKUP-HEATER BEFORE (features.py) FAILED`; heater inflated `savings_sek` from `12.0` to `15.73` and `meter_calibration` from `1.0` to `1.311`), `logs/before_surface_block.log` (`rc=1`, `2 of 3 R13-BACKUP-HEATER BEFORE (features_surface.py) FAILED`), `logs/before_card.log` (`5 CARD CHECK(S) FAILED`).
- After fix: `logs/final_after_features_block.log` (`@ 357502ec2b`, `rc=0`, `ALL 13 R13-BACKUP-HEATER AFTER (features.py) PASSED`), `logs/final_after_surface_block.log` (`@ 357502ec2b`, `rc=0`, `ALL 3 R13-BACKUP-HEATER AFTER (features_surface.py) PASSED`), `logs/final_after_card_block.log` (`@ 7e05455b5a`, `rc=0`, `ALL 6 R13-BACKUP-HEATER CARD CHECKS PASSED`).
- Added mutation sites scan (using `tests/mutation_table.py`'s `inventory()`, `unpinned_sites()`, and `new_unpinned()` with the mutated copy forced onto `sys.path[0]`): `logs/mutant_scan_final.log` (`@ 357502ec2b`, `rc=0`, `DONE: killed=71 survived=0 total=71`).
- Unpinned ledger ratchet check is red until `--pin-killed` runs in CI (see `## Red checks`).

## Null control

Homes without `heat_pump_backup_heater_entity`, `heat_pump_dhw_booster_entity`, or `immersion_feedback_enabled` and without a resistive event write no `heater_*` meta, no `savings_*_heater` receipt lines, and no `electric_heater` key on `SavingsMonth`:

- `logs/final_after_features_block.log`: `ok   R13-BACKUP-HEATER null control: unconfigured home writes no heater meta, no heater line, and no electric_heater key`
- `logs/final_after_surface_block.log`: `ok   R13-BACKUP-HEATER surface null control: unconfigured home publishes no electric_heater key and no heater meta/receipt lines`
- `logs/final_after_card_block.log`: `ok   R13-BACKUP-HEATER null control: rows without electric_heater draw no heater block`
- `logs/final_card_drift.log`: `card_drift: identical in all 51 states` (`rc=0`)
- `logs/final_env_drift_sensitive.log`: `NO UNCLAIMED DRIFT: 5 scenario(s) checked against 27852e18712c4f2e0e40818a3e94bd0d82678026` / `NO STALE FIXTURE: 5 committed fixture(s) still match what this tree computes` (`rc=0`)

## Figures

none

## Red checks

- `tests/mutation_table.py --scope changed --base 27852e18712c4f2e0e40818a3e94bd0d82678026 --max 0` (`@ 357502ec2b`, `rc=1`, `logs/final_mutation_max0.log`): `MUTATION TABLE REFUSED -- 73 unpinned site(s) against 2 at the ratchet base 27852e18712c4f2e0e40818a3e94bd0d82678026, 71 of them added by this diff.` Cheaper detector: `tests/mutation_table.py --pin-killed --base 27852e18712c4f2e0e40818a3e94bd0d82678026` run on a full runner (all 71 sites are already killed in `logs/mutant_scan_final.log`; no unverified `killed_by` JSONs were written here). Standing cost: none beyond CI's mutation step.
- Not completed whole on this shared 4-core VM (`load average` 6.3-11.2, 10m command timeout): `tests/features.py` (whole), `tests/features_surface.py` (whole), `tests/doc_claims.py`, `tests/features_actuation.py`, `tests/entities.py`, `tests/env_drift.py --all`, `node tests/card.mjs` (whole), mypy census (`HPO_TYPING_PYTHON` unset). See `RESULT.md` for exact details.

## Forward-carry

- Mild-weather phone/repair message delivery: `pump_signals.HEATER_MILD_NOTICE_KEY` (`"electric_heater_mild_weather"`) and `SavingsMonth.electric_heater.notice_key` Carry: `R13-MESSAGE-PATH`
- Recording `tests/mutation_ledger/killed_by/` pins for the 71 added sites (all killed by focused checks in `logs/mutant_scan_final.log`) Carry: `CI / integration runner (--pin-killed)`
- Running the full slow suites (`tests/features.py`, `tests/features_surface.py`, `tests/features_actuation.py`, `tests/entities.py`, `tests/doc_claims.py`, `tests/env_drift.py --all`, `node tests/card.mjs`) Carry: `CI`

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: `none`
