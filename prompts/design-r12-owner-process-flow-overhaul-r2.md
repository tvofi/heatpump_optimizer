## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=r12-owner-process-flow-overhaul model=pro
- Role/Topic: `designer` / `r12-owner-process-flow-overhaul`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `dab453011540f69a8214ba14bd5273252dffb8fa`
- Expected return ref(s): `refs/heads/design/r12-owner-process-flow-overhaul`

---

# Design Round 2: `R12-OWNER-PROCESS-FLOW-OVERHAUL`

Revise `design.md` from Round 1 (`origin/design/r12-owner-process-flow-overhaul` @ `3242e17374a07c7a84779186862c7251a4a58a68`) against Round 1 verdict `origin/design-verdict/r12-owner-process-flow-overhaul:verdict.md` (`e7e129385c`), base `origin/main` (`dab4530115`), and the owner's final resolved decisions below.

**Design-only commit**: push orphan ref `refs/heads/design/r12-owner-process-flow-overhaul-r2` containing `design.md` only. Zero production edits. Zero host-absolute paths, zero private entity IDs, zero opinions/attribution trailers.

## Resolved Owner Decisions (ALL locked — do NOT re-open D-1, D-2, D-3!)

1. **D-1 (RESOLVED — Visual target & style):**
   - **Simplified, sleek, professional control-room view** styled strictly in the integration's own theme and color tokens (`CARD_TOKENS`, `CARD_SCALE_TOKENS`, `themeFallbacks` — zero raw hex/rgb/hsl in `.pv-*` CSS).
   - **KPI bar at the top** summarizing key system states/metrics cleanly above the schematic (compact control-room strip matching the integration's typography & pill/card language).
   - **Functional/hydraulic visual language** inspired by the owner's live `vedpanna` dashboard (captured visually & described below — no `mock H` file exists):
     - Domed cylindrical vessels with smooth vertical temperature gradient fill, subtle internal sight-glass level indicator, sensor probe dots with small status indicator, clean centered kWh/%/temp text (never clipped on rounded caps, never colliding with internal coil/jacket curve).
     - Thin, crisp cased pipes (~3-4 px warm temperature ramp matching a compact top-right min/max legend bar, dark subtle casing) — zero fat 8px dashed bricks, zero chunky polka-dot squares.
     - Active flow indicated by subtle animated dashed centerline / directional chevron/triangle arrows ONLY where flow > 0 (speed proportional to mass flow, honest direction, respecting `prefers-reduced-motion`). Inactive pipes render solid/muted with zero motion.
     - True tees/junctions marked with a clean dot; non-junction crossings rendered with a crisp bridge hop/gap.
     - Clean equipment icons: upright wood boiler (flue + firebox embers/flames only while burning), dashed charging-pump/laddomat symbol, centered green 4-way mixing valve with attached `M` actuator badge, glowing run-ring circulation pump, 3-way A/B diverter valve with lit active port leg, outdoor heat pump unit with 3-blade fan + clean compact metric badge strip (`outdoor`, `power`, `supply/return`, `COP` when configured), zone radiator/underfloor emitter icons + temp + bars.
     - Compact bottom mass-balance flow readout strip distinguishing **measured**, **set**, **assumed**, and **calculated** (e.g., energy-balance derived return temp & tank draw split).

2. **D-2 (RESOLVED — Option B: align backend + tests to real `two_tank_4way` hydraulics):**
   - Update `process_plant.py` AND `tests/features_surface.py:6574-6598` (`_pv_charge_legs`) + `tests/card.mjs:16783-16786` in lockstep in PR 1/PR 2 for `two_tank_4way` (`joining_pipe`):
     - Wood tank and buffer tank coupled in parallel via **top U-shaped pipe** (up from both front top ports, across, down) and **bottom U-shaped pipe** (down from both front bottom ports, across, up).
     - All tank ports used on the **front face** (top, middle, bottom).
     - **4-way mixing valve** sits between the two tanks: draws from middle port of each tank + a T from the bottom pipe (return/bypass leg); feeds both floors in parallel.
     - **Diverter port A tees into `buffer_tank.mid`** (same port the 4-way valve draws from); **port B feeds the DHW tank jacket/coil**.
     - **Heat pump inflow comes from a T on the bottom pipe (`j_inlet`)**.
     - **House return + DHW jacket/coil return (joined by a T) return into the bottom pipe (`j_inlet`)**.
     - **Cold water passes through the wood-tank preheat coil, then into the DHW tank**.
     - **Wood boiler charges the wood tank (top in, bottom out) through the charging pump**.
   - Check golden claims impacted by PR 1 (`coord_dhw.json`, `coord_two_zone.json`, `coord_all_features.json`, `coord_grid_fee.json`, `coord_pv_forecast_sensor.json`, `config_flow.json`).

3. **D-3 (RESOLVED — omit `pump_dhw` when `vvc_pump_entity` is not present/assigned):**
   - Do NOT emit `pump_dhw` when `vvc_pump_entity` is absent/unassigned. Update `tests/features_surface.py:6537` in lockstep in PR 1.
   - When `vvc_pump_entity` IS assigned, wire `pump_dhw` into a closed VVC recirculation loop (`j_taps -> pump_dhw -> dhw_tank.recirc_in`).
   - Also explicitly state in §2/§3 whether `recirc_in` belongs on `process_plant.py` (`dhw_tank.ports`) or card-side `processNetwork` (keeping `process_plant.py` minimal & honest).

4. **Requirement #5 (NEW MANDATORY — Visual mass-balance conservation):**
   - All measured, modelled/calculated, or assumed mass balances must add up **visually** — flow cannot disappear to nowhere!
   - At every node, manifold tee, tank, valve (3-way/4-way mixing, diverter), pump, and closed loop (space heating, boiler charging, tank coupling, DHW/VVC potable + recirculation), total inflow must equal total outflow both numerically (`processSolve` residual `< 1e-9`) and visually.
   - No active supply leg without its matching active return leg; no active branch ending in an idle/zero sink or vice versa; no hidden split/merge that makes flow appear to vanish.
   - Automated conservation test across ALL `tests/plant_cells.py` cells and ALL run states `S1`-`S4`, plus visual verification in rendered PNGs.

## Round 1 Blocking Revise Points to Fix Completely (read `e7e129385c:verdict.md` in full!)

1. **`potable` side vs `0.05 kg/s` recirc contradiction** (`design.md:85,87,89`): narrow the zero-flow rule in `processFlows` to `s.to === "taps"` and the cold inlet chain (excluding `dhw_tank.hot_out -> j_taps`), or give `dhw_tank.hot_out -> j_taps` a distinct `side` so `j_taps` and `dhw_tank:potable` are NEVER overconstrained/inconsistent in `processSolve`.
2. **§4 column/row/routing contradictions** (`design.md:103,129-130,174`):
   - Route `buffer_tank` left face to `mixing_valve` right face (adjacent faces, not wrapping across both!).
   - Place `hybrid_source` cleanly between `heat_pump` and `diverter` (or widen Row B corridor) and specify its risers/channels.
   - Reserve `cooling`'s explicit slot in §4 table with clearance vs `heat_pump` badges and `CH_HP_RETURN`.
   - Specify exact port faces and riser order for `combi` `buffer_tank.top -> dhw_tank.coil_in` and `buffer_tank -> lower_zone.in` / `slab_shunt.a` passing Col 5 (`pump_space`).
3. **Invalid setup configurations in §6 & §8** (`design.md:206,258`):
   - Replace `mixing_valve_mode: "auto"` with `"smart_read"` and/or `"smart_write"` (actual `mixing_valve.SELECTABLE_MODES`).
   - Set `M13` (`valve_upper_direct_slab`) to `wood=False` (the 28 cells that actually resolve to `valve_upper_direct_slab`).
4. **Incomplete visual verification matrix & legibility floor** (`design.md:142-144,163,237,244-262`):
   - Include ALL missing combinations noted by the Round 1 reviewer (`two_tank_4way` + `separate` + `joining_pipe`, `buffer=absent`, no DHW, `single_tank_valve` + `buffer=absent`, `single_tank_valve` + `wood` + 1-zone / separate DHW, `no_valve` + `combi`, `room_heat_source` on `upper_zone`, `upper_floor_emitter`/`lower_floor_emitter` `radiator` vs `underfloor` vs mixed, `meter_leg === "common"` vs `"a"`, etc.) — and add emitter-varied cells to `tests/plant_cells.py` in PR 1.
   - Check D-4 (design-stage previews waived in favor of PR 2 prototype + mandatory `fix-review.md` step 17 full PNG inspection before merge) and address the 3 hidden prose decisions flagged by Round 1 (`0.05 kg/s` nominal VVC flow explicitly labelled `assumed`, chevron shimmer vs `.pv-dots` single-animation compatibility with `tests/card.mjs:16913`, solid temperature-colored pipe + dashed active centerline vs `docs/dashboard-card.md:1030-1035`).
5. **Carries `dr-1` through `dr-7`**: incorporate every single one from `e7e129385c:verdict.md` (coordination with `R12-NZONE-PHYSICS`/`R12-NZONE-CARD-DOCS`, `pages.json` unchanged check, `card.py` archscore metrics, full `read.num` -> `read.temp` enumeration, `process.*` i18n keys across all 6 locales, `(b3)` numeric literal allow-list check, line citation fixes `:17960-19051` and `valve_outlet_temp_entity`).

Push orphan ref `refs/heads/design/r12-owner-process-flow-overhaul-r2` containing `design.md` only and report the full 40-hex commit SHA and summary.
