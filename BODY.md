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

`dc7b175f963b4a01c423828da999365ab7304574`: three commits on `735c386509d42be4842b9509841ede3320790414` repairing the three reds of CI run 48229171746, no main merge (`git merge-tree --write-tree origin/main HEAD` reports no conflict). Measured on merge base `fadeb8cda158cdfb2d7f33bbaadc5d8d0ffb0abc`; origin/main at `11409a606b93b5972910688360c0a1b252dcc870`, 2026-12-09 06:53 UTC.

- `34891d924e`: the D12 matrix comment in `tests/features_surface.py` is two sentences, not one over 40 words. D6 harness `dev/audit/rounds/round4/D6/claims.py` C113 states README's six languages (the README sentence was true; the harness carried the pre-branch three-language list), and `claims.json`/`claims.md` are that harness's regenerated output.
- `67da2bb937`: `dev/audit/config/scopes.json` D6 is re-cut under its ledger cap (`max_units` 4500, whose rule re-cuts a seat that grows past it). da/fi/nb had fallen to `s7` "rest" (10224 units) and the card's grown strings left `s4` at 5745. `s4` keeps the card alone, `sv.json` moves to a new `s8`, da/fi/nb take `s9`-`s11`, one catalogue per seat; `s7` is unchanged.
- `dc7b175f96`: `.claude/workflows/audit-find.js` `BOXES` places D6-s8..s11 on B12, the box with no heavy seat (its `boxGaps` refuses a dispatched seat in no box). Alternative not taken: a new box B14, one more container per round for four text-only seats.
- Previous heads `735c3865` (orchestrator's main merge, no resolution) and `bd16bcc4` carry the reviewed code unchanged.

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

- Red 3 at the head: `python3 dev/audit/harnesses/owner_only_channel.py` prints `RESULT arms=48 failed=0` (at `735c3865`: `failed=1`, the SCOPES null arm; after the scopes re-cut alone, before the box edit: `failed=5`, the P1-P3 arms naming "D6-s8 is in 0 box(es), not exactly one"). `python3 -I tools/audit/check_scopes.py --self-test --repo .` prints `SELF-TEST passed (every perturbed scope refused)` (at `735c3865`: `SELF-TEST FAILED`). Null control: `owner_only_channel.py` prints `RESULT arms=48 failed=0` at merge base `fadeb8cd` and at origin/main `11409a60`.
- `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD`: `ok D6 mode=files seats=11 universe=408`, largest seat `s2` 4331 units; at `735c3865` `FAIL D6 ... s4 holds 5745 units ... s7 holds 10224 units`. Per-file units: `python3 tools/audit/text_ledger.py --dim D6 units <file> | wc -l` (card 3225; da 2523, de 2517, en 2524, fi 2522, nb 2507, sv 2520).
- Red 2: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` prints `claims_true=123` and `claims_false=0`, and `git status --short` is empty after it (at `735c3865`: `claims_true=122`, `claims_false=1`, C113 FALSE, both outputs modified).
- Red 1: `python3 tests/comment_ratchet.py`: `long_units_base=2272 long_units_head=2272`, `comment_ratchet: OK`.
- Gate scope: `python3 tests/closure.py select --diff 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe` prints `MODE: SCOPED` after the closures edit (before it: `MODE: FULL -- no recorded closure mentions .../translations/da.json, fi.json, nb.json`).
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: every FAIL line at the head is one the merge base also prints (the planted controls); rule: `comm -13` of the sorted check names at base and head is empty.
- `node tests/card.mjs` (after `tests/plan_view.py`): `ALL CARD CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 464 checks PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; `module_excess_loc` stays at its budget because `config_flow.py`'s `PRESET_WARNING` comment loses the three lines its new rows add.
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ALL 577 FEATURE CHECKS (surface) PASSED`; `tests/features.py` is byte-identical to the merge base (frozen; the D12 matrix lives in the surface seam, where `features_freeze.py --seam` homes it).

## Red checks

- `tests / fast (3.14, 2/4)` (run 48229171746, job 148067584290): `tests/comment_ratchet.py` refused `tests/features_surface.py: long units 0 -> 1`, a comment sentence over 40 words this branch added; repaired in `34891d924e`. Cheaper detector: `python3 tests/comment_ratchet.py` runs locally in seconds and the scoped gate selects it for a `tests/` diff; it existed and was not run before the push (state b), so no countermeasure is built. Carry: dismissed: the existing local check covers it
- `tests / fast (3.14, 3/4)` (job 148067584327): `dev/audit/rounds/round4/D6/claims.py` read C113 false against README's new six-language sentence; repaired in `34891d924e` by re-truthing the harness's documented list. Cheaper detector: the harness itself, which runs locally under a minute; a doc edit naming a measured fact did not select it (state b, the harness existed). No countermeasure built. Carry: dismissed: the harness existed and runs locally
- `governance / instrument-self-tests` (job 148059651449): not in the owed set, answered because the diff's scope selects it (defect-root-cause.md): repaired in `67da2bb937` and `dc7b175f96`; figures above.
- `gate` (job 148064739801): still being judged at the run; not owed. `nightly-status` (job 148059651322): main's nightly, repaired in #4183; not owed.

## Forward-carry

none

## Friction

gate-scoping: cost: `tests/closures.json` entries for the three new catalogues were added by hand beside `sv.json`, not re-derived (a full re-derivation is Linux-only and slow); closures-autofix re-derives on the pull request. Carry: dismissed: closures-autofix owns the re-derivation

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


