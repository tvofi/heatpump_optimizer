# D4-s1-twin Audit Report (Round 13)

- **Dimension / Scope / Step:** `D4` / `D4-s1` / `D4.M1` (independent twin `D4-s1-twin`)
- **Baseline SHA:** `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Machine:** Linux x86_64, 4 vCPU, 15 GiB RAM, Chromium headless shell 161.0.8219.4 / 159.0.8154.6 (Playwright 1.66.1), Home Assistant 2026.12.4 / `home-assistant-frontend==20261125.7`
- **Exposure:** none (worked strictly from stripped baseline; did not inspect paired finder directory or earlier reports)

## Method & Coverage

Enumerated the full `D4.M1` universe: 50 states from `node tests/card_drift.mjs --list` × 6 languages from `check_scopes.py --population` (`da`, `de`, `en`, `fi`, `nb`, `sv`) = **300 cells**.

| step | universe | examined | not_reached | notes |
| --- | ---: | ---: | ---: | --- |
| `D4.M1` | 300 | 300 | 0 | All 49 renderable states × 6 languages × 3 viewports (`375×812`, `768×1024`, `1280×800`) × 2 themes (`light`, `dark`) × 3 modes (`fine`, `coarse`, `reduced`) = **5,292** real Chromium renders via `d4_m1_sweep.mjs`. Completed the remaining 6 cells (`editor_schema` × 6 languages) inside a locally stood-up Home Assistant 2026.12.4 instance with `home-assistant-frontend==20261125.7` (`<ha-form>`, `series` expanded, `scenario_savings` enabled) via `editor_schema_ha_frontend.mjs` (108 editor renders + 24 error-state renders + 24 process-card editor renders + 108 live Lovelace card renders using entity states posted via `/api/states`) and `editor_tab_edges_ha.mjs` (keyboard Tab order, `CONFIG_CHECKS` edge cases, and all 5 expanded dialog pages inside HA Lovelace). |

Redispatched items from the prior round:
- `C1` (`editor_schema\tde`): `examined` (measured in real HA 2026.12.4 `<ha-form>` across 3 viewports × 2 themes × 3 modes)
- `C2` (`editor_schema\ten`): `examined` (measured in real HA 2026.12.4 `<ha-form>` across 3 viewports × 2 themes × 3 modes)
- `C3` (`editor_schema\tsv`): `examined` (measured in real HA 2026.12.4 `<ha-form>` across 3 viewports × 2 themes × 3 modes)
- `C4` (`unfinished`: real HA frontend render / `editor_schema`): `examined` (stood up local HA 2026.12.4 + `home-assistant-frontend==20261125.7` with posted entity states)
- `C5` (`unfinished`: round 12 first-cut report not archived): `not_reached` (cannot be inspected under the finder wall)

## Findings (5 new, all class `P9`)

### D4-s1-71 — High — Advisor page 2nd+ unpriced `.fact-row` overflows button and clips at dialog edge
- **Criteria:** `D4-criteria.md` P1 (no collision / text past its box)
- **Cause:** CSS line 10461 uses `.fact-unpriced-head + .fact-row .fact-value, .fact-row.unpriced .fact-value { font-size: 12px; max-width: 60%; }` (adjacent sibling `+`), while `renderAdvisorPage` (line 16074) omits the `unpriced` class. Only the first unpriced row wraps at 12 px; every 2nd+ unpriced row renders at 14 px with `flex: 0 0 auto` and no width cap (660.7–919.6 px wide), overflowing both admin `<button>` and non-admin `<div>` rows and clipping at `dialog.expanded`.
- **Measured (`advisor_unpriced_overflow.mjs`):**
  - `375×812`: `fi` +444.2 px btn / +413.2 px dlg; `en` +521.3 / +490.3; `da` +559.3 / +528.3; `nb` +564.0 / +533.0; `sv` +564.6 / +533.6; `de` **+703.0 / +672.0**.
  - `768×1024`: `fi` +74.9 / +39.9; `en` +152.0 / +117.0; `da` +190.0 / +155.0; `nb` +194.7 / +159.7; `sv` +195.3 / +160.3; `de` +333.8 / +298.8.
  - Null control (1st unpriced row `dhw_temp_entity`): `0.0 px` across all 18 cells. Non-admin `<div>` (`en` `375×812`): `+521.3 px`.
  - Perturbation (`+` → `~`): `max_btn_overflow_px=0`, `rows_overflowing=0` (`to_zero`).
- **Screenshot:** `screens/advisor-unpriced-en-375.png`

### D4-s1-72 — High — Four HTML controls omitted from `htmlTargetFloor` render below 24 px fine and 44 px coarse floors
- **Criteria:** `D4-criteria.md` F1 (hit targets)
- **Cause:** `htmlTargetFloor` (lines 9307–9334) is a hand-maintained selector allowlist omitting `.savings-scenario-chip` (line 16338), `.wi-wood-start` (18258), `.wi-wood-end` (18262), and `.wi-wood-liters` (18266). Distinct from known open `D4-s1-01` (SVG layout-editor pipes).
- **Measured (`html_target_floor_gaps.mjs`):**
  - `.savings-scenario-chip`: `100.7×22.0 px` (both fine and coarse)
  - `.wi-wood-start` / `.wi-wood-end`: `211.3×21.3 px` (both fine and coarse)
  - `.wi-wood-liters`: `185.0×21.0 px` (both fine and coarse)
  - `violations_fine=4`, `violations_coarse=4`, `min_height_px=21`.
  - Null controls (`.wi-remove-wood` 34.2×34 / 44×44 px, `.wi-quiet-frac` 129×24 / 129×44 px): `0` violations.
  - Perturbation (added to `htmlTargetFloor`): `violations_fine=0`, `violations_coarse=0` (`to_zero`).

### D4-s1-73 — Medium — Unwrapped `.savings-table` and `.asst-table` force whole `.dlg-body` horizontal scroll without hint
- **Criteria:** `D4-criteria.md` P1 / `D4.M1`
- **Cause:** Unlike `.setup-canvas`, `.replay`, and `.pv-canvas` (which has `.pv-scroll-hint`), `.savings-table` (line 23353) and `.asst-table` (line 16167) rely on `.dlg-body { overflow-x: auto }` (R7-D4-01, line 9848). On phones, trailing columns sit off screen with no scroll hint, and sideways scrolling moves the entire dialog body. `.dlg-body` remains scrollable, so severity is `medium`.
- **Measured (`savings_table_overflow.mjs`):**
  - `375×812` `.savings-table` (`scen=false`): `da` +11.9, `de` +40.4, `en` 0, `fi` +60.6, `nb` +22.0, `sv` +3.4 px (5/6 cells).
  - `375×812` `.savings-table` (`scen=true`): `da` +159.5, `de` +133.4, `en` +58.3, `fi` **+187.9**, `nb` +170.3, `sv` +145.4 px (6/6 cells).
  - `375×812` `.asst-table`: `da` +123.3, `de` +128.0, `en` +91.5, `fi` +94.4, `nb` +119.7, `sv` +117.5 px (6/6 cells).
  - Total: `17` cells. Null controls: `.receipt-table` at `375×812` (`0`) and all tables at `1280×800` (`0`).
  - Perturbation (local `overflow-x:auto` wrappers): `total_whole_body_scroll_cells=0` (`to_zero`).
- **Screenshots:** `screens/savings-de-375.png`, `screens/savings-fi-scen-375.png`

### D4-s1-74 — Medium — What-if `.wi-field` slider rows overflow `.dlg-body` at 375 px in five of six languages
- **Criteria:** `D4-criteria.md` P1
- **Cause:** `.whatif .wi-field` (lines 10476–10479) lacks `flex-wrap: wrap`, its label span sets `white-space: nowrap`, and `input[type="range"]` uses `width: 10em`, exceeding the 321 px `.dlg-body` width on phones in 5 of 6 languages.
- **Measured (`wi_field_overflow.mjs`):**
  - `375×812`: `fi` **+86 px**, `da` +67 px, `de` +24 px, `en` +11 px (`Comfort temperature 21.0 °C`), `nb` +7 px, `sv` 0 px (`langs_overflowing=5`).
  - Null control (`1280×800`): `0` across all 6 languages.
  - Perturbation (`flex-wrap: wrap; max-width: 100%` and `white-space: normal`): `langs_overflowing=0`, `max_overflow_px=0` (`to_zero`).
- **Screenshot:** `screens/wi-dhw-fi-375.png`

### D4-s1-75 — Medium — Non-primary dashed smooth-line traces fall below 3:1 contrast due to `stroke-opacity="0.7"`
- **Criteria:** `D4-criteria.md` P2 (3:1 chart marks)
- **Cause:** Line 13349 emits `stroke-dasharray="3 3" stroke-opacity="0.7"` on every `!line.primary` smooth curve without an opaque backing stroke. `tests/card_browser.mjs` R9-UI-4 (line 579) multiplies only `cs.opacity` and ignores `cs.strokeOpacity`, missing this.
- **Measured (`chart_secondary_line_contrast.mjs`):**
  - `dhw_temp` (`dhw_temp_lo` / `dhw_temp_hi`): `2.87:1` (light), **`2.74:1`** (dark) vs opaque `4.69:1` / `4.32:1`.
  - `house_temp` (`upper` / `lower` zone lines): `2.99:1` (light), `2.99:1` (dark) vs opaque `4.95:1` / `4.79:1`.
  - `below_3_count=8`, `min_ratio=2.74`. Null control (primary solid lines): `0` below 3.0:1.
  - Perturbation (remove `stroke-opacity="0.7"`): `below_3_count=0`, `min_ratio=4.32` (`to_zero`).

## Non-findings

- **Known open `D4-s1-01` still reproduces:** `.setup-svg.editing .setup-pipe.layout-match` measures `34.22×5.44`, `0×10.89`, `34.22×29.55`, `34.22×16.33` px (`stroke-width: 3.5px`) at `375×812`.
- **Known open `D4-s1-02` at baseline:** `fitWhy` now drops `.tt-shared` when too tall; `shared_steps_hover` at `375×812` measured `bottomOver` from `-9.1` (`da`) to `-48.6` (`en`) px (`hasShared=false`).
- **Known open `D4-s3-03` at baseline:** `0` elements under `11.9 px` inside `.tooltip` in `shared_steps_hover` at `375×812` (`.sp-note` and `.layout-verdict` not checked separately in that snippet).
- `tests/card_browser.mjs` exited `0` (165/165 `ok` checks on Chromium 1260).
- Full 5,292-run sweep had `0` console errors, `0` page errors, `0` HTML text contrast failures, `0` SVG text contrast failures (after applying `fillOpacity`), `0` reduced-motion running animations, `0` raw i18n token leaks, `0` missing focus rings, `0` dialog focus escapes, and `0` hover layout shifts.
- Mismatched theme pairings (`darkVars+lightMode`, `lightVars+darkMode`) across 7 interactive states (`boost_running`, `away_return`, `wood_alert`, `score_open`, `picker_open`, `draft_menu`, `layout_edit`): `0` text runs below `4.5:1`.
- Keyboard Tab reachability skipping consecutive same-element `<input type="time">` sub-fields: `36/36` on `expanded_plan`, `44/44` on `whatif_weekly`.
- `text.lane-more` (`»`) contrast with real SVG `fillOpacity` (`0.07` lane, `0.12` past, `0.35` slot-past): `9.67–14.79:1` light, `7.60–11.74:1` dark.
- `editor_schema` JS-level check across all 6 languages: 23 fields, 0 missing labels, 938/938 `STRINGS` keys per language; `sv` `stats.delta_detail_same` `{verdict}` placeholder is populated at line 16905.
- `dialog.expanded .tooltip` at `max-width:600px` sets `line-height:1.1` (`13.2 px` at `12 px`), yielding `0.8 px` Range bounding-box touch without visible glyph collision.
- `.asst-ai-entity` stretches to `44 px` in flex `.asst-row` next to `.asst-btn` (passes F1).
- `editor_schema` × 6 languages in real Home Assistant 2026.12.4 (`home-assistant-frontend==20261125.7`, `<ha-form>`, `series` expanded, `scenario_savings` enabled, 108 runs via `editor_schema_ha_frontend.mjs`): `0` overlap, `0` overflow, `0` ellipsis, `0` fine hit-target failures, `0` reduced-motion animations, `0` i18n leaks, `0` console/page errors, `docOverflowMax=0`, `scopeOverflowMax=0`, `hoverShiftPx=0`.
- `editor_schema` refused-config error state (`hours=0`, `currency="INVALID"`, 24 runs across 6 languages × `{375×812, 1280×800}` × `{light, dark}`): `2` `<ha-alert alert-type="error">` banners per run naming the field and accepted range/format (F3), `0` issues.
- `HeatpumpOptimizerProcessCardEditor` (24 runs across 6 languages × `{375×812, 1280×800}` × `{light, dark}`): `selectorCount=3`, `0` issues.
- Expanded `editor_schema` `<ha-form>` keyboard Tab order (`editor_tab_edges_ha.mjs`): `26` Tab stops inside after Title start (`27/27` controls reached in visual order), `9/9` `CONFIG_CHECKS` edge cases (`hours=1.5` accepted matching `errors.cfg_hours`; `0`, `169`, `"abc"`, `"eu"`, `"123"` refused), and `5/5` card dialog pages (`plan`, `setup`, `savings`, `advisor`, `health`) rendered inside HA Lovelace with `max_dialog_body_overflow_px=0`.
- Two HA-upstream `<ha-form>` styling observations (not caused by `heatpump-optimizer-card.js`): dark-mode `span.placeholder` on `<ha-selector-select>` measures `4.35:1` (`rgb(155,155,155)` on `rgb(54,54,54)`), and `<ha-picker-field>` clear/dropdown buttons measure `32×32 px` under coarse pointer.
- Live released-build `heatpump-optimizer-card` inside real HA 2026.12.4 Lovelace (108 inline runs, posted entity states): `0` overlap, `0` overflow, `0` ellipsis, `0` enabled text contrast failures, `0` fine/coarse hit-target failures, `0` reduced-motion animations, `0` i18n leaks, `0` console/page errors. `path.series[data-key=dhw_temp]` dashed stroke reproduces `D4-s1-75` (`2.87:1` light / `2.74:1` dark); the other 8 `chartContrast` hits are translucent fill washes (`price` `0.16`, `dhw_slots` `0.35`, `space_slots` `0.35`, `dhw_temp.band` `0.28`) paired with opaque borders/strokes; `button.vc-reset` (`disabled`, `2.58:1` light / `3.19:1` dark) is WCAG-exempt.
- F4 helper check across all 24 `editor_schema` fields × 6 languages (including conditional `show_scenario_savings`): `13` carry helpers (covering `solar_entity` `W/m²`, `hours` `h`, `currency`, `dhw_slots` `DHW`/`kW`, `dhw_temp` `DHW`, `solar` `W/m²`, `heat_space`/`heat_dhw`/`heat_source` `COP`/`kWh`); the `11` helperless fields use plain labels without units, acronyms, or physics terms.

## Harnesses

- `dev/audit/rounds/round13/D4/s1-twin/d4_m1_sweep.mjs`
- `dev/audit/rounds/round13/D4/s1-twin/advisor_unpriced_overflow.mjs`
- `dev/audit/rounds/round13/D4/s1-twin/html_target_floor_gaps.mjs`
- `dev/audit/rounds/round13/D4/s1-twin/savings_table_overflow.mjs`
- `dev/audit/rounds/round13/D4/s1-twin/wi_field_overflow.mjs`
- `dev/audit/rounds/round13/D4/s1-twin/chart_secondary_line_contrast.mjs`
- `dev/audit/rounds/round13/D4/s1-twin/editor_schema_ha_frontend.mjs`
- `dev/audit/rounds/round13/D4/s1-twin/editor_tab_edges_ha.mjs`

Screenshots: `screens/advisor-unpriced-en-375.png`, `screens/savings-de-375.png`, `screens/savings-fi-scen-375.png`, `screens/wi-dhw-fi-375.png`, `screens/plan-inline-375.png`, `screens/editor-en-375-light.png`, `screens/editor-en-1280-dark.png`, `screens/editor-de-375-light.png`, `screens/editor-error-en-375-light.png`, `screens/editor-series-expanded-en-1280-light.png`, `screens/ha-card-en-375-light.png`, `screens/ha-card-en-1280-dark.png`, `screens/ha-dialog-plan-en-1280-light.png`.

## Unfinished

- `C5`: round 12 first-cut report not archived (`s1`); cannot be inspected under the finder wall.
- Note: the real HA frontend measurements ran against a locally stood-up Home Assistant 2026.12.4 instance with `home-assistant-frontend==20261125.7` and entity states posted via `/api/states` rather than the owner's live installation with the `heatpump_optimizer` backend loaded.

## Leads

- `unknown` — `tests/card_browser.mjs` (`themeMismatch` / `gridStates`, R9-UI-4): P9 grid omits `da`/`de`/`fi`/`nb`, lacks `scenario_savings`, wood-slot, assistant-table, and 2nd-unpriced-advisor fixtures, and ignores `cs.strokeOpacity` on chart marks (line 579).
- `D4-s3` — `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`setupAssistantHtml` / `WhatIfPanel`): native `.asst-ai-entity` and `.wi-wood-*` inputs render black-on-white in dark mode (no `color-scheme` or themed colors).
- `D4-s3` — `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`.legend-chips` at `max-width:600px`, line 10662): `scrollbar-width: none` with no visual hint for off-screen chips at 375 px.
- `D4-s2` — `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`receiptHtml`, German `receipt.covers`): splices lowercase nouns (`"Umfasst spot-energie, netzentgelt energie, leistungspreis."`).
