STATUS: FINAL

# D4 slice 2: seat D4-s2, step M2 (config flow, strings, blueprints, card config)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree.

## Items covered
- Cells: `python3 tools/audit/check_scopes.py --repo . --ref HEAD --seat D4-s2` prints universe=18 and all 18 were examined: 5 blueprints; `config_flow.py`, `quick_setup.py`, `prefill_offer.py`; `strings.json` and 6 translations; `services.yaml`; `icons.json`; the config side of `www/heatpump-optimizer-card.js`.
- Within the cells, each part's own enumerator and counts are in `nonfindings/<part>.md`:
  - **A, flow pages:** `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/A/pages.py --list` prints universe=61 steps, examined=61, not_reached=0. That is 48 forms and 13 menus, 410 fields.
  - **B, strings:** 536 fields × 7 catalogues for help text; 2095 leaves × 7 for parity; 53 deliverable error codes and 103 table keys; 18 services and 99 fields; 18 + 91 icon keys. All examined.
  - **C, blueprints and card:** 5/5 blueprints, 26/26 inputs, 11/11 card config keys, 23/23 editor fields, 6/6 languages.
- Harnesses are under `harnesses/<part>/` here. They ran from the worktree at `dev/audit/rounds/r12pre/D4-k2/<part>/`; copy them back there to re-run. Every harness command in `findings.jsonl` was re-run by the seat after its subagent returned, with the same readings.

## Findings: 12
3 medium and 9 low:

| id | severity | criterion | claim |
|---|---|---|---|
| A1 | medium | F3 | 4 money fields bypass `_money`: no currency unit, and a maximum sized for SEK that refuses normal values at HUF |
| A2 | medium | F3 | an inverted compressor frequency min/max pair is saved without an error, so the frequency map learns 0 of 200 readings |
| A3 | low | I1 | the wizard's field order splits 4 groups on the zones and dhw pages |
| A4 | low | I1 | flow-meter fields sit in the middle of the compressor-frequency fields |
| A5 | low | F3 | 6 cross-field error strings give no figure |
| A6 | low | I2 | on the 4-page shortest path, `tibber_token` is a required free value with no default |
| B1 | low | F3 | 2 range errors name no bound: 28 of 28 cells |
| B2 | low | F4 | 5 translations drop the reference values from `room_source_a_factor`'s help text |
| C1 | medium | F3 | a wrong plan-sensor entity on the card hides series without any message |
| C2 | low | F3 | the card's `currency` key is not validated |
| C3 | low | F4 | the card editor has no helper text: 13 of 23 term fields |
| C4 | low | I3 | 4 blueprint entity selectors have no integration filter |

## Non-findings examined
Every check that held, with its command and number, is listed in `nonfindings/A.md`, `B.md` and `C.md`. Examples:
- 43 error codes reached over 1631 submits, none missing from any catalogue.
- 0 fields without help text, over 410 × 7 and 536 × 7.
- Translation parity: 0 missing and 0 extra.
- Out-of-range values refused on 138 of 138 number fields.
- Blueprint names and descriptions present on 26 of 26 inputs.

## Coverage gaps
- **No Home Assistant frontend:** config-flow rendering is inferred from schema and strings, and blueprint triggers and templates were checked statically (D4.md Limits). This input is unfinished.
- **Assistant steps:** their submit path needs a pasted AI reply or an AI Task entity, so it was not driven.
- **Prefill preview:** the second submit of `device_prefill` and `modbus_prefill` needs a device that resolves in the registry; only the first form was driven.
- **Entity translation keys:** the direction from the code's built entities to the strings was not driven through `async_setup_entry`.
- **Leads outside the cells:** recorded in the nonfindings files, with no harness.

DX0: 0.
