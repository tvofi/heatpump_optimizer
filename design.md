# Design: `R12-OWNER-PROCESS-FLOW-OVERHAUL`

- **Base SHA (`origin/main`):** `31b63d0796e6b83e789fcedcfc744ad2de0c8125` (includes `#4806` `954510d617` and `#4805` `31b63d0796`)
- **Shipped-defect RCA:** `dev/audit/rca/r11-process-flow-shipped-defect.md` (`#4797`, `ea0227a431`)
- **Visual-review policy:** `dev/governance/roles/design-review.md` step 4 and `dev/governance/roles/fix-review.md` step 17 (`#4798`, `6edbafa14b`)
- **Companion open PR:** `#4799` (`fix/r12-process-flow-beta-badge`, head `d74b1e1e1d`, marks the Process tab BETA pending this overhaul)
- **Plan ref (`origin/plan/r12`):** `dd41518ab8` (no `ADR-R12-037` exists in the tree yet)
- **Size:** `L` (design-only ref; zero production code edited here)
- **No finder harness:** owner report (`dev/audit/rca/r11-process-flow-shipped-defect.md` + dispatch requirements); failing fixtures and Chromium detectors are defined in §8.

## 1. Owner requirements & measured baseline (`31b63d0796`)

All four owner requirements are mandatory:

1. **Match the chosen design mockup** — layout, component geometry, typography, tank/pump/valve iconography, spacing, and colour/flow encoding.
2. **Clean, professional pipework** — orthogonal routing, consistent stroke weight/dash rhythm, rounded elbows, directional flow indicators, minimal crossings, no detours.
3. **Hydraulically coherent layout** — zero dead-end pipes, zero dangling branches, zero degree-0 parts; every pipe connects a real source port to a real sink port matching the configured topology.
4. **Information parity & full generalization** — inline boiler, wood tank top/bottom temps, buffer tank temp, heat pump state + flow temp, circulation pump, mixing valve + mode, diverter valve, upper/lower floor zone temps + bars, DHW tank + jacket/coil + circulation + to-taps, charging pump, active flow highlighting, and supply/return differentiation across every cell in `tests/plant_cells.py` and `tools/audit/enumerate.py d12-installs`.

Measured baseline on `origin/main` (`31b63d0796`, 954 `tests/plant_cells.py` cells including 22 `d12-installs`, 82 distinct pipe topologies):

| Defect | Measured at `31b63d0796` | Source |
|---|---|---|
| Fat dashed pipes / polka-dot flow | `PROCESS_STROKES = { pipe: 8, dots: 3, halo: 14 }`, `.pv-pipe.est { stroke-dasharray: 12 6; }`, `.pv-dots { stroke-dasharray: 0 16; }` | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:9056-9061`, `:17974` |
| Spaghetti crossings | `954 / 954` cells cross (`13,217` total); max `34` crossings (`single_tank_valve` + `wood` + `combi internal_coil`); owner reference cell has `14` crossings | `processGeometry` (`heatpump-optimizer-card.js:18417-18517`), `take`/`lane` modulo wrap (`:18468-18472`) |
| Canvas overflow | `viewBox` width `976–1488 px`, height `800 px`; `.pv-canvas { overflow-x: auto }` scrolls horizontally even on `1280 px` desktop | `heatpump-optimizer-card.js:9052-9053`, `:17980-17985` |
| Disconnected `pump_dhw` | Degree `0` in `795 / 954` cells (`components = 2`); `PROCESS_PUMPS.dhw_circulation` assigns `ports: {}` | `custom_components/heatpump_optimizer/process_plant.py:204`, `heatpump-optimizer-card.js:18026` |
| Multi-pipe port collisions | On owner cell: `heat_pump.in` receives both `j_inlet -> heat_pump.in` and `dhw_tank.coil_out -> heat_pump.in`; `buffer_tank.top` receives both `diverter.a -> buffer_tank.top` and `wood_tank.top -> buffer_tank.top` | `processCouple` (`heatpump-optimizer-card.js:18112-18138`), `process_plant.py:140-150`, `:260-277` |
| Clipped vessel labels & hidden inline telemetry | `processLabelBoxes` omits valves (`if (row.valve) return;`) and uses char-width estimates unchecked against vessel curves; `jacket`/`coil` crosses DHW bottom curve; `vvc_pump_entity`, `mixing_valve_target_entity`, `valve_outlet_temp_entity`, `heat_pump_cop_entity`, zone bars are not drawn | `heatpump-optimizer-card.js:18577-18599`, `:18714-18735`, `:18795-18849` |
| Browser geometry blind spot | `tests/card_browser.mjs:1251` skips every non-`<text>` SVG element (`<path>`, `<circle>`, `<rect>`) | `tests/card_browser.mjs:1247-1275` |

*(Note: RCA `r11-process-flow-shipped-defect.md` cited line numbers from `8178ae9f36`; `#4805` and `#4806` shifted card lines to the positions above.)*

## 2. Open decisions (`decision: owner`)

Per `dev/governance/roles/design-review.md`, open rulings are routed here before fixer dispatch rather than silently guessed:

- **D-1 — `decision: owner` — Chosen mockup reference artifact:** Neither `mock H` (cited at `heatpump-optimizer-card.js:18688` and `tests/card.mjs:16724`) nor any Round 12 mockup PNG/HTML file exists in `origin/main` (`31b63d0796`), `origin/plan/r12` (`dd41518ab8`), `origin/dispatch/agy-cloud-queue`, or the pruned historical ref `f60a68b943`. This spec therefore anchors visual fidelity on the repository's existing token/component system (`CARD_TOKENS`, `CARD_SCALE_TOKENS`, `PROCESS_SYMBOLS`), `docs/img/card/setup-light.png` / `plan-light.png`, the RCA, and the dispatch requirements. Before fixer dispatch (and before `fix-review.md` step 17 compares against the mockup), attach or commit the chosen mockup image/HTML so pixel-level comparison is grounded in the real target.
- **D-2 — `decision: owner` — Two-tank hydraulic wiring (RCA Cause #4):** `tests/features_surface.py:6574-6598` (`_pv_charge_legs`) and `tests/card.mjs:16783-16786` pin `("supply", "a", "heat_pump.out", "buffer_tank.top")` and `("return", "b", "dhw_tank.coil_out", "heat_pump.in")` across 731 diverter cells (82 two-tank cells). **Default in this design:** keep `process_plant.py` vocabulary unchanged and insert explicit manifold tees (`j_hp_return`, `j_buf_top`) in `processNetwork` so every physical port has exactly one connected stub. If the owner confirms `dhw_tank.coil_out` must land on `j_inlet` (when `inlet == "joining_pipe"`) and/or `diverter.a` must share `buffer_tank.mid`, update `process_plant.py` and `_pv_charge_legs` in PR 1 in lockstep.
- **D-3 — `decision: owner` — `pump_dhw` presence when `vvc_pump_entity` is unassigned:** `tests/features_surface.py:6537` expects `pump_dhw` on every `dhw_enabled` cell. **Default in this design:** keep `pump_dhw` present whenever `dhw_enabled` is true, wired into a closed VVC recirculation loop (`j_taps -> pump_dhw -> dhw_tank.recirc_in`) rendered idle/muted when `vvc_pump_entity` is absent or off (zero degree-0 parts, honest unconfigured state). Alternative: emit `pump_dhw` only when `vvc_pump_entity` is assigned (would break `tests/features_surface.py:6537` and hide the unconfigured VVC slot).
- **D-4 — `decision: owner` — Design-stage rendered previews:** Per `design-review.md` step 4 (`#4798`), rendered previews (light/dark, desktop/mobile, every supported setup combination) are required before `Design review: approve`. This design-only commit holds no production code, and the authoring environment has no Playwright package installed (`tests/pwlane/` contains only manifests; no `node_modules`). The fixer/prototype stage must generate the full matrix PNGs via `tests/card_browser.mjs` before `approve` / `merge`.

## 3. Owning seam & exact data contract

One owner per concern (`tests/seam_map.json`, `fixer.md` step 17), zero duplicated topology logic:

| Concern | Owning module | Role in overhaul |
|---|---|---|
| Layout catalog, edges, slots, attributes | `custom_components/heatpump_optimizer/topology.py` (`LAYOUTS` `:824`, `layout_edges` `:929`, `describe_setup` `:1036`, `"plant"` `:1175`) | Unchanged caller |
| Plant parts, ports, pipes, junctions, templates, `meter_leg`, `estimate` | `custom_components/heatpump_optimizer/process_plant.py` (`describe_plant` `:280-316`) | Single port-vocabulary change: add `recirc_in` to `dhw_tank.ports` (`:197`) |
| Plumbing answers write path | `custom_components/heatpump_optimizer/valve_store.py:89`, `process_plant.py:176-178`, `services.py:254` | Unchanged |
| Theme tokens & scale | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`CARD_TOKENS` `:8336-8373`, `CARD_SCALE_TOKENS` `:8381-8388`, `themeFallbacks` `:8415-8419`, `#4806` seam) | Reused verbatim; zero raw hex/rgb/hsl in `.pv-*` CSS |
| Temperature unit normalization | `heatpump-optimizer-card.js:14078-14085` (`tempToCelsius`, `#4805` seam) | Reused inside `processReader` so `°F`/`K` sensors never mislabel as `°C` |
| Network expansion, flow solver, router, SVG & KPI rendering | `heatpump-optimizer-card.js:17974-19050` | Rewritten in place (replaces old 1,092-line block; single bundle per `custom_components/heatpump_optimizer/frontend.py:27`) |

```mermaid
sequenceDiagram
    participant T as topology.py (describe_setup)
    participant P as process_plant.py (describe_plant)
    participant S as sensor.py (setup_topology)
    participant R as card: processReader (#4805 tempToCelsius)
    participant N as card: processNetwork
    participant F as card: processFlows + processSolve
    participant G as card: processGeometry (port-and-channel)
    participant V as card: processSvgHtml + processTilesHtml (#4806 tokens)

    T->>P: config, ThermalParameters, active_edges, zone_emitters
    P-->>T: plant {parts (+dhw_tank.recirc_in), pipes, junctions, templates, meter_leg, estimate}
    T-->>S: setup_topology
    S-->>R: topo.slots + hass.states
    S-->>N: topo.plant
    N-->>F: nodes, segments (+boiler loop, +VVC recirc, +manifold tees), junctions
    R-->>F: normalized °C / kW / kg·s⁻¹ / on-off readings
    F-->>G: segment flows, labels (measured/calculated/assumed), run state
    N-->>G: topological adjacency
    G-->>V: boxes, face-aware ports, channel polylines, crossings, label boxes, viewBox
```

### Contract deltas

1. **`process_plant.py:_add_dhw()` (`:196-204`):** Change `dhw_tank` ports from `("coil_in", "coil_out", "cold_in", "hot_out")` to `("coil_in", "coil_out", "cold_in", "hot_out", "recirc_in")`. Keep `plant["pipes"]` strictly equal to `layout_edges` (no non-edge pipe added to `plant["pipes"]`, preserving `tests/features_surface.py:6512-6516`). `pump_dhw` keeps `ports: ("in", "out")`, `role: "dhw_circulation"`, `host: "dhw_tank"`.
2. **`processReader(topo, states)` (`heatpump-optimizer-card.js:18172-18184`):** Add `temp(key)` returning `tempToCelsius(processNumber(state(key)), unit)` (returns `null` when absent/non-finite) and `str(key)` for enum/mode sensors (`heat_pump_mode_entity`). Leave `num(key)` untouched for non-temperature metrics (power, flow, frequency, COP). Reuse `tempToCelsius` from `:14078` — zero duplicate conversion logic.
3. **`processNetwork(plant)` (`:18062-18138`):**
   - Retain `plant.pipes` expansion through `via` parts (`hybrid_source`, `diverter`, `pump_space`), `wood_boiler`/`pump_boiler` loop, potable chain (`cold -> [wood_tank.coil_in -> wood_tank.coil_out ->] dhw_tank.cold_in`), and `processCouple` (`tanks === "joined"`).
   - **Add VVC recirculation loop** whenever `dhw_tank` has `recirc_in` and `pump_dhw` is present: replace direct `dhw_tank.hot_out -> taps` with `dhw_tank.hot_out -> j_taps` (`side: "potable"`), `j_taps -> taps` (`side: "potable"`), `j_taps -> pump_dhw.in` (`side: "recirc"`), and `pump_dhw.out -> dhw_tank.recirc_in` (`side: "recirc"`).
   - **Add explicit manifold tees (`j_hp_return`, `j_buf_top`, `j_port_<part>_<port>`):** after building segments, for any non-pass-through vessel/equipment port where `inDeg + outDeg > 1` (e.g., `heat_pump.in` receiving buffer/inlet return + `dhw_tank.coil_out`; `buffer_tank.top` receiving `diverter.a` + `wood_tank.top`, or combi feed + space feed), interpose one junction tee immediately outside that port so **every vessel nozzle touches exactly 1 stub segment**. Keep `side: "coupling"` on the `wood_tank.top -> j_buf_top` segment so `processFlows` still closes the unmeasured circulation with `0`.
4. **`processNode(net, ref)` (`:18141-18148`):** Treat `cold` and `taps` as open terminals (`null`). Any junction (`j_taps`, `j_hp_return`, `j_buf_top`, `j_port_*`) conserves as its own node. Tag `pump_dhw` as `pump_dhw:potable` and `dhw_tank.recirc_in` as `dhw_tank:potable` so `cold_in + recirc_in = hot_out = taps + pump_dhw.in`, guaranteeing zero residual (`< 1e-9`) under Gaussian elimination in `processSolve`.
5. **`processFlows(plant, net, read, opts)` (`:18210-18276`):**
   - Read `vvc = read.on("vvc_pump_entity")`. When `vvc === true`, assign small nominal recirc flow (`0.05 kg/s`, `label: "assumed"`) on `pump_dhw.out -> dhw_tank.recirc_in`; when `false` or `null`, assign `0` (`label: "calculated"`). Never emit `"measured"` without a flow meter.
   - Read `heat_pump_cop_entity` directly in `processTilesHtml` (`label: "measured"` when finite and `> 0`), falling back to `qv / p` only when `qLabel !== "assumed"`.
   - Read `read.temp(...)` for every temperature probe and `processRamp` input.
   - Keep `processRunState` (`:18279-18306`) reading `meter_leg === "a"` vs `"common"` identically, plus `defrost`, `fault`, `backup_heater`, `capacity_limited`, `dhw_booster`, `disinfection` boolean flags purely for visual badges.
6. **`plumbingAnswers` / `plumbingDrawn` (`:19007-19032`):** Unchanged contract; toggling `tank_coupling`, `pump_inlet`, or `dhw_exchanger` re-runs the full pipeline live before Save.

## 4. Port-and-channel orthogonal pipe router

Replaces `PROCESS_GRID` (`slot: 16`, fixed 112 px gutters, modulo `take`/`lane` wrap-around) with an **8 px base grid**, **6 collapsible columns**, **2 equipment rows**, and **6 named horizontal channels** whose lane heights collapse to `0` when unused.

### Column & row layout

| Col | Row A (hydronic core & house) | Row B (generation & DHW) | Collapses when |
|---|---|---|---|
| 1 | `wood_boiler`, `pump_boiler` (inline on supply!) | `hybrid_source` (inline before diverter/buffer) | No wood and no hybrid |
| 2 | `wood_tank` | — | No `wood_tank` |
| 3 | `mixing_valve` (3-way or 4-way) | — | No `mixing_valve` |
| 4 | `buffer_tank` (or dashed header bar if `absent`) | `heat_pump` (aligned under buffer) | Never |
| 5 | `pump_space` (upper), `slab_shunt` (lower, catalog-only) | `diverter` (right of HP, left of DHW) | Never (`pump_space` always present) |
| 6 | `upper_zone`, `lower_zone` (stacked inside house outline) + hosted `room_heat_source`; `pv` on roof | `dhw_tank` (left), `pump_dhw` + `taps` (right) | Never (zones always present) |

### Named horizontal routing channels (top to bottom)

| Channel | Band position | Carries | Active condition |
|---|---|---|---|
| `CH_SUP_SPACE` | Above Row A tanks & house roof base | `mixing_valve.ab -> pump_space.in` (or `buffer_tank.top -> pump_space.in`), `j_supply -> upper_zone.in` | Always |
| `CH_COUPLE_TOP` | Between `CH_SUP_SPACE` and tank mid-plane (tank shoulder height) | `wood_tank.top -> j_buf_top` (straight horizontal) | `templates.coupling.tanks === "joined"` |
| `CH_SUP_DIRECT` | Below `upper_zone`, above `lower_zone` | Direct raw-tank feed `buffer_tank -> lower_zone.in` (`valve_upper_direct_slab`) or `buffer_tank -> slab_shunt.a` (`slab_shunt`) | `valve_upper_direct_slab` or `slab_shunt` |
| `CH_RET_MAIN` | Between Row A and Row B | `j_ret_zones -> j_return_* -> buffer_tank.bottom / wood_tank.bottom / mixing_valve.c / j_inlet` | Always |
| `CH_HP_RETURN` | Row B lower corridor | `dhw_tank.coil_out -> j_hp_return -> heat_pump.in` | Separate or combi DHW |
| `CH_POTABLE` | Below Row B (bottom band) | `cold -> [wood_tank.coil_in -> wood_tank.coil_out ->] dhw_tank.cold_in` | Any DHW tank |

### Face-aware port attachment & per-topology routing

Every tank port (`top`, `mid`, `bottom`, `supply`, `return`) attaches on the **face pointing toward its connected peer** (`peerX >= tankCenterX ? "right" : "left"`), never forcing a right-side device to wrap around the far left face:

| Topology variant | Key channel assignments | Expected crossings |
|---|---|---|
| `no_valve` (1-zone, buffer `absent`, no DHW) | `heat_pump.out` -> `buffer_tank.supply` (bottom-right/left) -> `pump_space` -> `upper_zone.in`; `upper_zone.out` -> `CH_RET_MAIN` -> `buffer_tank.return` -> `heat_pump.in` | **0** |
| `no_valve` (2-zone, wood, DHW `coil`, wood coil) | `diverter.a` rises straight up col 4–5 gutter to `buffer_tank.top` (right face); `wood_tank.top -> buffer_tank.top` (left face); `wood_coil` via `CH_POTABLE`; `pump_dhw` inline right of `dhw_tank` | **1** (`diverter.a × CH_RET_MAIN`) |
| `single_tank_valve` (no wood, 1–2 zones, separate DHW) | `buffer_tank.top` (right) -> `mixing_valve.a` (left) -> `pump_space` -> `CH_SUP_SPACE` -> zones; `diverter.a` up right face; zone returns via `CH_RET_MAIN` | **1** (`diverter.a × CH_RET_MAIN`) |
| `single_tank_valve` + `wood` + `combi internal_coil` *(worst baseline: **34** crossings)* | `wood_tank` feeds `buffer_tank` (left face); `buffer_tank` feeds `mixing_valve` (right face) + `dhw_tank.coil_in` (via right gutter down to Row B); `dhw_tank.coil_out` returns via `CH_HP_RETURN` -> `CH_RET_MAIN` | **≤ 2** |
| `two_tank_4way` (separate tanks, `buffer_bottom`) | `wood_boiler` -> `pump_boiler` (upper y, straight!) -> `wood_tank.back_top`; `wood_tank.back_bottom` -> `wood_boiler.in` (lower y, straight!); `wood_tank.mid -> mixing_valve.a`, `buffer_tank.mid -> mixing_valve.b`, `mixing_valve.ab` -> `CH_SUP_SPACE` -> `pump_space`; `diverter.a` up col 4–5 gutter -> `buffer_tank.top` (right face); `diverter.b` -> `dhw_tank.coil_in`; `dhw_tank.coil_out` -> `j_hp_return` -> `heat_pump.in` | **1** (`diverter.a × CH_RET_MAIN`) |
| `two_tank_4way` (joined tanks, `joining_pipe`, wood coil — **owner ref**) | Same as above + `wood_tank.top -> j_buf_top` on `CH_COUPLE_TOP` (crossed once by `mixing_valve.ab` rising to `CH_SUP_SPACE`) + `j_inlet` on `CH_RET_MAIN` directly below `buffer_tank.bottom` | **2** *(down from **14**)* |
| `valve_upper_direct_slab` | `mixing_valve.ab` -> `CH_SUP_SPACE` -> `upper_zone.in`; `buffer_tank` direct -> `CH_SUP_DIRECT` -> `lower_zone.in` | **≤ 3** |
| `slab_shunt` (catalog-only, non-selectable) | `mixing_valve.ab` -> `CH_SUP_SPACE` -> `upper_zone.in`; `buffer_tank` -> `slab_shunt.a` (col 5 Row A lower) -> `lower_zone.in` | **≤ 3** |

### Routing invariants

1. **Deterministic lane allocation:** order horizontal tracks within each channel by vertical endpoint interval (left-edge sort / greedy non-overlapping interval packing), never `g.next++ % g.n` modulo wrap-around. Gutters expand automatically to `(max_risers + 1) * 10 px`.
2. **Rounded orthogonal elbows:** every 90° bend converts to quadratic Bézier `Q x,y nx,ny` with `r = min(8, segLen / 2)`.
3. **Localized crossing bridges:** for each crossing in `geom.crossings`, render an `8 px` `--hpo-surface` cutout halo strictly spanning `±8 px` around `(x, y)` on the higher-rank segment (`PROCESS_RANK`: `coupling < return < supply < potable < recirc`) — never a full-pipe white halo smearing adjacent vessels.
4. **Directional flow indicators:** place crisp triangular SVG chevrons (`5 px` span, tangent-rotated along segment flow sign `m >= 0 ? forward : reverse`) at the midpoint of the longest straight run of every flowing segment (`|m| >= 0.01 kg/s`).
5. **Responsive `viewBox`:** compact dimensions target `~1040 × 560` for the full owner cell and `~620 × 360` for `minimal`. CSS:
   - Desktop (`@media (min-width: 700px)`): `.pv-svg { width: 100%; max-width: 100%; height: auto; }` — zero horizontal scroll inside a `1280×800` dialog.
   - Mobile (`@media (max-width: 699px)`): `.pv-canvas { overflow-x: auto; -webkit-overflow-scrolling: touch; }` with `.pv-svg { width: auto; min-width: min(100%, 720px); height: auto; }` (capped at `vbW`) so SVG text never shrinks below legible scale (`>= 9 px` rendered), with an accessible `aria-label` noting horizontal scroll when `scrollWidth > clientWidth`.

## 5. Visual component specification & information parity

### Stroke, dash & token table (100% `CARD_TOKENS` / `CARD_SCALE_TOKENS`, `#4806`-compliant)

`PROCESS_STROKES` (replaces `heatpump-optimizer-card.js:17974`):

| Key | Value | Usage |
|---|---|---|
| `supply` | `3` | Primary supply pipes (solid, rounded caps/joins; `processRamp(T)` when probed, `--hpo-heat` fallback active / `--hpo-ink-2` idle) |
| `return` | `2.5` | Return pipes (solid, slightly thinner than supply for instant supply/return differentiation; `processRamp(T)` or `--hpo-ink-2`) |
| `potable` | `2.5` | Potable cold/preheat/hot-out (solid `--hpo-accent`) |
| `recirc` | `2` | VVC recirculation loop (`stroke-dasharray: 4 3`, `--hpo-accent` muted when idle, bright when `vvc_pump_entity` on) |
| `halo` | `8` | Local `±8 px` cutout at crossings only (`--hpo-surface`) |
| `chevron` | `5` | Directional flow arrowhead; animated shimmer pulse on active flow disabled under `prefers-reduced-motion: reduce` |
| `elbow` | `8` | Corner radius `r` for `Q` orthogonal elbows |
| `outline` / `fine` / `ring` / `slab` | `1.5` / `1` / `2` / `3` | Equipment outline / hairlines / active pump & HP ring / house floor slab |

Zero raw `#hex`/`rgb()`/`hsl()` literals inside `.pv-*` CSS rules; zero `font-family` overrides. All text tiers use `CARD_SCALE_TOKENS` (`--hpo-text-xs` 12 px, `--hpo-text-sm` 13 px, `--hpo-text-lg` 18 px; micro-captions `11 px` minimum in viewBox units, matching existing `control (4)` tier). Temperature ramp (`processRamp`) stays strictly between `--hpo-series-outdoor` and `--hpo-heat` and must clear `>= 3:1` non-text contrast against `--hpo-surface` across 11 samples in both themes. Active/idle state encoding uses `--hpo-ok` / `--hpo-ok-bg` (running), `--hpo-warn` / `--hpo-warn-bg` (DHW charging / boiler burning), `--hpo-crit` (fault), `--hpo-ink-2` at `opacity: 0.45` (idle/zero flow).

### Component geometry (fixing clipped labels)

- **Domed tanks (`buffer_tank`, `wood_tank`, `dhw_tank`):** flat vertical cylinder with shallow elliptical top/bottom domes (`r = min(w * 0.22, 16)`). Inner thermal stratification (`<linearGradient>` from `top` to `bottom` ramp colour, or 4 strata bands, neutral `--hpo-surface-2` when unprobed) is clipped by `<clipPath id="pv-clip-<id>">` to the exact interior path so paint never bleeds across dome borders. **Titles sit strictly above the top dome; presence/volume/exchanger captions sit strictly below the feet datum (`y_feet + 12 px`).**
  - `buffer_tank` `presence === "absent"`: slim dashed inline header manifold bar (`stroke-dasharray: 4 3`), caption `"no buffer configured"` below.
  - `dhw_tank`: `exchanger === "coil"` draws a helical `--hpo-accent` coil inside the lower cylinder clear of the temperature chip; `exchanger === "jacket"` draws left/right outer double-wall shell jackets (`4 px` offset, straight wall height only, joined to `coil_in`/`coil_out`). Combi variants (`internal_coil`, `tank_in_tank`, `external_station`, `custom`) draw their distinct internal coil / nested vessel / external plate icon plus translated variant caption below the feet.
- **Wood boiler (`wood_boiler`):** rectangular body, capped flue chimney, door frame, glass firebox window, dual-layer flame when `external_heat_entity` is on; title + status badge (`burning` / `idle`) strictly above/below in reserved label box.
- **Heat pump (`heat_pump`):** rounded outdoor cabinet, 3-blade circular fan grille + right-side louvres; active ring (`--hpo-ok` space, `--hpo-warn` DHW charging), optional fault/defrost/backup/capacity badges; status pill + power/freq/COP readout strictly in reserved box.
- **Pumps (`pump_space`, `pump_boiler`, `pump_dhw`):** ISO centrifugal circle (`r = 12 px`) with inscribed flow-direction triangle (pointing along actual segment flow direction, e.g., right-to-left on `pump_dhw` return); active ring + `--hpo-ok` fill when running; label offset cleanly outside the pipe axis.
- **Valves (`mixing_valve` 3/4-way, `slab_shunt`, `diverter`):** crisp bowtie triangles per port, `M` actuator box on mixing valves / floor shunt, port letters `A`/`B`/`C`/`AB` on 4-way and diverter, active leg fill highlight (`A` = `--hpo-ok`, `B` = `--hpo-warn`). **Inline label callout (never tooltip-only!):** renders valve name, mode (`topo.valve_mode` when applicable), `valve_outlet_temp_entity`, and `mixing_valve_target_entity` when mapped.
- **House zones (`upper_zone`, `lower_zone`):** architectural pitched-roof outline (`pv-house`) enclosing 1 floor (single-zone) or 2 stacked floors separated by a slab beam (two-zone). Each floor renders title, emitter graphic (finned radiator or underfloor serpentine), indoor temp chip, and a **horizontal temperature/comfort bar** (scaled across `15–26 °C`, filled from `processRamp` when probed, neutral empty track when unprobed). Hosted badges: `pv` on roof slope, `room_heat_source` beside host floor, `cooling` beside `heat_pump`.

### Information parity matrix (existing `setup_slots.py` keys only; zero invented keys)

| Required item | Slot key / source (`setup_topology`) | Inline SVG | KPI strip | Unconfigured behaviour |
|---|---|---|---|---|
| Boiler state & pump | `external_heat_entity` | `wood_boiler` flame + status + `pump_boiler` | — | Idle outline, `"idle"`/`"—"` |
| Wood tank top/bottom temps | `wood_tank_top_entity`, `wood_tank_bottom_entity` | Top & bottom chips + strata gradient | `Stored` (when volume + return present) | `"—"` chip, neutral strata |
| Buffer tank temp & presence | `buffer_tank_temp_entity`, `topo.buffer.volume_l`, `part.presence` | Center chip + volume / presence caption | `Stored` | `"—"` or `"no buffer configured"` |
| Heat pump state, supply/return, power/COP/freq | `heat_pump_switch_entity`, `heat_pump_duty_entity`, `heat_pump_supply_temp_entity`, `heat_pump_return_temp_entity`, `heat_pump_power_entity`, `heat_pump_thermal_power_entity`, `heat_pump_cop_entity`, `compressor_freq_sensor`, `heat_pump_defrost_entity`, `heat_pump_fault_entity`, `heat_pump_backup_heater_entity`, `heat_pump_capacity_limited_entity`, `heat_pump_mode_entity` | Status pill, `out`/`in` stub temp chips, optional fault/defrost badges | `Heat output`, `COP now` | `"unknown"` / `"—"`; zero invented values |
| Circulation pump & house flow | `space_circulation_pump_entity`, `house_flow_meter_entity`, `flow_meter_entity` | `pump_space` active ring + flow micro-label | — | Dimmed idle pump; `"assumed"` only when inferred |
| Mixing valve + mode + outlet/target | `topo.valve_mode`, `valve_outlet_temp_entity`, `mixing_valve_target_entity` | Inline valve title + mode badge + outlet/target chip | — | Mode from `topo.valve_mode`; omitted if unmapped |
| Diverter valve | `opts.dhwActive` + `part.kind === "diverter"` | Active `A`/`B` leg highlight | — | Muted when HP stopped/unknown |
| Upper/lower zone temps + bars + return | `indoor_temp_entity`, `lower_floor_temp_entity`, `house_supply_temp_entity`, `house_return_temp_entity`, `floor_return_temp_entity`, `indoor_humidity_entity` | Temp chip + horizontal comfort bar + emitter + return stub chip | `Indoor` | `"—"` + empty bar track |
| DHW tank, coil/jacket, inlet, booster, VVC, to-taps | `dhw_temp_entity`, `opts.dhwSetpoint`, `part.exchanger`, `part.variant`, `part.wood_coil`, `dhw_inlet_entity`, `heat_pump_dhw_booster_entity`, `dhw_disinfection_switch_entity`, `vvc_pump_entity` | Temp chip, setpoint, coil/jacket/combi graphic, `pump_dhw` VVC loop, `cold in` / `to taps` | `Hot water` (+ `set N`) | `"—"` chip, idle VVC loop |
| Outdoor & PV | `outdoor_temp_entity`, `pv_production_entity` | Roof `pv` badge | `Outdoor` | `"—"` / `"not configured"` |

Any new `STRINGS` keys (e.g., legend update if dash wording changes, `valve_mode` labels, `scroll_hint`) must be added to all 6 locales (`en`, `sv`, `de`, `fi`, `nb`, `da`).

## 6. Generalization matrix (`tests/plant_cells.py` + `enumerate.py d12-installs`)

| Axis | Values | Behaviour |
|---|---|---|
| Layout | `no_valve`, `single_tank_valve`, `two_tank_4way`, `valve_upper_direct_slab`, `slab_shunt` (catalog) | Exact channel mapping in §4; unused columns/channels collapse cleanly |
| Zones | 1 (`upper_zone`), 2 (`upper_zone` + `lower_zone`) | Single full-height floor vs two stacked floors with slab divider; emitters follow `zone.emitter` |
| Buffer | `absent`, `small`, `pass_through`, `store` | Slim dashed header bar vs full domed vessel with presence caption |
| Wood | off, on (`wood_tank` + `wood_boiler` + `pump_boiler`), on + `wood_coil` | Columns 1–2 collapse when absent; `CH_POTABLE` routes wood preheat coil when active |
| DHW | none, `separate` (`coil`), `separate` (`jacket`), `combi` (`internal_coil`, `tank_in_tank`, `external_station`, `custom`) | Diverter + `dhw_tank` + `pump_dhw` collapse when off; `combi` omits diverter and draws variant-specific tank graphic |
| Two-tank plumbing | `separate`/`joined` × `buffer_bottom`/`joining_pipe` | `CH_COUPLE_TOP` renders only when `joined`; `j_inlet` splits bottom return only when `joining_pipe` |
| Optional parts | `hybrid_source`, `pv`, `cooling`, `room_heat_source` (upper/lower) | Drawn at host/series position only when present in `plant.parts` |
| Optional sensors | all mapped vs all omitted (null control) | All omitted: zero `"measured"` labels, `"—"` readings, muted idle styling; Setup tab (`setupView !== "process"`) byte-identical |

**Census gap to close in PR 1:** `tests/plant_cells.py` currently generates `954` cells (`22` `d12-installs` + `896` cartesian + `36` toggles) with **zero** `dhw_exchanger: "jacket"` cells! Add `"dhw_exchanger": "jacket"` to `DHW` (or `TOGGLES`) and add `mixing_valve_mode: "auto"` so jacket vs coil and valve modes are covered by every census and visual check.

## 7. Alternatives considered

1. **Keep modulo lane assignment (`PROCESS_GRID` + `take`/`lane`) and only slim strokes (`8 px -> 3 px`).** Rejected: leaves `954/954` cells crossing (up to `34`), leaves `1488 px` overflow, keeps `diverter.a` wrapping around `buffer_tank`, and leaves `pump_dhw` degree `0`.
2. **Add a dynamic A\* / Sugiyama graph layout engine.** Rejected: non-deterministic box positions break locality (`(b1)` stability when toggling options) and bloat `heatpump-optimizer-card.js` past reasonable review/bundle cost; a fixed 6-column / 6-channel template with face-aware ports achieves `0–2` crossings on standard topologies and `<= 3` across all `954+` cells in ~150 lines.
3. **Move `pump_dhw` recirculation pipes into `process_plant.py` `plant["pipes"]`.** Rejected: violates `process_plant.py`'s core contract (`tests/features_surface.py:6512-6516`) that every pipe in `plant["pipes"]` implements a `layout_edges` edge (the existing `wood_boiler`/`pump_boiler` loop uses the exact same `processNetwork` synthesis pattern).
4. **Split the Process View into a second JS module under `www/`.** Rejected: `custom_components/heatpump_optimizer/frontend.py:27` registers one bundle (`CARD_FILENAME = "heatpump-optimizer-card.js"`); adding a second file adds cache-busting, resource registration, and `tests/card_rig.mjs` loader changes for zero runtime benefit.
5. **Keep `.pv-pipe.est { stroke-dasharray: 12 6; }` on all un-metered primary pipes.** Rejected: residential installs rarely meter every branch, so nearly every pipe turns dashed — directly violating Owner Requirement #2 and RCA Cause #1.

## 8. Mandatory verification plan (automated + visual)

### A. Programmatic topology & geometry invariants

1. **`tests/features_surface.py` (PR 1):** every `dhw_tank` carries `recirc_in`; every non-hosted part has `plant` pipe connectivity; hosted loop parts (`wood_boiler`, `pump_boiler`, `pump_dhw`) declare valid `host`/`role`/`ports`; zero entity IDs leak into `plant`.
2. **`tests/card.mjs` (PR 2, over ALL `tests/plant_cells.py` cells × 6 locales):**
   - `deg(p) >= 2` for every part with `ports.length > 0` (**fails on `31b63d0796`: `pump_dhw` degree `0` in `795` cells**).
   - `connectedComponents === 1` across all ported parts + junctions excluding open terminals `cold`/`taps` (**fails on `31b63d0796`: `795` cells**).
   - Zero dangling non-terminal stubs (`deg === 1` only at `cold`, `taps`); `portFanInOut === 1` on every vessel/equipment port.
   - Mass balance `|sum| < 1e-9` at every node across `none`, `power`, `stopped`, `metered`, `dhwActive`, `vvcActive`.
   - Crossing ceiling `geom.crossings.length <= 3` on every cell (**fails on `31b63d0796`: `954/954` cells > 0, max `34`, owner `14`**); `0` crossings on `no_valve` 1-zone bare, `<= 2` on owner cell.
   - Replace/update pinned defect checks in `tests/card.mjs`: `pvOwnerChecks` `out[5]`/`out[9]` (`:16785-16793`, which currently *requires* a crossing and dual `heat_pump.in` entry), owner golden SHA-256 (`:16809`), `(b3)` static numeric allow-list (`:16851-16862`), and `control (4)` stroke/dash assertions (`:16882-16888`).
   - Null control: Setup tab default HTML identical when `setupView !== "process"`; zero `"measured"` labels when no sensor mapped.
   - Mutation proof targets: removing `recirc` loop wiring, dropping `j_hp_return`, restoring `stroke-dasharray: 12 6`, reverting `tempToCelsius` inside `processReader`, dropping `clipPath` on tanks, dropping valve inline mode label, and flipping `overflow-x` on desktop.
3. **`tests/card_browser.mjs` (PR 2, lifting the `:1251` blind spot for `.pv-svg`):**
   - Every `<path>`, `<circle>`, `<rect>`, `<text>` inside `.pv-svg` lies strictly within `viewBox` (`>= 4 px` inset).
   - Zero `<text>` vs `<text>` overlap (`getBBox()` + pixel ink check).
   - Zero `<text>` vs pipe stroke overlap (sampled segments + stroke half-width + `2 px` margin).
   - Zero `<text>` vs vessel/equipment rim overlap (tank domes/bottom curve, pump circles, valve bowties — catches RCA Cause #5).
   - Zero pipe segment intersects any non-owning part box.
   - Desktop (`1280×800`): `canvas.scrollWidth <= canvas.clientWidth + 1` (**fails on `31b63d0796`: `1488 > ~1120`**).
   - Mobile (`375×812`): effective rendered `<text>` height `>= 9 px`, zero clipped unreachable ink.
   - **Fail/pass demonstration (`defect-root-cause.md:107-109`):** run the new `card.mjs` and `card_browser.mjs` assertions against unmodified `31b63d0796` (must FAIL on degree-0 `pump_dhw`, crossings `14`/`34`, desktop overflow `1488 px`, and DHW bottom-curve clip) and on the PR 2 head (must PASS), with healthy Setup/Plan SVGs as null controls.

### B. Exhaustive headless Chromium + PNG visual matrix (`fix-review.md` step 17)

Add `HPO_PROCESS_MATRIX_OUT=<dir> node tests/card_browser.mjs` emitting individual PNGs, stitched light/dark contact sheets, and `manifest.json` (`{ cell, state, theme, viewport, lang, sha256, viewBox, crossings, deg0, components, textOverlaps, scrollOverflow }`).

| Row | Configuration | States | Themes | Viewports |
|---|---|---|---|---|
| `M01` | `no_valve`, 1-zone, no wood, no DHW, buffer `absent` (null control) | `S1`, `S3` | light, dark | `1280×800`, `375×812` |
| `M02` | `no_valve`, 1-zone, buffer `small` (`50 L`), separate DHW `coil` | `S1`, `S2` | light, dark | `1280×800`, `375×812` |
| `M03` | `no_valve`, 2-zone, wood + boiler + wood coil, buffer `pass_through`, separate DHW `coil` | `S1`, `S4` | light, dark | `1280×800`, `375×812` |
| `M04` | `single_tank_valve`, 1-zone, buffer `store`, 3-way valve, no DHW | `S1`, `S3` | light, dark | `1280×800`, `375×812` |
| `M05` | `single_tank_valve`, 2-zone, buffer `store`, 3-way valve, separate DHW `coil` | `S1`, `S2` | light, dark | `1280×800`, `375×812` |
| `M06` | `single_tank_valve`, 2-zone, buffer `store`, 3-way valve, separate DHW `jacket` | `S1`, `S2` | light, dark | `1280×800`, `375×812` |
| `M07` | `single_tank_valve`, 2-zone, wood + boiler, combi `internal_coil` *(baseline worst: 34 crossings)* | `S1`, `S4` | light, dark | `1280×800`, `375×812` |
| `M08` | `single_tank_valve`, 2-zone, combi `tank_in_tank` & `external_station` & `custom` (sub-rows `M08a–c`) | `S1` | light, dark | `1280×800`, `375×812` |
| `M09` | `two_tank_4way`, 2-zone, separate tanks, `buffer_bottom`, separate DHW `coil` (typical) | `S1`, `S3` | light, dark | `1280×800`, `375×812` |
| `M10` | `two_tank_4way`, 2-zone, joined tanks, `joining_pipe`, wood coil, separate DHW `coil` **(owner ref)** | `S1`, `S2`, `S3`, `S4` | light, dark | `1280×800`, `375×812` |
| `M11` | `two_tank_4way`, 2-zone, joined tanks, `joining_pipe`, wood coil, separate DHW `jacket` | `S2`, `S4` | light, dark | `1280×800`, `375×812` |
| `M12` | `two_tank_4way`, joined, `buffer_bottom`, wood coil, DHW `coil`, + `hybrid_source` + `pv` + `cooling` + `room_heat_source` (lower) | `S1`, `S4` | light, dark | `1280×800`, `375×812` |
| `M13` | `valve_upper_direct_slab`, 2-zone, wood + boiler, separate DHW `coil` | `S1`, `S4` | light, dark | `1280×800`, `375×812` |
| `M14` | `slab_shunt` (catalog-only), 2-zone, buffer `store`, 3-way valve + floor shunt | `S1` | light, dark | `1280×800`, `375×812` |

Run states: `S1` `active_heating` (HP on, space pump on, metered temps/flows), `S2` `dhw_charging` (HP on, `dhwActive=true`, diverter leg `B` lit), `S3` `idle_unprobed` (all optional sensors omitted), `S4` `wood_charging` (boiler burning, `pump_boiler` on, `vvc_pump_entity` on, stratified wood tank `75 / 40 °C`). Spot-check `fi` (longest labels) alongside `en` in Chromium `getBBox()`.

**Review protocol (`fix-review.md` step 17):** the fixer attaches PNGs, contact sheets, and `manifest.json` in PR evidence; the fix reviewer independently re-runs `HPO_PROCESS_MATRIX_OUT` at the PR head SHA, inspects every PNG/contact sheet against the pinned mockup (D-1), commits evidence under `evidence/` (`ev/` for cloud/fork reviews), and blocks as `blocked <sha> harness: visual-check <artifact or mismatch>` on any missing or mismatched artifact.

## 9. Implementation split, hot files & budgets

- **Bundle & ratchet budgets:** `heatpump-optimizer-card.js` is `1,129,923` bytes (`22,123` lines); the Process View section is `1,092` lines (`55,652` bytes) JS + `38` lines (`2,739` bytes) CSS. Overhaul replaces that section in place (target delta `<= +250` lines / `<= +15 KB`; total card `< 1.15 MB`, well within `tests/card_drift.mjs` `64 MiB` `maxBuffer`). `tools/audit/archscore/metrics/card.py` must hold `card_dead_definitions = 0` and non-increasing `card_clone_copies`/`card_rule_copies`. Python `tests/structure_budgets.json` (21 metrics) stays unchanged or strictly lower.
- **Forbidden edits:** never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md` heading (`CLAUDE.md` rule 4).

| PR | Scope / files | Golden / claim files | Notes |
|---|---|---|---|
| **PR 1** | `process_plant.py` (`recirc_in`), `tests/plant_cells.py` (add `jacket`, `auto`, VVC/COP toggles), `tests/features_surface.py` (connectivity & loop checks; `:6537`, `:6574-6598`, `:6698`, `:6805` updated only if D-2 changes wiring) | `tests/golden/claimed_drift.txt` for `coord_dhw.json`, `coord_grid_fee.json`, `coord_two_zone.json`, `coord_all_features.json`, `coord_pv_forecast_sensor.json`, `config_flow.json` (if `recirc_in` moves `setup_topology.plant`) | Independent of card JS; `~60–100` prod lines |
| **PR 2** | `heatpump-optimizer-card.js` (router, network, flows, symbols, inline telemetry, tokens/CSS, 6 locales), `tests/card.mjs` (`:14786`, `:16641-16939`), `tests/card_browser.mjs` (lift `:1251` skip + `HPO_PROCESS_MATRIX_OUT`), `docs/dashboard-card.md:1016-1044` | `tests/golden/card_claimed_drift.txt` (claim moved `<style>`/process states) | Keeps Chromium gate & PNG matrix in the same PR as the SVG reshape so `fix-review.md` step 17 verifies it at merge time |
| **PR 3** | Remove `.pv-beta` badge & BETA notices after `#4799` merges and PR 2 passes step 17 visual sign-off (`heatpump-optimizer-card.js`, `README.md`, `docs/dashboard-card.md`, `tests/doc_claims.py`) | `tests/golden/card_claimed_drift.txt` | Serial after `#4799` and PR 2 |
