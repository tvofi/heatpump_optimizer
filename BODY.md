The climate entity shows what the pump delivers now, from one derived view of the published action and payload (R12-SEAM-climate-state, ADR-R12-011). Five findings, no issue filed for any of them, so this closes none.

- **D8-s1-02**: a single-channel block leaves `heat_pump_on` as planned, because the supply command reads it. `boost._zero_blocked` is unchanged. `entity.action_heating` and the new `entity.action_mode` ask which channel still draws under a block: none is idle, hot water alone is `hot_water`. `action_heating_channels` (the plan views' `active_now`) shares the switch rule. Heat Pump Action, which published the same stale mode, reads the same helper.
- **D8-s1-03**: `_apply_unsolved_payload` takes `dhw_heating_active` from the running action, as the solved half does. The key set is unchanged.
- **D8-s1-05**: `entity.published_displace` reads the payload's `ecl110_displace`, fallback included, for the climate entity and Heat Pump Action. With no heat-curve output configured and none in the action it stays empty: no displacement leaves the integration there, so the payload's fallback is in force nowhere.
- **D8-s1-06**: `entity.dhw_setpoint` is empty when `dhw_enabled` is false. The key stays.
- **D8-s2-01**: `_attr_name = None` stays and the device name is translated (`DeviceInfo.translation_key`, a `device` section in every catalogue). Removing the line was the alternative; with `has_entity_name` Home Assistant joins device and entity name, so English would read "Heat Pump Optimizer Heat Pump Optimizer". Read in Home Assistant 2025.6.0 (`helpers/entity.py: _friendly_name_internal`) and 2026.12.3 (`helpers/entity_registry.py: _async_get_full_entity_name`), not run in an instance. Both resolve the device's `translation_key`.

What a user sees change: in da, de, fi, nb and sv the device, and so the first part of every entity's full name, follows the language, on existing installations too unless the user renamed the device. Entity ids and unique ids do not change. The setup text that quotes the device name follows it. Sorted by FULL name, the climate entity (the device name alone) still leads the list in every language, English included, as before.

The heat-curve slot table moved from `sensor.py` to `entity.py`, whose helper reads it, so the `curve` row of `dev/audit/config/supported_installs.json` names `entity.py` as its gate's owner. The checks sit in `tests/features_actuation.py`, the section's home by `dev/audit/harnesses/features_freeze.py`; its closure is re-recorded, with the climate and sensor modules and their stubs added and nothing removed.

Limits: the displayed mode for a space draw under the plan's running floor (0.05 to 0.1 kW) with hot water blocked is `eco`, the plan's own lowest mode, since `hot_water` would name the blocked channel. An action that was `off` reads `idle` while a block is in force, as a full block already made it.

## Head

`981568f9d2cc1cc68acaac42460632639dca3f0d` merges origin/main `e24da1b7f0` into the authored head `570fe5aa88e36a5bb379809a4e380e9b7d1704d3`, because that head did not merge into main without the repository's merge drivers. The drivers resolved every conflict; no code file was resolved by hand. The figures below were taken at the authored head.

570fe5aa88e36a5bb379809a4e380e9b7d1704d3, merge base d61fb33c08.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant 'custom_components/heatpump_optimizer/climate.py:218 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'`:

`PROOF custom_components/heatpump_optimizer/climate.py:218 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`

Every mutant `mutant_run.py --list` draws on the production lines was run. The survivors were a default that no check read, a `None` action and an equivalent line; the first two got checks and the third is gone. The device-name revert is killed by `tests/entities.py` (two of the shown-name checks).

All 12 sites the diff adds are pinned in `tests/mutation_ledger/killed_by/`: `python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 1 --scripts tests/plan_view.py,tests/features_actuation.py`. Three pins whose lines moved were deleted and pinned afresh.

## Null control

The new checks on the unmodified production tree: 8 of the section's 11 go red (run there without the one clause that calls `action_mode`, which the base does not have), and the supply-command control is green at both ends. Without a block every row keeps the plan's action and mode. `env_drift.py --all` reports no drift against the merge base.

## Figures

Base, then head; each line is a check of `tests/features_actuation.py`, section "The climate entity shows the running state", over 3 actuators x 2 zone layouts x 3 steps x 4 blocks = 72 rows unless stated: `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`.

- D8-s1-02, rows heating at 0.0 kW: 12, 0. Rows off the rule: 18, 0. Space-blocked rows with a stale mode: 12 of 18, 0.
- D8-s1-02 null control, rows where the supply command or `heat_pump_on` differs from "off under a full block only": 0, 0.
- D8-s1-03, boost rows with a wrong flag, 16 rows (plan or none, hot water or none, four boosts): 2, 0.
- D8-s1-05, rows where an entity differs from the displacement in force, 20 rows (four outputs and none, four values): 4, 0.
- D8-s1-06, configurations without hot water that show a set-point: 8 of 8, 0 of 8.
- D8-s2-01, languages where the `heat` family splits by shown name: 5 (da, de, fi, nb, sv), 0: `PYTHONPATH=tests/hastub python3 tests/entities.py`.
- Structure: `module_excess_loc` 21519, 21508, recorded: `python3 tests/structure.py`.
- Architecture score dS +0.0000: `python3 tools/audit/archscore/score.py --diff origin/main`.

Sibling sweep, `grep -nE '\.get\("(mode|displace_value|heat_pump_on|dhw_heating_active)"' custom_components/heatpump_optimizer/*.py` and `grep -nE '"dhw_setpoint"|_attr_name' custom_components/heatpump_optimizer/*.py`:

- Shown mode: `climate.py`, `sensor.py: HeatPumpActionSensor`. Both closed here.
- Shown displacement: the same two. Closed here. `ECL110DisplaceSensor` already read the payload.
- Shown `heat_pump_on` (both entities): the command as sent, left as it is.
- `boost.py`, `pump_arbiter.py`, `early_cutoff.py`, `heat_curve.py` and the coordinator's own reads: commands or learner routing, which must see the command. Not displays.
- `debugger.py: cycle_row` `action_mode`: a log of the command. Left.
- `dhw_setpoint` in `sensor.py: DHWTemperatureSensor`: already guarded, unavailable without hot water, so Home Assistant publishes none of its attributes. The heating plan sensors: already guarded, key absent without hot water. The D8-s1-06 row set checks the tank sensor and `SpaceHeatingPlanSensor`.
- `_attr_name`: one site, the climate entity.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
