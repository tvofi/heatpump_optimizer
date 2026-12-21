# Root-cause analysis: R11 Process Flow shipped defects (`v11.0.0`)

Triggered under `dev/governance/rules/defect-root-cause.md` (first trigger: defect reached released version `v11.0.0`, `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`).

**Producing group:** `R11-OWNER-SETUP-PROCESS-VIEW` (design `f60a68b943`, design verdict `62e1ec565f`, Part 1 PR `#4331` / `d04a1285ea`, Part 2 PR `#4359` / `7cb371d3e1`).
**Remediation group:** `R12-OWNER-PROCESS-FLOW-OVERHAUL` (`ADR-R12-037`, design-first; shipped view marked BETA until overhaul merges).

## 1. Named technical causes (reproduced on `v11.0.0` / `origin/main`)

1. **Thick dashed pipework was mandated by the design itself.**
   `design.md` (`f60a68b943`, section 2b and section 6(4)) specified `PROCESS_STROKES = { pipe: 8, dots: 3, halo: 14 }` and `.pv-pipe.est { stroke-dasharray: 12 6; }` (`custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:8904-8908`, `:17751`) for every segment with `label !== "measured"`. Residential installs do not meter every branch, so nearly every pipe rendered as an `8px` dashed stroke with `3px` animated dots (`0 16`) over a `14px` halo instead of clean solid schematic lines.
2. **Spaghetti routing, floating junction dots, and pipes crossing out of bounds.**
   `processGeometry()` (`heatpump-optimizer-card.js:18253-18292`) routes every non-junction segment blindly into global horizontal bands (`S`, `U`, `L`, `R`, `W`) using modulo wrap-around (`g.next++ % g.n`, `b.next++ % b.n`) with no shortest-path routing, no obstacle avoidance, no crossing minimization, and no `viewBox` containment check. The `cold` endpoint is placed as an open junction dot at the far bottom-left (`gutters[0].x, wY`), and tees (`j_supply_*`, `j_return_*`) are assigned to arbitrary gutters.
3. **Disconnected `pump_dhw` circulation pump.**
   `custom_components/heatpump_optimizer/process_plant.py:203` registers `pump_dhw` as a hosted part (`host="dhw_tank"`), and `_add_pipes()` emits zero pipes touching `pump_dhw.in` or `pump_dhw.out`. The renderer draws a floating pump symbol beside the DHW tank with degree 0.
4. **Incorrect two-tank hydraulic wiring carried into `main`.**
   In `#4359` round 1 (`d43d40bf04`), the PR body noted that Part 1's vocabulary placed the diverter's A leg and exchanger return differently from the reference plant, and attempted to carry it to `R11-OWNER-TWO-TANK-COUPLING-COP`. Round 1 blocked on the carry grammar (`carry-missing: own-group`), not on hydraulic validity; once the carry line was resolved, the wrong wiring shipped.
5. **Clipped vessel labels and reduced inline telemetry.**
   `processLabelBoxes()` (`tests/card.mjs`) checks synthetic JS character-count boxes rather than rendered SVG `<text>` bounds against vessel paths, missing collisions where `jacket`/`coil` crosses the DHW tank bottom curve. `design.md` section 2b also moved per-branch telemetry into a 6-tile KPI strip.

## 2. Named process state and evidence

**Primary state: `(c)` — The process was followed and did not produce the intended result.**
**Secondary state: `(a)` — No process required human/visual inspection of rendered Chromium screenshots against the approved mockup before approving a new UI/SVG view.**

| Stage | Ref / File | Why it passed a broken feature |
|---|---|---|
| Design | `design/r11-owner-setup-process-view` (`f60a68b943`, re-cut 5) | Specified a coordinate-free band-and-column table and hardcoded `8px` `12 6` dashed pipes; section 6(4) stated *"Shapes are free: the check reads paint and text, never geometry."* |
| Design review | `design-verdict/r11-owner-setup-process-view` (`62e1ec565f`, 5 rounds) | Audited privacy sanitization, token allow-lists, and text specs across 5 rounds (`architecture-unsound` -> `harness` -> `approve` -> `privacy` -> `approve`), with no rendered SVG/PNG comparison against the chosen mockup. |
| Part 1 + review | `#4331` (`d04a1285ea`), `verdict/4331` (`6c32610cd8`) | Verified `process_plant.py` against logical `layout_edges` and mutation kills (pinning the implemented graph) with no physical hydraulic connectivity check (allowing `pump_dhw` degree 0 and wrong two-tank port targets). |
| Part 2 + review | `#4359` (`7cb371d3e1`), `verdict/4359` (`547adbd131`, 3 rounds) | `842` surface checks, `954` plant cells, `ALL CARD CHECKS PASSED`, `49` claimed card drifts, `100%` mutation kills, and green CI. Round 3 was a delta review (`production_delta_files=0`). No reviewer inspected a rendered Chromium screenshot of `process_owner`. |
| Chromium CI | `tests/card_browser.mjs:419, 804, 1142` | **Critical blind spot:** all three DOM/overlap/overflow walkers skip the entire `<svg>` subtree (`if (el.closest("svg") ...) continue;`, `if (c.tagName.toLowerCase() !== "svg") walk(c);`). Outer dialog overflow was checked; zero SVG `<path>` or `<text>` elements inside `.pv-svg` were inspected. |

## 3. Class reach

- The `<svg>` subtree skip in `tests/card_browser.mjs:419, 804, 1142` blinds the real-browser geometry lane for **every** SVG in the card (Setup schematic, Process Flow, and Plan chart). The Plan chart was guarded by dedicated viewBox text-overlap checks (`tests/card.mjs:1402-1589`) and hero-screenshot checks (`docs/img/card/card-plan-chart.png`); Process Flow had neither rendered SVG geometry invariants nor screenshot review.
- `RELEASE_NOTES.md` contains `82` lines referencing card, SVG, layout, overlap, clip, or visual fixes across prior releases, establishing visual/SVG regressions as a recurring escape class when new views omit rendered geometry and screenshot gates.

## 4. Cost test (wall-clock per release cycle)

- `cost(defect)`: Round 11 design/review/build (5 design rounds + `#4331` + `#4359` 3 review rounds) + emergency BETA badge fix + `R12-OWNER-PROCESS-FLOW-OVERHAUL` (size L) ≈ **18–26 wall-clock hours**.
- `P(recurrence)`: **0.5 / release cycle** for major new or redesigned SVG views (supported by 82 historical card/SVG fix lines in `RELEASE_NOTES.md`).
- Expected loss: `cost(defect) × P(recurrence)` ≈ **9–13 h / cycle**.
- `cost(countermeasure, recurring)`:
  1. Hydraulic-graph invariants (`tests/plant_cells.py` / `tests/features_surface.py`) and real-Chromium `.pv-svg` geometry invariants (`tests/card_browser.mjs`): adds ~2–4 s per browser/surface run ≈ **0.05 h / cycle**.
  2. Rendered-PNG visual inspection in `design-review.md` and `fix-review.md` (triggered only when a design/PR adds or reshapes a card view or SVG diagram; ~2–4 PRs/cycle × ~3 min): ≈ **0.15 h / cycle**.
- Total recurring cost: **0.20 h / cycle ≪ 9–13 h / cycle** (~50× payback).

## 5. Countermeasures

1. **Product/test gates (state `(c)`, required inside `R12-OWNER-PROCESS-FLOW-OVERHAUL` before merge):**
   - **Hydraulic-graph invariants (`tests/plant_cells.py` / `tests/features_surface.py`):** every active non-hosted component (including circulation pumps such as `pump_dhw`) must have connected `in`/`out` pipes; zero unintended degree-1 dangling stubs; two-tank port wiring verified against physical conservation and expected port targets.
   - **Real-Chromium SVG geometry gate (`tests/card_browser.mjs`):** inspect `.pv-svg` using `getBoundingClientRect()` / `getBBox()` (without skipping `<svg>` inside Process Flow) to assert: (a) every `<path>` and `<text>` stays strictly within `viewBox` with margin, (b) zero `<text>` overlaps any vessel rim, pipe, or other text, (c) pipe-crossing count stays below a strict threshold, and (d) rendered desktop and mobile PNGs (light and dark) are written as review artifacts for `process_owner` and key matrix cells.
   - **Demonstration rule (`defect-root-cause.md`):** both new checks must be demonstrated **failing** on the `v11.0.0` Process Flow implementation and **passing** on the overhaul before merge.
2. **Governance/policy update (state `(a)`, separate policy PR requiring owner review per `CLAUDE.md`):**
   - Require visual inspection of rendered previews/Chromium screenshots (light and dark, desktop and mobile) against the approved mockup before `Design review: approve` (`dev/governance/roles/design-review.md`) and `Fix review: merge` (`dev/governance/roles/fix-review.md`) whenever a design or PR adds or reshapes a card view or SVG diagram.

## 6. Verification

- Defect evidence matches shipped code at `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (`origin/main`).
- Privacy scan: contains no host filesystem paths, no install-specific entity IDs or constants, and no personal opinions.
- Automated detector fail/pass demonstration is owed in `R12-OWNER-PROCESS-FLOW-OVERHAUL` before merge.
