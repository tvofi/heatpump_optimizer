Fix review: blocked 99d720b1808f03bb801301f85f063b1918d61bc1 behaviour-changed: "All settings as text" shows the hot water times empty while the optimizer plans on the default times
pending-ci: gate

Group R12-MOVE-M4-OPTIONS-SCHEMA, round 1. Base of the review: d04e95af87a3d2eb7ca056c58bd5ca99b8766216. The dispatch named b264afde; the branch moved twice during the review and the inbox note asked for the newer head. b264afde to 99d720b1 changes one check in `tests/entities.py`, one deleted ledger row and three recorded structure rows; `custom_components/` is identical at b264afde, d17db3d1 and 99d720b1. The form comparison ran at b264afde and d17db3d1 with the same result, so it stands for this head.

"Before" below is d04e95af with f756df06 (the zone editor, another group) merged, so that only this group's own change is compared.

## Findings

1. **BLOCKS. The settings list loses the hot water times.** (`config_flow.py`, the `CONF_DHW_WINDOWS` row; read by `settings_index._raw`)
   - The row's default became a suggested value. `_raw` reads a marker's default and never a suggested value, so times nobody saved now print as empty.
   - House with a 200 L tank and no saved times, through `async_step_all_settings`:
     - before: `dhw_windows [dhw_windows]: 06:00-08:30, 17:00-22:00`
     - at the head: `dhw_windows [dhw_windows]: `
     - `ThermalParameters.from_config` at both ends: windows 6.0-8.5 and 17.0-22.0, so the plan still uses them.
   - `docs/configuration.md`, "All settings as text", promises the opposite: "a value the page pre-fills but nobody saved prints that default".
   - An emptied field now has its own meaning (times learned from use). It prints the same empty line as the default times, so the list, which is meant for support requests, cannot tell the two apart.
   - Reach: 178 of my 322 setups, among them the one with nothing optional configured, so the null control is broken for this page. It is the only value of 81,868 compared that differs.
   - Not declared: neither the body nor the claim names it, and the claim says "No default, range or selector moves". No check caught it: `tests/config_flow_steps.py`, `features_surface.py`, `doc_claims.py` and the `config_flow` golden all pass.
   - Cause confirmed: with that one row put back to its plain default in a throwaway tree, the line prints the times again. That is a probe, not the repair, since it brings the uncleared field back.
   - Wanted: the list prints the row's declared fallback for a key that was never saved, still prints nothing for a saved `""`, and still leaves out a probe's guess for an empty slot. A check must cover all three.
   Carry: R12-MOVE-M4-OPTIONS-SCHEMA

2. Note: same-class: the thermal pages' rows with a fallback (compressor modulation and others) already print empty in that list before this change. The repair of finding 1 may cover them, since the row now declares the fallback. Not required for this group.
   Carry: dismissed: older behaviour, unchanged by this diff

3. Note: claim-text: `tests/golden/claimed_drift.txt` says no default moves. 16 rows change from a default to a suggested value (the COP map was suggested already). The fixture does not show it, because its entries are seeded.
   Carry: R12-MOVE-M4-OPTIONS-SCHEMA

4. Note: visual-check: the three regrouped options pages were not rendered in Home Assistant's own frontend, by the fixer or by me; it is not available here. No card view or drawing changes.
   Carry: dismissed: frontend not available here

## Every form, before and after

322 setups (each level alone, then every pair of levels) over 15 axes: hot water, day times, wood furnace, hybrid source, room source A and B with every kind, water set-point unit, on/off switch, mode entity, flow meters, zones, heat curve control, grid tariff, thermal numbers, currency (SEK, EUR, HUF). All 22 options pages with fields: 7,084 forms. The Pre-fill prefix page is not in it.

| compared | result |
|---|---|
| fields lost or added | 0 |
| selectors: type, range, step, unit, options | 0 differ |
| value shown in the field | 0 differ |
| required or optional | 0 differ |
| section | 7 fields move, as the body says |
| order | only where those 7 fields moved |
| default against suggested value | 16 text rows, see note 3 |
| untouched page saved | 0 of 7,084 differ (313 are refused, the same at both ends) |
| translations, six languages and `strings.json` | no key lost or new; 7 labels and 7 helps move section; 2 helps reworded; 3 sections named, 1 renamed; nothing outside `options` |

Saves that differ, all named in the body: an emptied text stores `""`, an emptied building-page number stores nothing, the numbers of the thermal pages keep their value, and a slot under a switch is kept when the switch goes on and cleared when emptied as it goes off. Five walks through refused forms: a revealed day time emptied, a text cleared on a refused form and a slot cleared on a refused form now stay emptied; hidden day times and a retyped text end the same at both ends.

## Setup matrix and the no-setup-worse rule

The approved note's 13 rows are all reached by the axes above. I did not run the independent plant. This group changes no production code outside `config_flow.py` and the text files, and an untouched save stores the same bytes in every setup, so the plant's input is the same until a user empties a field. The rule is therefore argued from identical input, not measured.

## Other steps

- Mutants, my own, at b264afde: 8 of 8 killed by `tests/config_flow_steps.py` (emptying switched off, last-form condition, still-shown condition, hidden slot kept, last form forgotten, empty text as hot water, signed range, one section put back).
- Drift: `env_drift.py --all` against d04e95af at b264afde: no unclaimed drift, no stale fixture, 57 scenarios.
- At 99d720b1: `config_flow_steps.py`, `golden.py --only config_flow` and `structure.py` pass, and finding 1 reproduces. At d17db3d1: `assistant.py` passes. At b264afde: `features_surface.py` and `doc_claims.py` pass.
- `structure.py` was red at b264afde and d04e95af for improvements not recorded; 99d720b1 records them. The commit says the drop is the stack's own, so batch D must measure again if it records them too. `typing_ruler.py` is red at b264afde and on d04e95af alike, as the body says. The two `entities.py` reds that d17db3d1 repairs were on the base too; I did not rerun that script after b264afde.
- Architecture score of this group alone: dS +0.0000 NULL, as the body says.
- `VERSION`, manifest and release notes untouched. The deleted ledger row is right: `optimizer.py` holds that line once.
- The red history between main and this head was not read here (UNCHECKED).
- Harness: mine, in `harness/` (`forms.py <tree> <out>` at both ends, then `compare.py <folder>`; `settings_text.py <tree>` shows finding 1), not the finder's. The finding texts give metrics without a script; at the head they read 0 fields of the 17 texts that cannot be cleared and 0 split groups. D4-s2-01 was already 0 before this group.
