Round 12 Wave 1 group `R12-SEAM-card-visual` (approved shape `ADR-R12-012`), fixing 7 D4/P9 visual, token, keyboard, and editor-helper findings in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` and closing class roll-up #4741 (`R12-P9`).

Closes #4414
Closes #4415
Closes #4419
Closes #4420
Closes #4421
Closes #4427
Closes #4429
Closes #4741

Changes:
- `#4414` (`D4-k3-1`): `ManualPlan.laneSpecs()` paints `dhw_slots` and `space_slots` through `seriesPaint()` instead of literals `#e0544e` and `#4a90e2`. Added `CARD_TOKENS["--hpo-wood"]` (`{ light: "#7a4510", dark: "#c08a50" }`) and set `WOOD_LANE_COLOR = "var(--hpo-wood, #7a4510)"`. All 6 `(lane, theme)` groups at `fill-opacity: 0.85` clear 3:1 against `--hpo-plot` (min `3.45:1` light, `3.74:1` dark).
- `#4415` (`D4-k3-2`): rewrote `SCENARIO_SAVINGS_CSS` on `--hpo-*` tokens (`--hpo-divider`, `--hpo-radius-pill`, `--hpo-radius-s`, `--hpo-text-xs`, `--hpo-accent`/`--hpo-plot` matching `.boost-pill.busy` for `.active` at `5.79:1` light and `7.34:1` dark, and `--hpo-warn-bg`/`--hpo-ink` for `.savings-scenario-banner`). Added shared `isDarkMode(hass)` beside `themeFallbacks()` and reused it across all 6 `darkMode` reads including both `SCENARIO_SAVINGS_CSS` injections in `_savingsPageHtml()`.
- `#4419` (`D4-k1-1`): raised `VALUE_LABEL_CLEAR_EM` from `0.8` to `1.25` in `valueAxis` so adjacent tick label text boxes stay apart.
- `#4420` (`D4-k1-2`): raised `SETUP_CHIP_H` from `30` to `34`, `SETUP_CHIP_LINE` from `12` to `14`, and the page-name baseline from `yTop + 25` to `yTop + 27`, separating both the Configure/page-name pair and wrapped page-name lines by `14` units (`1.27 em` at `11 px`).
- `#4421` (`D4-k1-3`): added `readingOrderBoxes(boxes)` (grouping boxes into horizontal 40-unit rows sorted left to right) and in editing mode split painted pipes and hit bands (`.layout-pipe-paint`, `.layout-pipe-hit`, kept underneath all boxes) from focusable `.setup-pipe` stops (emitted after their earlier endpoint's row, `stroke: transparent; pointer-events: none` until `:focus-visible`). Keeps pipes visually behind boxes, boxes winning pointer overlap, keyboard pipe removal intact, and zero positive `tabindex`.
- `#4427` (`D4-k2-C3`): added `editor.<field>_help` for all 13 TERM-matching fields (`solar_entity`, `hours`, `currency`, `price`, `dhw_slots`, `actioned`, `outdoor`, `dhw_temp`, `house_temp`, `solar`, `heat_space`, `heat_dhw`, `heat_source`) in all 6 `STRINGS` tables (`en`, `sv`, `de`, `fi`, `nb`, `da`), stating `1-168 h` for `hours` and fallback-only semantics for `currency`, and wired `this._form.computeHelper` without emitting raw keys.
- `#4429` (`D4-k3-3`, `D4-k3-4`): added `"--hpo-text-xl": "28px"` to `CARD_SCALE_TOKENS` and `DIALOG_SCALED_TOKENS`; replaced literal `12px`/`2em` sizes in `RECEIPT_CSS`, `ASSISTANT_CSS`, and `SCENARIO_SAVINGS_CSS` with `--hpo-text-xl`/`--hpo-text-xs`; added `font-size: var(--hpo-text-base, 14px)` to `.empty`; added `font-family: inherit` to `.setup-assistant .asst-btn`.
- `tests/card_drift.mjs`: passed `maxBuffer: 64 << 20` in `showAt()` (matching `tests/card_browser.mjs`) because `heatpump-optimizer-card.js` crossed Node's 1 MiB default buffer at `8178ae9f36` (`1,114,050` bytes vs `1,037,030` bytes at `f7c25200b3`), causing `git show` to return `ENOBUFS` and report the base file missing.
- `tests/golden/card_claimed_drift.txt`: claimed the 49 moved states (`editor_schema` identical).
- `tests/card.mjs`: added 15 checks covering all 7 issues and updated 4 assertions for the retired literal lane colours, shared `.setup-pipe.coil-pipe, .layout-pipe-paint.coil-pipe` CSS rule, sorted pipe/hit-twin edge sets, and split invalid-pipe paint check.
- Screenshots under `docs/img/card/` are left untouched for the TEXT group per `ADR-R12-012`.

Alternatives considered:
- `#4415`: using `--hpo-crit-fill` for `.savings-scenario-chip.active` passed contrast (`6.54:1`) but borrows the error role for a neutral toggle; reusing `.boost-pill.busy`'s `--hpo-accent`/`--hpo-plot` pair matches the card's existing active control convention and avoids adding a new token.
- `#4421`: `tabindex="-1"` on pipes drops keyboard pipe removal, positive `tabindex` fails `tests/card_browser.mjs` (`R8 D4-01`), and column-major order still jumped up across column boundaries when a pipe touched the next column's left edge; row-major reading order with split paint/focus pipes satisfies both painting order and keyboard order.
- `#4415` / `archscore`: first draft duplicated `darkMode` reads and row-sort tokens (`card_clone_copies 100 -> 103`, `dS -0.0422 WORSENS`); extracting `isDarkMode(hass)` and `readingOrderBoxes(boxes)` returned `archscore` to `dS +0.0000 NULL`.

## Head

`8e8b6c7a3add3a46ba4126616749050661aa0e40` (base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, verified `date -u` 2026-12-21T17:33:14Z).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --list --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD` emitted 0 Python mutants (no added `.py` lines; production changes are in `.js`). Hand-mutated all 16 predicates/tokens individually against the R12 `tests/card.mjs` block:

- `KILLED` `#4414` `laneSpecs` dhw literal (`#e0544e`): `laneSpecs reuse seriesPaint tokens`
- `KILLED` `#4414` `WOOD_LANE_COLOR` literal (`#7a4510`): `WOOD_LANE_COLOR uses CARD_TOKENS --hpo-wood`
- `KILLED` `#4414` dark `--hpo-wood` set to `#7a4510`: `all lane slots at 0.85 opacity clear 3:1` (`wood|dark:1.91`)
- `KILLED` `#4415` active chip reverted to `--primary-color`/`#fff`: `SCENARIO_SAVINGS_CSS uses --hpo-* tokens`
- `KILLED` `#4415` banner reverted to `rgba(255,152,0,0.12)`: `SCENARIO_SAVINGS_CSS uses --hpo-* tokens`
- `KILLED` `#4415` `emptyBanner` dropped `themeFallbacks`: `_savingsPageHtml themes SCENARIO_SAVINGS_CSS fallbacks for dark mode`
- `KILLED` `#4415` `scenStyle` dropped `themeFallbacks`: `_savingsPageHtml themes SCENARIO_SAVINGS_CSS fallbacks for dark mode`
- `KILLED` `#4419` `VALUE_LABEL_CLEAR_EM` reverted to `0.8`: `VALUE_LABEL_CLEAR_EM is at least 1.25 em`
- `KILLED` `#4420` `SETUP_CHIP_LINE` reverted to `12`: `SETUP_CHIP_LINE >= 14 and SETUP_CHIP_H >= 34`
- `KILLED` `#4420` chip page baseline reverted to `yTop + 25`: `rendered setup-chip-page clears setup-chip-label`
- `KILLED` `#4421` `emitBoxes` reverted to `boxes`: `layout editor emits paint/hit pipes under boxes`
- `KILLED` `#4427` `computeHelper` detached: `card editor computeHelper answers every TERM field`
- `KILLED` `#4429` `--hpo-text-xl` dropped from `DIALOG_SCALED_TOKENS`: `CARD_SCALE_TOKENS and DIALOG_SCALED_TOKENS define --hpo-text-xl`
- `KILLED` `#4429` `.receipt-total` reverted to `2em`: `RECEIPT_CSS, ASSISTANT_CSS, SCENARIO_SAVINGS_CSS use type tokens`
- `KILLED` `#4429` `.empty` dropped `font-size`: `.empty in cardStyleBlock sizes from var(--hpo-text-base, 14px)`
- `KILLED` `#4429` `.asst-btn` dropped `font-family: inherit`: `.setup-assistant .asst-btn sets font-family: inherit`

## Null control

All 7 issues were re-verified on the unmodified baseline `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` using the finder harnesses from `r12pre/find/D4-k1`, `r12pre/find/D4-k2`, and `r12pre/find/D4-k3`, and the 15 new `tests/card.mjs` checks all failed (`15 R12 CHECK(S) FAILED`) on the unmodified card before any production edit:

- `#4414` (`m3_look.mjs`, `--states live_default,live_default_expanded,draft_menu_open,x_wood_lane_expanded`): baseline `series_split=4`, `lane_marks_below_3=2 lane_groups=6` (`space_slots|light 2.70`, `wood|dark 1.91`); fixed `series_split=0`, `lane_marks_below_3=0 lane_groups=6` (`dhw_slots|dark 4.16`, `dhw_slots|light 3.72`, `space_slots|dark 3.74`, `space_slots|light 3.45`, `wood|dark 4.47`, `wood|light 5.38`).
- `#4415` (`m3_look.mjs`, `--states x_savings_scenario --vps 375x812,1280x800`): baseline `chip_active_cells=4 chip_active_below_4_5=4 chip_active_min_ratio=2.63`; fixed `chip_active_cells=4 chip_active_below_4_5=0 chip_active_min_ratio=5.79` (light `5.79`, dark `7.34`), banner light `rgb(251, 241, 222)` on `rgb(33, 33, 33)`, dark `rgb(53, 44, 26)` on `rgb(225, 225, 225)`.
- `#4419` (`m1_card.mjs`, `--langs en --views 375x812,768x1024 --themes light --modes default --hover-max 0`): baseline `p1=238 cells_with_p1=41` (`232` value-axis, `6` setup-chip); fixed `p1=0 cells_with_p1=0`.
- `#4420` (`m1_card.mjs`, 6 setup states x `en,de` x `375x812,768x1024,1280x800`): baseline `p1=12 cells_with_p1=12`; fixed `p1=0 cells_with_p1=0`.
- `#4421` (`m1_card.mjs`, `layout_editing_tidy,layout_editing_dragged` x `en,de` x `375x812,768x1024,1280x800`): baseline `outOfOrder=21 cells_with_outOfOrder=12 unreached=0`; fixed `outOfOrder=0 cells_with_outOfOrder=0 unreached=0 noRing=0`.
- `#4427` (`card_config.mjs`): baseline `editor_fields=23 editor_fields_term=13 editor_fields_term_no_helper=13 editor_label_raw_keys=0 editor_label_english_fallback=0`; fixed `editor_fields_term_no_helper=0` (`editor_label_raw_keys=0`, `editor_label_english_fallback=0`, `editor_roundtrip_rejects=0`).
- `#4429` (`m3_look.mjs`, `D4-k3-3` 8 states x `1920x1080,1280x800` and `D4-k3-4` 2 states): baseline `offscale_font_selectors=7 text_runs=856` and `font_family_off_selectors=3`; fixed `offscale_font_selectors=0 text_runs=856` and `font_family_off_selectors=0`.
- Retired literal lane-colour sweep null control: `git show 8178ae9f363ace2c6a66a59ee2322d0c08012cb7:custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js | rg -c '#e0544e|#4a90e2|"#7a4510"'` returned `3`; at head only `CARD_TOKENS["--hpo-wood"]` defines `#7a4510` (`1`).

## Figures

- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +0.0000 NULL`
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (all 21 metrics within budget)
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`
- `python3 tests/closure.py select --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `MODE: SCOPED -- 11 script(s) run, 33 scoped out.`
- `node tests/card.mjs`: `ALL CARD CHECKS PASSED` (note: final 9-line `emptyBanner` test addition verified with the standalone R12 check runner, 15/15 ok and 16/16 mutants killed)
- `node tests/card_drift.mjs origin/main`: `card_drift: 49 state(s) moved and claimed, 1 identical`
- `node tests/card_browser.mjs`: `ALL BROWSER CHECKS PASSED` (full P9 grid, C4 contrast, R8 D4-01 Tab order)
- `python3 tests/arch_score_head.py`: passed
- `python3 tests/deployment_shape.py`: `ALL DEPLOYMENT SHAPE CHECKS PASSED`
- `python3 tests/doc_claims.py`: `ALL 476 checks PASSED`
- `python3 tests/env_drift.py --check`: `NO UNCLAIMED DRIFT: 5 scenario(s) checked against --check`; `NO STALE FIXTURE`
- `R12-P9` (`#4741`) class sweep (`ADR-R12-029`, no `tools/audit/classes/p9*.py` enumerator):
  - `SCENARIO_SAVINGS_CSS`, `ASSISTANT_CSS`, `RECEIPT_CSS` non-token colour literals: `0`, `0`, `0`
  - Remaining literal `font-size` rules in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`: 7 intentional SVG setup/process diagram tier rules (`.pv-title`, `.pv-cap`, `.setup-title`, `.setup-slot`, `.setup-slot.lead`, `.setup-chip-label`, `.setup-chip-page`, pinned by `tests/card.mjs`) plus 2 inherited `1em` headings (`.receipt-h`, `.setup-assistant .asst-head`); `0` HTML literal `px` or off-scale `em` sizes.
  - Remaining literal lane colour hexes outside `CARD_TOKENS`: `0`.
  - `node tests/card_browser.mjs` P9 grid: `0` failures.
  - `valueAxis(` call sites: `1`, `SETUP_CHIP_*` `chip(` call sites: `1`, `editor.*_help` coverage: `13/13` TERM fields x `6/6` languages.

## Red checks

- `tests/entities.py` hit the 10-minute command timeout while queued behind `env_drift.py` (no Python files or new tracked files were touched); left for CI's scoped gate alongside `tests/features.py`, `tests/golden.py`, and `tests/harness_headers.py`.
- `tests/card_drift.mjs` initially failed with `ENOBUFS` on `origin/main` because `heatpump-optimizer-card.js` reached `1,114,050` bytes at v11.0.0 (`8178ae9f36`), exceeding Node's 1 MiB default `maxBuffer`; fixed in this PR with `maxBuffer: 64 << 20` (matching `tests/card_browser.mjs`).

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
