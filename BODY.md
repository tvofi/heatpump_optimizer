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

## Head

98ef429797efe8d15acd5836c288e05148baee7f, merge base a181b4980afbc8872e431c4f27b75932fdfd3599 (origin/main, Merge #4014), measured 2026-12-05 UTC.

## Mutation proof

`mutant_run.py` draws only `.py` lines, so the diff's JS lines are mutated by hand, by spec (evidence/r11-d12-card-buffer-label/mutants.json, sha1 33fc7eed17), with the killing check narrowed to the matrix check's own FAIL line, so a mutant counts as killed only for the reason the fix states: `python3 tools/audit/seat/mutant_run.py --probe --diff a181b4980a...HEAD --spec mutants.json --cmd "sh -c '! node \"\$0\" <plandata> 2>&1 | grep -q \"^  FAIL  every row of the buffer matrix\"' tests/card.mjs"`:

- `PROOF LINE_REVERT_bufTitle: killed by tests/card.mjs, which the diff changed; green on the head and on an inert edit` (`bufTitle = tankTitle`, the fix reverted)
- `PROOF PREDICATE_NEGATE: killed by tests/card.mjs, which the diff changed; green on the head and on an inert edit` (`!buf.is_store`)
- `PROOF BOX_TITLE_REVERT: killed by tests/card.mjs, which the diff changed; green on the head and on an inert edit` (the box drawn with `tankTitle`)
- `PROOF EN_STRING_DROP: killed by tests/card.mjs, which the diff changed; green on the head and on an inert edit` (the en string removed)

Each also prints `ADVISORY ... rule C`, because the instrument's added-line set is read from the `.py` diff only (`_hunks`'s `-- "*.py"`), not because the mutants miss the added lines. Output: evidence/r11-d12-card-buffer-label/mutation_probe.out (sha1 e9277eb39c).

Failing test first: tests/card.mjs at this head run against the merge base's card reads `1 CARD CHECK(S) FAILED`, the new matrix check alone, failing on the `title` arm in each of the 17 non-store rows and on no other arm or row; at the head `ok    every row of the buffer matrix draws its role (26 rows)`, exit 0.

## Null control

evidence/r11-d12-card-buffer-label/null_control.sh (sha1 8f75e1353a, on refs/heads/handoff-wip/r11-d12-card-buffer-label-body at 3fbfffd522, not in the code tree) renders the setup page for each matrix row under the card at the merge base and at the head and compares a sha256 prefix of the rendered text per row: `store rows: IDENTICAL (9)`; its own control, `non-store rows differing: 17 of 17`, shows the hash reads the change. Output: null_control.out (sha1 267272390b). No golden fixture reads the card's setup page (`grep -rln "Buffer tank (\|too small to store" tests/` printed nothing at the base), so no claim file moves.

## Figures

- scope: `python3 tests/closure.py select --diff a181b4980afbc8872e431c4f27b75932fdfd3599`: `MODE: SCOPED -- 9 script(s) run, 31 scoped out`
- scoped scripts at the head, `PYTHONPATH=tests/hastub`: each exit 0: tests/arch_score_head.py `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`, tests/deployment_shape.py `ALL DEPLOYMENT SHAPE CHECKS PASSED`, tests/doc_claims.py `ALL 449 checks PASSED`, tests/entities.py `ALL 2896 ENTITY CHECKS PASSED`, tests/features.py `ALL 6461 FEATURE CHECKS PASSED`, tests/harness_headers.py `ALL 112 HARNESS HEADER CHECKS PASSED`, tests/plan_view.py `plan reason codes, price provenance and slot energy OK`, tests/card.mjs exit 0 with the new matrix check `ok`, `node tests/card_drift.mjs` `card_drift: identical in all 50 states`
- `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers node tests/card_browser.mjs` (the card is `GRID_SURFACE`): `P9 grid MODE: FULL (HPO_BROWSER_SCOPE=full)`, `ALL BROWSER CHECKS PASSED`, exit 0
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED
- Architecture score: dS +0.0000 NULL: `python3 tools/audit/archscore/score.py --diff a181b4980afbc8872e431c4f27b75932fdfd3599`
- class seams, the places a buffer node is named as a tank: `git grep -n -i '"[^"]*buffer tank[^"]*"' -- custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js custom_components/heatpump_optimizer/topology.py` (comment lines dropped), six seams, each against its disposition:
  - card.js `setup.box_buffer_tank`, the diagram box title: closed in this diff (drawn only where `is_store`)
  - card.js `setup.dhw_combi_caption`: already guarded, a combi store requires `buffer_is_store`
  - topology.py `render_text_summary`'s "Buffer tank: V L" line (the setup text summary): the same gap on another surface, carried below
  - card.js `places.buffer_tank` (the layout editor's place label): carried below
  - card.js `health.input_buffer_tank_temp_entity` and topology.py's `CONF_BUFFER_TANK_TEMP_ENTITY` slot label "Buffer tank temperature" (with its sv and de rows): a sensor's name on a plant whose loop water it reads; carried below

## Red checks

none

## Forward-carry

- The new en/sv/de key `setup.box_system_water` needs a row in every language R11-OWNER-LANGUAGES adds; the card's translation-parity check refuses a language missing it. Carry: R11-OWNER-LANGUAGES
- The buffer node is still named as a tank where `is_store` is false in `render_text_summary`'s tank line (topology.py), the layout editor's `places.buffer_tank` label and the buffer-temperature slot label; the D12 rule this PR applies (title by modelled role, gated on the published `buffer.is_store`) extends to each. Carry: R11-SEAM-product-text

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
