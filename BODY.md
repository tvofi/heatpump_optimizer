Resolves the three open D4 CSS/contrast defects remaining on `origin/main` (`d7de0b05fb22`) after `#4821` (`2f7dc0a1eb`, stamped `v11.0.3` at `b2b4acd470`) already merged `R12-OWNER-PROCESS-FLOW-OVERHAUL` PR 1 and PR 2 (`ADR-R12-037`, `dr-12`, KPI bar `processTilesHtml`, mass-balance strip `processBalanceStripHtml`, and `#4799` BETA badge intact).

Changes (strictly scoped to `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, `tests/card.mjs`, and `tests/golden/card_claimed_drift.txt`; `VERSION`, manifest version, and `RELEASE_NOTES.md` untouched; `#4799` BETA badge preserved):

- **D4-s3-03 (`themeFallbacks`)**: replaced the `/var\((--hpo-[\w-]+), ([^)]+)\)/g` regex (which stopped at the first `)` inside `rgba(127, 127, 127, 0.3)` on `.model-bar`, emitting invalid `background: var(--hpo-divider, #3a3a3a));` in dark mode) with a balanced-parenthesis scanner handling nested `rgba(...)` / `var(...)`, unspaced commas, bare vars, unknown tokens, scale tokens, and unclosed parens.
- **D4-s1-01 / D4-s3-01 (Process view `.pv-*` and `boostStyleBlock`)**:
  - Replaced HA-theme `var(--hpo-surface)` with `darkMode`-literal `var(--hpo-plot)` in all 14 `.pv-*` declarations (`.pv-canvas`, `.pv-bg`, `.pv-bridge`, `.pv-dots`, `.pv-chevron`, `.pv-junction`, `.pv-sight-track`, `.pv-probe`, `.pv-actuator`, `.pv-pump`, `.pv-window`, `.pv-chip`, `.pv-bal-pill`, `.pv-pill-set`), matching existing card convention (`rect.panel`, `.boost-pill.busy`, `.savings-scenario-chip.active`).
  - Switched `.boost-row` from `--hpo-ink` to HA-theme `--hpo-text`, switched `.boost-note, .boost-line` from `--hpo-ink-2` to HA-theme `--hpo-text-2`, and changed `.boost-pill, .boost-act` from `background: transparent` to `background: var(--hpo-plot, #ffffff)` so `--hpo-accent` always paints on its paired `darkMode`-literal surface.
  - Matched-theme visuals are unchanged because `--hpo-plot` carries `#ffffff` / `#1c1c1c` and `--hpo-text` / `--hpo-text-2` carry `#212121`/`#e1e1e1` and `#727272`/`#9b9b9b`.
- **D4-s1-02 / D4-s3-02 (`.pv-svg` width)**: changed the base `.pv-svg` rule from `width: 100%;` to `width: auto;` so it explicitly overrides global `svg { width: 100%; }` below `900px` (preserving intrinsic crisp `12.00 px` text and horizontal scroll on mobile while keeping tablet compact views un-scrolled) alongside the existing `@media (min-width: 900px)` fit and `@media (max-width: 899px)` `min-width: 840px` / `.pv-compact { min-width: 570px; }` floors.
- **Tests and claims**: added four D4 regression checks in `tests/card.mjs` (balanced-paren domain corpus + dark `.model-bar` + whole-stylesheet paren balance, zero `var(--hpo-surface)` inside `.pv-*`, BoostStrip pairing + accent/plot contrast `>= 4.5:1`, `.pv-svg` base `width: auto` + mobile scroll floors), pinned the 11-sample ramp contrast check to `--hpo-plot`, and claimed the 49 `<style>`-injecting states in `tests/golden/card_claimed_drift.txt` (`editor_schema` byte-identical).

Alternatives considered:
- Shadowing `--hpo-surface: var(--hpo-plot)` inside `.pv-canvas, .pv-balance-strip` was rejected in favor of explicit `var(--hpo-plot)` on `.pv-*` rules so `--hpo-surface` keeps one meaning across the stylesheet.
- Adding `background: var(--hpo-surface-2)` to `.boost-row` was rejected because it alters matched-theme tile visuals; pairing `.boost-row`/`.boost-note`/`.boost-line` with `--hpo-text`/`--hpo-text-2` and giving `.boost-pill, .boost-act` `var(--hpo-plot)` preserves matched-theme appearance while closing all mismatched pairings.

## Head

`e03490e3c4c1cb2b17407ef44a0842e886d77885` (base `origin/main` `d7de0b05fb22349f9b7c58a4119450266cc92116`, `v11.0.3`, branch `handoff/r12-owner-process-flow-overhaul-p2`).

## Mutation proof

Each fix reverted individually in memory against the four D4 checks in `tests/card.mjs` (all 8 revert mutants killed, fixed control passes with `fails=0`):
- `control (fixed)` -> `ALIVE fails=0`
- `revert themeFallbacks (D4-s3-03)` -> `KILLED fails=1 [D4-s3-03]`
- `revert .pv-bg to --hpo-surface (D4-s1-01)` -> `KILLED fails=1 [D4-s1-01/D4-s3-01]`
- `revert .pv-canvas to --hpo-surface (D4-s1-01)` -> `KILLED fails=1 [D4-s1-01/D4-s3-01]`
- `revert .pv-bal-pill to --hpo-surface (D4-s1-01)` -> `KILLED fails=1 [D4-s1-01/D4-s3-01]`
- `revert .boost-row to --hpo-ink (D4-s1-01)` -> `KILLED fails=1 [D4-s1-01/D4-s3-01]`
- `revert .boost-pill background to transparent (D4-s1-01)` -> `KILLED fails=1 [D4-s1-01/D4-s3-01]`
- `revert .boost-note/.boost-line to --hpo-ink-2 (D4-s1-01)` -> `KILLED fails=1 [D4-s1-01/D4-s3-01]`
- `revert .pv-svg width: auto to width: 100% (D4-s1-02)` -> `KILLED fails=1 [D4-s1-02/D4-s3-02]`

No Python production files under `custom_components/` were modified, so `mutant_run.py` draws zero Python mutants.

## Null control

Failing-first run of the four new D4 checks in `tests/card.mjs` against unmodified `origin/main` (`d7de0b05fb22`):
- `D4-s3-03`: FAIL (`rgba fallback: dark got=background: var(--hpo-divider, #3a3a3a));`, `nested var fallback: ... #e1e1e1)));`, `unspaced comma: ... rgba(1,2,3,.4));`, `unbalanced=background: var(--hpo-divider, #3a3a3a))`)
- `D4-s1-01/D4-s3-01` (Process view): FAIL (`surfaceHits=28 pvBgPlot=false`)
- `D4-s1-01/D4-s3-01` (BoostStrip): FAIL (`.boost-row` used `--hpo-ink`, `.boost-pill, .boost-act` used `background: transparent`, `.boost-note, .boost-line` used `--hpo-ink-2`)
- `D4-s1-02/D4-s3-02` (`.pv-svg`): FAIL (`base=display: block; width: 100%; height: auto;`)

Headless Chromium verification (Python Playwright against `d7de0b05fb22` before vs `e03490e3c4c1` after, all 4 theme/`darkMode` pairings across tile+boost, plan+boost, setup+process, savings, advisor, health):
- Matched themes (`light+false`, `dark+true`): 0 low-contrast elements before and after (null control).
- `dark+false` mismatch before -> after: `.pv-title`/`.pv-hero` `1.06:1` -> cleared, `.pv-tone-crit` `2.61:1` -> cleared, `.pv-tone-warn` `2.88:1` -> cleared, `.pv-cap`/`.pv-bal-pill` `3.54:1` -> cleared, `.boost-row`/`.boost-label` `1.06:1` -> cleared, `.boost-pill` `2.95:1` -> cleared, `.boost-line` `3.54:1` -> cleared; 0 elements `< 4.5:1` after.
- `light+true` mismatch before -> after: `.pv-title`/`.pv-hero` `1.31:1` -> cleared, `.pv-tone-warn` `1.95:1` -> cleared, `.pv-tone-crit` `2.39:1` -> cleared, `.pv-cap`/`.pv-bal-pill` `2.78:1` -> cleared, `.boost-row`/`.boost-label` `1.31:1` -> cleared, `.boost-pill` `2.32:1` -> cleared, `.boost-line` `2.78:1` -> cleared; 0 elements `< 4.5:1` after.
- `.model-bar` dark mode: `background: var(--hpo-divider, #3a3a3a));` -> `background: var(--hpo-divider, #3a3a3a);`.
- Viewports (owner `M14` `vbW=1028`, compact `M01` `vbW=576`):
  - `M14` `1280x800`: `svgW=898`, `clientW=1172`, `scrollW=1172`, `minFontPx=10.49` (unchanged, zero desktop scroll).
  - `M14` `768x1024`: `svgW=840 -> 1028`, `scrollW=856 -> 1044`, `clientW=680`, `minFontPx=9.81 -> 12.00`.
  - `M14` `375x812`: `svgW=840 -> 1028`, `scrollW=856 -> 1044`, `clientW=311`, `minFontPx=9.81 -> 12.00`.
  - `M01` `768x1024`: `svgW=664 -> 576`, `clientW=680`, `scrollW=680`, `minFontPx=13.84 -> 12.00`.
  - `M01` `375x812`: `svgW=570 -> 576`, `clientW=311`, `scrollW=586 -> 592`, `minFontPx=11.88 -> 12.00`.

## Figures

- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 11 script(s) run, 33 scoped out` (`custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, `tests/card.mjs`, `tests/golden/card_claimed_drift.txt`).
- `node tests/card.mjs`: `ALL CARD CHECKS PASSED`.
- `node tests/card_drift.mjs origin/main`: `card_drift: 49 state(s) moved and claimed, 1 identical` (`editor_schema` identical).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (21 metrics).
- `python3 -m tools.audit.archscore.score --diff origin/main`: `Architecture score: dS +0.0000 NULL`.
- `tools.audit.archscore.metrics.card`: `card_dead_definitions=0`, `card_clone_copies=100`, `card_rule_copies=67`.
- `tests/card_browser.mjs`: not run under Node in this environment because Node `playwright` is not installed; equivalent Chromium checks ran via Python Playwright and CI executes `tests/card_browser.mjs`.

## Red checks

`none`

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
