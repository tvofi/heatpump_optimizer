# Design: `R12-OWNER-PROCESS-FLOW-OVERHAUL` (Round 3)

- **Base SHA (`origin/main`):** `dab453011540f69a8214ba14bd5273252dffb8fa` (includes `#4806` `954510d617`, `#4805` `31b63d0796`, `#4807` `a68c4768dc`, and `#4799` `dab4530115`)
- **Round 1 ref & verdict:** `origin/design/r12-owner-process-flow-overhaul` (`3242e17374a07c7a84779186862c7251a4a58a68`), verdict `origin/design-verdict/r12-owner-process-flow-overhaul:verdict.md` (`e7e129385ca13afe6f05c424470643fa6a195f9d`)
- **Round 2 ref & verdict:** `origin/design/r12-owner-process-flow-overhaul-r2` (`8b256778c9bc59cae09e3d816e1c680e4234f55f`), verdict `origin/design-verdict/r12-owner-process-flow-overhaul-r2:VERDICT.md` (`aadf5470eacdbf59c86a44c3f943fda4dfc1d159`)
- **Shipped-defect RCA:** `dev/audit/rca/r11-process-flow-shipped-defect.md` (`#4797`, `ea0227a431`)
- **Visual-review policy:** `dev/governance/roles/design-review.md` step 4 and `dev/governance/roles/fix-review.md` step 17 (`#4798`, `6edbafa14b`)
- **BETA badge status:** `#4799` is merged at `dab4530115` (`process.beta`, `.pv-beta`, `README.md:1056-1059`, `docs/dashboard-card.md:1018-1021`, `tests/doc_claims.py:4939-4940`, `tests/card.mjs:17000-17003`); PR 3 removes it after PR 2 passes step 17 sign-off
- **Size:** `L` (design-only orphan ref; zero production code edited here)
- **No finder harness:** owner report (`dev/audit/rca/r11-process-flow-shipped-defect.md` + Round 2 owner rulings); failing assertions and Chromium detectors are specified in §8.

## 1. Owner requirements & measured baseline (`dab4530115`)

All five requirements are mandatory:

1. **Control-room visual standard (D-1)** — sleek, token-strict schematic matching §5's functional/hydraulic language inspired by the live `vedpanna` dashboard, using only `CARD_TOKENS`, `CARD_SCALE_TOKENS`, and `themeFallbacks`.
2. **Clean, professional pipework** — orthogonal routing on an 8 px base grid, thin crisp cased pipes (3–4 px warm temperature ramp + ramp legend bar), rounded elbows, true tees marked with dots, non-connecting crossings rendered with localized bridge cutouts, subtle animated dashed centerline + static chevrons only where flow > 0 (respecting `prefers-reduced-motion`).
3. **Hydraulically coherent layout (D-2 Option B, D-3)** — zero dead-end pipes, zero dangling branches, zero degree-0 parts; real `two_tank_4way` pipework in `process_plant.py`; `pump_dhw` emitted only when `vvc_pump_entity` is assigned.
4. **Information parity & full generalization** — KPI strip at top, inline equipment telemetry, zone emitters (`radiators` / `floor`), compact bottom mass-balance flow readout strip distinguishing `measured` / `set` / `assumed` / `calculated`, across every cell in `tests/plant_cells.py` and `tools/audit/enumerate.py d12-installs`.
5. **Visual & numerical mass-balance conservation** — at every node, tee, tank, valve, pump, and closed loop, total inflow equals total outflow numerically (`processSolve` residual `< 1e-9`) and visually (no active supply without matching return), verified by automated tests across all `tests/plant_cells.py` cells and all run states `S1`–`S8` plus rendered PNG inspection.

Measured baseline at `dab4530115` (`954` `tests/plant_cells.py` cells including `22` `d12-installs`, `896` cartesian, `36` toggles/bases):
- Distinct topology counts (explicit equivalence keys): **`52` distinct pipe sets** (`edge, side, from_port, to_port, via, leg`); `60` with `templates`; `65` with `part_ids`; `87` with `part_id + presence`; `105` with `part_id + presence + variant + exchanger + wood_coil`. (`82` is the count of `two_tank_4way` diverter cells; `107` total `two_tank_4way` cells.)
- `heatpump-optimizer-card.js`: `1,131,507` bytes / `22,151` lines; Process View JS `:17987-19077` (`1,091` lines / `55,734` bytes); CSS `:9067-9111` (`45` lines / `3,124` bytes including `.pv-beta`).
- `tools/audit/archscore/metrics/card.py` baseline: `card_dead_definitions = 0`, `card_clone_copies = 100`, `card_rule_copies = 67` (`tokens: 116563`, `functions: 687`, `clone_classes: 31`, `rule_classes: 21`).
- `tests/structure_budgets.json`: `21` metrics (excl. `recorded_at`); `tests/card_drift.mjs:722` `MAX_BUFFER = 64 << 20`; `custom_components/heatpump_optimizer/frontend.py:27` single bundle.
- `tests/mutation_ledger/killed_by/process_plant.py/`: `51` pinned mutation files.

| Defect | Measured at `dab4530115` | Source |
|---|---|---|
| Fat dashed pipes / polka-dot flow | `PROCESS_STROKES = { pipe: 8, dots: 3, halo: 14 }`, `.pv-pipe.est { stroke-dasharray: 12 6; }`, `.pv-dots { stroke-dasharray: 0 16; }` | `heatpump-optimizer-card.js:9081-9088`, `:18001` |
| Spaghetti crossings | `954 / 954` cells cross (`13,217` total); max `34` (`single_tank_valve` + `wood` + `combi internal_coil`); owner cell `14` | `processGeometry` (`:18444-18544`), modulo `take`/`lane` (`:18495-18499`) |
| Canvas overflow | `viewBox` `976–1488 × 800`; `.pv-canvas { overflow-x: auto }` scrolls horizontally even at `1280 px` | `heatpump-optimizer-card.js:9077-9078`, `:18007-18012` |
| Disconnected `pump_dhw` | Degree `0` in `795 / 954` cells (`components = 2`); `PROCESS_PUMPS.dhw_circulation` sets `ports: {}` | `process_plant.py:204`, `heatpump-optimizer-card.js:18053` |
| Multi-pipe port collisions | On owner cell: `heat_pump.in` receives both `j_inlet` and `dhw_tank.coil_out`; `buffer_tank.top` receives both `diverter.a` and `wood_tank.top` | `processCouple` (`:18139-18165`), `process_plant.py:140-150`, `:257-277` |
| Emitter constant mismatch | `presets.py:118-119` publishes `"floor"` / `"radiators"`; card checks `"underfloor"`, so floor serpentine never renders (`0` emitter-varied cells in `tests/plant_cells.py`) | `heatpump-optimizer-card.js:18810`, `tests/card.mjs:16741`, `tests/plant_cells.py` |
| Clipped vessel labels & hidden telemetry | `processLabelBoxes` skips valves (`if (row.valve) return;`); `jacket`/`coil` crosses DHW bottom curve; `vvc_pump_entity`, `mixing_valve_target_entity`, `valve_outlet_temp_entity` text chip (note: `valve_outlet_temp_entity` already drives pipe colour via `PROCESS_PROBES.mixing_valve.ab` at `:18668`), `heat_pump_cop_entity`, and zone comfort bars are omitted | `heatpump-optimizer-card.js:18612`, `:18668`, `:18757-18760`, `:18822-18875` |
| Browser geometry blind spot | `tests/card_browser.mjs:1251` skips every non-`<text>` SVG element | `tests/card_browser.mjs:1247-1276` |

## 2. Resolved owner decisions & recorded design choices

All decisions below are **locked** — do not re-open during implementation:

- **D-1 (Visual reference — locked):** Mockup file matching is waived in favour of §5's control-room token/component specification inspired by live `vedpanna` hydraulics: top KPI bar, domed cylindrical vessels with smooth vertical `<linearGradient>` temp fill, internal sight-glass level indicator, sensor probe dots, clean centered kWh / % / temp text; thin crisp cased pipes (3–4 px warm temperature ramp + legend bar); subtle animated dashed centerline + static chevrons only where `|m| >= 0.01 kg/s` (respecting `prefers-reduced-motion`); tee dots vs localized crossing bridge cutouts; clean equipment icons; compact bottom mass-balance flow readout strip distinguishing `measured` / `set` / `assumed` / `calculated`. Zero raw hex/rgb/hsl in `.pv-*` CSS.
- **D-2 Option B (`two_tank_4way` real hydraulics — locked):** Align `process_plant.py` + `tests/features_surface.py:6574-6598` + `tests/card.mjs:16769-16794` in lockstep to the real `two_tank_4way` pipework: top and bottom U-shaped coupling pipes on the front face (`tanks === "joined"`); 4-way mixing valve between tanks drawing from middle ports + a T from the bottom pipe (`j_c`), feeding both floors in parallel; diverter port `A` tees into `buffer_tank.mid` (`j_buf_mid`), port `B` feeds DHW jacket/coil; heat pump inflow draws from a T on the bottom pipe (`j_inlet`); house return + DHW jacket/coil return join at a T (`j_ret_hp` / `j_hp_return`) returning into the bottom pipe (`j_inlet` on `joining_pipe`, `j_buf_bot` on `buffer_bottom`); cold water passes through the wood-tank preheat coil then into `dhw_tank.cold_in`; wood boiler charges `wood_tank` (top in, bottom out) through `pump_boiler`.
- **D-3 (`pump_dhw` & `recirc_in` ownership — locked):** Omit `pump_dhw` (and `recirc_in`) whenever `vvc_pump_entity` is absent/unassigned; update `tests/features_surface.py:6537` and `:6698` in lockstep in PR 1. **`recirc_in` belongs on `process_plant.py` (`dhw_tank.ports`)**, emitted conditionally alongside `pump_dhw` when `bool(config.get(CONF_VVC_PUMP_ENTITY))` (matching `wood_tank`'s conditional `coil_in`/`coil_out` pattern at `process_plant.py:160`). Card-side `processNetwork` owns only the VVC loop segments (`j_taps`, `j_taps -> pump_dhw.in`, `pump_dhw.out -> dhw_tank.recirc_in`), never inventing vessel ports.
- **D-4 (Design-stage previews — routed/waived for design ref):** Because this orphan commit carries no production code and the authoring sandbox lacks Playwright `node_modules`, design-stage rendered previews are waived in favour of the PR 2 prototype branch plus **mandatory** `fix-review.md` step 17 full PNG inspection via `HPO_PROCESS_MATRIX_OUT` before PR 2 merges.
- **Recorded product choices (previously hidden in Round 1 prose):**
  1. **Nominal VVC recirculation flow (`0.05 kg/s` = `3.0 L/min`):** When `vvc_pump_entity` is assigned and `on` without a VVC flow meter, `processFlows` assigns `0.05 kg/s` on `pump_dhw.out -> dhw_tank.recirc_in` with explicit `label: "assumed"` (never `"measured"`); when `off` or `null`, assigns `0` (`label: "calculated"`).
  2. **Single animation (`@keyframes pv-flow` only):** No second animation (no chevron shimmer pulse). Flow motion uses `.pv-dots` re-styled as a subtle dashed centerline (`stroke-dasharray: 4 10`, `stroke-width: 1.5`, disabled under `prefers-reduced-motion: reduce`), paired with **static** tangent-rotated SVG chevron arrowheads at run midpoints. Preserves `tests/card.mjs:16891-16892` and `:16913`.
  3. **Solid temp-colored cased pipes replacing `12 6` dashed `est` strokes:** Primary pipes render solid so un-metered residential installs avoid dashed clutter; provenance (`measured` / `set` / `assumed` / `calculated`) moves to the compact bottom mass-balance readout strip, `data-label` attributes, and KPI captions. `docs/dashboard-card.md:1035-1041` updates in PR 2 to match.

## 3. Owning seam & exact data contract

One owner per concern (`tests/seam_map.json`, `fixer.md` step 17), zero duplicated topology logic:

| Concern | Owning module | Role in overhaul |
|---|---|---|
| Layout catalog, edges, slots, attributes | `custom_components/heatpump_optimizer/topology.py` (`LAYOUTS` `:824`, `layout_edges` `:929`, `describe_setup` `:1036`, `"plant"` `:1175`) | Unchanged caller |
| Plant parts, ports, pipes, junctions, templates, `meter_leg`, `estimate` | `custom_components/heatpump_optimizer/process_plant.py` (`describe_plant` `:280-316`) | D-3 conditional `recirc_in` + `pump_dhw` (`:190-205`); D-2 Option B `two_tank_4way` tees/ports (`:109-150`, `:242-278`) |
| Plumbing answers write path | `custom_components/heatpump_optimizer/valve_store.py:89`, `process_plant.py:176-178`, `services.py:254` | Unchanged |
| Theme tokens & scale | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`CARD_TOKENS` `:8354-8383`, `CARD_SCALE_TOKENS` `:8399-8406`, `themeFallbacks` `:8433-8437`) | Reused verbatim; zero raw hex/rgb/hsl in `.pv-*` CSS |
| Temperature unit normalization | `heatpump-optimizer-card.js:14105-14112` (`tempToCelsius`) | Reused inside `processReader.temp(key)` |
| Network expansion, flow solver, router, SVG, KPI & balance strip | `heatpump-optimizer-card.js:17987-19077` | Rewritten in place (single bundle per `frontend.py:27`) |

```mermaid
sequenceDiagram
    participant T as topology.py (describe_setup)
    participant P as process_plant.py (describe_plant)
    participant R as card: processReader (tempToCelsius)
    participant N as card: processNetwork + processCouple
    participant F as card: processFlows + processSolve
    participant G as card: processGeometry (port-and-channel)
    participant V as card: processSvgHtml + processTilesHtml + processBalanceStripHtml

    T->>P: config, ThermalParameters, active_edges, zone_emitters
    P-->>T: plant {parts (+cond recirc_in/pump_dhw), pipes (two_tank_4way Option B), junctions, templates}
    T-->>R: topo.slots + hass.states
    T-->>N: topo.plant
    N-->>F: nodes, segments (+boiler loop, +cond VVC recirc, +manifold tees), junctions
    R-->>F: normalized °C / kW / kg·s⁻¹ / on-off readings
    F-->>G: signed flows, labels (measured/set/assumed/calculated), run state
    N-->>G: topological adjacency
    G-->>V: boxes, face-aware ports, channel polylines, crossings, label boxes, viewBox
```

### Contract deltas

1. **`process_plant.py:_add_dhw()` (`:190-205`) — D-3:**
   - Gate both `recirc_in` and `pump_dhw` on `has_vvc = bool(config.get(CONF_VVC_PUMP_ENTITY))`:
     `recirc = ("recirc_in",) if has_vvc else ()` on `dhw_tank.ports`; emit `pump_dhw` (`ports: ("in", "out")`, `role: "dhw_circulation"`, `host: "dhw_tank"`) only when `has_vvc` is true.
   - `plant["pipes"]` stays strictly equal to `layout_edges` (`tests/features_surface.py:6512-6516`); no non-edge pipe is added to `plant["pipes"]`.
2. **`process_plant.py` (`two_tank_4way` only) — D-2 Option B:**
   Let `buf_mid = "buffer_tank.supply" if absent else "buffer_tank.mid"`, `buf_bot = "buffer_tank.return" if absent else "buffer_tank.bottom"`, `sep_dhw = ("heat_pump", "dhw_tank") in b.edges and "diverter" in b.parts`, `combi = ("buffer_tank", "dhw_tank") in b.edges`, `joining = p.pump_inlet == PUMP_INLET_JOINING_PIPE`:
   - **Supply:**
     - `("heat_pump", "buffer_tank")`: `heat_pump.out -> j_buf_mid` (`via: [..., "diverter"]` if `sep_dhw`, `leg: "a"` if `sep_dhw`).
     - `("buffer_tank", "mixing_valve")`: `buf_mid -> j_buf_mid`, `j_buf_mid -> mixing_valve.b`.
     - `("wood_tank", "mixing_valve")`: `wood_tank.mid -> mixing_valve.a`.
     - `("mixing_valve", "upper_zone" | "lower_zone")`: unchanged via `j_supply_mixing_valve` and `pump_space`.
     - `("heat_pump", "dhw_tank")` (`sep_dhw`): `heat_pump.out -> dhw_tank.coil_in` (`via: [..., "diverter"]`, `leg: "b"`).
     - `("buffer_tank", "dhw_tank")` (`combi`): `j_buf_mid -> dhw_tank.coil_in` (`buf_mid` stays single-stub).
     - `("wood_tank", "dhw_tank")` (`dhw_coil`): `wood_tank.coil_out -> dhw_tank.cold_in` (`side: "potable"`).
   - **Return when `joining` (`pump_inlet == "joining_pipe"`):**
     - `upper_zone.out` / `lower_zone.out` (+ `dhw_tank.coil_out` if `combi`) → `j_return_mixing_valve`.
     - If `sep_dhw`: `j_return_mixing_valve -> j_ret_hp` and `dhw_tank.coil_out -> j_ret_hp` (`leg: "b"`); `j_ret_hp -> j_inlet` (no `leg`, combined return). Without `sep_dhw`: `j_return_mixing_valve -> j_inlet`.
     - `j_inlet -> heat_pump.in` (no `leg`, combined return) and `j_inlet -> j_bottom_buf`.
     - `j_bottom_buf -> buf_bot`, `j_bottom_buf -> j_c`, `j_c -> mixing_valve.c`, `j_c -> wood_tank.bottom`.
   - **Return when `buffer_bottom` (`pump_inlet == "buffer_bottom"` or `None` typical):**
     - `j_return_mixing_valve` feeds `mixing_valve.c`, `wood_tank.bottom`, and `j_buf_bot`.
     - `j_buf_bot -> buf_bot`, plus `j_buf_bot -> j_hp_return` (if `sep_dhw`, joined with `dhw_tank.coil_out -> j_hp_return` `leg: "b"` and `j_hp_return -> heat_pump.in` no `leg`) or `j_buf_bot -> heat_pump.in` (if no `sep_dhw`).
   - **Every edge preserves `sides == ["return", "supply"]` (or `["potable"]` for `wood_tank -> dhw_tank`) and every junction has `inDeg >= 1` and `outDeg >= 1`** (`tests/features_surface.py:6512-6525`). Every vessel port has `fanInOut === 1`.
   - **Non-`two_tank_4way` layouts (`no_valve`, `single_tank_valve`, `valve_upper_direct_slab`, `slab_shunt`):** `plant["pipes"]` unchanged (avoids moving `coord_dhw.json` / `coord_all_features.json` diverter legs).
   - **Mass-balance check on `two_tank_4way` (`joined`, `joining_pipe`, `sep_dhw`):** `m_house = m_mv_a + m_mv_b + m_mv_c`; `j_ret_hp` passes `m_house + m_dhw_ret` to `j_inlet`; `j_inlet` sends `m_hp_in = m_hp_a + m_dhw_ret` to `heat_pump.in` and `m_house - m_hp_a` to `j_bottom_buf`; `j_bottom_buf` sends `m_buf_mid = m_mv_b - m_hp_a` to `buffer_tank.bottom` (negative while charging buffer) and `m_mv_c + m_mv_a` to `j_c`; `j_c` sends `m_mv_c` up to `mixing_valve.c` and `m_mv_a` to `wood_tank.bottom`; `j_buf_mid` receives `m_hp_a + m_buf_mid = m_mv_b` into `mixing_valve.b`. Every node sums identically to `0`.
3. **`processReader(topo, states)` (`heatpump-optimizer-card.js:18199-18211`):**
   - Add `temp(key)`: `const v = processNumber(state(key)); return v === null ? null : tempToCelsius(v, unit(key));` (guards `tempToCelsius` `:14105-14112` against non-finite). Add `str(key)` for enum sensors (`heat_pump_mode_entity`).
   - Move **every** temperature `read.num(...)` consumer to `read.temp(...)` (carry `dr-4`): `processLift` (`:18215-18216`), `processRunState` (`:18322-18323,18328-18329`), `processValveShare` (`:18341-18342,18347-18348,18355`), `processSegTemp` (`:18682`), `processSvgHtml` (`:18854-18855,18857`), `processTilesHtml` (`:18932`), `processStored` (`:18970,18975,18978-18979`). Keep non-temperature `read.num(...)` calls untouched (`:18227,18263,18277,18309,18321`).
4. **`processNetwork(plant)` & `processCouple(...)` (`:18089-18165`):**
   - Retain `plant.pipes` expansion through `via` parts (deduplicating shared `heat_pump.out -> ... -> diverter.ab` hop), boiler loop, and potable chain.
   - **Conditional VVC loop (only when `dhw_tank.ports` includes `recirc_in` and `pump_dhw` is present):** replace `dhw_tank.hot_out -> taps` with `dhw_tank.hot_out -> j_taps` (`side: "potable"`), `j_taps -> taps` (`side: "potable"`), `j_taps -> pump_dhw.in` (`side: "recirc"`), and `pump_dhw.out -> dhw_tank.recirc_in` (`side: "recirc"`).
   - **`processCouple` (`tanks === "joined"`):** adds top U-pipe `wood_tank.top -> buffer_tank.top` (`side: "coupling"`). When `inlet === "joining_pipe"`, `j_c -> wood_tank.bottom` and `j_bottom_buf -> buffer_tank.bottom` already share the bottom U-pipe (mark both + `j_bottom_buf -> j_c` on front face). When `inlet !== "joining_pipe"`, interpose `j_bottom` connecting `j_return_mixing_valve -> j_bottom`, `j_bottom -> wood_tank.bottom`, `j_bottom -> j_buf_bot`. In `M16` (`two_tank_4way` + `buffer=absent` + `joined`), the `first.ports.includes("top")` guard (`heatpump-optimizer-card.js:18145`) suppresses the coupling U-pipe and `j_bottom` because `buffer_tank` exposes only `("supply", "return")` (carry `dr-9`).
   - **Manifold tees (`j_port_<part>_<port>`) & south-side / degree-4 split:** after expansion, for any non-pass-through equipment/vessel port with `inDeg + outDeg > 1` (e.g., `buffer_tank.top` in `single_tank_valve` + `wood` + `combi`, `heat_pump.in` with `diverter`), interpose one tee (`j_buf_top`, `j_buf_bot`, `j_hp_return`, or `j_port_*`) outside that port so **every vessel/equipment nozzle has `fanInOut === 1`**. Preserve `side: "coupling"` on `wood_tank.top -> j_buf_top` when joined. Whenever a tee would exceed degree `4` or connect `>= 2` Row B / south-of-`CH_RET_MAIN` peers (`heat_pump`, `diverter`, `dhw_tank`) from a Row A tee, split those south/east peers onto a paired tee (`j_buf_top_e` / `j_buf_top_s` / `j_buf_bot_hp` in `CH_RET_MAIN` lower lane `PROCESS_LANE.south`, `j_buf_mid_e` on `two_tank_4way` + `combi`, or `j_ret_mv_w` on `two_tank_4way` `buffer_bottom`) so every junction has degree `<= 4`, **zero** collinear overlaps occur, and `processGeometry` reads only the junction's `lane` tag (preserving `(b3)`). Define **`PROCESS_LANE.recirc = "W"`** (bottom potable/recirc band right of `dhw_tank`, extending `heatpump-optimizer-card.js:18058`), **`PROCESS_LANE.south = "SL"`** (distinct lower sub-lane inside `CH_RET_MAIN`, strictly below `"L"`/`"R"` lanes and above `heat_pump.top`), **`PROCESS_PROBES.dhw_tank.recirc_in = "dhw_temp_entity"`** (`:18672`), and guard `processSegTemp` (`:18681-18683`) so `part.role === "dhw_circulation"` reads `"dhw_temp_entity"` instead of `PROCESS_PROBES.pump.out` (`"house_supply_temp_entity"`) (carry `dr-11`).
5. **`processNode(net, ref)` (`:18168-18175`):**
   - `cold` and `taps` return `null`. Junctions conserve as their own node. Set `dhw_tank`'s `row.potable = { in: "cold_in", out: "hot_out", recirc: "recirc_in" }` and treat `part.role === "dhw_circulation"` as `:potable` so `pump_dhw:potable` and `dhw_tank:potable` close cleanly.
6. **`processFlows(plant, net, read, opts)` (`:18237-18303`):**
   - **Fix Round 1 `potable` vs `0.05 kg/s` contradiction:** narrow `:18250` from `if (s.side === "potable")` to:
     `for (const s of segs) if (s.side === "potable" && s.to !== "j_taps") known(s, 0, "calculated");`
     - *VVC absent:* `dhw_tank.hot_out -> taps` (`s.to === "taps" !== "j_taps"`) and cold inlet are both `0`; residual `0`.
     - *VVC present & `on`:* `cold_in = 0`, `j_taps -> taps = 0`, `pump_dhw.out -> dhw_tank.recirc_in = 0.05 ("assumed")`; `processSolve` (`heatpump-optimizer-card.js:18363-18364,18433`) derives `j_taps -> pump_dhw.in = 0.05 ("assumed")` (depends solely on `pump_dhw.out -> dhw_tank.recirc_in`, `"assumed"`) and `dhw_tank.hot_out -> j_taps = 0.05 ("calculated")` (depends on both `j_taps -> taps`, `0` `"calculated"` with coefficient `1`, and `pump_dhw.out -> dhw_tank.recirc_in`, `0.05` `"assumed"` with coefficient `1`, so `deps.every((kn) => kn.label === "assumed")` is `false`); `dhw_tank:potable` sums `0 + 0.05 - 0.05 = 0` with zero conflict and residual `< 1e-9`.
     - *VVC present & `off`/`null`:* `pump_dhw.out -> dhw_tank.recirc_in = 0 ("calculated")`; every potable/recirc segment solves to `0`.
   - Read `heat_pump_cop_entity` directly in `processTilesHtml` (`label: "measured"` when finite `> 0`), else fall back to `qv / p` only when `qLabel !== "assumed"`.
   - Keep `meter_leg === "a"` vs `"common"` unchanged; read `heat_pump_defrost_entity`, `heat_pump_fault_entity`, `heat_pump_backup_heater_entity`, `heat_pump_capacity_limited_entity`, `heat_pump_dhw_booster_entity`, `dhw_disinfection_switch_entity` purely for status badges.
   - Return `residualMax` (max `|sum|` across all solved nodes) for `processBalanceStripHtml`.
7. **`plumbingAnswers` / `plumbingDrawn` (`:19034-19059`):** unchanged; toggling `tank_coupling`, `pump_inlet`, or `dhw_exchanger` re-runs the full pipeline live before Save.

## 4. Port-and-channel orthogonal pipe router

Replaces `PROCESS_GRID` (`slot: 16`, fixed 112 px gutters, modulo `take`/`lane` wrap) with an **8 px base grid**, **6 collapsible columns**, **2 equipment rows**, and **6 named horizontal channels** that collapse to height `0` when unused.

### Column & row layout

| Col | Row A (hydronic core & house) | Row B (generation & DHW) | Collapses when |
|---|---|---|---|
| 1 | `wood_boiler` (upper) + `pump_boiler` (lower, dashed laddomat unit) | — | No `wood_tank` |
| 2 | `wood_tank` | — | No `wood_tank` |
| 3 | `mixing_valve` (3-way or 4-way, centered `M` valve) | `cooling` (reserved slot, decorative dashed host tether to `heat_pump.left`, `32 px` gutter clear of `heat_pump` badges and above `CH_HP_RETURN`) | No `mixing_valve` and no `cooling` |
| 4 | `buffer_tank` (or dashed inline header bar if `absent`) | `heat_pump` (`out` on `right`, `in` on `top` aligned under `j_inlet` / `j_buf_bot`) | Never |
| 5 | `pump_space` (upper), `slab_shunt` (lower, catalog-only) | `hybrid_source` (left collapsible sub-slot, `in` left / `out` right) → `diverter` (right sub-slot, `ab` left / `a` top / `b` right) | Never (`pump_space` always present) |
| 6 | `upper_zone`, `lower_zone` (stacked inside house outline, `in` left / `out` right to east house gutter) + hosted `room_heat_source` (clear of east return riser); `pv` on roof | `dhw_tank` (left), `j_taps` + `pump_dhw` + `taps` (right, only when `vvc_pump_entity` assigned; `taps` stub only when unassigned) | Never (zones always present) |

*Note on `hybrid_source` & Col 5 sub-slot width:* placed inline in Col 5 Row B strictly between `heat_pump.out` (Col 4 Row B right) and `diverter.ab` (Col 5 Row B right), eliminating Round 1's Col 4 → Col 1 → Col 5 detour. Without `diverter`, `hybrid_source.out` rises via sub-gutter `R_HYB_OUT` (between Col 5 sub-slots, left of `pump_space`/`slab_shunt`) to `j_buf_sup` / `buffer_tank`'s right face (`1` crossing with `upper_zone.out -> j_buf_ret`, `0` overlaps; matrix row `M24`). When removing DHW collapses `diverter` inside Col 5 (while `pump_space` keeps Col 5 in `B.cols`), `tests/card.mjs:16835-16848` uses the generalized `deltaW`/`deltaY` shift formula in §8.A.2.

*Note on `cooling`:* sits in Col 3 Row B strictly clear of `heat_pump` (Col 4 Row B, `32 px` gutter apart), `heat_pump` bottom metric badges, and `CH_HP_RETURN`. In `no_valve` + `cooling`, Col 3 uncollapses for `cooling` only; `(b1)` locality (`wood`, `dhw`, `zones` axes) is unaffected.

### Named horizontal routing channels (top to bottom)

| Channel | Band position | Carries | Active condition |
|---|---|---|---|
| `CH_SUP_SPACE` | Above Row A tanks & house roof base | `mixing_valve.ab -> pump_space.in` (or `j_buf_top -> pump_space.in`), `j_supply_* -> upper_zone.in` | Always |
| `CH_COUPLE_TOP` | Between `CH_SUP_SPACE` and tank top domes (two lanes: lane 0 above lane 1) | `wood_tank.top -> buffer_tank.top` (`two_tank_4way` joined); on `single_tank_valve` + `wood`, `wood_tank.top -> j_buf_top` uses lane 0 (entering `j_buf_top` **top**) while `j_buf_top -> mixing_valve.a` uses lane 1 (leaving `j_buf_top` **left**, zero collinear overlap) | `tanks === "joined"` or `wood` single-tank |
| `CH_SUP_DIRECT` | Below `pump_space` / `upper_zone`, above `slab_shunt` / `lower_zone` | `j_buf_top -> lower_zone.in` (`valve_upper_direct_slab`) or `j_buf_top -> slab_shunt.a` (`slab_shunt`) | `valve_upper_direct_slab` or `slab_shunt` |
| `CH_RET_MAIN` | Between Row A and Row B (lane 0 = bottom U-pipe; lanes 1–2 = `mixing_valve.c`/`wood_tank.bottom` & `diverter.a`; lower sub-lane `SL` strictly above `heat_pump.top` = `j_hp_return`, `j_buf_top_e`, `j_buf_bot_hp`, `R_COMBI_SUP` horizontal) | `j_return_*`, bottom U-pipe `wood_tank.bottom <-> j_c <-> j_bottom_buf <-> buffer_tank.bottom`, `j_inlet`, `j_ret_hp` / `j_hp_return`, combi `j_buf_top_e -> dhw_tank.coil_in` | Always |
| `CH_HP_RETURN` | Row B lower corridor (below `diverter` / `hybrid_source`) | `dhw_tank.coil_out -> R_DHW_RET -> j_ret_hp / j_hp_return` | Separate DHW |
| `CH_POTABLE` | Below Row B (bottom band, `PROCESS_LANE.potable = PROCESS_LANE.recirc = "W"`) | `cold -> [wood_tank.coil_in -> wood_tank.coil_out ->] dhw_tank.cold_in`; right of `dhw_tank`: `j_taps -> pump_dhw.in -> pump_dhw.out -> dhw_tank.recirc_in` (when VVC assigned) | Any DHW tank |

### Face-aware port attachment, riser order & exact crossing counts

Every tank port attaches on the adjacent face toward its connected peer (never wrapping across opposite faces):
- `wood_tank` (Col 2): `top`, `mid`, `bottom` on **right** (front face, toward `mixing_valve` / `buffer_tank`); `back_top`, `back_bottom` on **left** (toward `wood_boiler` / `pump_boiler`); `coil_in`, `coil_out` on **bottom** (into `CH_POTABLE`).
- `buffer_tank` (Col 4):
  - Single-tank / `no_valve` / `valve_upper_direct_slab` / `slab_shunt`: `top` face holds the single nozzle stub into `j_buf_top` (in `CH_COUPLE_TOP`). On `single_tank_valve` + `wood`, `wood_tank.top -> j_buf_top` enters `j_buf_top` from the **top** (lane 0) and `j_buf_top -> mixing_valve.a` leaves **left** (lane 1, below lane 0) so the two never run collinearly. On `combi` / `valve_upper_direct_slab` / `slab_shunt`, east/south peers split onto `j_buf_top_e` (in `CH_RET_MAIN` lower lane `SL` for `M10` `combi` so `j_buf_top_e -> dhw_tank.coil_in` stays below Row A without crossing `CH_SUP_SPACE` or `pump_space -> upper_zone`, or at `CH_COUPLE_TOP` east of `j_buf_top` for `R_DIRECT` into `CH_SUP_DIRECT`), and `dhw_tank.coil_out` / `j_buf_bot` meet at `j_buf_bot_hp` / `j_hp_return` in `CH_RET_MAIN` lower lane `SL` (strictly above `heat_pump.top`).
  - `two_tank_4way`: `top` (joined U-pipe) and `bottom` (bottom U-pipe) sit on the **left** (front) face toward `wood_tank`; `mid` sits on the **left** face facing `mixing_valve.b` (`right` face) through `j_buf_mid` placed in the Col 3–4 gutter. `diverter.a` (or `j_buf_mid_e -> j_buf_mid` on `combi`) rises Col 4–5 to `CH_RET_MAIN` lane `SL` (below lane 0, strictly above `heat_pump.top`), runs left under `buffer_tank` (zero body crossing), and turns straight up into the **bottom** of `j_buf_mid` (zero collinear overlap with `j_buf_mid -> mixing_valve.b`).
- `upper_zone` / `lower_zone` (Col 6 Row A): `in` on **left** face; **`out` on `right` face** (drops down the east house return gutter strictly above `CH_RET_MAIN` and clear of `room_heat_source` and `dhw_tank`), eliminating the `j_supply_* -> lower_zone.in × upper_zone.out -> j_return_*` crossing on every 2-zone topology.
- `heat_pump` (Col 4 Row B): `out` on **right** face (`-> hybrid_source.in / diverter.ab / R_HP_SUP`); `in` on **top** face (`<- j_inlet / j_hp_return / j_buf_bot_hp`).
- `diverter` (Col 5 Row B): `ab` on **left**, `a` on **top**, `b` on **right** (`-> dhw_tank.coil_in`).
- `dhw_tank` (Col 6 Row B): `coil_in` (upper) / `coil_out` (lower) on **left**; `cold_in` on **bottom**; `hot_out` (upper) / `recirc_in` (lower, when VVC assigned) on **right**. **Row B horizontal barrier:** keeping `coil_in` physically above `coil_out` means `heat_pump.out -> [hybrid_source] -> diverter.ab -> diverter.b -> dhw_tank.coil_in` (or `heat_pump.out -> j_buf_top_e -> dhw_tank.coil_in` on `M10` `combi`) forms a horizontal wall across Cols 4–6; every `sep_dhw` / `combi` cell therefore pays **+1** crossing where `R_DHW_RET` (or `dhw_tank.coil_out -> j_buf_bot_hp`) rises from `CH_HP_RETURN` across that wall to `CH_RET_MAIN`.

| Topology variant | Exact face / channel / riser order (0 collinear overlaps verified) | Crossings |
|---|---|---|
| `no_valve` (1-zone, `absent`, no DHW) & `+ hybrid_source` (`M24`) | `heat_pump.out` (or `hybrid_source.out` via `R_HYB_OUT`, left of `pump_space`) `-> j_buf_sup -> buffer_tank.supply (right) & pump_space.in -> upper_zone.in`; `upper_zone.out (right) -> CH_RET_MAIN -> j_buf_ret` (left of `R_HP_SUP`) `-> buffer_tank.return (right) & heat_pump.in (top)` | **1** (`R_HP_SUP` / `R_HYB_OUT × (upper_zone.out -> j_buf_ret)`) |
| `no_valve` (2-zone, wood, sep DHW `coil`, wood coil, `buf=store`) | `wood_tank.top -> CH_COUPLE_TOP -> j_buf_top`; `diverter.a -> Col 4–5 -> j_buf_top`; `zones.out (right) -> j_return_buffer_tank -> j_buf_bot -> buffer_tank.bottom / wood_tank.bottom / j_hp_return`; `dhw_tank.coil_out -> CH_HP_RETURN -> R_DHW_RET -> j_hp_return -> heat_pump.in` | **2** (`diverter.a × (j_return_buffer_tank -> j_buf_bot)`, `R_DHW_RET × (heat_pump.out -> diverter.ab)`) |
| `single_tank_valve` (no wood, 1-zone / 2-zone, sep DHW) | `buffer_tank.top -> j_buf_top` (left to `mixing_valve.a`, right from `diverter.a`); `mixing_valve.ab -> CH_SUP_SPACE -> pump_space -> zones`; `zones.out (right) -> j_return_mixing_valve` (`j_buf_bot` at `(x_hp_ret, CH_RET_MAIN)` on 2-zone, or above `j_return_mixing_valve` on 1-zone); `dhw_tank.coil_out -> CH_HP_RETURN -> R_DHW_RET -> j_hp_return` (lane `SL`, left to `heat_pump.in`). *(Jordan-curve floor: `buffer_tank` sits inside the `mixing_valve -> zones -> j_return_mixing_valve -> mixing_valve.b` loop while `heat_pump`/`diverter` sit outside, so both `diverter.a` and `j_buf_bot -> j_hp_return` cross `CH_RET_MAIN`.)* | **3** (1-zone) / **4** (2-zone: adds `diverter.a × (j_return_mixing_valve -> mixing_valve.b)`) |
| `single_tank_valve` + `wood` + `combi internal_coil` (`M10`, baseline **34**) | `wood_tank.top -> CH_COUPLE_TOP lane 0 -> j_buf_top (top)`; `j_buf_top (left) -> CH_COUPLE_TOP lane 1 -> mixing_valve.a (right)` (no collinear overlap); `heat_pump.out -> j_buf_top_e` (`CH_RET_MAIN` lane `SL`, Col 4–5) splitting `j_buf_top_e -> dhw_tank.coil_in` along lane `SL` (never crosses `CH_SUP_SPACE` or `pump_space -> zones`) and single riser `j_buf_top_e -> j_buf_top`; `dhw_tank.coil_out -> CH_HP_RETURN -> j_buf_bot_hp` (above `heat_pump.in`, below `j_return_mixing_valve -> mixing_valve.b`) | **6** (`wood_top × mv.ab`, `j_buf_top_e × (j_ret_mv -> j_buf_bot)`, `j_buf_top_e × (j_ret_mv -> mv.b)`, `(hp.out -> j_buf_top_e) × (dhw.coil_out -> j_buf_bot_hp)`, `(j_ret_mv -> mv.b) × (j_buf_bot -> wood.bot)`, `(j_ret_mv -> mv.b) × (j_buf_bot -> j_buf_bot_hp)`) |
| `two_tank_4way` (`separate`, `buffer_bottom`, sep DHW) | `wood_tank.mid -> mixing_valve.a`; `buffer_tank.mid -> j_buf_mid -> mixing_valve.b`; `diverter.a` rises Col 4–5 → lane `SL` left under `buffer_tank` → straight up into `j_buf_mid` **bottom**; `zones.out (right) -> j_return_mixing_valve` (east of `buffer_tank`) feeding `j_buf_bot` (lane 0, west to `buffer_tank.bottom`, south to `j_hp_return` lane `SL`) and split tee `j_ret_mv_w` feeding `mixing_valve.c` (lane 1) & `wood_tank.bottom` (lane 2) — so Col 3–4 crosses `j_ret_mv_w -> mixing_valve.c` & `wood_tank.bottom`, **not** `j_return_mixing_valve -> j_buf_bot`; `R_DHW_RET -> j_hp_return` (lane `SL`) | **6** (`div.a × (j_ret_mv_w -> mv.c)`, `div.a × (j_ret_mv_w -> wood.bot)`, `div.a × (j_buf_bot -> j_hp_ret)`, `(j_ret_mv_w -> mv.c) × (j_buf_bot -> j_hp_ret)`, `(j_ret_mv_w -> wood.bot) × (j_buf_bot -> j_hp_ret)`, `R_DHW_RET × (hp.out -> div.ab)`) |
| `two_tank_4way` (`joined`, `joining_pipe`, wood coil, sep DHW — **owner ref `M14`**, baseline **14**) | Above + `wood_tank.top (right) -> buffer_tank.top (left)` on `CH_COUPLE_TOP` (U-pipe); bottom U-pipe `wood_tank.bottom (right) <- j_c <- j_bottom_buf -> buffer_tank.bottom (left)` on `CH_RET_MAIN` lane 0 with `j_c -> mixing_valve.c (bottom)` straight up; `j_return_mixing_valve` (`zones.out` from east) + `R_DHW_RET` (`dhw_tank.coil_out` via `CH_HP_RETURN`) join at `j_ret_hp` (Col 5–6 `CH_RET_MAIN` lane 0) → left along lane 0 (above `diverter.a` lane `SL`) → `j_inlet` (above `heat_pump.in`, feeding `heat_pump.in` down & `j_bottom_buf` left) | **4** (`mv.ab × CH_COUPLE_TOP`, `div.a × (j_inlet -> hp.in)`, `div.a × (j_bottom_buf -> j_c)`, `R_DHW_RET × (div.b -> dhw.coil_in)`) |
| `two_tank_4way` (`joined`, `combi` + optional `wood_coil` — `M23`) | Same U-pipes & bottom `j_inlet`/`j_bottom_buf`/`j_c`; `heat_pump.out -> j_buf_mid_e` (`CH_RET_MAIN` lane `SL`, Col 4–5) splits `j_buf_mid_e -> j_buf_mid` (left on lane `SL`, up into `j_buf_mid` bottom) and `j_buf_mid_e -> dhw_tank.coil_in` (right on lane `SL` to Col 5–6); `dhw_tank.coil_out -> j_return_mixing_valve` (Col 5–6) | **4** (`mv.ab × CH_COUPLE_TOP`, `(j_buf_mid_e -> j_buf_mid) × (j_inlet -> hp.in)`, `(j_buf_mid_e -> j_buf_mid) × (j_bottom_buf -> j_c)`, `(j_buf_mid_e -> dhw.coil_in) × (dhw.coil_out -> j_ret_mv)`) |
| `valve_upper_direct_slab` (`wood=False`, 2-zone, sep DHW / `combi`) | `j_buf_top` → left to `mixing_valve.a`; `diverter.a -> j_buf_top_e` (east of `j_buf_top` on `CH_COUPLE_TOP`) → `R_DIRECT` down to `CH_SUP_DIRECT` below `pump_space` to `lower_zone.in (left)`; `upper_zone.out (right) -> j_return_mixing_valve`; `lower_zone.out (right) -> j_buf_bot` (stepping left of `j_return_mixing_valve` to `j_hp_return` / `j_buf_bot_hp` lane `SL`). On `combi`, `heat_pump.out -> j_buf_top_s` (lane `SL`) feeds `dhw_tank.coil_in` and rises to `j_buf_top_e` | **4** (`(div.a -> j_buf_top_e) × (upper.out -> j_ret_mv)`, `(div.a -> j_buf_top_e) × (lower.out -> j_buf_bot)`, `(j_ret_mv -> mv.b) × (j_buf_bot -> j_hp_ret)`, `R_DHW_RET × (hp.out -> div.ab)`) |
| `slab_shunt` (catalog-only, `wood=False`, 2-zone, sep DHW) | Same `j_buf_top` + `j_buf_top_e` + `R_DIRECT -> CH_SUP_DIRECT -> slab_shunt.a (left)` → `slab_shunt.ab (right) -> lower_zone.in (left)`; `lower_zone.out (right) -> j_return_slab_shunt -> slab_shunt.b (bottom) & j_buf_bot` | **4** (same 4 as `valve_upper_direct_slab`, replacing `lower.out -> j_buf_bot` with `j_return_slab_shunt -> j_buf_bot`) |

*(Note: `two_tank_4way` `joined` + `buffer_bottom` + sep DHW (`M18`) with `j_bottom` connecting `j_return_mixing_valve -> j_bottom -> {wood_tank.bottom, j_buf_bot}` and `j_return_mixing_valve -> mixing_valve.c` yields **7** crossings, **0** collinear overlaps; `single_tank_valve` + `wood` + sep DHW (2-zone) yields **6** crossings, **0** overlaps. Every row above was verified coordinate-by-coordinate against orthogonal segment intersections with `0` collinear overlaps.)*

### Routing invariants

1. **Deterministic lane allocation:** greedy left-edge interval packing within each channel, never `g.next++ % g.n` modulo wrap. Gutters expand automatically to `(maxRisers + 1) * G.riserPitch` where `riserPitch: 10`, `elbowRadius: 8`, `crossingPad: 8`, `baseGrid: 8` live on `PROCESS_GRID` / `PROCESS_STROKES` (zero banned numeric literals inside `processGeometry`, preserving `(b3)` `tests/card.mjs:16850-16862`, carry `dr-6`).
2. **Rounded orthogonal elbows:** every 90° bend converts to `Q x,y nx,ny` with `r = Math.min(S.elbow, segLen / 2)`.
3. **Localized crossing bridges:** for each crossing in `geom.crossings`, render a `±8 px` `--hpo-surface` cutout on the higher-rank segment (`PROCESS_RANK`: `coupling < return < supply < potable < recirc`) — never a full-pipe halo. True tees render filled dots (`r = 4`).
4. **Directional flow indicators:** static tangent-rotated chevron arrowheads (`5 px` span) at the midpoint of the longest straight run of every flowing segment (`|m| >= 0.01 kg/s`), plus the single `@keyframes pv-flow` dashed centerline on `.pv-dots`.
5. **Responsive `viewBox` & `>= 9 px` legibility floor across ALL 3 viewports (`tests/card_browser.mjs:106`):**
   - Compact dimensions target `~1040 × 560` for the full owner cell (`two_tank_4way`), `~620 × 360` for `minimal`. Micro-caption floor raised from `11 px` to **`12 px`** (`--hpo-text-xs`) in viewBox units.
   - Desktop (`@media (min-width: 900px)`): `.pv-svg { width: 100%; max-width: 100%; height: auto; }` — zero scroll inside `1280×800` dialog (`scale = 1.0`, `12 px` rendered).
   - Tablet (`768×1024`) & mobile (`375×812`) (`@media (max-width: 899px)`): `.pv-canvas { overflow-x: auto; -webkit-overflow-scrolling: touch; }` with `.pv-svg { width: 100%; min-width: 840px; height: auto; }` (for `760 < vbW <= 1120`: at `vbW = 1120`, `12 * 840 / 1120 = 9.00 px >= 9 px`; at `1040`, `9.69 px`; `tests/card_browser.mjs` asserts `vbW <= 1120`) and `.pv-svg.pv-compact { min-width: 570px; }` (for `vbW <= 760`: even at `vbW = 760`, `12 * 570 / 760 = 9.00 px >= 9 px`; at `620`, `11.03 px >= 9 px` on phone and zero horizontal scroll on `768×1024` tablet since `570 <= 768`). Accessible `aria-label` + `process.scroll_hint` caption shown when `scrollWidth > clientWidth`.

## 5. Visual component specification & information parity

### Stroke, dash & token table (`CARD_TOKENS` / `CARD_SCALE_TOKENS` only)

`PROCESS_STROKES` (replaces `heatpump-optimizer-card.js:18001`):

| Key | Value | Usage |
|---|---|---|
| `supply` / `return` / `potable` / `recirc` | `4` / `3` / `3` / `2.5` | Crisp thin solid pipes (`processRamp(T)` when probed, `--hpo-heat` fallback active / `--hpo-accent` potable / `--hpo-ink-2` idle) |
| `casing` | `1.5` | Subtle border stroke drawn beneath each primary pipe (`width = pipe + casing`, `--hpo-divider`) giving cased control-room depth |
| `dots` | `1.5` | Animated dashed centerline inside active pipes (`stroke-dasharray: 4 10`, `--hpo-surface`, `@keyframes pv-flow`, disabled under `prefers-reduced-motion: reduce`) |
| `halo` | `8` | Local `±8 px` cutout at crossings only (`--hpo-surface`) |
| `chevron` | `5` | Static directional flow arrowhead (zero second animation) |
| `elbow` | `8` | Corner radius `r` for `Q` orthogonal elbows |
| `outline` / `fine` / `ring` / `slab` | `1.5` / `1` / `2` / `3` | Equipment outline / hairlines & sight glass / active run ring / house slab |

Zero raw `#hex`/`rgb()`/`hsl()` literals inside `.pv-*` CSS; zero `font-family` overrides. All text tiers use `CARD_SCALE_TOKENS` (`--hpo-text-xs` `12 px` min, `--hpo-text-sm` `13 px`, `--hpo-text-lg` `18 px`). `processRamp` stays between `--hpo-series-outdoor` and `--hpo-heat` and clears `>= 3:1` non-text contrast against `--hpo-surface` across 11 samples in both themes. State tones: `--hpo-ok` / `--hpo-ok-bg` (running, 4-way/3-way valve, diverter A), `--hpo-warn` / `--hpo-warn-bg` (DHW charging, diverter B, wood burning), `--hpo-crit` (fault), `--hpo-ink-2` at `opacity: 0.45` (idle).

### Component geometry (fixing clipped labels & emitter mismatch)

- **Domed vessels (`buffer_tank`, `wood_tank`, `dhw_tank`):** flat vertical cylinder with shallow elliptical top/bottom domes (`r = Math.min(w * 0.22, 16)`). Smooth vertical `<linearGradient id="pv-grad-<id>">` (top → bottom `processRamp`, neutral `--hpo-surface-2` when unprobed) clipped by `<clipPath id="pv-clip-<id>">` to the exact interior dome path. Internal vertical **sight-glass level indicator** bar (`4 px` wide track inside right wall showing charge fraction when probed, empty track when unprobed) and **sensor probe dots** (`r = 2.5`) on the wall at probed elevations. Clean centered stacked text (kWh / % when volume + return probe exist; temp always; `"—"` when unprobed). **Titles strictly above top dome; presence/volume/exchanger/variant captions strictly below feet datum (`y_feet + 12 px`).**
  - `buffer_tank` `presence === "absent"`: slim dashed inline header manifold bar (`stroke-dasharray: 4 3`), caption `"no buffer configured"` below.
  - `dhw_tank`: `exchanger === "coil"` draws helical `--hpo-accent` coil inside lower cylinder clear of temp chip; `exchanger === "jacket"` draws outer double-wall shell jackets (`4 px` offset, straight wall only, joined to `coil_in`/`coil_out`). Combi variants (`internal_coil`, `tank_in_tank`, `external_station`, `custom`) draw distinct internal coil / nested vessel / external plate graphics + variant caption below feet.
- **Wood boiler (`wood_boiler`):** upright body, capped flue chimney, door frame, glass firebox window, dual-layer flame when burning; title + status badge strictly above/below.
- **Charging pump / laddomat (`pump_boiler`):** ISO centrifugal circle (`r = 12`) inside a dashed rectangular laddomat unit frame (`stroke-dasharray: 4 3`, `--hpo-ink-2`), glowing `--hpo-ok` run ring when active, arrow oriented along actual flow direction.
- **Circulation pumps (`pump_space`, `pump_dhw`):** ISO centrifugal circle (`r = 12`) with inscribed flow triangle oriented along actual segment flow vector, glowing `--hpo-ok` run ring when running (`pump_dhw` rendered **only** when `vvc_pump_entity` is assigned).
- **Valves (`mixing_valve` 3/4-way, `slab_shunt`, `diverter`):** bowtie triangles (`mixing_valve` / `slab_shunt` styled centered green `--hpo-ok` / `--hpo-ok-bg` with centered `M` actuator badge), port letters `A`/`B`/`C`/`AB`, active leg highlight (`A` = `--hpo-ok`, `B` = `--hpo-warn`). Inline callout renders valve name, mode (`topo.valve_mode`), `valve_outlet_temp_entity`, and `mixing_valve_target_entity` when mapped.
- **Heat pump (`heat_pump`):** rounded outdoor cabinet, 3-blade circular fan grille + right-side louvres, active ring, metric badges (kW, Hz, COP, flow/return chips, defrost/fault/backup/capacity flags).
- **House zones (`upper_zone`, `lower_zone`):** pitched-roof outline (`pv-house`), 1 or 2 stacked floors separated by slab beam. **Fix emitter check (`card.js:18810`): match `p.emitter === "floor"` (serpentine) vs `"radiators"` (finned radiator), matching `presets.py:118-119`.** Indoor temp chip + horizontal comfort bar (`15–26 °C`, `processRamp` when probed, empty track when unprobed).
- **Inline ramp legend bar & compact bottom mass-balance readout strip (HTML outside `<svg>`):**
  - **Temperature ramp bar:** `--hpo-series-outdoor` (`10 °C`) → `--hpo-heat` (`tMax °C`) gradient bar with dash/tee/bridge key.
  - **Mass-balance strip (`.pv-balance-strip`):** compact wrapped row listing HP, Space, Wood boiler (when present), and DHW recirc (when `vvc_pump_entity` assigned) mass flows (`L/min` + `kg/s`) with pill badges distinguishing `measured` / `set` / `assumed` / `calculated`, plus net tee balance (`Δ = 0.00 kg/s` when residual `< 1e-9`).

### Information parity matrix (existing `setup_slots.ASSIGNABLE_KEYS` only; 48 total)

| Required item | Slot key / source (`setup_topology`) | Inline SVG / balance strip | KPI strip | Unconfigured |
|---|---|---|---|---|
| Boiler & laddomat | `external_heat_entity` | `wood_boiler` flame + `pump_boiler` | — | Idle outline, `"idle"` |
| Wood tank | `wood_tank_top_entity`, `wood_tank_bottom_entity` | Top/bottom chips, gradient, sight glass, probes, kWh/% | `Stored` | `"—"`, neutral fill |
| Buffer tank | `buffer_tank_temp_entity`, `topo.buffer.volume_l`, `part.presence` | Center chip, gradient, sight glass, kWh/%, caption | `Stored` | `"—"` / `"no buffer configured"` |
| Heat pump | `heat_pump_switch_entity`, `heat_pump_duty_entity`, `heat_pump_supply_temp_entity`, `heat_pump_return_temp_entity`, `heat_pump_power_entity`, `heat_pump_thermal_power_entity`, `heat_pump_cop_entity`, `compressor_freq_sensor`, `heat_pump_defrost_entity`, `heat_pump_fault_entity`, `heat_pump_backup_heater_entity`, `heat_pump_capacity_limited_entity`, `heat_pump_mode_entity` | Status pill, `out`/`in` chips, kW/Hz/COP, alert badges | `Heat output`, `COP now` | `"unknown"` / `"—"` |
| Space pump & flow | `space_circulation_pump_entity`, `house_flow_meter_entity`, `flow_meter_entity` | `pump_space` run ring + balance strip | — | Idle; `"assumed"` if inferred |
| Mixing valve & mode | `topo.valve_mode`, `valve_outlet_temp_entity`, `mixing_valve_target_entity` | Inline name + mode + outlet/target chip | — | Mode from `topo.valve_mode` |
| Diverter | `opts.dhwActive` + `part.kind === "diverter"` | Active `A`/`B` leg highlight | — | Muted when HP stopped/unknown |
| Zones & emitters | `indoor_temp_entity`, `lower_floor_temp_entity`, `house_supply_temp_entity`, `house_return_temp_entity`, `floor_return_temp_entity`, `indoor_humidity_entity`, `part.emitter` (`"radiators"`/`"floor"`) | Temp chip, comfort bar, emitter icon, return chip | `Indoor` | `"—"` + empty bar |
| DHW, VVC & taps | `dhw_temp_entity`, `opts.dhwSetpoint`, `part.exchanger`, `part.variant`, `part.wood_coil`, `dhw_inlet_entity`, `heat_pump_dhw_booster_entity`, `dhw_disinfection_switch_entity`, `vvc_pump_entity` | Temp chip, setpoint, coil/jacket/combi, conditional `pump_dhw` + `0.05 kg/s` `assumed`, `cold in` / `to taps` | `Hot water` (+ `set N`) | `"—"`, `pump_dhw` omitted if unassigned |
| Outdoor & PV | `outdoor_temp_entity`, `pv_production_entity` | Roof `pv` badge | `Outdoor` | `"—"` / `"not configured"` |

All new `STRINGS` keys (`valve_mode.*`, `scroll_hint`, `balance.*`, `ramp_legend`, alert badge labels) go under `process.*` in all 6 locales (`en`, `sv`, `de`, `fi`, `nb`, `da`) so `tests/card.mjs:16893-16897` accepts them (carry `dr-5`).

## 6. Generalization matrix & PR 1 census gaps

| Axis | Values | Behaviour |
|---|---|---|
| Layout | `no_valve`, `single_tank_valve`, `two_tank_4way`, `valve_upper_direct_slab` (`wood=False`), `slab_shunt` (catalog) | Exact §4 channel mapping; unused columns/channels collapse |
| Valve mode | `none`, `manual`, `smart_read`, `smart_write` (`mixing_valve.SELECTABLE_MODES`) | Displayed on valve inline callout; never pass invalid `"auto"` |
| Zones & emitters | 1 vs 2 zones; `upper_floor_emitter`/`lower_floor_emitter` ∈ `{radiators, floor}` | Single full-height vs stacked floors; serpentine for `"floor"`, finned for `"radiators"` |
| Buffer | `absent`, `small`, `pass_through`, `store` | Slim dashed header bar vs full domed vessel |
| Wood | off, on + boiler + laddomat, on + `wood_coil` | Cols 1–2 collapse when absent; `CH_POTABLE` routes wood preheat coil |
| DHW | none, `separate` (`coil` / `jacket`), `combi` (`internal_coil`, `tank_in_tank`, `external_station`, `custom`) | Active `combi` occurs only on `single_tank_valve`, `two_tank_4way`, `valve_upper_direct_slab` (`thermal_model.py:316-321`); `no_valve` + combi flag falls back to `separate`/`coil` |
| VVC | `vvc_pump_entity` unassigned, assigned+`off`, assigned+`on` | Omitted (`recirc_in` absent) vs muted closed loop (`0 kg/s`) vs active (`0.05 kg/s` `assumed`) |
| Two-tank plumbing | `separate`/`joined` × `buffer_bottom`/`joining_pipe` | Top U-pipe only when `joined`; bottom U-pipe + `j_c` + `j_inlet` per D-2 Option B |
| Optional parts | `hybrid_source`, `pv`, `cooling`, `room_heat_source` (upper/lower) | Drawn at §4 slots only when present |
| Optional sensors | all mapped vs all omitted (null control) | All omitted: zero `"measured"` labels, `"—"` readings; Setup tab byte-identical |

**Census gaps closed in PR 1 (`tests/plant_cells.py`):** add (1) `dhw_exchanger: "jacket"`, (2) `mixing_valve_mode: "smart_read"` and `"smart_write"` (replacing invalid `"auto"`), (3) `vvc_pump_entity: "switch.vvc"` (`TOGGLES`), (4) `heat_pump_cop_entity` toggle, and (5) emitter-varied cells (`upper_floor_emitter`/`lower_floor_emitter` across `("radiators","floor")`, `("floor","radiators")`, `("floor","floor")`, `("radiators","radiators")`, currently `0` cells).

## 7. Alternatives considered

1. **Keep `PROCESS_GRID` + modulo lanes and only thin strokes (`8 px -> 3 px`).** Rejected: leaves `954/954` crossing cells (max `34`), `1488 px` overflow, and degree-0 `pump_dhw`.
2. **Keep `process_plant.py` unchanged and insert tees only in card JS (Round 1 default for D-2).** Rejected by owner D-2 Option B: real `two_tank_4way` installs land diverter `A` on `buffer_tank.mid`, HP inlet on `j_inlet`, and DHW + house return joined into `j_inlet`.
3. **Emit `pump_dhw` unconditionally and leave `recirc_in` card-only.** Rejected by owner D-3 and `tests/seam_map.json`: keeps degree-0 or unconfigured phantom pump when `vvc_pump_entity` is unassigned and splits port vocabulary across two owners.
4. **Dynamic A\* / Sugiyama layout engine.** Rejected: breaks `(b1)` locality and bloats `heatpump-optimizer-card.js`.
5. **Second JS module under `www/`.** Rejected: `frontend.py:27` registers one bundle (`CARD_FILENAME = "heatpump-optimizer-card.js"`).
6. **Second CSS animation (chevron shimmer) or `12 6` dashed `est` strokes.** Rejected: violates `tests/card.mjs:16891-16892` / `:16913` and turns nearly every residential pipe dashed.

## 8. Mandatory verification plan (automated + visual)

### A. Programmatic topology, mass-balance & geometry invariants

1. **`tests/features_surface.py` (PR 1):**
   - `:6537`: `"pump_dhw": p.dhw_enabled and bool(config.get(_pv_c.CONF_VVC_PUMP_ENTITY))`; `:6698`: pass `CONF_VVC_PUMP_ENTITY` in `_pv_hosted` fixture.
   - `:6574-6598` (`_pv_charge_legs`), `:6797-6806`, `:6849-6855`: update in lockstep for D-2 Option B (`two_tank_4way` diverter `a -> j_buf_mid`, `buffer_tank.mid -> j_buf_mid -> mixing_valve.b`, `dhw_tank.coil_out -> j_ret_hp` / `j_hp_return`, combined return into `heat_pump.in` with `leg=None`; non-`two_tank_4way` diverter cells unchanged).
   - Assert `recirc_in in dhw_tank.ports` iff `pump_dhw in parts` iff `vvc_pump_entity` configured; zero entity IDs leak into `plant`.
2. **`tests/card.mjs` (PR 2, all `tests/plant_cells.py` cells × 6 locales):**
   - **New invariants:** `deg(p) >= 2` for every ported part; `connectedComponents === 1` excluding `cold`/`taps`; `portFanInOut === 1` on every vessel/equipment nozzle; **mass-balance residual `< 1e-9` at every node across ALL cells and ALL states `S1`–`S8`** (including `vvcOff` and `vvcOn`); `collinearOverlaps === 0` across all cells; `crossings <= 4` on `no_valve` (`<= 2`), `single_tank_valve` without wood (`<= 4`), owner ref `M14` (`<= 4`, down from `14`), `two_tank_4way` + `joined` + `combi` `M23` (`<= 4`), `valve_upper_direct_slab` (`<= 4`), and `slab_shunt` (`<= 4`); `crossings <= 6` on `single_tank_valve` + `wood` + `combi` `M10` (`<= 6`, down from `34`), `single_tank_valve` + `wood` + sep DHW (`<= 6`), and `two_tank_4way` `separate` `buffer_bottom` (`<= 6`); `crossings <= 7` across all cells (covering `two_tank_4way` `joined` `buffer_bottom` sep DHW, e.g. `M18`); zero `"measured"` labels when no sensor mapped; `docs/img/card/pages.json` Setup-tab structural hash unchanged when `setupView !== "process"` (carry `dr-2`).
   - **Every existing assertion updated in PR 2 (none left broken silently):**
     - `:16683-16687` (C1 + mass balance + null control extended with `vvcOff`/`vvcOn`).
     - `:16705,16717` (`PROCESS_GRID.charW` label width check).
     - `:16736-16741` (symbol regexes: `pv-strata` replaced with `<linearGradient>` + `<clipPath>` + sight glass; `pv-cap[^>]*>M<`; `pv-grille`; `p.emitter === "underfloor"` → **`"floor"`**).
     - `:16769-16794` (`pvOwnerChecks`: `out[1]`–`out[7]`, `out[9]` aligned to D-2 Option B, `heat_pump.in` on `top` face, `buffer_tank.mid` on `left` face, `zone.out` on `right` face, `j_taps` when VVC assigned / `taps` when unassigned, `dhw_tank.hot_out -> j_taps` labelled `"calculated"` and `j_taps -> pump_dhw.in` labelled `"assumed"` when VVC on).
     - `:16800-16803` (`pvOwnerChecks` perturbation indices `1, 5, 7`).
     - `:16809` (owner golden SHA-256 in both themes).
     - `:16835-16848` (`(b1)` locality: removing DHW collapses `diverter`'s sub-slot inside Col 5 while `pump_space` keeps Col 5 in `B.cols`, and dynamic gutters/channels can resize on axis toggles; replace `shift` with `const deltaW = (k) => (B.cols[k] ? A.cols[k].w - B.cols[k].w : A.cols[k].w); const shiftX = Object.keys(A.cols).map(Number).filter((k) => k < a.col).reduce((s, k) => s + deltaW(k), 0);` and `shiftY` summing collapsed/resized band heights strictly above `a.band`, asserting `b.w === a.w && b.h === a.h && a.x - b.x === shiftX && a.y - b.y === shiftY`).
     - `:16850-16862` (`(b3)` numeric literal allowlist — satisfied via `PROCESS_GRID` / `PROCESS_STROKES` constants, carry `dr-6`).
     - `:16864-16889` (`control (4)` CSS slice before `.dlg-tabs {`, new `stroke-width` values for `supply`/`return`/`potable`/`recirc`/`casing`/`dots`/`halo`, `stroke-dasharray` for `.pv-dots` centerline + `.pv-laddomat` + absent header, `@media (min-width: 900px)` / `(max-width: 899px)`).
     - `:16891-16892` & `:16913` (`@keyframes pv-flow` single animation preserved; nothing outside `.pv-dots` animates).
     - `:16909-16912` (SVG `<text>` allowlist extended explicitly for numeric unit chips `kW`, `Hz`, `L`, `kWh`, `%`, `COP`, `°C` normalized, and port tags `A`/`B`/`C`/`AB`; mass-balance readout strip lives in HTML outside `<svg>`).
     - `:16917-16938` (11-sample `>= 3:1` ramp contrast check kept intact).
     - `:17000-17003` (kept in PR 2; removed in PR 3).
   - **Mutation proof targets:** removing `s.to !== "j_taps"` narrowing, dropping `j_buf_mid` or `j_ret_hp`, reverting `p.emitter === "floor"` to `"underfloor"`, reverting `tempToCelsius` in `processReader`, dropping `clipPath`, omitting `pump_dhw` check when VVC assigned, restoring `stroke-dasharray: 12 6`, flipping desktop `overflow-x`, dropping `min-width: 840px` / `.pv-compact` `min-width: 570px` at tablet/phone width, flipping `dhw_tank.hot_out -> j_taps` label check from `"calculated"` to `"assumed"`.
3. **`tests/card_browser.mjs` (PR 2, lifting `:1251` skip for `.pv-svg`):**
   - Every `<path>`, `<circle>`, `<rect>`, `<text>` inside `.pv-svg` lies strictly within `viewBox` (`>= 4 px` inset).
   - Zero `<text>` vs `<text>`, `<text>` vs pipe stroke (`+2 px`), or `<text>` vs vessel rim overlap; zero pipe crosses a non-owning part box.
   - Desktop (`1280×800`): `canvas.scrollWidth <= canvas.clientWidth + 1`.
   - Tablet (`768×1024`) & mobile (`375×812`): `vbW <= 1120` (for `.pv-svg`) / `vbW <= 760` (for `.pv-compact`), effective rendered `<text>` height **`>= 9 px`**, zero clipped unreachable ink.
   - **Fail/pass proof (`defect-root-cause.md:107-109`):** new assertions must FAIL on `dab4530115` (degree-0 `pump_dhw`, crossings `14`/`34`, desktop overflow `1488 px`, `"floor"` emitter mismatch, DHW clip) and PASS on PR 2 head.

### B. Exhaustive headless Chromium + PNG visual matrix (`fix-review.md` step 17)

`HPO_PROCESS_MATRIX_OUT=<dir> node tests/card_browser.mjs` emits individual PNGs, light/dark contact sheets, and `manifest.json` (`{ cell, state, theme, viewport, lang, sha256, viewBox, crossings, collinearOverlaps, deg0, components, maxResidual, textOverlaps, minFontPx, scrollOverflow }`). All rows render in **light & dark**, **`1280×800`, `768×1024`, and `375×812`** (`tests/card_browser.mjs:106`), plus `fi` longest-label spot-check alongside `en`.

| Row | Resolved configuration | States |
|---|---|---|
| `M01` | `no_valve`, 1-zone, no wood, no DHW, buffer `absent` (null control) | `S1`, `S3` |
| `M02` | `no_valve`, 1-zone, buffer `small` (`50 L`), separate DHW `coil` | `S1`, `S2` |
| `M03` | `no_valve`, 2-zone, wood + boiler + wood coil, buffer `pass_through`, separate DHW `coil` | `S1`, `S4` |
| `M04` | `no_valve`, 1-zone, buffer `large`, `dhw_combi_tank_enabled=True` (verifies fallback to `separate`/`coil`) | `S1` |
| `M05` | `single_tank_valve`, 1-zone, `manual`, buffer `store`, no DHW | `S1`, `S3` |
| `M06` | `single_tank_valve`, 1-zone, `smart_read`, buffer `absent` (`d12-installs E + valve`), no DHW | `S1`, `S3` |
| `M07` | `single_tank_valve`, 1-zone, `smart_write`, wood + boiler, buffer `store`, separate DHW `coil` (`d12-installs F - two_zone`) | `S1`, `S4` |
| `M08` | `single_tank_valve`, 2-zone, `manual`, buffer `store`, separate DHW `coil` | `S1`, `S2`, `S4`, `S5` |
| `M09` | `single_tank_valve`, 2-zone, `manual`, buffer `store`, separate DHW `jacket` | `S1`, `S2`, `S4` |
| `M10` | `single_tank_valve`, 2-zone, wood + boiler, combi `internal_coil` *(baseline worst: 34)* | `S1`, `S4` |
| `M11a–c` | `single_tank_valve`, 2-zone, combi `tank_in_tank` / `external_station` / `custom` | `S1` |
| `M12` | `two_tank_4way`, 2-zone, `tank_coupling` & `dhw_exchanger` **unset** (resolves to `separate`, `buffer_bottom`, separate DHW `coil` with `typical: true` exercising the `typical` banner per `process_plant.py:201,312`; carry `dr-10`) | `S1`, `S3` |
| `M13` | `two_tank_4way`, 2-zone, `separate`, `joining_pipe`, separate DHW `coil` | `S1`, `S2` |
| `M14` | `two_tank_4way`, 2-zone, `joined`, `joining_pipe`, wood coil, separate DHW `coil` **(owner ref)** | `S1`, `S2`, `S3`, `S4`, `S5`, `S6`, `S7`, `S8` |
| `M15` | `two_tank_4way`, 2-zone, `joined`, `joining_pipe`, wood coil, separate DHW `jacket` | `S2`, `S4` |
| `M16` | `two_tank_4way`, 2-zone, `joined`, `buffer_bottom`, buffer `absent` (`d12-installs F - buffer`) | `S1`, `S4` |
| `M17` | `two_tank_4way`, 2-zone, `joined`, `buffer_bottom`, no DHW (`d12-installs F - dhw`) | `S1`, `S4` |
| `M18` | `two_tank_4way`, 2-zone, `joined`, `buffer_bottom`, wood coil, DHW `coil`, + `hybrid_source` + `pv` + `cooling` + `room_heat_source` (`lower_zone`) | `S1`, `S4` |
| `M19` | `two_tank_4way`, 2-zone, `room_heat_source` hosted on `upper_zone`, `meter_leg === "common"` vs `"a"` | `S1`, `S2` |
| `M20` | `valve_upper_direct_slab`, 2-zone, **`wood=False`**, separate DHW `coil` | `S1`, `S2` |
| `M21` | `slab_shunt` (catalog-only), 2-zone, buffer `store`, 3-way valve + floor shunt | `S1` |
| `M22a–d` | Emitter combos (`radiators`/`floor`, `floor`/`radiators`, `floor`/`floor`, `radiators`/`radiators`) on 2-zone `two_tank_4way` | `S1` |
| `M23` | `two_tank_4way`, 2-zone, `joined`, `joining_pipe`, `combi internal_coil` (+ `wood_coil` variant) *(carry `dr-11`)* | `S1`, `S4` |
| `M24` | `no_valve`, 1-zone, `buffer=absent`, no DHW (`diverter` absent), + `hybrid_source` *(exercises `R_HYB_OUT` without `diverter`; carry `dr-11`)* | `S1`, `S3` |

Run states: `S1` `active_heating` (HP on, space pump on, metered, `vvc_pump_entity` unassigned — no `pump_dhw`); `S2` `dhw_charging` (HP on, `dhwActive=true`, diverter `B` lit); `S3` `idle_unprobed` (all optional sensors omitted); `S4` `wood_charging` (boiler burning, `pump_boiler` on, `wood_tank` `75 / 40 °C`, `vvc_pump_entity` assigned & `on` → `0.05 kg/s` `assumed`); `S5` `vvc_assigned_off` (`vvc_pump_entity` assigned & `off` → `0.00 kg/s` `calculated`); `S6` `hp_alerts` (`defrost` + `backup_heater` + `capacity_limited` + `dhw_booster` + `disinfection`; `S6b` `fault`); `S7` `units_fahrenheit` (`°F` sensors via `tempToCelsius`); `S8` `units_kelvin` (`K` sensors via `tempToCelsius`).

**Review protocol (`fix-review.md` step 17):** fixer attaches PNGs, contact sheets, and `manifest.json`; fix reviewer independently re-runs `HPO_PROCESS_MATRIX_OUT` at PR 2 head, inspects every PNG/contact sheet, commits evidence under `evidence/` (`ev/` for cloud/fork reviews), and blocks as `blocked <sha> harness: visual-check <artifact or mismatch>` on any missing or mismatched artifact.

## 9. Implementation split, carries, hot files & budgets

- **Carries incorporated:**
  - `dr-1` + `dr-8`: Coordinate **both** PR 1's `process_plant.py` edits (`_add_dhw`, `two_tank_4way` D-2 Option B) with `design/R12-NZONE-PHYSICS` (`bec77df6cb`, which generalizes `process_plant.py:50,:140,:219,:232,:257` for dynamic zone place names) **and** PR 2's `heatpump-optimizer-card.js`, `tests/card.mjs`, and `tests/card_browser.mjs` edits with planned `R12-NZONE-CARD-DOCS` (process-topology boxes/pipes across all 6 locales).
  - `dr-2`: Verify `docs/img/card/pages.json` Setup-tab structural hash unchanged when `setupView !== "process"`.
  - `dr-3`: Record `card_dead_definitions`, `card_clone_copies`, and `card_rule_copies` before/after via `tools/audit/archscore/metrics/card.py` on PR 2 (baseline at `dab4530115`: `0 / 100 / 67`).
  - `dr-4`: All `read.num(...)` → `read.temp(...)` temperature consumers enumerated in §3.3 (including `processSvgHtml` `:18854-18855,18857`).
  - `dr-5`: All new `STRINGS` keys under `process.*` in all 6 locales.
  - `dr-6`: Routing spacing constants stored on `PROCESS_GRID` / `PROCESS_STROKES` for `(b3)` compliance (`tests/card.mjs:16850-16862`).
  - `dr-7`: Exact citations updated at `dab4530115` (`:17987-19077`, `:9067-9111`, `valve_outlet_temp_entity` at `:18668`).
  - `dr-9`: `M16` coupling suppression relies on `first.ports.includes("top")` (`heatpump-optimizer-card.js:18145`; §3.4).
  - `dr-10`: `M12` leaves `tank_coupling` and `dhw_exchanger` unset so `typical: true` exercises the `typical` banner (`process_plant.py:201,312`; §8.B).
  - `dr-11`: Added `M23`/`M24` matrix rows (§8.B) and defined `PROCESS_LANE.recirc`, `PROCESS_LANE.south`, and `PROCESS_PROBES.dhw_tank.recirc_in` + `pump_dhw` probe guard (§3.4).
- **Bundle & ratchet budgets:** Process View replacement targets `<= +250` lines / `<= +15 KB` (total card `< 1.15 MB`, within `tests/card_drift.mjs:722` `64 MiB`). `card_dead_definitions = 0`, non-increasing `card_clone_copies` / `card_rule_copies`. Python `tests/structure_budgets.json` (`21` metrics) unchanged or lower. Never touch `VERSION`, manifest version, or `RELEASE_NOTES.md` heading (`CLAUDE.md` rule 4).

| PR | Scope / files | Golden / claim files | Notes |
|---|---|---|---|
| **PR 1** | `custom_components/heatpump_optimizer/process_plant.py` (D-3 conditional `recirc_in` + `pump_dhw`; D-2 Option B `two_tank_4way` tees/ports; coordinate `:50,:140,:219,:232,:257` with `R12-NZONE-PHYSICS` per `dr-8`), `tests/plant_cells.py` (add `jacket`, `smart_read`, `smart_write`, `vvc`, `cop`, emitter combos), `tests/features_surface.py` (`:6537`, `:6574-6598`, `:6698`, `:6797-6806`, `:6849-6855` + `recirc_in`/`pump_dhw` parity) | `tests/golden/claimed_drift.txt`: **ONLY `coord_dhw.json` and `coord_all_features.json`** (both `no_valve` + `dhw=True` + `vvc_pump_entity` unset; `coord_two_zone.json`, `coord_grid_fee.json`, `coord_pv_forecast_sensor.json`, `coord_minimal.json` have `dhw=False`, `config_flow.json` is form-schema only — never claim unmoved fixtures per `CLAUDE.md` rule 3; verify D-2 Option B moves zero `coord_*.json` via `env_drift.py`) | Check `51` pinned mutation files under `tests/mutation_ledger/killed_by/process_plant.py/` |
| **PR 2** | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (router, D-2 Option B network/couple, D-3 VVC loop, narrowed `potable` zero-flow, `read.temp`, `"floor"` emitter fix, vessel gradient/clip/sight-glass/probes, cased pipes, ramp legend, balance strip, tokens/CSS, 6 locales), `tests/card.mjs` (all assertions in §8.A.2 + `:14786`), `tests/card_browser.mjs` (lift `:1251` skip + `HPO_PROCESS_MATRIX_OUT`), `docs/dashboard-card.md:1035-1048` | `tests/golden/card_claimed_drift.txt` (moved `<style>`/process states) | Mandatory `fix-review.md` step 17 full PNG review at merge time |
| **PR 3** | Remove already-merged `#4799` BETA badge: `heatpump-optimizer-card.js` (`.pv-beta` `:9070-9076`, `process.beta` at `:52,1154,2201,3062,3914,4766`, `processSwitchHtml` `:19010`), `README.md:1056-1059`, `docs/dashboard-card.md:1018-1021`, `tests/doc_claims.py:4939-4940` (`STATELESS_EXEMPT`), `tests/card.mjs:17000-17003` | `tests/golden/card_claimed_drift.txt` | Serial after PR 2 merges |
