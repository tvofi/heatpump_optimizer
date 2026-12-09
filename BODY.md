R11-OWNER-LANGUAGES (owner item, round-11 start plan): the integration and the dashboard card ship Finnish (`fi`), Norwegian Bokmål (`nb`) and Danish (`da`) beside en, sv and de.

- Integration: `translations/fi.json`, `nb.json`, `da.json` carry exactly `strings.json`'s keys and each text's `{placeholders}`, as `tests/entities.py`'s existing per-catalogue checks require ("<lang>.json has exactly strings.json's keys", "every translation names exactly the placeholders strings.json names"), which read `SHIPPED_LANGS` from the directory.
- Code-side text: `narrative.TEMPLATES`, `config_flow.PRESET_WARNING` and `topology._TRANSLATIONS` (`_FI`, `_NB`, `_DA`) gain the three languages through the existing per-language tables; no new mechanism.
- Card: `STRINGS` gains `fi`, `nb`, `da`, key-for-key with `en`. `tests/card.mjs` adds "the card carries a dictionary for every language the integration ships, and no other", so copCodes and the other registry checks that loop over `STRINGS` now run over six languages and a language missing on either side fails. Its optional-marker, no-data-wording and hot-water-word tables gain the three languages.
- Copy style (issue #3780, R11-SEAM-product-text): the new catalogues use the straight quote, sentence-case titles and `°C`. `_PT_STYLE_BAD`, `_PT_QUOTED`, the sentence-case loop, `_HISTORY_MARKERS`, the legal-notice, promise and legionella marker tables and `_FAM_COLLATION` gain fi/nb/da rows (Carry 0, item 0a8cc03e: built here). `setup.box_system_water` has a row in every new card language (Carry 1, item 7c19f793: built here; card parity check).
- Entity names follow the #1760 family rule in each language (a shared lead word per family, e.g. nb "Varmtvann: temperatur"); the climate entity takes a native name in fi/nb/da, as sv does, so its `heat_pump_action` sibling sorts beside it.
- `tests/closures.json`: the three files are added beside `sv.json`/`de.json` in the 12 closures that record those (every reader goes through the directory glob). Without it the gate reads `MODE: FULL` on any touch of them.
- README, `docs/index.html`, `docs/how-it-works.md`, `docs/dashboard-card.md` and `docs/architecture.md` name the six languages.
- The wording is this seat's; no native speaker has reviewed it.

## Head

2d0fae9e48fab5aaae7767bde975d4607865de0c, measured on merge base 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe (origin/main at 2026-12-09 02:55 UTC).

## Mutation proof

- `mutant_run.py --probe --mutant 'custom_components/heatpump_optimizer/topology.py:445 STMT_DEL'` (the `_NB` table) with `--cmd "env PYTHONPATH=tests/hastub python3 tests/features_surface.py"`: `PROOF custom_components/heatpump_optimizer/topology.py:445 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`.
- Hand mutants (perturbations the brief names), each on a copy of the head:
  - one key deleted from fi.json (`options.step.comfort.data.after_save`): `tests/entities.py` reds "fi.json has exactly strings.json's keys [options.step.comfort.data.after_save]" and "every flow field has a label where the frontend looks, in fi.json [1 of 385 render the raw key]".
  - `{entry_ids}` renamed to `{entry_id}` in fi `exceptions.simulate_plan_no_plan.message`: reds "fi.json: every text names the same {placeholders} as strings.json" and "every translation names exactly the placeholders strings.json names [fi:exceptions.simulate_plan_no_plan.message]".
  - `header.enlarge` deleted from the card's `fi` table: `tests/card.mjs` reds "every card language is key-for-key with en and keeps en's placeholders [fi: missing header.enlarge]".
  - "Outdoor temperature" deleted from `topology._FI`: `tests/features_surface.py` reds "every D12 setup row reads the same plant in every language ... [full/fi: English labels ['outdoor_temp_entity'] ...]".
- `vacuous_probe.py --head HEAD --base <merge base>`: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0`.

## Null control

- An unconfigured or unknown language reads as before: features.py "null control: English and an unknown language read as before" (`describe_setup(cfg, "xx")` renders the English text byte for byte), entities.py "and an unknown language falls back to English rather than a KeyError", card.mjs "an unknown one falls back to en".
- No solver, model or actuator line changed; the diff adds text tables only, so no golden fixture moves (`GOLDEN_MODE=drift python3 tests/golden.py` at the head).
- A value identical to English (product names Heat Pump Optimizer, Tibber, Nord Pool; units) is not treated as a finding; the parity checks compare key and placeholder sets, never values.

D12 combination matrix (the setup text is the only part of this change that reaches a plant axis; the rest is words keyed by fixed ids):

| row | axis | expected | test |
|---|---|---|---|
| full | buffer store, DHW tank, wood tank, mixing valve, two zones, outdoor probe | same slots, places, entities and inferred plant as English; every slot label translated; no English heading | features_surface.py "every D12 setup row reads the same plant in every language, ..." |
| no buffer | buffer absent (volume 0) | as above | same check |
| no DHW | `dhw_enabled` False | hot-water tank absent in every language, as in English | same check |
| no wood | `wood_furnace_enabled` False | wood tank absent in every language | same check |
| no mixing valve | valve key absent | as English | same check |
| one zone | zone masses absent | one zone in every language | same check |
| no outdoor probe | optional sensor absent | slot shown empty, label translated | same check |
| minimal | all of the above absent | no place invented in any language | same check |

Perturbation: "and each dropped axis moves the plant its row describes (perturbation)" passes only because every row differs from the full install. Unreached: the external-heat flag (`describe_setup` reads no such key; dropping it moved nothing, so its row was removed), cooling, emitters, control surface and PV (no text table reads them; translations change words, never which entity or mode is used).

## Figures

- Gate scope: `python3 tests/closure.py select --diff 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe` prints `MODE: SCOPED` after the closures edit (before it: `MODE: FULL -- no recorded closure mentions .../translations/da.json, fi.json, nb.json`).
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: every FAIL line at the head is one the merge base also prints (the planted controls); rule: `comm -13` of the sorted check names at base and head is empty.
- `node tests/card.mjs` (after `tests/plan_view.py`): `ALL CARD CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 464 checks PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; `module_excess_loc` stays at its budget because `config_flow.py`'s `PRESET_WARNING` comment loses the three lines its new rows add.
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ALL 577 FEATURE CHECKS (surface) PASSED`; `tests/features.py` is byte-identical to the merge base (frozen; the D12 matrix lives in the surface seam, where `features_freeze.py --seam` homes it).

## Red checks

none

## Forward-carry

none

## Friction

gate-scoping: cost: `tests/closures.json` entries for the three new catalogues were added by hand beside `sv.json`, not re-derived (a full re-derivation is Linux-only and slow); closures-autofix re-derives on the pull request. Carry: dismissed: closures-autofix owns the re-derivation

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
