## HPO Cloud Seat Dispatch: DESIGN-REVIEWER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/design-review.md` (adversarial review at pinned `design/<group>` head; push verdict to `refs/heads/design-verdict/<group>`).

--- SEAT ---
HPO_SEAT_KEY: role=design-reviewer group=r12-owner-process-flow-overhaul model=pro
- Role/Topic: `design-reviewer` / `r12-owner-process-flow-overhaul`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `3242e17374a07c7a84779186862c7251a4a58a68`
- Expected return ref(s): `refs/heads/design-verdict/r12-owner-process-flow-overhaul`

---

# Design Review: R12-OWNER-PROCESS-FLOW-OVERHAUL (`3242e17374`)

Review the design ref `origin/design/r12-owner-process-flow-overhaul` at SHA `3242e17374a07c7a84779186862c7251a4a58a68` (`design.md`, 274 lines) under `dev/governance/roles/design-review.md` and `dev/governance/roles/fix-review.md` step 17 (`#4798`).

## Scope & Context
- Base SHA: `31b63d0796e6b83e789fcedcfc744ad2de0c8125` (`#4806` + `#4805` already merged on `origin/main`).
- Companion PR: `#4799` (BETA badge on Process Flow tab).
- Shipped-defect RCA: `dev/audit/rca/r11-process-flow-shipped-defect.md`.
- Owner requirements (all 4 mandatory):
  1. Match the chosen design mockup (clean, cohesive HA dashboard aesthetic, crisp equipment symbols, compact typography, clean tabs/status pill).
  2. Clean, professional pipework (no fat dashed 8px bricks, no polka-dot flow markers, clean orthogonal routing, rounded elbows, minimal crossings, proper crossing bridges, no detours).
  3. Hydraulically coherent layout (zero dead-end pipes, zero dangling branches, zero grey terminal dots floating in space, zero degree-0 parts; every pipe connects a real source port to a real sink port matching the configured topology).
  4. Information parity with owner's existing HA process flow tab & full generalization across every supported setup combination (`tests/plant_cells.py` and `tools/audit/enumerate.py d12-installs`), with exhaustive Chromium + rendered PNG visual verification across every supported setup combination before approval/merge.

## Specific Visual Defects Visible in Owner's Two Screenshots (check design covers every one)
1. Fat brown/grey dashed rectangles for pipes (`8px` dashed) and chunky orange square dots (`stroke-dasharray: 0 16` style) instead of sleek hydraulic lines and subtle directional flow indicators.
2. Multiple pipes ending in mid-air with grey terminal dots (top-right above Circulation pump, bottom-left far left, and two grey dots between Buffer tank / Wood tank / Heat pump).
3. Vertical dashed pipes exiting the bottom of Wood tank and Hot water tank straight out the bottom edge of the viewport to nowhere.
4. Grotesque rectangular pipe loop detours above Buffer tank and far left above Wood boiler.
5. Many unnecessary crossings and pipes running straight across each other with no bridges/order.
6. Label clipping: `"Wood tank"` clipped on top-left corner of tank rounded cap; `"Hot water"` clipped on top-left corner of tank rounded cap; `"coil"` / `"jacket"` text colliding directly with bottom blue heating-coil squiggle curve inside Hot water tank.
7. Valve labeling & placement: 4-way mixing valve with floating `"M"` box sitting awkwardly off-center; diverter green butterfly valve floating between HP and DHW with pipes awkwardly colliding.
8. Owner's setup items required for info parity: Wood boiler + charging pump, Wood tank (top + bottom temps + stratification), 4-way mixing valve (with mode), Buffer tank (temp + stratification), Heat pump (state + flow temp + COP when configured), Circulation pump, Upper & Lower floor zones (temps + radiator bars), Hot water tank (temp + coil/jacket + circulation pump + to taps).
9. Both states shown in screenshots: running (heat pump green border + active orange flow) and idle (heat pump idle + muted flow) must stay clear and visually distinct.

## What to Check Adversarially
1. **Open decisions D-1 through D-4**: Verify each `decision: owner` item is genuinely an owner decision (not something the designer dodged), check whether any hidden decision is buried inside the prose without being surfaced, and state clearly what the owner needs to decide before fixer dispatch.
   - Specifically inspect D-1 (missing `mock H` artifact in repo): verify whether any mockup exists elsewhere on `origin` (refs/tags/branches) and whether `design.md` anchors concretely enough to build against once D-1 is resolved.
   - Specifically inspect D-2 (two-tank hydraulic wiring: `dhw_tank.coil_out` and `diverter.a` manifold tees vs changing `process_plant.py`) and verify the physical hydraulics make sense on the owner's two-tank joined setup!
   - Specifically inspect D-3 (`pump_dhw` closed VVC recirculation loop).
2. **Router & layout feasibility**: Check §4–§7 of `design.md` (read the entire file at `3242e17374a07c7a84779186862c7251a4a58a68:design.md`). Verify the 6-column/2-row port-and-channel router handles worst-case cells (954 `plant_cells`, combi `internal_coil`, `two_tank_4way` joined with wood boiler + wood coil + hybrid + PV + cooling + room_heat_source) without port collisions, label collisions, or horizontal scrolling on `1280x800` desktop.
3. **Visual verification gate**: Verify §8 (`HPO_PROCESS_MATRIX_OUT` matrix `M01`–`M14` + `S1`–`S4`) truly covers every supported setup combination (compare against `tests/plant_cells.py` and `tools/audit/enumerate.py d12-installs`) — flag any missing topology/coupling/DHW/emitter/extra-feature combination!
4. **Line citations & budgets**: Spot-check line citations against `31b63d0796` (card JS, `process_plant.py`, `tests/features_surface.py`, `tests/card_browser.mjs`) and check the PR 1 / PR 2 / PR 3 split, golden claims, and `card.py` archscore / `structure_budgets.json` constraints.
5. **No production edits**: Confirm `3242e17374` touches only `design.md`.

## Output & Push
Push your verdict ref cleanly (`design-verdict/r12-owner-process-flow-overhaul`) with exact verdict line:
`Design review: approve <3242e17374a07c7a84779186862c7251a4a58a68>` or `Design review: revise <3242e17374a07c7a84779186862c7251a4a58a68>` (or `block` if missing mockup D-1 prevents approving the visual contract).
Do NOT use any host-absolute paths in your report or pushed ref.
