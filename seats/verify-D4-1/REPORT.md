# verify-D4-1: nine D4 findings

Harnesses: `vlib.mjs` (shared mount), `v01_setup_rows.mjs`, `v02_v04_locale.mjs`, `v03_gate.sh`, `v7x_layout.mjs 71|72|73|74`, `v75_pixels.mjs`; output in `logs/`. Box: 4 CPU, Chrome for Testing 159 with Playwright 1.63 (the box's own browser; the lane's pinned build 1260 could not be downloaded, its CDN is blocked here), thread_factor 1. Counts and pixels: no timing number is reported.

My first run of `v7x_layout.mjs` lacked a viewport meta tag and laid phones out 980 px wide; those numbers were discarded and the mount fixed.

| id | vote | severity | reproduced | independent |
|---|---|---|---|---|
| D4-s1-01 | weaken | low | 80 of 186 rows cut; --perturb 3; en 0, fi 0; load1 2.50 | dhw config 80/186 open, 1/48 closed; empty config 72/168 open, 1/42 closed; full config 96/247 open, 1/85 closed; German twins 2 rows |
| D4-s1-02 | verify | medium | 1115 (223 x 5), 37 states; ampm_24 313, ampm_12 313; perturbed 100 per language and 0; load1 10.01 | 0 of 56 tile texts and 0 of 145 plan texts (de) change with the profile; dots under a comma profile: 3 tile, 10 plan; AM/PM under 24 h (en): 11 tile, 18 plan |
| D4-s1-03 | verify | low | setup-picker 0, picker_edit_seen 0; --unfold 1 and 1; other driven states 1 and 2 | picker mutant: gate exit 0, 0 states; fixed driver: exit 1, 1 state; control exit 1 |
| D4-s1-04 | verify | low | de_lowered 5; perturbed 0; load1 10.01 | 11 words over seven lines in de; 0 in da, en, fi, nb, sv |
| D4-s1-71 | weaken | medium | 765.8 px past the row, 734.8 px past the dialog (de, 375); 12 rows overflowing; --perturb 0 and 0; first row 0; load1 2.94 | 12 of 12 cut at 375/768; 429 to 699 px at 375; worst share hidden 0.77; unreachable 0.0 px |
| D4-s1-72 | weaken | low | 4 fine, 4 coarse, min 21 px; --perturb 0 and 0; controls 0; load1 2.94 | 4 of 56 (fine), 4 of 55 (touch); 3 fail 2.5.8 spacing |
| D4-s1-73 | weaken | low | 17 cells (11 savings, 6 assistant), max 197 px; --perturb 0; receipt 0; 1280 px 0; load1 3.79 | 14 of 18 cells: 2 of 6 savings, 6 of 6 with scenario, 6 of 6 assistant; max 150 px; unreachable 0.5 px |
| D4-s1-74 | weaken | low | 6 languages, max 100.4 px (fi); --perturb 0 and 0; 1280 px 0; load1 3.51 | 3 of 6 languages; max 73 px (fi); unreachable 0.5 px at most |
| D4-s1-75 | weaken | low | 8 of 8 below 3:1, min 2.74; primaries 0; --perturb 0, min 4.32; load1 3.51 | 8 of 8 painted below 3:1; min 2.75 (dark dhw_temp), 2.97 to 2.99 (house_temp); primaries 4.32 or more; 0 dashed lines without band or zones |

## D4-s1-01: weaken, low

- **Metric:** Setup rows whose drawn name or value differs from its whole string, per household config, folds closed and open, six languages
- **Reproduced (V1):** 80 of 186 rows cut; --perturb 3; en 0, fi 0; load1 2.50
- **Independent (V2):** dhw config 80/186 open, 1/48 closed; empty config 72/168 open, 1/42 closed; full config 96/247 open, 1/85 closed; German twins 2 rows
- **Method:** Box: 4 CPU, Chrome for Testing 159 with Playwright 1.63 (the box's own browser; the lane's pinned build 1260 could not be downloaded, its CDN is blocked here), thread_factor 1. V1: slot_cuts.mjs and --perturb. V2: v01_setup_rows.mjs, three configs through topology.describe_setup, load1 4.91.
- **Attacks:** Number stands: 80/186, perturbation to 3, en and fi 0 (null control); leave-one-language-out 58 to 80. First question (what goes wrong, how often, what stops it): nothing in the house; the page as it opens cuts 1 of 48 rows (1 of 42 without hot water, 1 of 85 full), the 80 appear only after the reader opens all five folds of unset inputs. Two rows reading the same: true, one German pair, only with hot water. 'A touch user never sees the full text' is wrong for an admin: a tap on a row opens the picker, which held the whole name in 108 of 108 tries. Hence low.
- **Reachable (V3):** Yes: describe_setup is what the integration publishes, and the card draws it for any install in da, de, nb, sv
- **Class:** P9 (nearest; its detector looks for clipping ancestors, so it cannot see text shortened in code)
- **Seam rule enumerates:** Yes: 9 lines, holding all callers of ellipsize and fitSlotRow, the two definitions included

## D4-s1-02: verify, medium

- **Metric:** V1: texts with a decimal point in comma languages over all rendered states. V2: visible texts that change when hass.locale number_format/time_format change (0 = the profile is ignored), beside dot and AM/PM counts under a comma/24 h profile
- **Reproduced (V1):** 1115 (223 x 5), 37 states; ampm_24 313, ampm_12 313; perturbed 100 per language and 0; load1 10.01
- **Independent (V2):** 0 of 56 tile texts and 0 of 145 plan texts (de) change with the profile; dots under a comma profile: 3 tile, 10 plan; AM/PM under 24 h (en): 11 tile, 18 plan
- **Method:** Box: 4 CPU, Chrome for Testing 159 with Playwright 1.63 (the box's own browser; the lane's pinned build 1260 could not be downloaded, its CDN is blocked here), thread_factor 1. V1: copy.mjs, --perturb tile, --perturb clock. V2: v02_v04_locale.mjs on the tile and the plan dialog, load1 6.91.
- **Attacks:** Exact: 223 in each of five languages, 313 AM/PM texts at 24 h and at 12 h; tile perturbation 223 to 100, clock perturbation 313 to 0; en 0 dots is by definition of the metric, not an independent control. The five languages are one set of call sites counted five times, so the size is 223 sites-by-state, not 1115 separate faults. Not re-run here: the finder's live Home Assistant page; instead the shipped home-assistant-frontend wheel was read and its formatters branch on locale.time_format. First question: nothing in the house; every non-English install sees it on the default tile (3 texts) and every English profile set to 24 h (11 texts), always, and no setting stops it. The values stay readable, so it is no higher than medium.
- **Reachable (V3):** Yes: hass.locale is set by the real frontend; the card has no read of it (its 4 lines matching 'locale' are comments or toLocale calls)
- **Class:** new: none covers locale formatting (nearest N-copy-style)
- **Seam rule enumerates:** Yes, with excess: 83 lines, 81 toFixed (geometry among them) and 2 toLocale; a fixer must part printed from drawn

## D4-s1-03: verify, low

- **Metric:** Whether tests/card_drift.mjs, run as CI runs it in a scratch git copy, reports picker_open_filtered when one line of the picker markup changes
- **Reproduced (V1):** setup-picker 0, picker_edit_seen 0; --unfold 1 and 1; other driven states 1 and 2
- **Independent (V2):** picker mutant: gate exit 0, 0 states; fixed driver: exit 1, 1 state; control exit 1
- **Method:** Box: 4 CPU, Chrome for Testing 159 with Playwright 1.63 (the box's own browser; the lane's pinned build 1260 could not be downloaded, its CDN is blocked here), thread_factor 1. V1: drift_reach.mjs and --unfold. V2: v03_gate.sh, the real gate against a mutant card, load1 3.07.
- **Attacks:** Test gap by mutation: production line class="setup-picker" gains an attribute (www/heatpump-optimizer-card.js). Gate exit 0, 0 states moved. Control mutant on the headline tile: exit 1, seen. Same picker mutant with the driver pressing the fold first: exit 1, picker_open_filtered seen. tests/card.mjs on the mutant exits 0, on the unmutated copy 0: the assertion suite does not notice this mutant either; card.mjs and card_browser.mjs do open the picker by other routes, so its contents are not untested, only undiffed. First question: nothing in the house; a developer's picker change passes the no-behaviour-change gate undeclared. Low is right.
- **Reachable (V3):** Not a Home Assistant path: a developer and CI path, run on every card change
- **Class:** N-silent-zero (nearest: a missed target returns the same as success); not N-instrument-locator, which is a wrong reported location
- **Seam rule enumerates:** Yes for guarded skips: 10 lines in six drivers, each silent when its target is missing; a driver that misses without such an if is not listed

## D4-s1-04: verify, low

- **Metric:** Capitalised words of the receipt line labels that are missing with their capital from the covers sentence, all seven publishable lines, six languages
- **Reproduced (V1):** de_lowered 5; perturbed 0; load1 10.01
- **Independent (V2):** 11 words over seven lines in de; 0 in da, en, fi, nb, sv
- **Method:** Box: 4 CPU, Chrome for Testing 159 with Playwright 1.63 (the box's own browser; the lane's pinned build 1260 could not be downloaded, its CDN is blocked here), thread_factor 1. V1: copy.mjs, --perturb covers. V2: v02_v04_locale.mjs, load1 6.91.
- **Attacks:** Reproduced, and to 0 under the perturbation. No null control was given; mine: the other five languages lose 0 inner capitals. The count follows the fixture: 5 words for the finder's three lines, 11 for all seven. First question: a spelling fault in one sentence on one page in one language; nothing is misread.
- **Reachable (V3):** Yes: German, Savings page, any month with a receipt
- **Class:** N-copy-style
- **Seam rule enumerates:** Yes: one line, 15947, the only translated label re-cased in script; the CSS uppercase at 10498 is outside the rule

## D4-s1-71: weaken, medium

- **Metric:** Share of an unpriced reason drawn outside the dialog at rest, and px still hidden after scrolling the dialog body fully right, on the ranking topology.rank_sensor_advisor gives a default install
- **Reproduced (V1):** 765.8 px past the row, 734.8 px past the dialog (de, 375); 12 rows overflowing; --perturb 0 and 0; first row 0; load1 2.94
- **Independent (V2):** 12 of 12 cut at 375/768; 429 to 699 px at 375; worst share hidden 0.77; unreachable 0.0 px
- **Method:** Box: 4 CPU, Chrome for Testing 159 with Playwright 1.63 (the box's own browser; the lane's pinned build 1260 could not be downloaded, its CDN is blocked here), thread_factor 1. Font arm: the finder's page falls back to this box's sans-serif; mine loads the Roboto that ships in the home-assistant-frontend wheel, with a device-width viewport. V1: advisor_unpriced_overflow.mjs and --perturb. V2: v7x_layout.mjs 71, load1 4.90.
- **Attacks:** Real, and the ranking is not contrived: an install with nothing optional wired lists 2 unpriced rows, one with hot water 3. 12 of 12 second rows are cut at 375 and 768 px in every language; the first row 0 (null control), 1280 px 0. Pixels differ from the finder's 703 by the fallback font (765.8 here, 699 with Roboto); the count and the direction agree. What the claim overstates is 'clips': the dialog body scrolls sideways, and after that 0.0 px is hidden. First question for a high: the house does nothing wrong; on every phone up to 77 % of one explanatory sentence is off screen until the reader scrolls sideways, and that scroll is what stops it. An advisory text, reachable: medium. Same visible result as D4-s1-73 and D4-s1-74 (the dialog body scrolls sideways), another cause.
- **Reachable (V3):** Yes: default install, all six languages, admin and non-admin, any screen up to 768 px
- **Class:** P9
- **Seam rule enumerates:** No: it names a harness that measures this one row, not the seams; the two CSS lines 10456 and 10461 and rowHtml at 16074 are the seam

## D4-s1-72: weaken, low

- **Metric:** Visible interactive elements of the Savings page and the plan dialog with one wood and one quiet slot whose smaller side is under 24 px (fine) or 44 px (real touch context); of those, how many fail the WCAG 2.5.8 spacing exception
- **Reproduced (V1):** 4 fine, 4 coarse, min 21 px; --perturb 0 and 0; controls 0; load1 2.94
- **Independent (V2):** 4 of 56 (fine), 4 of 55 (touch); 3 fail 2.5.8 spacing
- **Method:** Box: 4 CPU, Chrome for Testing 159 with Playwright 1.63 (the box's own browser; the lane's pinned build 1260 could not be downloaded, its CDN is blocked here), thread_factor 1. Font arm: the finder's page falls back to this box's sans-serif; mine loads the Roboto that ships in the home-assistant-frontend wheel, with a device-width viewport. V1: html_target_floor_gaps.mjs and --perturb. V2: v7x_layout.mjs 72, every control rather than four named ones, load1 4.91.
- **Attacks:** Count exact: my sweep of 56 controls finds the same four and no fifth, fine and touch. The chip is 22.0 px in Roboto (23 here in the fallback font); three of the four (the wood inputs) also fail the 2.5.8 spacing exception, the chip passes it. First question for a high: the house does nothing wrong; a finger may miss. How often: the chip needs scenario savings (off by default), the wood inputs need a wood furnace and an added slot; the inputs are 185 to 211 px wide, so only the height is short. An owner criterion (F1) fails, on opt-in controls: low.
- **Reachable (V3):** Yes, but only opt-in: CONF_SCENARIO_SAVINGS_ENABLED defaults to False; show_whatif follows the wood furnace setting or a wood source
- **Class:** P9
- **Seam rule enumerates:** No: it names a harness with the four selectors written in; my generic sweep of the two surfaces found no other

## D4-s1-73: weaken, low

- **Metric:** Of 18 cells (six languages; savings, savings with scenario, assistant) at 375x812, those whose dialog body scrolls sideways; px unreachable after a full scroll
- **Reproduced (V1):** 17 cells (11 savings, 6 assistant), max 197 px; --perturb 0; receipt 0; 1280 px 0; load1 3.79
- **Independent (V2):** 14 of 18 cells: 2 of 6 savings, 6 of 6 with scenario, 6 of 6 assistant; max 150 px; unreachable 0.5 px
- **Method:** Box: 4 CPU, Chrome for Testing 159 with Playwright 1.63 (the box's own browser; the lane's pinned build 1260 could not be downloaded, its CDN is blocked here), thread_factor 1. Font arm: the finder's page falls back to this box's sans-serif; mine loads the Roboto that ships in the home-assistant-frontend wheel, with a device-width viewport. V1: savings_table_overflow.mjs and --perturb. V2: v7x_layout.mjs 73, load1 5.00.
- **Attacks:** 17 reproduces exactly in the finder's setting, and to 0 when perturbed; with Home Assistant's own font it is 14. The savings table as it ships by default (no scenario column) scrolls in 2 of 6 languages: fi 29 px, de 10 px. Nothing is out of reach (0.5 px at most): the stylesheet's own comment by .dlg-body says the sideways scroll was put there so this table's last column could be reached, so the fault is a missing hint and a moving page, not lost text. First question: the house does nothing wrong; a phone reader scrolls once. Low. The perturbation moves the scroll into a wrapper: the table still overflows as much.
- **Reachable (V3):** Yes: assistant proposals for an admin in every language; the savings table by default only in de and fi; the scenario column is opt-in
- **Class:** P9
- **Seam rule enumerates:** No: it names a harness that measures these two tables

## D4-s1-74: weaken, low

- **Metric:** Languages whose .whatif .wi-field rows make the plan dialog body scroll sideways at 375x812 in Roboto, and by how many px
- **Reproduced (V1):** 6 languages, max 100.4 px (fi); --perturb 0 and 0; 1280 px 0; load1 3.51
- **Independent (V2):** 3 of 6 languages; max 73 px (fi); unreachable 0.5 px at most
- **Method:** Box: 4 CPU, Chrome for Testing 159 with Playwright 1.63 (the box's own browser; the lane's pinned build 1260 could not be downloaded, its CDN is blocked here), thread_factor 1. Font arm: the finder's page falls back to this box's sans-serif; mine loads the Roboto that ships in the home-assistant-frontend wheel, with a device-width viewport. V1: wi_field_overflow.mjs and --perturb. V2: v7x_layout.mjs 74, load1 5.00.
- **Attacks:** The count of languages is a font artefact: 5 on the finder's box, 6 on this one, 3 (fi 73, da 54, de 11 px) with the font Home Assistant ships; en, nb and sv fit. The defect stands in those three, on a panel that is on by default. One row does it, the hot-water minimum: at rest its value readout is off screen, so a Finnish or Danish reader moving the slider cannot see the number without scrolling (screenshot wi_fi_375.png). First question: the house does nothing wrong; the wrong minimum could be tried, but the panel simulates until it is saved. Everything is reachable by scroll: low.
- **Reachable (V3):** Yes: what_if defaults to true; phone width, da, de, fi
- **Class:** P9
- **Seam rule enumerates:** No: it names a harness; it does sweep every .wi-field drawn by default, but not the wood or quiet-hours fields

## D4-s1-75: weaken, low

- **Metric:** WCAG contrast of the painted line colour, read from a 4x screenshot with each path shown alone, against the panel colour of the same picture
- **Reproduced (V1):** 8 of 8 below 3:1, min 2.74; primaries 0; --perturb 0, min 4.32; load1 3.51
- **Independent (V2):** 8 of 8 painted below 3:1; min 2.75 (dark dhw_temp), 2.97 to 2.99 (house_temp); primaries 4.32 or more; 0 dashed lines without band or zones
- **Method:** Box: 4 CPU, Chrome for Testing 159 with Playwright 1.63 (the box's own browser; the lane's pinned build 1260 could not be downloaded, its CDN is blocked here), thread_factor 1. V1: chart_secondary_line_contrast.mjs and --perturb. V2: v75_pixels.mjs, pixels not computed styles, load1 1.08.
- **Attacks:** All eight fall under 3:1 in the pixels too, and none of the solid lines does (null control, 4.32 at worst). The zone lines miss by 0.01 to 0.03, the hot-water band by 0.13 to 0.26. First question: the house does nothing wrong; faint dashes, the main line stays clear. How often: a single-zone home with no lead history draws 0 dashed lines; the band needs lead history, the zone lines a two-zone home. The zone lines are data in their own right, so P2 is failed and not only grazed by decoration, but the consequence is a line that is hard to see for some: low.
- **Reachable (V3):** Yes, conditional: published_plan fills dhw_temp_lo/hi only with lead history, upper/lower only for two zones
- **Class:** P9
- **Seam rule enumerates:** No: it names a harness for these four series; the seam is one line, 13349, the only visible stroke-opacity in the card
