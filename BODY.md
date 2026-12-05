R11-D12-card-buffer-label, survey gap G6 (dev/audit/rounds/round11/D12-survey/SURVEY.md at 645103d828, branch survey/r11-d12-generalization). The setup diagram in `setupSvgHtml` titled the buffer node "Buffer tank (V L)" (or "Heat pump tank" under the two-tank layout) on every install, including a plant with no buffer, which the model carries as 35 L of loop water with `buffer.is_store` false. Where `is_store` is false the box is now titled by its modelled role, "System water (V L)" (sv "Systemvatten", de "Systemwasser", key `setup.box_system_water`), and keeps the caption the valve axis already picks ("too small to store" with a valve, the no-valve caption without one). A store install's diagram text is unchanged. Re-measured at this merge base: the brief's figure stands, every non-store row titled as a tank (17 of 17, `## Null control`).

The gate is the published flag, not a volume threshold in the card: `ThermalParameters.buffer_is_store` (a throttling valve and at least `BUFFER_STORE_MIN_VOLUME`) is the model's own rule, so the drawing cannot disagree with what the optimizer plans around. Rejected: hiding the box (the pump-to-buffer edge and the buffer slots still attach to `buffer_tank`, so the pipes and the temperature slot would lose their node), and a card-side volume test (a second copy of the model's rule). The wood, hot-water and lower-zone boxes, already gated, are the pattern followed.

Combination matrix (D12 axes this change reaches), every row driven by the new check "every row of the buffer matrix draws its role (26 rows)" in tests/card.mjs, which asserts per row the title, the caption, and that the wood, hot-water and lower-zone boxes appear exactly when configured:

| buffer | mixing valve | wood | DHW | lower zone | layout | rows | title | caption |
|---|---|---|---|---|---|---|---|---|
| store (750 L) | manual | on/off | on/off | on/off | single tank | 8 | Buffer tank (750 L) | stores up to 70 °C |
| not a store (35 L) | manual | on/off | on/off | on/off | single tank | 8 | System water (35 L) | too small to store |
| not a store (35 L) | none | on/off | on/off | on/off | single tank | 8 | System water (35 L) | no mixing valve: delivery is not throttled |
| store | manual | on | on | on | two-tank | 1 | Heat pump tank (750 L) | stores up to 70 °C |
| not a store | manual | on | on | on | two-tank | 1 | System water (35 L) | too small to store |
| store | none | - | - | - | - | 0 | unreachable: `buffer_is_store` requires a throttling valve | |

Axes not reached: secondary heat other than wood, control surface, optional sensors, emitters and cooling do not enter `setupSvgHtml`'s buffer box (its title reads only `buffer.is_store`, `buffer.volume_l` and `two_tank_modelled`; its caption only `valve_mode`, `buffer.is_store` and `buffer.max_temp`). A combi hot-water store needs `buffer_is_store`, so the combi caption "made in the buffer tank" never sits beside a System water box.

## Carry 0

Carry 0 of this group (roster `handoff/audit-r11-roster`, appended 2026-12-05T14:20Z): D12 survey pass 2 gap P2-G4, from `handoff-body/r11-d12-survey-p2` at 3a1d949694. The zone boxes of the setup diagram were typed by position (`SETUP_PLACE_TYPE`: the upper zone, or the single-zone house, a radiator circuit; the lower zone a slab, titled "Lower floor (slab)"), while `presets.derive` builds the slab store from the configured emitter answer. `describe_setup` now publishes `zone_emitters` (`topology._zone_emitters`): each drawn zone's answer, by place; the single-zone house (drawn at `upper_zone`) is the lower answer, the one `derive` models the emitter loop from in both zone modes; an answer not given, or not one of `presets.EMITTERS`, is null, and with no answer at all the field is not published, so an install that never answered describes itself exactly as before. The card types the box from it (`SETUP_EMITTER_TYPE`) and titles a radiator lower floor "Lower floor (radiators)" (sv "Nedervåning (radiatorer)", de "Untergeschoss (Heizkörper)", key `setup.box_lower_floor_radiators`); with no answer it falls back to the positional type and title.

Placement: the house-is-the-lower-answer rule is the model's (`presets.derive`), so the published field is pinned against `derive`'s own slab mass in `tests/features_model.py` (the seam the `features_freeze.py` freeze names as the block's home; `tests/features.py` is frozen) ("the single-zone house is drawn from the answer the model reads"), not restated. Rejected: deriving the type in the card from the config keys (the card does not read the entry; a second copy of the house rule), publishing the answers unmapped (the card would need the house rule to place them), and publishing the field with nulls on every install (it moved the five coordinator goldens that carry `setup_topology`, `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal`, `coord_two_zone`, as `env_drift.py --all` reported at the first commit, `5 UNCLAIMED DRIFT(S)`: the owner's null control requires those byte-identical, so the second commit publishes only where an answer exists).

The options flow: stored at its default, an emitter answer is no longer its absence (the description publishes it), so `config_flow._ABSENT_IS_NOT_DEFAULT` lists both answers, as `tests/config_flow_steps.py`'s proven-set check derives (`_ABSENT_FALLBACKS is exactly the proven set` failed at 79e31216bc with the two keys "unproven but listed"). Consequence: an untouched save of the Building type and emitters page on an install that never answered now stores the two answers the page shows, and reloads; that test's expected-reload derivation now reads the questionnaire's posted keys from its builder (`_dynamic_keys`), and lists that page. The picture then follows the answers the page showed. `module_excess_loc` (config_flow.py is over its cap) is held flat by rewording the registry's comment in its own lines.

Combination matrix (D12 axes this change reaches: zones and each zone's emitter answer). Card rows driven by "every row of the zone emitter matrix types its box (12 rows)" in tests/card.mjs, asserting per row each zone box's accessible name, its title and the type its disc draws ("House, underfloor slab circuit"); publishing rows driven by "zone emitters: every row of the matrix publishes each drawn zone's answer (32 rows)" in tests/features_model.py (zones x upper x lower over floor, radiators, not given, and an invalid "steam"; a row with no valid answer must publish no field):

| zones | upper answer | lower answer | house / upper box | lower box |
|---|---|---|---|---|
| one | any | floor | House, slab | none |
| one | any | radiators | House, radiator | none |
| one | any | not given or invalid | House, radiator (positional) | none |
| two | floor | floor / radiators / not given | Upper floor, slab | Lower floor (slab), slab / Lower floor (radiators), radiator / Lower floor (slab), slab |
| two | radiators | floor / radiators / not given | Upper floor, radiator | as above |
| two | not given or invalid | floor / radiators / not given | Upper floor, radiator (positional) | as above |

Axes not reached: the buffer, secondary heat, valve, DHW, control surface, optional sensors and cooling do not enter the zone box's type or title (`setupSvgHtml` reads only `zone_emitters`, `two_zone` and the place); G6's matrix above already crosses the buffer with the lower-zone box, and runs with no `zone_emitters`, the positional picture.

## Head

e80285823c7c7652e7fea9f06e3999740bdc0bda, the pull request's head: two commits over the handed-off 6c100b9d67563b66e7f51972a505764eec1091b8, c70efa3b15 (`record: the delivery row for #4116`) and e80285823c (`ci: pin killed mutants`, mutation-autofix, which adds the five `tests/mutation_ledger/killed_by/topology.py/` entries for the sites under `## Unpinned sites` and nothing else); neither changes code or a test. The evidence below was measured at 6c100b9d67, merge base a181b4980afbc8872e431c4f27b75932fdfd3599 (origin/main, Merge #4014), 2026-12-05 UTC. G6 is 98ef429797 (the previous seat's head, unchanged); Carry 0 is the four commits on top of it.

## Mutation proof

The JS lines are mutated by spec (`mutant_run.py` draws only `.py` lines), each killing check narrowed to its matrix check's own FAIL line, so a mutant counts as killed only for the reason the fix states. Card command: `python3 tools/audit/seat/mutant_run.py --probe --diff a181b4980a...HEAD --spec <spec> --cmd "sh -c '! node \"\$0\" <plandata> 2>&1 | grep -q \"^  FAIL  <check>\"' tests/card.mjs"`.

Carry 0, card, at the head (spec mutants_card.json, sha1 7e8d5ea331, check "every row of the zone emitter matrix"):

- `PROOF EMITTER_TYPE_REVERT: killed by tests/card.mjs, which the diff changed; green on the head and on an inert edit` (the box typed by `SETUP_PLACE_TYPE` alone, the fix reverted)
- `PROOF EMITTER_MAP_SWAP: killed by tests/card.mjs, which the diff changed; green on the head and on an inert edit` (floor and radiators swapped in `SETUP_EMITTER_TYPE`)
- `PROOF LOWER_TITLE_REVERT: killed by tests/card.mjs, which the diff changed; green on the head and on an inert edit` (the lower title always "(slab)")
- `PROOF EN_TITLE_DROP: killed by tests/card.mjs, which the diff changed; green on the head and on an inert edit` (the en string removed)

Carry 0, topology.py and config_flow.py, at 72a8917f05 (the one later commit changes tests/card.mjs alone), every mutant `mutant_run.py --list --diff a181b4980a...HEAD` draws (13, two `LINE_REVERT`s included) plus three by spec (mutants_py.json, sha1 278a11cc5f). Killing check for topology.py, the model seam script alone: `--cmd "sh -c 'python3 \"\$0\" 2>&1 | grep -q \"^ALL [0-9]* FEATURE CHECKS (MODEL SEAM) PASSED\"' tests/features_model.py"`; for config_flow.py, the proven-set check's own FAIL line: `--cmd "sh -c '! python3 \"\$0\" 2>&1 | grep -q \"^  FAIL _ABSENT_FALLBACKS is exactly the proven set\"' tests/config_flow_steps.py"`:

- topology.py, against the model seam script: `PROOF custom_components/heatpump_optimizer/topology.py:705 LINE_REVERT` (`setup = {` back to `return {`, so the field is never added), and `:705 STMT_DEL`, `:602 RETURN_DEL`, `:604 GUARD_OFF`, `:609 RETURN_DEL`, `:750 GUARD_OFF` (the publish guard), `:752 RETURN_DEL`, `:601 STMT_DEL`, `:605 STMT_DEL`, `:749 STMT_DEL`, `:751 STMT_DEL` (the publish itself): each `killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- by spec, the same check: `PROOF HOUSE_FROM_UPPER` (the single-zone house read from the upper answer), `PROOF ALWAYS_PUBLISH` (`if any(...)` to `if True:`, the null control's guard), `PROOF UNVALIDATED_ANSWER` (an answer outside `EMITTERS` published as given): each `killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- config_flow.py: `PROOF custom_components/heatpump_optimizer/config_flow.py:2521 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit` (the two answers unregistered, the fix reverted). `:2516 STMT_DEL` (the whole frozenset deleted) reads `SURVIVED` under the FAIL-line check, because the module then fails to import and prints no FAIL line; against the script's exit code (`--cmd "python3 tests/config_flow_steps.py"`): `PROOF custom_components/heatpump_optimizer/config_flow.py:2516 STMT_DEL: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`

G6, re-run at 79e31216bc (the card and the buffer matrix check unchanged since; spec mutants_g6.json, sha1 ad19abb94b, check "every row of the buffer matrix"): `PROOF LINE_REVERT_bufTitle`, `PROOF PREDICATE_NEGATE`, `PROOF EN_STRING_DROP`, each `killed by tests/card.mjs, which the diff changed; green on the head and on an inert edit`.

Each card mutant also prints `ADVISORY ... rule C`, because the instrument reads its added-line set from the `.py` diff only.

Failing test first: at 98ef429797 (G6's head, before Carry 0) tests/card.mjs with the new checks reads `1 CARD CHECK(S) FAILED`, the zone emitter matrix alone, failing on the 6 rows whose answer differs from the positional type and on none of the other 6; tests/features_model.py with the new block, run against 98ef429797's topology.py, prints `FAIL zone emitters: every row of the matrix publishes each drawn zone's answer (32 rows)` (every answered row published nothing) and then stops on `TypeError: 'NoneType' object is not subscriptable` in the house check, the field being absent. At the head both pass. `cloud-setup.sh --kernels python3 tests/features_model.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.

## Unpinned sites

The five sites `tools/pr/ci_predict.py --base a181b4980a --only mutation` lists, each with a value check that kills it at this head (the `PROOF` lines above, killing check tests/features_model.py's zone-emitter block); pinned by `mutation-autofix` at e80285823c (four by tests/features_model.py, `_zone_emitters RETURN_DEL` by tests/env_drift.py, as its ledger entry records):

- `custom_components/heatpump_optimizer/topology.py:602 RETURN_DEL`: value check, the 32-row publishing matrix (`PROOF` above)
- `custom_components/heatpump_optimizer/topology.py:604 GUARD_OFF`: value check, the matrix's two-zone rows (`PROOF` above)
- `custom_components/heatpump_optimizer/topology.py:609 RETURN_DEL`: value check, the single-zone rows and the house check (`PROOF` above)
- `custom_components/heatpump_optimizer/topology.py:750 GUARD_OFF`: value check, every answered row (`PROOF` above)
- `custom_components/heatpump_optimizer/topology.py:752 RETURN_DEL`: value check, every row (`PROOF` above)

## Null control

Carry 0: emitter_null_topo.py (sha1 1eacc53dec) writes `describe_setup` for the six survey cells plus a one- and a two-zone install with no emitter answer, at 98ef429797 and at the head; emitter_null_card.mjs (sha1 8fc028f3d9) renders each under that tree's card and prints a sha256 prefix of the setup page. The description (`describe_setup`'s output compared as JSON) is the same at both ends for the two unconfigured installs and differs for all six answered cells. The rendered page is the same at both ends: one zone unconfigured, one zone radiators, two zone unconfigured, two zone upper radiators / lower floor (the shipped answers): 4 of 4. Differing: one zone floor, two zone floor/floor, floor/radiators, radiators/radiators: 4 of 4, exactly the cells the survey harness counts a mismatch in, which shows the hash reads the change.

G6 (the previous seat's, its diff unchanged at this head): store rows render byte-identical, `store rows: IDENTICAL (9)`, control `non-store rows differing: 17 of 17`.

No golden fixture reads the card's setup page or `setup_topology`'s zone fields; `GOLDEN_MODE=drift` in the scoped gate below; no claim file moves.

## Figures

- the finder's harness, survey `emitter_topo.py` (sha1 f98e685a87) and `emitter_card.mjs` (sha1 ded5e26fa5), extracted byte for byte from `handoff-body/r11-d12-survey-p2` at 3a1d949694 Appendix A: at 98ef429797 `RESULT badge_mismatch_total=5` (the survey's figure, re-measured); at the head `RESULT badge_mismatch_total=0`, every cell `badge_mismatch=0`, the null-control cell (two zone, radiators / floor) 0 at both ends
- scope: `python3 tests/closure.py select --diff a181b4980afbc8872e431c4f27b75932fdfd3599`: `MODE: SCOPED -- 30 script(s) run, 10 scoped out`
- the first commit's run of the same gate read `5 UNCLAIMED DRIFT(S)` (the five coordinator goldens, `setup_topology.zone_emitters: present on one side only`), and the second's `5 of 2896 ENTITY CHECKS FAILED` (the features freeze, `tests/features.py` above its recorded `lines`), `_ABSENT_FALLBACKS is exactly the proven set` and a comment-ratchet refusal; prepr at 72a8917f05 refused the agreement lane (`UNREGISTERED "data-type=\"([a-z_]+)\"" in tests/card.mjs, tools/audit/harnesses/r10_card_voice_states.mjs`), repaired at 6c100b9d67 by reading the accessible name (`agreement.mjs`: `RESULT divergent=0 unregistered=0`, `AGREEMENT ok`); each is repaired at the head as described above, none reached a pushed pull request
- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=a181b4980a ./tests/run.sh` at 72a8917f05 (the head's only later commit, 6c100b9d67, changes tests/card.mjs alone; `node tests/card.mjs` re-run at the head: `ALL CARD CHECKS PASSED`): `MODE: SCOPED -- 30 script(s) run, 10 scoped out`, `32 TEST SCRIPT(S) PASSED; 9 SCOPED OUT AND NOT RUN`, exit 0 (env_drift.py --all, card.mjs, card_drift.mjs, features.py, features_model.py, config_flow_steps.py, entities.py, doc_claims.py, structure.py and stress.py among them); `python3 tests/structure.py`: STRUCTURE RATCHET PASSED; `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers node tests/card_browser.mjs` (the card is `GRID_SURFACE`): `P9 grid MODE: FULL (HPO_BROWSER_SCOPE=full)`, `ALL BROWSER CHECKS PASSED`, exit 0
- Architecture score: dS +0.0000 NULL: `python3 tools/audit/archscore/score.py --diff a181b4980afbc8872e431c4f27b75932fdfd3599`
- class seams for Carry 0, the places the card or topology names an emitter: `git grep -n -E '"[^"]*\b(slab|radiators?|underfloor)\b[^"]*"' -- custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (comment lines dropped) plus the same words in `topology.py`'s strings, each against its disposition:
  - card `setup.box_lower_floor` "Lower floor (slab)": closed in this diff (drawn only where the lower answer is not radiators)
  - card `SETUP_PLACE_TYPE.upper_zone` / `.lower_zone`: closed, the fallback only where no answer is published
  - card `setup.type_radiator` / `setup.type_slab`: the accessible name of the disc's type, which now follows the answer: closed
  - card `places.slab_shunt` and topology.py's layout catalog strings ("Valve on the radiators, slab fed direct", "Separate slab shunt" and their descriptions, sv and de): name the layout's plumbing; measured: with `lower_floor_emitter=radiators` the valid, selectable layout `valve_upper_direct_slab` is still labelled "Valve on the radiators, slab fed direct" (null control: correct with `floor`); carried below
- class seams for G6: as at 98ef429797 (the previous seat's six, dispositions unchanged; its carries below)

## Red checks

- `tests / mutation` at c70efa3b15: red on the 5 site(s) under `## Unpinned sites`, unpinned when the pull request first ran; mutation-autofix pinned all five at e80285823c (`ci: pin killed mutants`) and `tests / mutation` is green there. Cheaper detector: one exists and ran. prepr's step 6d (`tools/pr/ci_predict.py --only mutation`) listed exactly these five sites before handoff, and `python3 tests/mutation_table.py --pin-killed` run at the handoff head would have written the same five ledger entries before the push, so the check would never have been red; its standing cost is one pin drive per fixer handoff that adds a site, the same drive mutation-autofix already runs in CI, so it moves the cost earlier without adding to it. It was not run because the protocol hands the pin to mutation-autofix (`ci-autofix.md`), which is why the red is answered here and not prevented. The red that reached `gate` was the body's, not the code's: this section named the check `mutation`, the literal prepr's `--fill-red` writes (`tools/pr/prepr.sh` `fill_red`), while `pr-contract`'s red history names it `tests / mutation`, so the substring test in `policy_lint.mjs` could not match; recorded under `## Friction`.

## Forward-carry

- The new en/sv/de key `setup.box_system_water` needs a row in every language R11-OWNER-LANGUAGES adds; the card's translation-parity check refuses a language missing it. Carry: R11-OWNER-LANGUAGES
- The buffer node is still named as a tank where `is_store` is false in `render_text_summary`'s tank line (topology.py), the layout editor's `places.buffer_tank` label and the buffer-temperature slot label; the D12 rule this PR applies (title by modelled role, gated on the published `buffer.is_store`) extends to each. Carry: R11-SEAM-product-text
- The layout catalog's names assume the lower zone is a slab: with `lower_floor_emitter=radiators` (two zones, manual valve, 750 L), `describe_setup`'s catalog still offers the valid, selectable `valve_upper_direct_slab` as "Valve on the radiators, slab fed direct" and `slab_shunt` as "Separate slab shunt" (topology.py's layout labels and descriptions, sv and de); null control: with `floor` the names are right. The rule this PR applies to the zone boxes (name the configured emitter, published as `zone_emitters`) extends to them; re-measure at your merge base. Carry: R11-SEAM-product-text
- The new en/sv/de key `setup.box_lower_floor_radiators` has no carry of its own: the card's translation-parity check refuses a language missing it, as for `setup.box_system_water` above. Carry: dismissed: enforced by the card's translation-parity check, which a new language cannot pass without the key

## Friction

- `defect-root-cause.md`: stale: prepr's `fill_red` (`tools/pr/prepr.sh`, the same at origin/main) writes ``- `mutation` at <sha>`` under `## Red checks`, while `pr-contract`'s red history names the check `tests / mutation`; `policy_lint.mjs` matches by substring, so a body prepr filled passes prepr and is refused by `pr-contract` once the red is in the head's history (#4116 at e80285823c, `gate` run 47560192610). Writing the check's full name in `fill_red` closes it; it is prepr body-check parity with pr-contract. Carry: R11-PREDICT-RESIDUE

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
