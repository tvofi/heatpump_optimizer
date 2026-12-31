# Round 13 Audit Finder Report — D4-s3-twin (`D4.M3`)

- **Dimension**: `D4` (UI/UX — Professional look, step `D4.M3`)
- **Scope**: `D4-s3` (`[{"files":["**"],"steps":["M3"]}]`)
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Exposure**: none (`""`; worked from baseline only, without reading paired finder output, prior round records, `docs/`, or `gh`)
- **Environment**: Linux x86_64, Node v22.23.5, Playwright 1.66.1, headless Chromium; wall times marked `provisional: true`

## Method & Coverage

Enumerator: `node tests/card_drift.mjs --list` (50 states) × the `language` row of `python3 tools/audit/check_scopes.py --repo <repo> --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 --population` (`da`, `de`, `en`, `fi`, `nb`, `sv`) = **300** `(state, language)` cells.

- `dev/audit/rounds/round13/D4/s3-twin/m3_sweep.mjs` rendered all 300 `(state, language)` cells across 3 viewports (`375x812`, `768x1024`, `1280x800`) and light/dark themes, plus theme-mismatch (`dark_vars_darkMode_false`, `light_vars_darkMode_true`), unthemed fallbacks, coarse-pointer/reduced-motion, `1920x1080` wide, and 8 extra error/empty/scenario states (**2,072 renders**, `state_errors=0`, `console_errors=0`, `page_errors=0`, `wall_s=300.9 s`, `provisional: true`).
  - Note: after the 300.9 s sweep, 3 small harness hygiene fixes were applied to `m3_sweep.mjs` (`extra_health_full` real `learning_model_status` attributes, `rect.setup-box` fallback for off-viewport `setup-svg`, and `load1`/`thread_factor`/`swapins` `RESULT` lines); `extra_health_full`, `setup-svg`, and standalone `heatpump-optimizer-process-card` were re-verified scrolled into view directly in Chromium.
- `dev/audit/rounds/round13/D4/s3-twin/m3_theme_contrast.mjs` verified theme-mismatch and unthemed WCAG 2.2 contrast for live `.whatif` error/delta states and chart SVG marks with built-in perturbations (`load1=1.22`, `thread_factor=1.00`, `swapins=0`).
- `dev/audit/rounds/round13/D4/s3-twin/m3_svg_and_consistency.mjs` verified fixed-viewBox SVG scaling (`replay` and `setup-svg`) at `375x812`, `620x800`, `768x1024`, and `1280x800`, Savings-tab `%` spacing across all 6 languages plus card `STRINGS` and HA `strings.json`/`translations/*.json`, notice-banner consistency, and `D4-s3-03` elements (`load1=1.35`, `thread_factor=1.00`, `swapins=0`).
- Static consistency checks also covered `icons.json`, `services.yaml`, `blueprints/automation/*.yaml`, `strings.json`, `translations/*.json` (2,378 keys each), and card `STRINGS` (938 keys × 6 languages).

### Redispatched items

- **C1 (`examined`)**: All 50 `card_drift.mjs --list` states (including all 21 previously unrendered states) rendered in Chromium across 6 languages; `de/375x812` tooltip rendered at `12 px` / `line-height: 13.2 px`. Real Home Assistant frontend rendering of config-flow/options pages remains in `unfinished` per `D4.md` Limits.
- **C2 (`examined`)**: Full fresh sweep executed against baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`.

## Findings (5)

| ID | Severity | Class | Summary | Baseline | Perturbed |
|---|---|---|---|---|---|
| `D4-s3-71` | medium (`bug`) | `P9` | `.whatif .dearer` error/delta text pairs `darkMode`-keyed `--hpo-crit` against HA `--card-background-color` | `4` fails, min `2.39:1` (`2.61:1` dark vars / `darkMode: false`, `2.39:1` light vars / `darkMode: true`) | `0` fails |
| `D4-s3-72` | medium (`bug`) | `P9` | Chart SVG axis/lane labels, `.lane-more`, `.lane-label-plate`, and `.now` line read raw HA vars with sub-AA / light-only fallbacks instead of `--hpo-ink`/`--hpo-ink-2`/`--hpo-plot` | `11` contrast fails (min `1.06:1`), `3` plate mismatches (`17.04:1`) | `0` fails, `0` mismatches |
| `D4-s3-73` | medium (`bug`) | `P9` | Fixed-viewBox `replay` (literal `font-size="11"/"12"`, `viewBox 600`) and `setup-svg` (`viewBox 720`) shrink text below 12 px at `375-768 px` (worst at `620x800`: `9.00 px`) and inflate to `19.56-23.64 px` at `1280x800` (resembles `D4-s3-03` on the 12 px floor, different elements and mechanism) | `130` sub-12 px nodes, min `9.00 px` | `0` sub-12 px nodes, min `12.00 px` |
| `D4-s3-74` | low (`hygiene`) | `N-copy-style` | Percent spacing mismatch: Savings tab renders `"19 %"` (receipt) above `"19%"` (table) in all 6 languages; card `STRINGS` has 8 unspaced keys vs spaced siblings; `strings.json`/`en.json` mix 7 spaced vs 5 unspaced | `6` view mismatches, `8` card keys, `5` `strings.json` minority | `0` view mismatches |
| `D4-s3-75` | low (`hygiene`) | `N-copy-style` | `.savings-scenario-banner` (`12px`, `8px 10px`, `6px`, `0px` left border) diverges on all 4 properties from sibling notices `.wood-alert`, `.space-blocked-alert`, and `.hist-note` (`13px`, `8px 12px`, `0px`, `3px` left border) | `4` divergent props | `0` divergent props |

Note on `D4-s3-71`: sibling `.whatif .cheaper` and `.whatif .wi-hint.wi-warn` rules sit on the same `dialog.expanded` `--hpo-surface` background with the same `darkMode`-keyed token pattern; `m3_theme_contrast.mjs` hooks the live `pin_fail` `.dearer` elements (and `m3_sweep.mjs` also measured `extra_save_fail` and `draft_dirty_menu_open` `.dearer` at `2.61:1` / `2.39:1`).

## Non-findings

- **Known-open `D4-s3-03` did not reproduce** at baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`: `sub12_html_distinct=0` across 2,072 renders; `.tooltip` measured `12px` (`375x812` in `de` and `en`) and `13px` (desktop), `.layout-verdict` `12px`, `.sp-note` `12px`.
- **Known-open `D4-s2-02` and `D4-s2-03` did not reproduce** in the checked JSON files: `translations/de.json` `exceptions.run_optimization_no_prices.message` uses `{entry_ids}`; `strings.json` and `translations/sv.json` `config.error.dhw_min_too_close` contain the literal `'5 °C'` glyph (`0` literal `\u` escapes across all 7 files).
- **Series and legend colours**: `low_series_contrast_distinct=0`, consistent per series across all states within light and dark themes. The `chip_vs_series_mismatch=2` hit on `solar` is `dotStyle()`'s dashed `repeating-linear-gradient` (not a colour mismatch).
- **Layout stability & console hygiene**: `row_issues=0`, `overflows_distinct=0`, `dlg_scroll_overflows=0`, `console_errors=0`, `page_errors=0`, `state_errors=0` across 2,072 renders.
- **Opacity-scaled labels & Health model rows**: `healthLow=[]` (3 `.model-bar` rows from real `learning_model_status` attributes) and `savingsLow=[]` (`.savings-est`, `.savings-other`, `.savings-scenario-note`, `.savings-scenario-chip`).
- **Process card & scrolled `setup-svg` contrast**: standalone `heatpump-optimizer-process-card` `pv-cap` clears WCAG AA (`4.81:1` dark vars/`darkMode: false`, `6.13:1` light vars/`darkMode: true`, `12 px` at `375x812`). `setup-svg` text sits on `rect.setup-box` (`--hpo-surface-2`, paired with `--hpo-ink`/`--hpo-ink-2`); earlier `m3_sweep.json` low-contrast hits on `setup-svg` and `pv-svg` were off-viewport `elementsFromPoint` fallback artifacts.
- **i18n parity**: card `STRINGS` has 938 keys × 6 languages (`0` missing/extra; `sv` `stats.delta_detail_same` receives `{verdict}` at call site); HA `strings.json` + 6 translations have 2,378 keys each (`0` missing/extra, `0` placeholder mismatches, `0` unit-case errors).

## Harnesses

- `dev/audit/rounds/round13/D4/s3-twin/m3_sweep.mjs`
- `dev/audit/rounds/round13/D4/s3-twin/m3_theme_contrast.mjs`
- `dev/audit/rounds/round13/D4/s3-twin/m3_svg_and_consistency.mjs`

## Unfinished

- No real Home Assistant frontend locally (`D4.md` Limits): config-flow/options, services UI, and blueprints visual rendering are inferred from schemas, YAML, and translation files only.
- Known-open `D4-s1-02`'s combined `.tt-shared` + `.tt-why` idle-explanation tooltip branch was not forced simultaneously on the recorded `plan_view.py` fixture (standalone `de/375x812` hover tooltip typography measured `12 px` / `13.2 px`).

## Leads (outside `D4.M3`)

- **`D4-s1`**: `tests/card_browser.mjs` `R8 D4-01` failed at `375x812` — Tab jumped upward from `plan input.wi-dhw-min@(150,1567)` to `button.dlg-tab@(24,73)` and from `advisor button.fact-act@(36,717)` to `button.dlg-tab@(24,73)`.
- **`D4-s1`**: `.savings-scenario-chip` (`SCENARIO_SAVINGS_CSS`) renders `22 px` tall at `375x812` and `620x800` (below 24 px WCAG 2.5.8 hit target floor; missing from `htmlTargetFloor`).
- **`D4-s2`**: `translations/de.json` (plus `en.json`, `nb.json`) `services.set_mode.fields.mode.description` contains an embedded newline + double-space indent while `da.json`, `fi.json`, `sv.json` do not.
