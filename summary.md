# R12-TEXT-verify-strings summary

- Job: r12-post1500-w3-text-verify-strings
- Nonce: 13d700dc
- Base head: dd6b2a7e02f77d6880abee4ad49caf75780fc0e9 (handoff/r12-batch-q-ag-r4)
- Merged ref: 0e416f880c488d0d67600b2907b38a4f490a7830 (main at dispatch; origin/main advanced to b94d5b453d8fe8f802266602f403484c6741490f during run via PR #4963, touching no strings or translations)
- Merge commit: 09dab6118fe137d46f40faec6b2fcfbe5018dd7d
- Fix commit: 426a32b2bf8bb49832cb018d68e6ab8ebc99a7fd
- Code ref: refs/heads/handoff/r12-batch-v-strings

## Merge conflict resolutions (09dab6118f)

- `custom_components/heatpump_optimizer/strings.json` and `translations/{da,de,en,fi,nb,sv}.json`: kept `0e416f880c` `space_setpoint_power_feedback` description (proportional power-feedback law; verified against `pump_arbiter.py` constants: 5 min start hold, 1.0 K/kW, +/-1.5 K offset, 10% floor above min power, 0.3 K down clamp) and dropped the duplicate `frost_hold` / `frost_hold_below_c` keys already moved under `sections.frost`.
- `tests/features_frozen_budgets.json`: took `0e416f880c` lower cap `105357` (from `105459`; `tests/features.py` is 105231 lines).
- `tests/structure_budgets.json`: ledger-merged `module_excess_loc` to `19592` (0 budget raises).
- Protected files untouched: `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/*`.

## String and translation drift fixes (426a32b2bf)

- `custom_components/heatpump_optimizer/translations/de.json`: replaced `Wärmepumpen-Betriebssteuerung` with `Steuerung der Pumpenfunktion` in `options.step.entities.sections.frost.data_description.frost_hold`.
- `custom_components/heatpump_optimizer/strings.json` and `translations/{da,de,en,fi,nb,sv}.json`: reordered `options.step.menu_overview_setup.menu_options` so `setup_check` immediately follows `setup_overview` (matching `config_flow._MENU_NODES`).

## Verification results

- `tools/audit/text_ledger.py --self-test`: PASS (30 checks, 0 failed).
- `tools/audit/text_ledger.py units --dim D6` over `strings.json` and `translations/*.json`: 25095 units total (`strings.json`: 3594, `en.json`: 3594, `da.json`: 3589, `de.json`: 3586, `fi.json`: 3587, `nb.json`: 3570, `sv.json`: 3575).
- JSON syntax, duplicate-key check, leaf parity, placeholder parity, `services.yaml` parity: PASS (2308 leaves across all 7 files, 0 duplicate keys, 0 missing/extra keys, 0 placeholder mismatches).
- `tests/structure.py`: PASS (25/25 ratchet metrics ok, `module_excess_loc 19592 <= 19592`).
- `tests/config_flow_steps.py`: PASS (1339/1339 checks, EXIT=0, re-run after fixes).
- `tests/entities.py`: hit 10-minute command timeout at line 34454/53823 during rerun after fixes. All 7 previously failing string/translation checks passed on rerun (`de` UI label check + 6 `menu_overview_setup` menu-order checks), with 0 string/translation failures in lines 1..2332 (2333..2765 are `nightly_ha` negative-control outputs). Tail string/translation checks (51 InputReader keys vs options fields, `hybrid_source`/`duty_step` enum translations across all languages, 0 reserved `unknown`/`unavailable` state keys) were run standalone and passed.
  - Pre-existing non-string failures observed in `tests/entities.py` (from `dd6b2a7e02`, not modified here):
    - `and still covers every python file of the integration`: missing `setup_check.py`, `setup_history.py`, `setup_page.py` in `tests/closures.json`.
    - `the deployment-shape lane's closure is the whole tracked package`: 171/174 production files.
- `tests/validate.py` (run before JSON-only fixes; merge added only `arbiter_record.py`, `duty_switch.py`, `pump_arbiter.py`): EXIT=1 with pre-existing `[2zone winter, no DHW] 1 heating steps carry no reason code` (not modified here).
