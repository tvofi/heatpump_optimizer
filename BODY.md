Refresh card-bundle figures, options-flow hot-water screenshot, and image metadata against `origin/main` (`R11-DOCS-SCREENSHOTS-CARD`, Part 2 of `R11-DOCS-SCREENSHOTS` after `R11-OUTSIDE-THERMAL-PRICE`).

Closes: none

## Image inventory (`git ls-files docs/img/card docs/img/model/card-dhw-band-weekly.png` + `docs/img/readme/**`)

### Replaced
- `docs/img/card/card-plan-chart.png`: **replaced** (`1864x1700` -> `1864x1522`). Before: uncollapsed `Plan by reason` + 8 legend chips inside the dashboard tile, `Heating now` pill, `41.2 kWh` / `30.64 SEK`, old slots, neither heat-price series enabled. After: collapsed `> Plan by reason` / `> Why now`, `Heating space+DHW` pill, `41.5 kWh` / `31.06 SEK`, rendered from `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` with `series: { heat_space: true }` so `Heat price, heating` is shown (Carry 0 / `898423b4`). Updated alt text in `README.md` and `docs/index.html`, and declared `height="1522"` in `docs/index.html`.
- `docs/img/card/tile-light.png` & `docs/img/card/tile-dark.png`: **replaced** (`900x729` -> `900x729`, `pages.json` `structure: 0fd21e821e11cb73`). Before: `Heating now` status pill. After: `Heating space+DHW` status pill via `tests/card_browser.mjs` (`HPO_PAGES_OUT`). Updated `docs/dashboard-card.md` alt text (`with a Heating space+DHW status pill`).
- `docs/img/model/card-dhw-band-weekly.png`: **replaced** (`2360x1442` -> `2360x1558`). Before: `41.2 kWh` / `30.64 SEK`, 8 legend chips on one row, old slots. After: `41.5 kWh` / `31.06 SEK`, all 10 legend chips (`Heat price, heating` and `Heat price, hot water` wrapped onto row 2), updated solved slots and 45 °C floor band (`Fri 07:30-08:30` `45.00..47.04`, `Sat 19:00-21:00` `45.00..45.00`) via `docs/img/model/make_card_weekly_figure.mjs`. Updated declared `height="1558"` in `docs/index.html`.
- `docs/img/card/chart-anatomy.svg` & `docs/img/card/chart-dashed-lines.svg`: **replaced**. Regenerated via `TZ=UTC node docs/img/card/make_card_figures.mjs` from `tests/plan_view.py` 1-zone and 2-zone payloads: updated solved slots, `shared-band` positions, two-zone temperature axis (`16..22 °C`), and clamped x-axis gap dropping `02:00 AM` / `10:00 PM` per `9e32901689`.
- `docs/img/card/options-hot-water-by-day.png`: **replaced** (`1240x3256` -> `1240x3256`). Before: stale header `hot_water` and old wording (`Only guarantee hot water at set times` / `On: hot water is guaranteed...`). After: rendered from `custom_components/heatpump_optimizer/translations/en.json` `options.step.hot_water` (`Hot water`, `Only plan hot water for set times`, `On: the plan aims for hot water only during the times below...`).

### Current (not re-committed)
- `docs/img/card/advisor-light.png`, `docs/img/card/advisor-dark.png`: **current** (`1056x716`, `structure: 9b30f4ad501e8236`).
- `docs/img/card/health-light.png`, `docs/img/card/health-dark.png`: **current** (`1056x992`, `structure: 10447dc0f4b62f8b`).
- `docs/img/card/plan-light.png`, `docs/img/card/plan-dark.png`: **current** (`1056x792`, `structure: beba38c443f3c49a`, already carries `41.5 kWh`, `31.06 SEK`, and both `Heat price` chips).
- `docs/img/card/plan-why-light.png`, `docs/img/card/plan-why-dark.png`: **current** (`1056x792`, `structure: 3fdaa80599373e68`).
- `docs/img/card/savings-light.png`, `docs/img/card/savings-dark.png`: **current** (`1056x146`, `structure: 07e4bcc9dd8c2456`).
- `docs/img/card/setup-light.png`, `docs/img/card/setup-dark.png`: **current** (`1056x698`, `structure: 5d1eaaf120c1d002` — matches live structure; kept from Ubuntu Linux render `30e547d7f7` rather than overwriting with macOS `1056x706` lacking Liberation Sans).
- `docs/img/card/pages.json`, `docs/img/card/make_card_figures.mjs`, `docs/img/model/make_card_weekly_figure.mjs`: **current**.
- `docs/img/readme/**` (all 9 PNG/SVG figures and scripts): **current** (verified none renders from `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`).

### Removed
- `none`

## Carries & D12 matrix
- **Carry 0** (`898423b4` from `r11-outside-thermal-price`): resolved. Re-rendered `docs/img/card/card-plan-chart.png` with `series: { heat_space: true }` so `Heat price, heating` is visible in the price panel; updated alt text in `README.md` and `docs/index.html`.
- **Carry 1** (`a0e752f6` from `#3563` via `R11-SEAM-docs`): resolved. Re-measured all 14 `tests/card_browser.mjs` `HPO_PAGES_OUT` figures against `docs/img/card/pages.json`: replaced `tile-light.png` / `tile-dark.png` (`Heating space+DHW`), `card-dhw-band-weekly.png`, `options-hot-water-by-day.png`, and card SVGs; marked unchanged `advisor-*`, `health-*`, `plan-*`, `plan-why-*`, `savings-*`, `setup-*` as `current` and left byte-identical.
- **D12 combination matrix** (`custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` via `tests/card_rig.mjs` at `db36b7c462ba`):
  - `space+dhw`: both `Heat price, heating` and `Heat price, hot water` legend chips present (`hasHSChip: true`, `hasHDChip: true`); `heat_space` drawn when toggled on (`card-plan-chart.png`).
  - `no_dhw`: `Heat price, hot water` chip and series omitted (`hasHSChip: true`, `hasHDChip: false`).
  - `combi`: `Heat price, hot water` chip and series omitted when DHW forecast carries no separate `heat_price` (`hasHSChip: true`, `hasHDChip: false`).
  - `cooling`: both `Heat price` chips and series omitted (`hasHSChip: false`, `hasHDChip: false`).

## Head

db36b7c462ba786add4fb023da1a8c64c7ee7323

## Mutation proof

`tests/doc_claims.py` exercises red-fixture mutations verifying that any 1 px mismatch between `docs/index.html` declared `width`/`height` attributes and committed PNG headers fails `check_image_dimensions` (`image_dim_findings`) and that any PNG size or structure mismatch against `docs/img/card/pages.json` fails `check_card_figures` (`card_figure_findings`); `tests/card_browser.mjs` (`P40 red case`) additionally mutates a rendered page height by `+1 px` and verifies `figureDrift` rejects it.

## Null control

Re-rendering unchanged card pages (`advisor-*`, `health-*`, `plan-*`, `plan-why-*`, `savings-*`, `setup-*`) at `origin/main` yields identical `pages.json` structures (`14/14` match) and identical `900x729` / `1056x{146,716,792,992}` sizes (`12/14`, with `setup-*` `698` on Linux vs `706` on macOS lacking Liberation Sans), so all 12 unchanged dialog PNGs and all `docs/img/readme/**` files remain untouched. `tests/doc_claims.py`, `tests/closure.py selftest`, `tests/structure.py`, `tests/layout.py --guard`, `tests/comment_ratchet.py`, `tools/policy/policy_lint.mjs --budgets --hooks`, and `tools/site/build_docs.mjs` all pass on `db36b7c462ba786add4fb023da1a8c64c7ee7323`.

## Figures

- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py` (`ALL 473 checks PASSED`)
- `python3 tests/closure.py selftest` (`ALL 118 closure shrink pins PASSED`)
- `python3 tests/structure.py` (`STRUCTURE RATCHET PASSED`)
- `PYTHONPATH=tests/hastub python3 tests/layout.py --guard --base ad5dc94588c2` (`layout: GUARD: 0 refusal(s) against ad5dc94588c2`, `files=229 long_units_base=2261 long_units_head=2261`)
- `python3 tests/comment_ratchet.py --base ad5dc94588c2` (`comment_ratchet: OK`)
- `node tools/policy/policy_lint.mjs --hooks` (`HOOKS ok: 4 wired hook(s) exist and pass their own --self-test`)
- `node tools/site/build_docs.mjs --root . --tree TREE --out OUT --mermaid none` (`built 9 page(s) ... RESULT: PASS`)
- `NODE_OPTIONS=--max-old-space-size=4096 node tests/card.mjs` (`ALL CARD CHECKS PASSED` before rebase onto `#4306` which touched only `tools/ci/selftest_closures.json`)

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
