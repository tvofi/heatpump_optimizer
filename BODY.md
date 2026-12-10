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

`fe565991b100b10eb2a283887c49b8fa0d3c118c`: two commits on `f362b91942eb3423ae51048ec2b73bdab21a69a1`, the previous head. They repair the CI stand-in red at that head: `ciproxy/4192-f362b919` (commit `66a7ed705f`, `RESULT.md` VERDICT FAIL). The stand-in merged main `2ebc53eb34`, and `run.sh` rc=1 on `python3 tests/entities.py`, `node tests/card.mjs` and `python3 tests/harness_headers.py`. The delta reviewer reviews from `f362b919`. Measured at origin/main `5b7302256300126daa30a94ed99f67cf615c8861` (also the merge base), 2026-12-10 19:02 UTC.

- `e2c6cdc112` merges origin/main `5b73022563` into `f362b919`, as the dispatch task requires. Merge drivers: `env_drift.py --install-merge-driver` (claimnotes, ledgermerge). The ledger driver merged `tests/closures.json` as sets, and `tools/merge/d6_register.py` merged `dev/audit/rounds/round4/D6/claims.{json,md}`. There was no content conflict and no hand resolution.
- `fe565991b1` adds the missing words to the three languages, with no other change. All three reds have one cause: main added English keys after this branch's fi/nb/da were written. The house-circuit flow meter came from #4200, R11-OWNER-FLOW-METER-HEAT-P2, and the heat-price series from the v10.3.0 stamp's merged PRs. Keys added:
  - `translations/{da,fi,nb}.json`: `options.step.entities_metering.sections.compressor.data` and `.data_description`, for each of `house_flow_meter_entity`, `house_supply_temp_entity` and `house_return_temp_entity`; and `options.error.house_flow_meter_needs_probes` and `options.error.house_flow_meter_direct_slab`. That is 8 keys per language. Each is inserted at en's position, and `git diff --stat` shows insertions only.
  - card `STRINGS` `da`/`fi`/`nb`: `health.input_house_flow_meter_entity`, `health.input_house_supply_temp_entity`, `health.input_house_return_temp_entity`, `series.heat_space`, `series.heat_dhw`, `series.heat_note` and `series.heat_unit`. That is 7 keys per language. None of these en values has a placeholder.
  - The words follow each catalogue's own vocabulary for the same concepts in its pump-side flow meter text: da fremløb/retur/blandeventil, nb tur/retur/shuntventil, fi meno-/paluuvesi/sekoitusventtiili. No native speaker has reviewed them, as with the rest of this PR.
- `harness_headers.py`'s D6 failure is not a separate defect. At the stand-in's merged tree `73ed1470` the D6 harness regenerates claim C112 ("every translation file carries exactly the keys strings.json declares") as `missing={'da': 8, 'fi': 8, 'nb': 8}` and **false**. That gives claims_true 122 against the header's 123 and claims_false 1 against 0, and leaves `claims.json`/`claims.md` modified. These are the same eight keys per language. After `fe565991`, C112 reads true and the record stays byte-identical. The claim and the README sentence were both right; no harness or doc edit is needed.

`f362b91942eb3423ae51048ec2b73bdab21a69a1` merges the authored code head `10b4e43839dfeaa4c4d46dc97f5a51b507454975`.

`10b4e43839dfeaa4c4d46dc97f5a51b507454975`: one commit on `0c10be5483d8a03fa90cb86e579ed1f6a758b08c`, the approved head. It repairs the ciproxy red at that head (`ciproxy/4192-0c10be54`, VERDICT FAIL, `node tests/card.mjs`). There is no main merge: `git merge-tree --write-tree origin/main HEAD` reports no conflict. The delta reviewer reviews from `0c10be54`.

Failing test first: `node tests/card.mjs` (after `PYTHONPATH=tests/hastub python3 tests/plan_view.py`) at `0c10be54`:

- `FAIL every card language is key-for-key with en and keeps en's placeholders`. The line reads `fi: missing savings.wood_not_counted; fi: missing savings.wood_estimated; nb: missing savings.wood_not_counted; nb: missing savings.wood_estimated; da: missing savings.wood_not_counted; da: missing savings.wood_estimated`.
- `FAIL and a planted missing key, dropped or unlisted extra placeholder, or extra key in any language fails it (null controls)` (`planted on health.ago in sv,de,fi,nb,da`). This is the same drift: the null control needs a clean tree before it can plant a defect.

Per language, there is no extra key and no placeholder mismatch. Neither key has a placeholder. sv and de already carry both keys, which main added to `en` with the wood-cost savings text.

- `fi`: adds `savings.wood_not_counted` "polttopuuta ei laskettu" and `savings.wood_estimated` "Säästöstä vähennetään arvioitu polttopuukustannus.".
- `nb`: adds `savings.wood_not_counted` "ved ikke regnet med" and `savings.wood_estimated` "Besparelsen trekker fra en anslått vedkostnad.".
- `da`: adds `savings.wood_not_counted` "brænde ikke medregnet" and `savings.wood_estimated` "Besparelsen fratrækker en anslået brændeomkostning.".
- In each of the three, `savings.wood_note` gains en's reason clause ("its price or the sensors that estimate it are missing"). Main re-worded en's value in the same change; no parity check reads values, so without this the old meaning would stay.

`en`, `sv`, `de` and production logic are unchanged; `tests/card.mjs` is unchanged. After the fix, `node tests/card.mjs` prints `ALL CARD CHECKS PASSED`, with both lines above `ok`. `python3 tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED: nothing to pin`, and `python3 tests/comment_ratchet.py` prints `comment_ratchet: OK` (long units 2271 -> 2271).

`bash tools/audit/seat/cloud-setup.sh --kernels node tests/card.mjs`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none`. Scoped prepr (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`) gives rc=0, and CI PREDICT predicts no closures, fast, governance or instrument red. `vacuous_probe.py` prints `PASS` (rule A 0, B 0, C 0).

Previous head:

`0c10be5483d8a03fa90cb86e579ed1f6a758b08c` merges main `6ece58f` into the previous head: an automatic merge by the orchestrator, no resolution (its only reds are inherited from a merge base before #4209/#4210, which cure them on main). The reviewed code is unchanged.

`13ead2cb94a44866507366b886ec07976e6ca74c` merges the authored code head `8c1d5df9ccaa30b7cd996c7c3ab2e2695797d4a9`.

`8c1d5df9ccaa30b7cd996c7c3ab2e2695797d4a9`: one commit on `15636000e0deb6d1c7da04ead8a602654200fc7e`, answering fix-review block `15636000` (mutation-vacuous), test-only, no main merge (`git merge-tree --write-tree origin/main HEAD` exits 0 at origin/main `d30c3c1c4c02b9b1fd23f88ea2d16907d6d38cfb`, 2026-12-10 04:40 UTC). The delta reviewer reviews from `15636000`.

- `tests/features_surface.py`, section "R11-SEAM-product-text: layout and buffer text name what is configured": the layout-catalog matrix `_pt_layout_want` gains fi, nb and da, each with the labels `topology._FI`/`_NB`/`_DA` ship for the two emitter-named layouts (`valve_upper_direct_slab`, `slab_shunt`), emitter-named and positional. The matrix is now 6 languages x 32 answer cases = 192 rows (was 96). `_pt_words` gains the fi/nb/da emitter words (`patter`, `laat`, `plate`, `plade`).
- New check "layout catalog: every language's label, description and requirement is translated": for every row outside English, every catalog entry's `label`, `description` and `requirement` must differ from the English row's same field. A missing table entry makes `_tr` return the English text, which this refuses. It reads `describe_setup(...)["catalog"]`, the shipped output, not a copy of the tables. The known-layout note is the `slab_shunt` entry's `description`.

Previous head:

`15636000e0deb6d1c7da04ead8a602654200fc7e` merges the authored code head `30b744f3a7233f7e6d06bb45472805ca8f4d4fef` and then merges origin/main `84b68dc994` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`30b744f3a7233f7e6d06bb45472805ca8f4d4fef`: three commits on `b94598f651acbe2d30e24e40e97deac3d90c0054`, the reviewed head (verdict "Fix review: merge b94598f6"); the delta reviewer reviews from `b94598f6`. Measured against origin/main `84b68dc994c068ca1a6516f5b3c12b2bb4f152ab`, 2026-12-09 22:44 UTC.

- `3e201b0d37f534fea603e1f3df2dd87cddf47cce`: merges origin/main `84b68dc994c068ca1a6516f5b3c12b2bb4f152ab` into `b94598f6` (`git merge --no-ff`, claimnotes and ledgermerge drivers configured; the ledger driver merged `tests/closures.json` and `dev/audit/rounds/round4/D6/claims.{json,md}`). Resolution, per file:
  - `tests/features_surface.py` (the one content conflict): both sides appended a section at the end of the file. Main's R11-SEAM-product-text section (#4196) is kept as main wrote it, and this PR's "Setup text in every language over the D12 setup rows (R11-OWNER-LANGUAGES)" section follows it unchanged. Rule: `git diff origin/main 3e201b0d -- tests/features_surface.py` deletes no line of main's. Main had not made this PR's change in the file.
- `7b47841300`: a semantic conflict the textual merge leaves. #4196 and #4194 added English product text and translated it into sv and de only. This PR's fi, nb and da tables lack it, so `3e201b0d` fails this PR's own checks (Figures). The commit adds it to fi, nb and da, with no other change:
  - `topology._FI`, `_NB`, `_DA`: "System water", "System water temperature", the lower-floor layout entries ("Valve on the upper floor, lower floor fed direct", "Separate lower floor shunt", their description, requirement and known-layout note).
  - card `STRINGS` `fi`/`nb`/`da`: `health.input_buffer_tank_temp_entity_system_water` and `health.input_floor_return_temp_entity_floor` / `_radiators`. The base `health.input_floor_return_temp_entity` is re-worded to main's new en sense ("Floor or radiator loop ...").
  - `translations/{fi,nb,da}.json`: `exceptions.set_thermal_params_no_hot_water` (keeping `{entry_ids}`, `{keys}`), `services.set_thermal_parameters.fields.entry_id` (the text these catalogues already give `assign_entity`'s `entry_id`). Main also re-worded ten en values: the floor-return label and description in three flows, the buffer-probe description in three flows, and the wood valve-outlet description. Their fi/nb/da texts are re-translated to the new sense. Rule: the key set where en's value differs between `d6da72aa8c` and `84b68dc994`, printed by flattening `en.json` at both. No parity check reads values, so without this re-translation they would silently carry the old meaning.
- `30b744f3a7`: `tests/doc_claims.py` `_WOOD_MIX_TERMS` gains fi, nb and da term triples. Main's R11-D12-WOOD-MIX-PROBE-TEXT check refuses a shipped language with no triple, and the merge put fi/nb/da in its catalogue set. Each triple is matched against the texts `7b478413` wrote (fi "kahden varaajan mallia"/"puu"/"puskurivaraaja", nb and da "totankmodellen"/"ved" or "brænde"/"buffertank").

Figures for `7b478413` below hold at `30b744f3`, which changes only `tests/doc_claims.py`.

Earlier heads, as the reviewed body recorded them:

`b94598f651acbe2d30e24e40e97deac3d90c0054` merges the authored code head `ce5862e0868729250ab2d87b5361a690cb1831f7`.

`ce5862e0868729250ab2d87b5361a690cb1831f7`: one commit on `cbf8a12457da28944a4e37d58a46b06dda9b7d41`, which merges origin/main `d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4` into `3f7ebee58c024b6b7cb10b6e40c6fd103e2c2a7f` (clean merge, no resolution; merge base now `d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4`; measured 2026-12-09 13:09 UTC). Main had added `menu.remove_slot_at_dhw`, `menu.remove_slot_at_space` and `slots.group_aria` to the card's `en`, `sv` and `de` after this branch added `fi`, `nb` and `da`, so the merged tree failed `tests/card.mjs`'s key-for-key check. The commit adds the three keys to `fi`, `nb` and `da`, each keeping `en`'s placeholders (`{start}`, `{end}`; `{lane}`, `{times}`). `da` lacked them too: CI's line named only fi and nb because the check prints its first six entries (`bad.slice(0, 6)`).

`3f7ebee58c024b6b7cb10b6e40c6fd103e2c2a7f` merges the authored code head `d47ec50baae06dff146d42be4c62055b469bd64f`.

`d47ec50baae06dff146d42be4c62055b469bd64f`: two commits on `56ffa7fb9d9d4e51d408acf1de7bdd6fe93398b8` answering fix-review block `f7e98c85` (class-open: axis d12 unenumerated), test-only, no main merge (`git merge-tree --write-tree origin/main HEAD` exits 0).

- `f160f3fd1b`: the D12 setup-language matrix in `tests/features_surface.py` gains the emitter axis (a radiator lower zone, two-zone and single-zone, with the underfloor and upper-zone null rows) and the hot-water coil in the wood tank, a second unenumerated axis found re-checking the matrix. Every row and language also refuses any English source phrase of `topology._TRANSLATIONS` that the English summary carries, and a new check pins which rows relabel the loop-return probe.
- `d47ec50baa`: the new matrix comment split under the 40-word sentence cap (`tests/comment_ratchet.py`).

`56ffa7fb9d9d4e51d408acf1de7bdd6fe93398b8` merges the authored code head `dc7b175f963b4a01c423828da999365ab7304574`.

`dc7b175f963b4a01c423828da999365ab7304574`: three commits on `735c386509d42be4842b9509841ede3320790414` repairing the three reds of CI run 48229171746, no main merge (`git merge-tree --write-tree origin/main HEAD` reports no conflict). Measured on merge base `fadeb8cda158cdfb2d7f33bbaadc5d8d0ffb0abc`; origin/main at `11409a606b93b5972910688360c0a1b252dcc870`, 2026-12-09 06:53 UTC.

- `34891d924e`: the D12 matrix comment in `tests/features_surface.py` is two sentences, not one over 40 words. D6 harness `dev/audit/rounds/round4/D6/claims.py` C113 states README's six languages (the README sentence was true; the harness carried the pre-branch three-language list), and `claims.json`/`claims.md` are that harness's regenerated output.
- `67da2bb937`: `dev/audit/config/scopes.json` D6 is re-cut under its ledger cap (`max_units` 4500, whose rule re-cuts a seat that grows past it). da/fi/nb had fallen to `s7` "rest" (10224 units) and the card's grown strings left `s4` at 5745. `s4` keeps the card alone, `sv.json` moves to a new `s8`, da/fi/nb take `s9`-`s11`, one catalogue per seat; `s7` is unchanged.
- `dc7b175f96`: `.claude/workflows/audit-find.js` `BOXES` places D6-s8..s11 on B12, the box with no heavy seat (its `boxGaps` refuses a dispatched seat in no box). Alternative not taken: a new box B14, one more container per round for four text-only seats.
- Previous heads `735c3865` (orchestrator's main merge, no resolution) and `bd16bcc4` carry the reviewed code unchanged.

## Mutation proof

- Delta `fe565991` (data only: JSON catalogue entries and card `STRINGS` entries, no `.py` line, so `mutant_run.py --list` draws nothing). Hand mutants, each on a scratch worktree at `fe565991`, restored after with `git checkout -- .`:
  - Deleting `fi.json` `options.error.house_flow_meter_direct_slab`: `python3 dev/audit/rounds/round4/D6/claims.py` prints `claims_true=122` and `claims_false=1`, C112 false. That is the stand-in's `harness_headers.py` red. `tests/entities.py`'s "fi.json has exactly strings.json's keys" reads the same key set (see the `e2c6cdc1` null control in `## Figures`).
  - Deleting card `STRINGS.da["series.heat_unit"]`: `node tests/card.mjs` prints `3 CARD CHECK(S) FAILED`, among them "every card language is key-for-key with en ..." `[... da: missing series.heat_unit]`.

- Block `15636000` (mutation-vacuous), each mutant a whole-entry deletion from `topology.py` at the head (`ev/mut.py`: removes an entry's one or two lines inside `_FI`/`_NB`/`_DA`; the file still imports), run as `PYTHONPATH=tests/hastub python3 tests/features_surface.py`, then `git checkout` of the file:
  - The reviewer's mutant, all 15 entries removed (the five lower-floor layout phrases x fi, nb, da): `2 of 617 FEATURE CHECKS (surface) FAILED`, "layout catalog: each emitter-named layout is named by the answers (192 rows)" `[((False, 'floor', 'floor', 'fi'), 'valve_upper_direct_slab', 'Valve on the upper floor, lower floor fed direct'), ...]` and "layout catalog: every language's label, description and requirement is translated" `[((False, 'floor', 'floor', 'fi'), 'valve_upper_direct_slab', 'label'), (..., 'description'), ...]`. At `15636000` the same mutant printed `ALL 616 FEATURE CHECKS (surface) PASSED` (the review's evidence).
  - nb "Separate lower floor shunt" alone: `2 of 617 ... FAILED`, both checks naming `((False, 'floor', ..., 'nb'), 'slab_shunt', ...)`. At `15636000`: `ALL 616 ... PASSED`.
  - Each of the 15 entries alone (5 phrases x 3 tables): 15 of 15 red. Each of the two labels reds both checks; each of the valve description, the shunt's known-layout note and the valve requirement reds "... is translated" only (`1 of 617`), the check this commit adds, so each such mutant fails for the stated reason: the language falls back to English.
- The diff adds no production line, so `mutant_run.py --list` draws nothing at this delta; `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`.

Earlier heads:

- `mutant_run.py --probe --mutant 'custom_components/heatpump_optimizer/topology.py:445 STMT_DEL'` (the `_NB` table) with `--cmd "env PYTHONPATH=tests/hastub python3 tests/features_surface.py"`: `PROOF custom_components/heatpump_optimizer/topology.py:445 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`.
- Hand mutants (perturbations the brief names), each on a copy of the head:
  - one key deleted from fi.json (`options.step.comfort.data.after_save`): `tests/entities.py` reds "fi.json has exactly strings.json's keys [options.step.comfort.data.after_save]" and "every flow field has a label where the frontend looks, in fi.json [1 of 385 render the raw key]".
  - `{entry_ids}` renamed to `{entry_id}` in fi `exceptions.simulate_plan_no_plan.message`: reds "fi.json: every text names the same {placeholders} as strings.json" and "every translation names exactly the placeholders strings.json names [fi:exceptions.simulate_plan_no_plan.message]".
  - `header.enlarge` deleted from the card's `fi` table: `tests/card.mjs` reds "every card language is key-for-key with en and keeps en's placeholders [fi: missing header.enlarge]".
  - "Outdoor temperature" deleted from `topology._FI`: `tests/features_surface.py` reds "every D12 setup row reads the same plant in every language ... [full/fi: English labels ['outdoor_temp_entity'] ...]".
- Emitter and coil rows (block `f7e98c85`), each on a copy of the head, `PYTHONPATH=tests/hastub python3 tests/features_surface.py`:
  - "Radiator loop return" deleted from `_FI`, `_NB` or `_DA` (three mutants): each reds "every D12 setup row reads the same plant in every language ..." with `[lower radiators/<lang>: English labels ['floor_return_temp_entity']; lower radiators/<lang>: English phrases ['Radiator loop return']]`; at `56ffa7fb` the fi and nb mutants left the file green (the verdict's evidence).
  - "(refilled through a coil in the wood tank)" deleted from `_FI`: reds the same check `[DHW coil in wood tank/fi: English phrases [...]]`.
  - "(modelled as heat into the heat-pump tank)" deleted from `_DA`: reds it on the rows that reach it `[no mixing valve/da ...; one zone/da ...; one zone, radiators/da ...]`; "none (delivery is not throttled)" deleted from `_NB`: `[no mixing valve/nb ...; minimal/nb ...]`. Neither phrase is in the old heading list, so both survived at `56ffa7fb`.
  - The relabel dropped (`== "radiatorsX"`): reds "and each dropped or added axis moves the English text its row describes (perturbation) [['lower radiators']]" and "a radiator lower zone names the loop probe 'Radiator loop return'; an underfloor or upper-zone answer, or one zone, relabels nothing (null control)". The relabel widened to any zone's answer (`"radiators" in zone_emitters.values()`): reds the latter only (upper radiators relabels).
- `vacuous_probe.py --head HEAD --base <merge base>`: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0`.

## Null control

- At this head (`PYTHONPATH=tests/hastub python3 tests/features_surface.py`): `ALL 617 FEATURE CHECKS (surface) PASSED`; `15636000`'s 616 plus the one new check. "layout catalog: agreeing or absent answers keep the catalog byte-identical" passes over all 192 rows, fi/nb/da included: an install whose emitter answers agree, or are not given, reads the catalog of an install with no answers, every field byte-identical. Production code is unchanged at this delta (`git diff 15636000 HEAD --stat` names `tests/features_surface.py` only), so no golden moves.
- The new check reads the reviewer's survivors (above) and nothing at the head; the label check's sv/de/en rows are unchanged.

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
| lower radiators | `lower_floor_emitter` radiators, two zones | the loop-return probe reads "Radiator loop return" in English and a translated label in every language | same check, and "a radiator lower zone names the loop probe 'Radiator loop return'; ... (null control)" |
| lower underfloor | `lower_floor_emitter` floor | English text identical to full; nothing relabelled | the null-control check |
| upper radiators | `upper_floor_emitter` radiators, two zones | English text identical to full; the upper answer relabels nothing | the null-control check |
| one zone, radiators | zone masses absent, `lower_floor_emitter` radiators (`_zone_emitters` maps the single-zone house to the lower answer) | English text identical to one zone; no loop probe drawn, so no relabel | the null-control check, and the language check |
| DHW coil in wood tank | `dhw_wood_coil_enabled` True | "(refilled through a coil in the wood tank)" translated in every language | the language check |

Every row, every language: besides the slot labels and the heading list, no English source phrase of `topology._TRANSLATIONS` that the English summary carries survives in the translated summary, so a conditional phrase (store/too small, unthrottled valve, single-tank wood, coil) is checked on each row that reaches it.

Perturbation: "and each dropped or added axis moves the English text its row describes (perturbation)" passes only because every row but the three null emitter rows reads differently from the full install; the null rows instead read byte for byte as the row they extend. Axes re-checked against every `_tr` site in `topology.py`: the summary and slot labels reach buffer, DHW, coil, wood (own store or folded), mixing valve, zones, emitters and each optional slot's present/empty wording, all enumerated above. The catalog's layout label, description and requirement are translated for every layout on every config, so no axis selects them. The sensor-gap and advisor lists label slots without the relabel, but neither ranks the loop-return slot, so the emitter axis does not reach them. Unreached: the external-heat flag (`describe_setup` reads no such key), cooling, control surface and PV (no text table reads them; translations change words, never which entity or mode is used).

## Figures

- At `fe565991` (merge base and origin/main `5b73022563`, 2026-12-10 UTC; `PYTHONPATH=tests/hastub` throughout):
  - `python3 tests/entities.py` prints `ALL 3068 ENTITY CHECKS PASSED`; its FAIL lines are the planted controls (a3/a4/a5/a8/a9/hb/...). Null control: at `e2c6cdc1`, the main merge without the commit, flattening `strings.json` against each `translations/<lang>.json` prints `da missing 8`, `fi missing 8` and `nb missing 8` (sv, de: 0) — the eight keys `## Head` lists. `ciproxy/4192-f362b919` names the same keys.
  - `node tests/card.mjs` (after `tests/plan_view.py`) prints `ALL CARD CHECKS PASSED`. Null control: at `e2c6cdc1`, the check's own `parity` rule over `STRINGS` prints 21 entries — the 7 keys of `## Head` in each of da, fi and nb — beside the listed `sv:stats.delta_detail_same:verdict`. At `fe565991` it prints only that listed entry.
  - `python3 tests/harness_headers.py` prints `ALL 112 HARNESS HEADER CHECKS PASSED`, and `git status --short` is empty after it. Null controls: at origin/main `2ebc53eb34` and at `5b73022563`, each alone: `ALL 112 HARNESS HEADER CHECKS PASSED`. `f362b919` merged with `2ebc53eb34` (tree `73ed1470`, the stand-in's): `3 of 112 HARNESS HEADER CHECKS FAILED`, with `claims.md` C112 reading `missing={'da': 8, ..., 'fi': 8, 'nb': 8, ...}` **false**.
  - `GATE_SCOPE=auto ./tests/run.sh`: `MODE: SCOPED -- 32 script(s) run, 9 scoped out`, `1 TEST SCRIPT(S) FAILED`. The one red is `tests/golden.py` under run.sh's local default `GOLDEN_MODE=strict` (`55 of 56 GOLDEN SCENARIOS CHANGED`). The changes are battery and DHW-profile floats, and main's own "System water temperature" label; this diff touches no input of either. In the same run, the drift lane `env_drift.py origin/main` reads ok. Drift mode is what CI runs (the stand-in's lane list has `env_drift.py --all` in place of `golden.py`), and CLAUDE.md rule 3 and fixer.md step 5 make it the comparison of record. `GOLDEN_MODE=drift python3 tests/env_drift.py --all 5b73022563` prints `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56 committed fixture(s)`. No claim file is touched.
  - `bash tools/audit/seat/cloud-setup.sh --kernels node tests/card.mjs`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`. Scoped prepr (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`) at `fe565991`: rc=0.
  - `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 tests/comment_ratchet.py`: `comment_ratchet: OK`. `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`. `vacuous_probe.py --head HEAD --base 5b73022563`: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0`.

Figures of `10b4e438` and before:

- At `8c1d5df9cc` (merge base `84b68dc994`): `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 tests/comment_ratchet.py`: `long_units_base=2271 long_units_head=2271`, `comment_ratchet: OK` (the new comment is two sentences under 40 words). `python3 tests/closure.py select --diff 84b68dc994`: `MODE: SCOPED -- 31 script(s) run, 9 scoped out`. `vacuous_probe.py --head HEAD --base 84b68dc994`: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0`. Mutant counts: 15 single-entry mutants, rule "every entry of the five lower-floor layout phrases in `_FI`, `_NB`, `_DA`", 15 red (`awk '/FAILED/' ev/mutants_each.txt`).

Figures of `15636000` and before:

- Merge `3e201b0d` against head `7b478413` (`PYTHONPATH=tests/hastub` throughout). `tests/features_surface.py`: `1 of 616 FEATURE CHECKS (surface) FAILED` at `3e201b0d` ("every D12 setup row reads the same plant in every language ..." `[no buffer/fi: English labels ['buffer_tank_temp_entity']; no buffer/fi: English phrases ['System water', 'System water temperature']; ...]`), and `ALL 616 FEATURE CHECKS (surface) PASSED` at `7b478413`.
- `tests/entities.py`: at `3e201b0d`, `comm -13` of the sorted FAIL names at head vs merge prints five: "fi.json / nb.json / da.json has exactly strings.json's keys", "every translation names exactly the placeholders strings.json names", "every service and field is named and described in all three catalogues". At `7b478413`, `comm -23` (FAIL names the head has and the merge commit lacks) is empty; the remaining FAILs are the planted controls.
- `node tests/card.mjs` (after `tests/plan_view.py`): `3 CARD CHECK(S) FAILED` at `3e201b0d`, `ALL CARD CHECKS PASSED` at `7b478413`. `node tests/card_drift.mjs`: `card_drift: identical in all 50 states`.
- `tests/doc_claims.py`: `1 of 465 checks FAILED` at `7b478413` (R11-D12-WOOD-MIX-PROBE-TEXT `[... ("translations/da.json", "no terms for language 'da'") ...]`, the same for fi and nb), `ALL 465 checks PASSED` at `30b744f3`.
- Hand mutant at `7b478413`: `"System water": "Systemvann"` deleted from `_NB` reds the language check `[no buffer/nb: English phrases ['System water']; no mixing valve/nb: ...; minimal/nb: ...]`, `1 of 616` failed; restored, `git status --short` empty.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; no row moved, so `tests/structure_budgets.json` is not re-recorded. `python3 tests/closure.py select --diff 84b68dc994` prints `MODE: SCOPED -- 31 script(s) run, 9 scoped out`.
- `python3 tests/comment_ratchet.py` (the 40-word sentence check, `tests/features_plan.py` included): `long_units_base=2271 long_units_head=2271`, `comment_ratchet: OK`. `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin` (0 new unpinned sites against `84b68dc994`).
- `vacuous_probe.py --head HEAD --base 84b68dc994`: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0`.

Figures of the reviewed head `b94598f6` and before:

- Card keys at `ce5862e086`: `PYTHONPATH=tests/hastub python3 tests/plan_view.py && node tests/card.mjs` prints `ALL CARD CHECKS PASSED`. Null control: the same at `cbf8a12457` (the main merge without the commit) prints `2 CARD CHECK(S) FAILED`, "every card language is key-for-key with en ..." naming `fi: missing menu.remove_slot_at_dhw` and the five sibling entries, and its planted-controls companion.
- `python3 tests/structure.py` at `ce5862e086`: `STRUCTURE RATCHET PASSED`. Scope: `python3 tests/closure.py select --diff d6da72aa8c` prints `MODE: SCOPED -- 31 script(s) run, 9 scoped out`.
- Red 3 at the head: `python3 dev/audit/harnesses/owner_only_channel.py` prints `RESULT arms=48 failed=0` (at `735c3865`: `failed=1`, the SCOPES null arm; after the scopes re-cut alone, before the box edit: `failed=5`, the P1-P3 arms naming "D6-s8 is in 0 box(es), not exactly one"). `python3 -I tools/audit/check_scopes.py --self-test --repo .` prints `SELF-TEST passed (every perturbed scope refused)` (at `735c3865`: `SELF-TEST FAILED`). Null control: `owner_only_channel.py` prints `RESULT arms=48 failed=0` at merge base `fadeb8cd` and at origin/main `11409a60`.
- `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD`: `ok D6 mode=files seats=11 universe=408`, largest seat `s2` 4331 units; at `735c3865` `FAIL D6 ... s4 holds 5745 units ... s7 holds 10224 units`. Per-file units: `python3 tools/audit/text_ledger.py --dim D6 units <file> | wc -l` (card 3225; da 2523, de 2517, en 2524, fi 2522, nb 2507, sv 2520).
- Red 2: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` prints `claims_true=123` and `claims_false=0`, and `git status --short` is empty after it (at `735c3865`: `claims_true=122`, `claims_false=1`, C113 FALSE, both outputs modified).
- Red 1: `python3 tests/comment_ratchet.py`: `long_units_base=2272 long_units_head=2272`, `comment_ratchet: OK`.
- Gate scope: `python3 tests/closure.py select --diff 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe` prints `MODE: SCOPED` after the closures edit (before it: `MODE: FULL -- no recorded closure mentions .../translations/da.json, fi.json, nb.json`).
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: every FAIL line at the head is one the merge base also prints (the planted controls); rule: `comm -13` of the sorted check names at base and head is empty.
- `node tests/card.mjs` (after `tests/plan_view.py`): `ALL CARD CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 464 checks PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; `module_excess_loc` stays at its budget because `config_flow.py`'s `PRESET_WARNING` comment loses the three lines its new rows add.
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ALL 578 FEATURE CHECKS (surface) PASSED` (577 at `56ffa7fb`; the emitter check is the new one); `tests/features.py` is byte-identical to the merge base (frozen; the D12 matrix lives in the surface seam, where `features_freeze.py --seam` homes it).

## Red checks

- At `f362b919` (CI stand-in `ciproxy/4192-f362b919`, commit `66a7ed705f`, merged with main `2ebc53eb34`, the CI-of-record for that head): `python3 tests/entities.py` ("every flow field has a label/description" and the per-catalogue key checks for da, fi, nb), `node tests/card.mjs` (the key-for-key check and its null control), and `python3 tests/harness_headers.py` (D6 `claims.py`: claims_true 123/122, claims_false 0/1, committed output modified). All three are repaired by `fe565991`, which adds the keys (`## Head`). Main does not fail alone: `harness_headers.py` at `2ebc53eb34` and at `5b73022563` prints `ALL 112 HARNESS HEADER CHECKS PASSED`. The stand-in's tree `73ed1470`, reproduced here by `git merge 2ebc53eb34` into `f362b919`, prints `3 of 112 HARNESS HEADER CHECKS FAILED`. Cheaper detector: none before the merge. Main added the keys after this branch's last authored head, so only a merged tree fails. This is state (d), main moved under the branch, as at `0c10be54` and `3f7ebee5`. Carry: dismissed: the merged-tree run is the cheapest detector of a semantic conflict with main
- At `f362b919`, CI run 48603693103:
  - `tests / fast (3.14)` shards 2/4, 3/4 and 4/4 are red. Their failing scripts are `tests/entities.py` (`9 of 3068 ENTITY CHECKS FAILED`: da/fi/nb "has exactly strings.json's keys" and "every flow field has a label/description where the frontend looks"), `tests/harness_headers.py` (`3 of 112`, D6 C112) and `node tests/card.mjs` (`2 CARD CHECK(S) FAILED`, key-for-key and its null control). These are the three reds of the stand-in entry above, repaired by `fe565991`; the answer is the same. Carry: dismissed: same semantic conflict with main as the stand-in entry, repaired here
  - `tests / closures` is red: `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: tools/audit/seat/verify_eight.py`. The cause is not in this diff. `tests/closures.json`'s `tests/entities.py` entry lacks that file at origin/main `5b73022563` and at `2ebc53eb34` as well as here (rule: membership of the path in the entry's list at each ref). Main's `0cd09e404c` (verify_eight `source_swapped`) is the last change to the file. `tests / closures-autofix` did not repair it. It reported `skip-failed-recording -- THE REPAIR DID NOT HAPPEN`, because `tests/entities.py` exited non-zero while being recorded, and that was this head's translation red. At `fe565991` `tests/entities.py` passes, so the bot's recording can merge on this head; this seat does not hand-record a closure (`PREPR_SKIP_CLOSURES=1` by owner ruling; `ci-autofix.md`). Cheaper detector: none this seat can run. The closures job is the measured detector, and a full derivation is refused off CI. Carry: dismissed: inherited closure gap on main, repaired by closures-autofix once the recording run is green
  - `gate` aggregates the reds above. `pr-contract / pr-contract` is red only because the body did not name `tests / closures`; this body names it. Carry: dismissed: aggregate and body check, answered in this body
  - `tests / replay`, `tests / nightly-status` and `tests / closures-autofix` are not in `merge_train.py owed-reds`, so they are not owed. Carry: dismissed: outside the owed set

- At `0c10be54` (ciproxy `ciproxy/4192-0c10be54`): `node tests/card.mjs`, the key-for-key check and its null control, which miss `savings.wood_not_counted`/`savings.wood_estimated` in fi, nb and da; repaired in this head. Cheaper detector: none before the merge. Main added the keys to en, sv and de after this branch's last authored head, so only the merged tree fails; state (d), main moved under the branch, as at `3f7ebee5`. Carry: dismissed: the merged-tree run is the cheapest detector of a semantic conflict with main

- At `15636000` (not owed; neither is in `merge_train.py owed-reds`): `governance / instrument-self-tests` is main's `check_scopes` D5 s10 cap red, cured on main by #4209 (merged `d30c3c1c`). Carry: dismissed: inherited from main, cured by #4209. `tests / nightly-status` grades main. Carry: dismissed: main's nightly, not this PR's tree

- At `7b478413`: no CI run yet. `tests / nightly-status`: main's known red (#4183), not in the owed set (`merge_train.py owed-reds`); not owed. Carry: dismissed: main's nightly, owned by #4183
- At `b94598f6` (run in progress at the handoff): `tests / nightly-status` failure (job 148719129835), as above; `gate` and `sweep-self` cancelled by the head moving, not owed.

Earlier heads:

- `tests / fast (3.14, 4/4)` (run 48301505011, job 148296242328) at `3f7ebee5`: `FAILED node tests/card.mjs`, the key-for-key check missing the three keys main added; repaired in `ce5862e086`. Cheaper detector: none before the merge: the branch's own tree passed `tests/card.mjs`, and the keys existed only on main, so the red appears only on the merged tree CI builds; the state is (d), main moved under the branch. Carry: dismissed: the merged-tree CI run is the cheapest detector of a semantic conflict with main
- `gate` (job 148296576950): `FAIL run(s) [48301505011] at this head are still being judged`, the aggregate of the red above; it clears with it. `tests / nightly-status` (job 148295378056): not in the owed set (`merge_train.py owed-reds`); not owed.
- `tests / fast (3.14, 2/4)` (run 48229171746, job 148067584290): `tests/comment_ratchet.py` refused `tests/features_surface.py: long units 0 -> 1`, a comment sentence over 40 words this branch added; repaired in `34891d924e`. Cheaper detector: `python3 tests/comment_ratchet.py` runs locally in seconds and the scoped gate selects it for a `tests/` diff; it existed and was not run before the push (state b), so no countermeasure is built. Carry: dismissed: the existing local check covers it
- `tests / fast (3.14, 3/4)` (job 148067584327): `dev/audit/rounds/round4/D6/claims.py` read C113 false against README's new six-language sentence; repaired in `34891d924e` by re-truthing the harness's documented list. Cheaper detector: the harness itself, which runs locally under a minute; a doc edit naming a measured fact did not select it (state b, the harness existed). No countermeasure built. Carry: dismissed: the harness existed and runs locally
- `governance / instrument-self-tests` (job 148059651449): not in the owed set, answered because the diff's scope selects it (defect-root-cause.md): repaired in `67da2bb937` and `dc7b175f96`; figures above.
- `gate` (job 148064739801): still being judged at the run; not owed. `nightly-status` (job 148059651322): main's nightly, repaired in #4183; not owed.

## Forward-carry

none

## Friction

- fixer: contradiction: the standing brief names commit identity `tvofi`, the seat fire `hpo-fixer`; commits use `hpo-fixer`, the seat-level line. Carry: dismissed: dispatch text, no tree change owed
- fixer: unclear: the brief said change nothing beyond `tests/features_surface.py`; the merged tree failed this PR's own language checks, so the semantic-merge commit carries main's new text into fi/nb/da (its own commit, for the delta reviewer). Carry: dismissed: semantic merge, reviewed in this delta
gate-scoping: cost: `tests/closures.json` entries for the three new catalogues were added by hand beside `sv.json`, not re-derived (a full re-derivation is Linux-only and slow); closures-autofix re-derives on the pull request. Carry: dismissed: closures-autofix owns the re-derivation

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none




