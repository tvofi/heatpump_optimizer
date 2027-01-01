# D4-s3, audit round 13: professional look (step D4.M3)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Counts: 10 findings, 9 non-findings, 2 leads.

## Method

`render_grid.mjs` loads the STATES block of `tests/card_drift.mjs` and drives every state in Chromium with real events, in 6 languages, 3 widths and 2 themes, then again under a coarse pointer at 375 and 768 px. `grid_summary.mjs` counts what is inconsistent across the cells. `findings.mjs` measures each finding and takes `--patch <name>` for its perturbation. `drift_reach.mjs` checks the markup gate's own drivers in the gate's own rig. The enumerator is

    for s in $(node tests/card_drift.mjs --list); do for l in da de en fi nb sv; do echo "$s $l"; done; done

(50 states x 6 languages = 300 lines, all examined). C1 and C2 are examined.

## Findings

### D4-s3-01 (high, bug, class guess P2): Chart tooltip rounds the price to one decimal; in EUR it is up to 43 % off and merges prices

Hovering the plan chart prints each hour's price through fmtTick (one decimal): with euro-sized prices the shown figure is up to 42.9 % off, 48 of 72 hovered steps are off by more than 5 %, and 6 distinct prices show as 3.

- Mechanism: tooltipHtml formats every row, price included, with the axis-tick formatter fmtTick; the Price now tile prints the same quantity with toFixed(2). In SEK the worst error is 5.3 % (0.95 shown as 0.9, while the tile says 0.95).
- Number: **42.9 %**. Metric: max over hovered plan steps of |price in tooltip - plan price| / plan price, tests/plan_view.py's plan scaled 0.09 to EUR.
- Symbol: `heatpump-optimizer-card.js:tooltipHtml`. Command: `NODE_PATH=$HOME/pwlane/node_modules PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/pw-browsers HPO_PLANDATA=<plan.json> node dev/audit/rounds/round13/D4/s3/findings.mjs`
- Perturbation: --patch tooltip_price (dev/audit/rounds/round13/D4/s3/patches.mjs, in memory); result 0.0.
- Control: 5.3 % in SEK (same plan unscaled: the error shrinks with the size of the price, as the mechanism says).
- Property: A price is printed with enough decimals to tell the plan's prices apart, the same on every surface. Seams: `grep -n 'fmtTick(' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`
- Fix scope: Give price rows the tile's formatter (or a price formatter chosen by magnitude) in tooltipHtml; check the price axis ticks, which share fmtTick.

### D4-s3-02 (medium, bug, class guess P8): Card ignores hass.locale: decimal points in comma languages, 12-hour clock with a 24-hour profile

With hass.locale set as Home Assistant sets it, sv, de and nb render 99 decimals with a point and 0 with a comma over three states, and an en-GB profile with time_format 24 gets 16 AM/PM texts.

- Mechanism: Every number goes through toFixed; the card reads only hass.language, and setLanguage cuts en-GB to en, so toLocaleString picks the US clock. In fi and da the clock itself is 11.00, beside prices such as 0.95.
- Number: **99 count**. Metric: decimals written with a point in rendered texts of sv, de, nb over score_open, savings_page, tooltip_hover at 1280 px, hass.locale set.
- Symbol: `heatpump-optimizer-card.js:tilesHtml`. Command: `NODE_PATH=$HOME/pwlane/node_modules PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/pw-browsers HPO_PLANDATA=<plan.json> node dev/audit/rounds/round13/D4/s3/findings.mjs`
- Perturbation: --patch tile_comma (dev/audit/rounds/round13/D4/s3/patches.mjs, in memory); clock half: --patch clock_24; result 93 (6 comma decimals appear); clock_24: 16 -> 0.
- Control: 33 point decimals in en, 0 AM/PM in sv (en's point is right for its locale; sv shows a 24-hour clock without help).
- Property: Numbers and clock times follow hass.locale's number_format and time_format on every surface. Seams: `grep -nE 'toFixed\(|toLocale(Date|Time)?String\(' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`
- Fix scope: One number helper and one clock helper that read hass.locale, used by the texts (not by SVG coordinates).

### D4-s3-03 (low, bug, class guess P9): Replay legend: the line swatches stand 72 to 96 px away from their labels

On the Savings page the 'promised' and 'measured' swatches are painted 72.3 to 96.1 px left of the words they belong to, in 36 of 36 cells (6 languages, 3 widths, 2 themes); the rule asks for 6 px.

- Mechanism: The 26x8 swatch svgs lose their width attribute to the card-wide `svg { width: 100%; height: auto }` rule, repeated by `.replay svg`; the svg box grows, the label wraps, and the line stays at the box's left end.
- Number: **96.1 px**. Metric: max over legend items of label left edge minus painted swatch line right edge, savings_page.
- Symbol: `heatpump-optimizer-card.js:replayHtml`. Command: `NODE_PATH=$HOME/pwlane/node_modules PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/pw-browsers HPO_PLANDATA=<plan.json> node dev/audit/rounds/round13/D4/s3/findings.mjs`
- Perturbation: --patch legend_swatch (dev/audit/rounds/round13/D4/s3/patches.mjs, in memory); result 6.0 px in every cell; 0 of 36 over 8 px.
- Control: 6.0 px (the declared gap, reached once the swatch keeps its own size).
- Property: A legend swatch stands beside its label at the declared gap. Seams: `grep -nE 'svg *\{' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js; grep -nE '<svg width=' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`
- Fix scope: A fixed size and flex: none for .replay-leg svg.

### D4-s3-04 (low, bug, class guess N-copy-style): Receipt reason bars start and end at different x positions, so their lengths cannot be compared

The bars under 'Where the money went' start up to 7.2 px apart in 36 of 36 cells.

- Mechanism: Each .receipt-bar is its own grid with an auto value column, so a wider amount (312.00 against 96.00) shifts that row's track.
- Number: **7.2 px**. Metric: max minus min of the left edges of .rb-track within one receipt, savings_page.
- Symbol: `heatpump-optimizer-card.js:receiptHtml`. Command: `NODE_PATH=$HOME/pwlane/node_modules PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/pw-browsers HPO_PLANDATA=<plan.json> node dev/audit/rounds/round13/D4/s3/findings.mjs`
- Perturbation: --patch receipt_bars (dev/audit/rounds/round13/D4/s3/patches.mjs, in memory); result 0.0.
- Control: 0.0 px (with one shared value column).
- Property: Bars drawn to one scale share one baseline. Seams: `grep -nE 'grid-template-columns:[^;]*auto' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`
- Fix scope: One grid for all rows (subgrid) or a fixed value column.

### D4-s3-05 (low, bug, class guess N-copy-style): German receipt sentence lower-cases nouns: 'spot-energie, netzentgelt energie, leistungspreis'

The German sentence naming what the receipt covers writes 4 nouns in lower case that the table above it writes with a capital.

- Mechanism: receiptHtml joins the line names after .toLowerCase(), an English sentence rule that German spelling forbids.
- Number: **4 count**. Metric: distinct capitalised words of the receipt's line names that its covers sentence prints in lower case, de.
- Symbol: `heatpump-optimizer-card.js:receiptHtml`. Command: `NODE_PATH=$HOME/pwlane/node_modules PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/pw-browsers HPO_PLANDATA=<plan.json> node dev/audit/rounds/round13/D4/s3/findings.mjs`
- Perturbation: --patch receipt_case (dev/audit/rounds/round13/D4/s3/patches.mjs, in memory); result 0.
- Control: 3 in en (lower case is right in English mid-sentence, so the en count is no defect; only de is claimed).
- Property: A translated label is spliced into a sentence without changing its case. Seams: `grep -n 'L(.*toLowerCase()' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`
- Fix scope: Sentence-form strings per language, or no case change.

### D4-s3-06 (low, bug, class guess P9): Receipt amounts break away from their unit on a phone: '498.00' / 'SEK' on two lines

At 375 px 20 of 96 receipt amounts put the number and its unit on different lines (sv 6, de 6, fi 8, light and dark together).

- Mechanism: The .num cells of the receipt table may wrap at the space before the unit; the chart tooltip already holds a value and its unit on one line.
- Number: **20 count**. Metric: receipt table cells ending in number plus unit whose unit is painted on another line than the number, savings_page at 375 px.
- Symbol: `heatpump-optimizer-card.js:receiptHtml`. Command: `NODE_PATH=$HOME/pwlane/node_modules PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/pw-browsers HPO_PLANDATA=<plan.json> node dev/audit/rounds/round13/D4/s3/findings.mjs`
- Perturbation: --patch receipt_nowrap (dev/audit/rounds/round13/D4/s3/patches.mjs, in memory); result 0.
- Control: 0 at 1280 px (the same cells with room).
- Property: A value and its unit stay on one line. Seams: `grep -nE 'class="num"' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`
- Fix scope: white-space: nowrap on .receipt-table .num, with the label column taking the wrap.

### D4-s3-07 (low, bug, class guess new): Savings replay chart text grows with the window: axis labels at 21.7 px beside a 13 px caption

At 1280 px the replay chart's smallest text is 21.67 px, larger than the dialog's 18 px title; at 1920 px it is 30.14 px against 22.95 px.

- Mechanism: The svg has a 600-unit viewBox at width 100 % and font-size 11 in user units, with no cap, so text scales with the dialog instead of the type scale. It is the other end of known-open D4-s3-03 (text under the floor), at a seam that entry does not name.
- Number: **21.67 px**. Metric: smallest effective px (font-size x svg scale) of .replay svg text at 1280 px viewport.
- Symbol: `heatpump-optimizer-card.js:replayHtml`. Command: `NODE_PATH=$HOME/pwlane/node_modules PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/pw-browsers HPO_PLANDATA=<plan.json> node dev/audit/rounds/round13/D4/s3/findings.mjs`
- Perturbation: --patch replay_cap (dev/audit/rounds/round13/D4/s3/patches.mjs, in memory); result 11.
- Control: 10.27 px at 375 px (the same chart where the svg is drawn near its viewBox size).
- Property: Chart text keeps to the card's type scale at every width. Seams: `grep -nE 'font-size="1[0-9]"' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`
- Fix scope: Size the replay text as the plan chart does (from the drawn width) or cap the svg's width.

### D4-s3-08 (low, hygiene, class guess P9): Away return-time field keeps the browser's raw look next to the card's styled time fields

The away strip's date-time field differs from the what-if time field in 4 of 4 properties in dark (background, corner radius, font size, border) and 3 of 4 in light.

- Mechanism: The .away-strip rules style the label and status but not the datetime-local input, so it keeps the inset border, square corners and 13.33 px font of the browser.
- Number: **4 count**. Metric: of background, radius, font size and border, how many differ between the away datetime input and input.wi-day-start, dark theme, color-scheme set.
- Symbol: `heatpump-optimizer-card.js:cardStyles .away-strip`. Command: `NODE_PATH=$HOME/pwlane/node_modules PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/pw-browsers HPO_PLANDATA=<plan.json> node dev/audit/rounds/round13/D4/s3/findings.mjs`
- Perturbation: --patch away_field (dev/audit/rounds/round13/D4/s3/patches.mjs, in memory); result 1 of 4 in both themes (border, which the patch leaves).
- Control: 1 of 4 (after the shared background, radius and font are applied).
- Property: Inputs of one kind share one style. Seams: `grep -nE 'type="?(datetime-local|time)' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`
- Fix scope: Put the away input under the time-field rule.

### D4-s3-09 (low, hygiene, class guess N-copy-style): Percentages are written two ways on the card: '(8%)', '19 %' and '19%'

Each of en, sv and de mixes a spaced and an unspaced percent sign between the headline, the receipt and the savings table.

- Mechanism: receiptHtml appends ' %', the savings table's pct() appends '%', and headline.savings_pct is spaced in five languages and unspaced in en.
- Number: **2 count**. Metric: distinct percent styles (spaced, unspaced) in one language over score_open and savings_page.
- Symbol: `heatpump-optimizer-card.js:receiptHtml`. Command: `NODE_PATH=$HOME/pwlane/node_modules PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/pw-browsers HPO_PLANDATA=<plan.json> node dev/audit/rounds/round13/D4/s3/findings.mjs`
- Perturbation: --patch pct_style (dev/audit/rounds/round13/D4/s3/patches.mjs, in memory); result en 1; sv and de stay at 2 through the savings table's pct().
- Control: 1 in en (with the receipt's own literal changed).
- Property: One language writes a percentage one way. Seams: `grep -nE '\)\} ?%`|pct\}? ?%' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`
- Fix scope: One percent helper keyed on the language.

### D4-s3-10 (medium, bug, class guess N-silent-zero): card_drift.mjs states picker_open_filtered and draft_dirty_menu_open never open the picker or menu

Two of the ten checked states of the markup gate never render the element they are named for: 0 .sp-filter and 0 .slot-menu, so picker and slot-menu markup can change without the gate showing it in those states.

- Mechanism: The picker driver looks for a slot that now sits in a folded block and skips silently (`if (hit)`); the menu driver opens the menu on the svg it captured before its own drag, which the drag's re-render has detached.
- Number: **2 count**. Metric: checked card_drift states whose rendered tree holds no element of the kind the state exists to show, in the gate's own rig.
- Symbol: `tests/card_drift.mjs:STATES`. Command: `HPO_PLANDATA=<plan.json> node dev/audit/rounds/round13/D4/s3/drift_reach.mjs`
- Perturbation: --unfold and --live-svg together (each flag alone: 1); result 0.
- Control: 1 or more in the 8 other checked states (the same selector count where the driver does reach its state).
- Property: A state driver that cannot reach its state fails instead of rendering something else. Seams: `node dev/audit/rounds/round13/D4/s3/drift_reach.mjs`
- Fix scope: Open the fold first, reopen on the live svg, and throw where a guarded element is absent.

## Non-findings

- Every series keeps one colour per theme across all states, legend and trace alike: 0 of 18 theme-series pairs with two colours, 3000 cells.
- Headline numbers in one row share font size and baseline within 0.5 px: 0 of 1476 rows (fine) and 0 of 984 (coarse) misaligned.
- Empty states share one type style per theme: 1 style in light, 1 in dark, over no_plan, no_plan_expanded, savings_empty, setup_not_published, advisor_empty, advisor_page.
- No console error or uncaught exception in any state: 0 of 3000 cells.
- No unfilled placeholder, undefined or NaN is printed: 0 texts in 3000 cells.
- HTML text keeps to the type scale: 6 sizes: 12, 13, 14, 15, 18, 28 px.
- Known open D4-s3-03 did not reproduce as worded in these cells: tooltip, picker-note and layout-verdict text is at the 12 px floor, not below it: tooltip 12 and 13 px, .sp-note 12 px, .layout-verdict 12 px; smallest HTML text 12 px. SVG text does go below (8 px lane and axis labels).
- English slot and sensor names in translated setup and advisor cells come from the fixtures (harness gap), not the card: topology.py translates these labels before publishing: fixture labels only; the fixtures in tests/card_rig.mjs are English.
- A dark-theme palette split first seen in whatif_edited was a harness gap: that driver replaces _hass and drops the theme: 0 split pairs after the rig keeps theme and language.

## Results at the baseline

```
RESULT tooltip_sek_distinct_times=72 count
RESULT tooltip_sek_steps=72 count
RESULT tooltip_sek_worst_error=5.3 %
RESULT tooltip_sek_plan_prices=6 count
RESULT tooltip_sek_shown_prices=6 count
RESULT tooltip_sek_steps_off_over_5pct=4 count
  sek: tile "0.95"; 0.95->0.9 SEK/kWh, 2.35->2.4 SEK/kWh, 1.15->1.1 SEK/kWh, 2.85->2.9 SEK/kWh, 1.3->1.3 SEK/kWh, 0.78->0.8 SEK/kWh
RESULT tooltip_eur_distinct_times=72 count
RESULT tooltip_eur_steps=72 count
RESULT tooltip_eur_worst_error=42.9 %
RESULT tooltip_eur_plan_prices=6 count
RESULT tooltip_eur_shown_prices=3 count
RESULT tooltip_eur_steps_off_over_5pct=48 count
  eur: tile "0.09"; 0.086->0.1 EUR/kWh, 0.212->0.2 EUR/kWh, 0.103->0.1 EUR/kWh, 0.257->0.3 EUR/kWh, 0.117->0.1 EUR/kWh, 0.07->0.1 EUR/kWh
RESULT legend_gap_min=72.3 px
RESULT legend_gap_max=96.1 px
RESULT legend_cells_over_8px=36 of 36
RESULT bar_start_spread_max=7.2 px
RESULT bar_cells_misaligned=36 of 36
RESULT lowercased_nouns_de=4 count
  de: Umfasst spot-energie, netzentgelt energie, leistungspreis. Der Einsparungswert vergleicht nur den Spotpreis und das Netzentgelt pro kW
RESULT lowercased_nouns_en=3 count
  en: Covers spot energy, grid energy fee, capacity charge. The savings figure compares only the spot price and the per-kWh grid fee. kWh yo
RESULT amount_split_375=20 of 96 cells
  by language (light+dark): {"sv":6,"de":6,"fi":8}
RESULT amount_split_1280=0 count
RESULT replay_axis_px_375=10.27 px (title 18, its own sentence 13)
RESULT replay_axis_px_768=12.65 px (title 18, its own sentence 13)
RESULT replay_axis_px_1280=21.67 px (title 18, its own sentence 13)
RESULT replay_axis_px_1920=30.14 px (title 22.95, its own sentence 16.58)
RESULT dot_decimals_in_comma_locales=99 count (sv, de, nb)
RESULT comma_decimals_in_comma_locales=0 count
RESULT dot_decimals_en_control=33 count
RESULT ampm_with_time_format_24_enGB=16 count
RESULT ampm_with_time_format_24_sv_control=0 count
RESULT away_field_props_differ_light=3 of 4
  away {"bg":"rgb(255, 255, 255)","radius":"0px","px":"13.3333px","border":"inset rgb(118, 118, 118)"} day {"bg":"rgb(255, 255, 255)","radius":"5.6px","px":"14px","border":"solid rgba(0, 0, 0, 0.12)"}
RESULT away_field_props_differ_dark=4 of 4
  away {"bg":"rgb(59, 59, 59)","radius":"0px","px":"13.3333px","border":"inset rgb(133, 133, 133)"} day {"bg":"rgb(28, 28, 28)","radius":"5.6px","px":"14px","border":"solid rgba(225, 225, 225, 0.12)"}
RESULT percent_styles_en=2 spaced+tight
RESULT percent_styles_sv=2 spaced+tight
RESULT percent_styles_de=2 spaced+tight
RESULT thread_factor=1 (Node, no BLAS)
RESULT load1=1.93 
RESULT swapins=0 count
```

## Limits

- No Home Assistant frontend here. Theme variables are the browser lane's Home Assistant defaults, and `color-scheme` follows the theme as I expect Home Assistant to set it; I did not check that against a running instance.
- The EUR arm of D4-s3-01 is the fixture plan with prices multiplied by 0.09, not a recorded euro day.
- Font sizes and wraps were taken with Liberation Sans; Home Assistant's own font is narrower or wider by a few percent, so D4-s3-06's count can move.
- `tests/card_browser.mjs` was not run; it belongs to step M1.
- D4-s3-10 checked the ten states whose drivers skip silently or whose element I could name, not all 50.

## Leads

- D4-s1, `chart now label`: At 375 px with the window starting at now, the 'now' label is painted over the price trace and beside the top tick label (tooltip_hover, savings-free plan states).
- D4-s1, `expanded dialog head`: At 375 px the dialog's tabs wrap and the close button falls alone onto a third row at the left.

## Harnesses

- `dev/audit/rounds/round13/D4/s3/render_grid.mjs`
- `dev/audit/rounds/round13/D4/s3/grid_summary.mjs`
- `dev/audit/rounds/round13/D4/s3/findings.mjs`
- `dev/audit/rounds/round13/D4/s3/drift_reach.mjs`
- `dev/audit/rounds/round13/D4/s3/patches.mjs`

Screenshots are in `shots/`.

## Exposure

The task's list of known-open D4 findings; nothing else from earlier rounds.
