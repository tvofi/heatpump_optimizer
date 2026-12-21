## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=r12-owner-process-flow-overhaul model=pro
- Role/Topic: `designer` / `r12-owner-process-flow-overhaul`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/design/r12-owner-process-flow-overhaul`

---

# Task: Design `R12-OWNER-PROCESS-FLOW-OVERHAUL` (`designer.md`)

Read `CLAUDE.md`, `dev/governance/roles/designer.md`, `dev/governance/roles/fix-review.md` (especially step 17 visual check!), and the shipped-defect RCA merged in `#4797` + policy merged in `#4798`.
Start from current `origin/main` (after `#4806` and `#4805` merged!).
This is a **design-only** group — do NOT edit production code.
Push your architect note to:
- `refs/heads/design/r12-owner-process-flow-overhaul` (containing `design.md`)

## Owner requirements (verbatim intent — ALL 4 mandatory)
1. **Match the chosen design mockup**: the shipped Process Flow schematic does NOT look like the chosen design mockup; bring layout, component geometry, typography, tank/pump/valve iconography, spacing, and colour/flow encoding faithfully in line with the chosen mockup.
2. **Clean, professional pipework**: eliminate visually grotesque pipework (awkward bends, unnecessary crossings, cluttered dashed routing, arbitrary detours); use clean orthogonal routing, consistent stroke weight/dash rhythm, rounded elbows, clear directional flow indicators, and minimal crossings.
3. **Hydraulically coherent layout**: eliminate dead-end pipes, branches that start/end nowhere, and disconnected flows. Every pipe connects a real source port to a real sink port consistent with the actual configured hydraulic topology.
4. **Information parity & full generalization**: render the owner's setup with the **same amount of information** as the Home Assistant process flow tab (boiler, wood tank top/bottom temps, buffer tank temp, heat pump state + flow temp, circulation pump, mixing valve + mode, diverter valve, upper/lower floor zone temps + bars, DHW tank + jacket/coil + circulation + to-taps, charging pump, active flow highlighting, supply/return differentiation), **and generalize cleanly across ALL supported setups** (`tests/plant_cells.py` / `enumerate.py d12-installs`).

## Mandatory verification plan (must be baked into `design.md`)
- Define an **exhaustive visual verification matrix** covering **every supported setup combination** (1-zone, 2-zone, with/without wood boiler, with/without wood tank, with/without buffer tank, with/without DHW, with/without mixing valve, with/without diverter valve, coil vs jacket DHW, active heating vs DHW vs idle vs wood charging states, dark & light themes, narrow/wide viewports).
- Specify automated **headless Chromium rendering + PNG capture** of every cell plus programmatic **topology/geometry invariants** (zero dangling pipe endpoints, zero overlapping text/badges, zero disconnected components, every active node/port rendered cleanly).
- Every rendered PNG must be **visually inspected** by the fixer and independently re-rendered and inspected by the fix reviewer (`fix-review.md` step 17) before approval/merge.

## Deliverables
1. Detailed `design.md` specifying:
   - Exact data contract (reusing `#4805`/`#4806` seams, zero duplicated topology logic).
   - Port-and-channel orthogonal pipe router (explicit channel assignments per topology variant, preventing crossings and dangling stubs).
   - Visual component spec matching the chosen mockup (tanks, boiler, heat pump, pumps, 3-way/4-way valves, house zones, labels, active/idle flow styling).
   - Generalization rules across every supported cell in `tests/plant_cells.py` / `enumerate.py d12-installs`.
   - Exhaustive Chromium + PNG verification plan & programmatic geometry/topology assertions.
   - Clean implementation split (respecting structural ratchet & card bundle size budgets).
2. Zero host-absolute paths, no opinions, no `Co-Authored-By`.
3. Do NOT touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
