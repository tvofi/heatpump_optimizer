# Design: R11-OWNER-SETUP-PROCESS-VIEW: the process view of the configured plant (re-cut 5)

Base `3efca419f5cf325ea99f6190ce0aa23aa48b92f3`, code read there; `origin/main` is still that SHA at this re-cut, so it is its own merge base. Starts from re-cut 4 `4a7a894f25` (design ref tip), which kept the approved contract of `200aab2d1628ebaebf9aedc92adff010028306b7` (verdict `4d36349c56`). Owner material: prototype `d34445d9a6` (ref `reference/r11-process-view-prototype`) and mockups `f135ae3459` (ref `reference/r11-process-view-mockups`, `process-view-mockups-2.html`, mock H and the strip of mock E).

**Kept unchanged from 200aab2d / 4a7a894f25:** the flow model (§2a), the `plant` contract (§2) apart from one part field, the D12 matrix (§5) plus one row, the evidence plan (§6) apart from C3 and (4), §7. **Changed:** §2's P2 composition, §2b (visual language and geometry template), alternatives 7, 9, 10 and 11, C3 (now acceptance (a)), new control (b), control (4), and the mocks (§8). The predecessor R11-OWNER-TOPOLOGY-ROLE-SLOTS has no merge on main and no handoff head, so † rows stay provisional.

## 0. Answers: owner rulings 2026-12-16 22:38Z and 23:05Z

| ruling | answer | where |
|---|---|---|
| 22:38Z: "much closer to the prototype … SCADA-like plant overview … real valve symbols, real but stylized tanks, boilers, heat pump", in the integration's design voice | The drawing is a plant overview of real symbols: P&ID valves, domed tanks with stratification and front ports, a boiler cabinet with flue and fire window, an outdoor unit, pumps, radiators and an underfloor loop. Colour, type, spacing and wording come only from card tokens and `STRINGS`. | §2b, §8 |
| 23:05Z: "heavily inspired by H" | H's composition is the template: the plant room on the left, the zones as floors of a house cross-section on the right, fat temperature-coloured pipes with moving dots, few large figures, running machines ringed in `--hpo-ok`. | §2b |
| 23:05Z: "but with a KPI strip" | A strip of the card's figure tiles (`.tiles`/`.tile`) across the top of the process view. Its tile set is derived from `plant`, never fixed. | §2b KPI strip |
| no background grid | No `<pattern>`, no grid layer, no bays. The canvas background is one `--hpo-surface` rect. Control (4) asserts it. | §2b, §6 (4) |
| 23:05Z: "render the hydraulic layout on my install correctly (see prototype piping)" | **Acceptance (a)**: the owner's plant, described by topology only, renders from `plant` with every hydraulics bullet of the reference notes asserted on the geometry output. The one fact `plant` could not yet express, the separate tank's exchanger (jacket against coil), becomes a plumbing answer. | §2, §6 (a), §8 mock 1 |
| 23:05Z: "in addition to being fully generalized" | **Acceptance (b)**: geometry is a function of `plant` alone. Three checks pin that: locality, the owner plant equal to its enumerated cell, and a source check. | §6 (b), §8 mock 2 |
| colours, type, spacing and wording from tokens and `STRINGS`; no prototype palette literal, no Swedish literal | Unchanged from re-cut 4, re-stated for the new stroke tier, the hero size and the flame. | §2b, §6 (4) |
| describe the owner's plant by topology only | §6 (a) and mock 1 name parts, ports and pipes only. The mock values are synthetic, and no entity id or install value appears. | §6 (a), §8 |

## 1. Scope and size

- **P1, plant vocabulary** (Carry 0). Owner: `custom_components/heatpump_optimizer/topology.py`, a pure function over config called from `describe_setup`. Size **M**.
- **P2, process view.** Owner: the card, which only reads `setup_topology` and `hass.states`. Size **L**.
- P1 lands first in the one PR. The orchestrator decides any split of M + L.

## 2. Shape

**P1: an additive `plant` key on `describe_setup`.** It is pure over config. Today's keys (`edges`, `catalog`, `slots`, `positions` and the rest) stay byte-identical.
- **parts**, each with an id, a kind and kind fields:
  - `heat_pump`, and the hybrid source (`CONF_HYBRID_SOURCE_ENABLED`, in series on the HP supply);
  - the diverter, only with a separate DHW tank;
  - **buffer**, `presence` by these predicates:
    - **absent**: `CONF_BUFFER_TANK_VOLUME` is not in the options and `CONF_BUFFER_TANK_TEMP_ENTITY` is unset. A quick setup that answers "no buffer" writes no volume (`quick_setup.py`). It is drawn as a header pipe pair with the caption "no buffer configured" (never "no buffer"). The `buffer_tank` edges map to the header. The quick setup's "no" leaves `DEFAULT_BUFFER_TANK_VOLUME` (35 L), which reads as small, not absent.
    - **small**: a volume is set below `BUFFER_STORE_MIN_VOLUME`, or only the probe is set, in which case the model's 35 L default applies. It is drawn as a short vessel with the existing caption `setup.buffer_too_small`.
    - **pass-through**: volume ≥ `BUFFER_STORE_MIN_VOLUME` and `buffer_is_store` false (no throttling valve). It is a full vessel with the caption "no valve to store with".
    - **store**: `buffer_is_store` true. A full vessel, no caption.
  - `wood_tank`, with wood_boiler and its charging pump whenever the wood tank is present;
  - `mixing_valve`: 4-way on `two_tank_4way`, 3-way elsewhere. Also `slab_shunt`;
  - `dhw_tank`:
    - variant separate, or the combi type from `CONF_DHW_COMBI_TANK_TYPE` (`custom` is drawn as an internal coil and labelled custom);
    - **exchanger** (separate tank only, new in re-cut 5): `jacket` or `coil`, from the *hot-water exchanger* plumbing answer (prose, not yet in the tree). A missing answer reads `coil` with `typical: true`, so the legend says "typical plumbing (not configured)". No model reads it: the coupling design's offset default treats jacket and coil alike. It is the one fact the owner's plant needs that no key carries (the coupling design reuses the combi and wood-coil keys for the hot-water kind, so jacket against coil is open);
    - a wood preheat coil with `CONF_DHW_WOOD_COIL_ENABLED`;
  - zones, with emitter from `zone_emitters`;
  - room_heat_source: `CONF_EXTERNAL_HEAT_ENABLED` with no wood tank;
  - pv (`CONF_PV_ENABLED`);
  - cooling: `CONF_HEAT_PUMP_MODE_ENTITY` set and `CONF_NO_COOLING_CIRCUIT` false. It is a part, so Carry 0's perturbation drops it;
  - pumps: space circulation, DHW circulation and boiler charging.
- **ports**: top, mid and bottom on tank fronts; coil_in and coil_out; a, b and ab on the diverter and valves.
- **pipes**: `{edge, side, from_port, to_port, via}`. Each pipe names the `layout_edges` edge it implements.
- **junctions**: the Ts.
- **rooms**: from `CONF_ROOM_TEMPERATURE_ENTITIES`.
- **meter_leg**: `common` when `CONF_HEAT_METER_SEES_DHW` is on, `a` otherwise. It is read from the existing key and never stored again.
- **estimate**, the inputs §2a needs. Each is read from the config key that feeds the model parameter, with that parameter's default (`DEFAULT_HEAT_PUMP_MAX_POWER`, `DEFAULT_HEAT_PUMP_COP_NOMINAL`), plus `emitter_design_delta_t`, `CONF_RADIATOR_POWER_FRACTION` and `WATER_CP_KJ_PER_KG_K` / `WATER_KG_PER_L`. None is re-derived in the card.

**Plumbing templates** (derived, never stored) are as in re-cut 2:
- on `two_tank_4way`, the coupling group's two keys, joined or separate, with missing keys read as separate;
- every other layout offers no answer;
- the legend says "typical plumbing (not configured)" wherever no answer configured the template.

**P2.** The process view is a Setup | Process switch in the expanded dialog's setup tab. Setup is the default. The pipeline is `plant` + `hass.states` → flows (pure) → geometry (pure) → SVG. Each stage is a top-level function that the tests call without a DOM.

```
options(incl. coupling keys) ─describe_setup─▶ setup_topology.plant (static, recorder-excluded)
card: plant + hass.states + slot table ─▶ flows ─▶ { kpi tiles (HTML), geometry ─▶ svg } ─▶ setup tab, Process mode
tag click ─▶ existing openPicker ─▶ assign_entity      (plumbing editing: coupling group's P3, Setup mode)
```

The view is two stacked blocks: the KPI strip (HTML), then the plant canvas (SVG). Geometry derives from `plant` by the band-and-column template of §2b. It is never placed per install.

### 2a. Flow model: the prototype's semantics, re-derived

- **Run state** (`_runState` precedence):
  - HP on: duty > flow meter > power or heat, and a switch reading off overrides all three;
  - house loop: meter > pump > supply above indoor + 1 K;
  - DHW charging by the `_dhwCharging` rule, never `dhw_heating_active` alone.
- **HP ṁ**:
  - (i) the flow meter, measured, only on its `meter_leg`. With `meter_leg` = a, a DHW interval leaves the B leg and the common leg to (ii) to (iii), and the A leg keeps the meter's value, measured.
  - (ii) Q/(cp·ΔT) when ΔT ≥ 2 K, else Q/(cp·`emitter_design_delta_t_floored`), labelled calculated. Q is the thermal power entity, under the same leg rule as (i).
  - (iii) with no usable Q, Q = P·`cop_nominal_floored`, where P is the power reading or else `max_electrical_power`, over cp·`emitter_design_delta_t_floored`, labelled assumed.
  - The result is clamped to [0.03, 1.5] kg/s.
- **House loop**: the house flow meter (measured); else the HP's design ṁ by (iii) with P = `max_electrical_power` (assumed). Two zones split by `CONF_RADIATOR_POWER_FRACTION` (assumed), or by meters.
- **Valve share**: f = (Tv−Tr)/(Tsrc−Tr) (calculated). Wood first, smoothed over 3 K.
- **Boiler loop while burning** (`external_heat_entity` on): the design ṁ by (iii), assumed.
- **Everything else**: by conservation at each T and tank (calculated).
- **Dropped from the prototype**: the fixed house-loop flow, the fixed upper-zone share, the fixed ΔT, the near_full spill, the boiler loop from `rise`, burn detection from history, `SLOT_PATTERNS` and `fallback_entities`, and the `known ? … : true` defaults. No `plant` means no view.
- **Labels**: measured, set, assumed and calculated. `set` is used only for the commanded run state and for the valve position from `mixing_valve_write_entity`. A stopped loop is static. An unknown run state is static and labelled unknown. A pipe with no probe is not temperature-coloured (§2b). An absent optional entity shows the empty plate, never a number.


### 2b. Visual language: mock H with a KPI strip, in the card's tokens and voice

**Sources** (base SHA, `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`):
- `CARD_TOKENS` (:7579), `CARD_SCALE_TOKENS` (:7623) and `tokenDeclarations` (:7641);
- the figure tiles: CSS `.tiles` (:7812), `.tile-k` (:7842), `.tile-v` (:7846), `.tile-u` (:7852), and `tilesHtml` (:12304);
- `SERIES_DEFS` (`outdoor`), `SETUP_BADGE_GLYPH` (:5745), `.status-pill` tones (:7779-7802), `.dlg-tabs` (:8286), `_reducedMotion` (:5525);
- `STRINGS` (:47).

From the owner material, the design takes **composition and symbol shapes only**: mock H (`mockH`, and the primitives `tank`, `boiler`, `heatpump`, `valve3`, `pump`, `radiator`, `underfloor`), mock E's tile strip, and the prototype's piping for acceptance (a). It takes no coordinate, no colour literal and no caption.

**KPI strip.** HTML above the SVG, built by a new process-tiles builder beside `tilesHtml`. It reuses `.tile`, `.tile-k`, `.tile-v`, `.tile-n` and `.tile-u` unchanged. Its grid is a new modifier on `.tiles`, `repeat(auto-fit, minmax(150px, 1fr))`, so it shows six across in the dialog and wraps on a phone. `tilesHtml` and the overview's four tiles stay byte-identical (null control). The tiles, in a fixed order, each present only when its row holds:

| tile | present when | value and caption |
|---|---|---|
| Outdoor | always (the outdoor slot is required) | probe; no caption |
| Heat output | `heat_pump` | Q by §2a (ii)/(iii) or the thermal-power entity; caption = its label (measured, calculated, assumed) |
| COP now | electrical power measured **and** Q measured or calculated | Q/P, caption calculated. Omitted when Q is assumed, because Q = P·`cop_nominal_floored` would print the nominal back. |
| Stored | a wood tank, or a buffer that is not `absent`, with a probe and a volume | Σ V·`WATER_KG_PER_L`·`WATER_CP_KJ_PER_KG_K`·(T̄ − T_ret)/3600 kWh, T_ret the house return probe; caption names the stores; omitted without a return probe |
| Hot water | `dhw_tank` | DHW probe; caption "set N" from the published `dhw_setpoint` attribute |
| Indoor | always | first zone's indoor; caption the zone title when there are two zones |

A tile whose part is configured but whose sensor is absent shows "—" with `setup.not_configured`. Nothing is invented.

**Canvas: the band-and-column template.** One SVG with a `--hpo-surface` background rect: no `<pattern>`, no grid, no bays. The plant room is on the left and the house section on the right. Coordinates come only from this table of bands and columns, in `--hpo-space-*` multiples. A column whose part is absent collapses, and the columns to its right move left by its width.

- **Bands, top to bottom:**
  - S, the supply lane;
  - U, the coupling arch lane;
  - A, the store band (tanks, the boiler, the valve);
  - L, the bottom-pipe lane;
  - B, the machine band (diverter, heat pump, DHW tank);
  - R, the return lane;
  - W, the potable lane.
- **Columns, left to right:**
  1. secondary source: boiler or hybrid source;
  2. secondary store: the wood tank, front face right;
  3. coupling and mixing: the 4-way or 3-way valve, and the bottom pipe's Ts;
  4. primary store: the buffer with its front face left, the short vessel when small, or the header pair captioned "no buffer configured" when absent;
  5. feed: the circulation pump on S and the house riser;
  6. house section: the roof outline and one floor per zone, upper above lower, in `--hpo-surface-2` with a `--hpo-divider` outline and slab line.
- **Placement inside the house section.** Emitters sit on their zone's floor. PV sits on the roof slope. A room heat source (generic external heat, later a masonry heater) sits on its floor. Cooling is a fan-coil on the upper floor. The heat pump goes in band B under columns 4–5, with the diverter on its top. The DHW tank goes in band B under column 6. A combi draws its vessel inside the buffer, and a wood coil inside the wood tank.

**Routing rules.**
- Store ports are on the face toward column 3, and source-loop ports on the back face.
- **Coupling** (`two_tank_4way` × joined): the top pipe runs up from both front top ports into U, across, and down. The bottom pipe runs down from both front bottom ports into L, across, and up. Separate tanks draw neither.
- The **valve** takes each store's mid port, plus a T on the bottom pipe for its return leg. Its outlet rises in column 3 to S.
- **`no_valve`**: the riser leaves the buffer's top port. **`valve_upper_direct_slab`**: a second feed runs from the buffer's top port to the lower floor. **`slab_shunt`**: a 3-way sits on the lower-floor branch in column 5.
- **Heat-pump supply**: AB into the diverter. A tees into the primary store's mid-port pipe, or into the house supply when the buffer is absent. B goes to the DHW exchanger. With no diverter the supply goes straight to A's target.
- **Heat-pump inlet**: a T on the bottom pipe when the inlet answer is the joining pipe, otherwise the buffer's bottom port.
- **Returns** collect on R. The zone returns and the exchanger return meet at a T, then rise to the bottom-pipe T when joined, or to the buffer's bottom port.
- **Potable**: cold in runs on W, through the wood coil when configured, to the DHW cold inlet. Hot out leads to "to taps".
- Junctions are dots. A crossing that is not a junction gets a bridge: the pipe of later flow rank passes over, on a `--hpo-surface` halo.
- On a phone the canvas keeps its size and pans sideways, with no text shrink.

**Symbols** (new top-level PROCESS_SYMBOLS, one entry per part kind; the shapes of mock H):
- **valves**, in P&ID triangles:
  - 2-way: two triangles;
  - 3-way: three triangles, labelled A, B and AB;
  - 4-way: four triangles;
  - an "M" actuator box on a stem.

  The open ports take the `--hpo-ok`/`--hpo-ok-bg` pair.
- **pump**: a circle with a triangle in the flow direction. Running fills the triangle in `--hpo-ok` and adds a ring.
- **tanks**: domed vessels on feet with stratification bands (at least 4, interpolated between probes). A probe-less tank is neutral `--hpo-surface-2`. The jacket tank is an outer shell around an inner vessel. A coil is an accent stroke 1.8.
- **boiler**: a cabinet with a flue, a loading door and a fire window. While burning, a **static** flame of two paths in `--hpo-heat` and `--hpo-warn`.
- **heat pump**: an outdoor unit with a grille, three **static** blades, louvres, and a display plate showing the supply reading.
- **emitters**: a radiator is a panel with ramp-coloured fins; underfloor is a slab with a ramp-coloured serpentine.
- **pv**: a panel on the roof. **cooling**: a fan-coil box. **external heat**: the `heat_source` badge glyph on a cabinet.

**Colour.** Only `--hpo-*` tokens, switched by `tokenDeclarations(darkMode)`.
- Equipment fill is `--hpo-surface-2`, with an `--hpo-ink-2` outline at 1.5.
- The temperature ramp is linear sRGB between `--hpo-series-outdoor` at 10 °C and `--hpo-heat` at the plant's highest configured max temperature. This is the ramp whose 11-sample contrast the verdict measured (light 3.87–4.63, dark 4.20–5.49 against `--hpo-surface`). Mock H's oklch with a fixed 85 °C is not taken.
- A pipe without a probe is `--hpo-ink-2`.
- Running machines get an `--hpo-ok` ring at opacity 0.6.
- State is a word in its tone colour after the part title. Exceptional states (DHW charging, defrost, capacity-limited, fault, offline) use the in-SVG pill from the five `.status-pill` tone pairs (re-cut 4, note svg-status-pill).

**Type.** No font-family. Part titles are 13/600. Readings are 12/600 with an 11 caption. A **hero figure** is 18/600 (`--hpo-text-lg`). Hero figures are few: per store top and bottom, boiler water, DHW, and indoor per floor. Each sits on an `--hpo-surface` chip at opacity 0.85 when it is drawn over a ramp fill. Every other reading is a two-line label in a reserved band. Tabular numerals throughout.

**Strokes: one new tier, PROCESS_STROKES.**
- pipe body 8 (`--hpo-space-2`);
- flow dots 3;
- bridge halo 14 (8 + 2·3);
- ring 1.8;
- house slab 3.5.

The card's 1, 1.5, 1.8 and 3.5 serve everything else. Dashes:
- estimate `12 6` on the pipe body;
- dot train `0 16` with round caps on the overlay.

**Motion.** Only the dot overlay moves (`stroke-dashoffset`). It runs on every pipe with |ṁ| ≥ 0.01, measured or not, at 160·|ṁ| px/s clamped to [7, 150], in the direction of ṁ's sign. A still pipe is at opacity 0.35. Under `_reducedMotion()` the dots stay. Mock H spins the fan and flickers the flame. Both stay static here, because the brief orders "nothing animated without flow". The ring carries the running state. Alternative 10 records this.

**Wording.** Every visible string is `L(key)` in all six languages. The keys are re-cut 4's set (`git show 4a7a894f25:design.md`, §2b Wording), plus these:
- tiles: "Outdoor", "Heat output", "COP now", "Stored", "Hot water", "Indoor";
- captions: "preheat coil", "cold in", "to taps", "jacket", "coil", "idle", "burning", "charging hot water", "room heat source", "pv", "set {n}";
- the legend: "solid: measured · dashed: estimated · dots move with the flow".

No Swedish literal, and no place name or install value.

**Switch.** Setup | Process on `.dlg-tabs`. Setup mode is unchanged.

## 3. Alternatives, and why each lost

1. **Grow `setupSvgHtml` into the P&ID.** Lost: it has no ports or lanes, and the null control needs it byte-identical.
2. **Geometry in Python.** Lost: label widths depend on `STRINGS` and the browser font.
3. **The flow model in the coordinator.** Lost: it would lag `hass.states` and add recorder payload.
4. **Separate packaging.** Recommendation: **in-card**.
   - A non-optimizer install has no `setup_topology`.
   - `describe_setup`, `assign_entity` and `apply_topology` would become a cross-repository API.
   - HACS splits integrations and plugins into two installs and two release trains.
   - `tests/card.mjs` and the D12 enumerator would not reach it.
   - What would change this: demand from non-optimizer users, or a second integration publishing an equivalent plant.
5. **A stored DHW answer for combi or wood coil.** Lost: it would be a second copy of the combi and coil keys. The exchanger answer (§2) is not that, because no key carries jacket against coil.
6. **This group owns the coupling keys.** Lost: the coupling design is their only computational reader.
7. **The prototype's palette and voice behind tokens.** Lost: the owner ruled it out (21:17Z, standing at 22:38Z and 23:05Z).
8. **A buffer role from `buffer_is_store` alone.** Lost: verdict ebec17cb64, point 2.
9. **Plain setup boxes** (re-cut 3), and **the column plant sheet of re-cut 4** (mock D's density: tag plates everywhere, thin pipes). Lost: owner 23:05Z chose H.
10. **H's spinning fan and flickering flame.** Lost: the brief's "nothing animated without flow". Both would also add the card's first non-flow `@keyframes`. Making either move is a one-class change plus one (4) allow-list entry, so the owner can reverse it cheaply.
11. **Hand-placed geometry for the owner's plant with a generic fallback for every other cell.** Lost: it fails acceptance (b) by construction, and the prework measured that kind of drawing as wrong on 4 layouts.
12. **Mock E's bays and leader callouts.** Lost: the owner took only E's strip. Bays are a background structure, and the ruling says no grid.

## 4. Sibling sites (commands)

- `python3 tools/audit/enumerate.py d12-cells` × `enumerate.py d12-installs`.
- `grep -rn 'describe_setup(' custom_components/`. Callers are unchanged, because the change is additive.
- `grep -n setup_topology custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`. Only `_setupPageHtml` gains the switch.
- `python3 -c "from custom_components.heatpump_optimizer.topology import ASSIGNABLE_KEYS; print(*ASSIGNABLE_KEYS, sep='\n')"`. Each key maps by §7a or §7c.
- `grep -n 'CONF_HEAT_METER_SEES_DHW' custom_components/heatpump_optimizer/*.py`. `plant.meter_leg` is its only new reader, and `flow_meter.py`'s `metered_run` keeps its own.
- The §2b token set: `grep -n '"--hpo-' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`. Control (4)'s allow-list is generated from `CARD_TOKENS` and `CARD_SCALE_TOKENS`, never typed.
- The figure tiles: `grep -n 'class="tile' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`. `tilesHtml` is unchanged (null control); the process strip is a second builder on the same classes.
- The exchanger answer's sites: `grep -n 'CONF_DHW_COMBI_TANK_ENABLED\|CONF_DHW_WOOD_COIL_ENABLED' custom_components/heatpump_optimizer/*.py`. The answer is display-only, and no model site reads it.
- Bug classes (`dev/audit/config/bugclasses.json`): `N-untranslated-splice`, `N-copy-style`, `N-comment-style`, the card clipping class (`node tests/card_browser.mjs`), and `P1` on `_slot_extras`.

## 5. D12 matrix (re-measure at the merge base)

Null control on every row: the keys other than `plant` are byte-identical.

| axis level | drawing | flows | test |
|---|---|---|---|
| buffer absent (no volume, no probe) | header pipe pair, "no buffer configured" | one loop, HP ṁ = house ṁ | P1-a, C2 |
| buffer small (< `BUFFER_STORE_MIN_VOLUME`, probe only, or the quick setup's 35 L `DEFAULT_BUFFER_TANK_VOLUME`) | short vessel, `setup.buffer_too_small` | one loop through the vessel | P1-a, C2 |
| buffer large, no throttling valve | full vessel, "no valve to store with" | one loop through the vessel (pass-through) | P1-a, C2 |
| buffer store (`buffer_is_store`) | full vessel | decoupled at the tank, sum zero | P1-a, C2 |
| two_tank_4way × joined/separate × inlet | template §2 | conservation at each T | P1-a, C2, C3 |
| secondary: none / wood + tank / wood folded / generic external / PV / hybrid | none / boiler + tank + 4-way / chain into buffer / heat mark / pv part / series part | — / wood first, boiler loop assumed / while burning / none / none / HP loop through it | P1-a, C2 |
| mixing valve throttling / absent | 3- or 4-way / direct | f calculated, position `set` / — | C2 |
| DHW none / separate + diverter / combi × 4 types / wood coil | — / diverter + tank / buffer→dhw per type / preheat coil | — / diverter follows duty / potable static / potable static | P1-a, C2 |
| separate DHW tank × exchanger jacket / coil / missing | jacket shell / inner coil / inner coil + "typical plumbing (not configured)" | B leg ends at the exchanger, unchanged | P1 additions, (a) |
| KPI strip × each tile's row (present / part absent / sensor absent) | tile / omitted / "—" + `setup.not_configured` | COP omitted when Q is assumed | C2-s, (4) |
| `CONF_HEAT_METER_SEES_DHW` off / on (with a separate DHW tank) | meter plate on the A leg / on the common leg | DHW charging: off → A leg measured ≈ 0, B and common assumed or calculated; on → common and B measured | C2, C2-s |
| control surface on/off, set-point/curve, power, frequency | pill only | run state from switch or power; frequency from `compressor_freq_sensor` once the predecessor publishes it, otherwise **unreached** | C2 |
| emitters floor / radiators; zones one / two | radiator or slab symbol by `zone_emitters`; one or two branches + T | split by `CONF_RADIATOR_POWER_FRACTION` (assumed), or meters | C1, C2 |
| cooling none / circuit | — / cooling part | colour follows probes, same direction | P1-a (perturbation) |
| each §7a key present / absent (one generated row per key) | plate filled / `setup.not_configured` | consumer moves from estimate to measured / back | C2-s |
| no optional sensor at all | plates empty | zero `measured` labels | null |

**Not reached:**
- masonry heater: no key; it maps to room_heat_source when its key lands;
- potable draw: no signal;
- valve position feedback: no key at the base or in the predecessor's WIP. The row arrives with the key (§7c).


## 6. Evidence plan

Failing tests first. P1 and C1, C2 and C2-s are unchanged from re-cut 4 (`git show 4a7a894f25:design.md`, §6). Their perturbations stand.
- **P1-a** gains the exchanger: a separate tank with the answer missing reads `coil` and typical.
- **C1** gains the symbol-presence rule below.

**P1 additions, in `tests/features.py`:**
- the exchanger answer is offered only with a separate DHW tank, and is refused by `apply_topology` otherwise;
- a missing answer reads `coil`, `typical: true`;
- perturbation: default it to `jacket`, and the typical row goes red;
- null control: an install that never saves the answer keeps its options and every key other than `plant` byte-identical.

**Acceptance (a): the owner's plant renders correctly (replaces C3), in `tests/card.mjs`.**

The fixture is a topology-only config:
- `two_tank_4way`, a wood boiler with its charging pump, and the wood tank;
- tanks joined, with the heat-pump inlet at the joining pipe;
- a separate DHW tank with a diverter, exchanger `jacket`, and the wood coil;
- two zones: radiators upper, underfloor lower.

It runs through `describe_setup` → `plant` → geometry. It holds no entity id and no install value. One assertion on the geometry's pipe graph per hydraulics bullet of `process-view-REFERENCE.md`:
1. The top pipe joins wood.front.top to buffer.front.top, and its polyline rises above both ports (⊓). The bottom pipe joins the two front bottom ports and dips below both (⊔).
2. Every coupling, valve and diverter port used lies on its tank's front face (wood: right face, buffer: left face).
3. The 4-way's inlets are wood.front.mid, buffer.front.mid, and a T on the bottom pipe. Its one outlet reaches both zone branches through one T (the floors are in parallel). The valve carries an actuator, and its state reads offline when the online entity says so.
4. Diverter A ends at a T on the buffer mid-port pipe, between that port and the valve: the same port the valve draws. B ends at dhw.jacket_in.
5. The heat-pump inlet starts at a T on the bottom pipe.
6. The zone returns and dhw.jacket_out meet at a T, and that line ends at a T on the bottom pipe.
7. Potable: cold_in → wood.coil_in, then wood.coil_out → dhw.cold_in. Hot out leads to taps.
8. Boiler loop: boiler → charging pump → wood.back.top, and wood.back.bottom → boiler.
9. Crossings: the valve riser bridges the top pipe, A bridges the bottom pipe, and potable bridges the return lane. Each is a bridge, never a T.

Pinned as a golden: the cell's SVG, in both themes, on synthetic states. It is config-derived, so it is not a claimed fixture.

Flows: the scenarios and the parity claims of re-cut 4's C3 (dhw_B_meter with the flag on, future_slots), unchanged.

Perturbations, each turning a named assertion red:
- inlet answer set to buffer bottom → 5;
- tanks separate → 1;
- A routed to the buffer's top port → 4;
- exchanger missing → 4 (B ends at a coil, not a jacket);
- wood coil off → 7;
- the bottom-pipe return T moved to the buffer's bottom port → 6.

Controls for (a):
- **Null control**: a fixture scan finds no `sensor.`, `switch.`, `binary_sensor.` or `number.` id, and none of the privacy list below.
- **Owner check**: `tests/card_browser.mjs` writes the cell's light and dark screenshots for the PR body, where the owner can compare them with the prototype. The assertions above are the gate. The screenshot is evidence only.

**Acceptance (b): fully generalised, nothing special-cased.** Three tests in `tests/card.mjs`:
- **(b1) Locality**, over every enumerated cell and each part kind that cell has. Removing that part (the nearest valid cell with the part off) changes only:
  - the boxes of the removed part and of the parts to its right in its own band, which shift by exactly that column's width;
  - the pipes touching the removed part.

  Every other part's box is identical.
  - Perturbation: tie the boiler's x to the DHW exchanger, and the jacket→coil toggle moves column 1, so the test goes red.
- **(b2) The owner plant is a cell.** The (a) fixture's geometry equals the geometry of its enumerated D12 cell, built by `enumerate.py`'s generator with the same answers, byte for byte. The view has no path that knows the owner fixture.
  - Perturbation: a geometry branch on `plant.parts.length === <owner count>` goes red on the other cells' C1, and on (b2) when the count is changed.
- **(b3) Source check.** Two rules on the geometry stage's functions:
  - they read `plant.parts`, `plant.ports`, `plant.pipes` and `plant.junctions`, plus the band-and-column table, and never `layout`, an entity id or a part id literal;
  - numeric literals in them are only 0, 1, 2 and ½. Every other number comes from the table or from PROCESS_STROKES.

  It is a script over the function source, in the shape of the card's other source checks.
  - Perturbation: `if (layout === "two_tank_4way") x += 12` goes red.

C1 (no label on a pipe, sampled every 3 units against boxes widened by 2; no part overlap; the drawn edge set equal to `layout_edges`) runs over every cell, and those cells are (b)'s population. Re-measure the count at the merge base with `python3 tools/audit/enumerate.py d12-cells` and `enumerate.py d12-installs`; carry no number.

**Symbol presence, in C1** (the owner's "real symbols"):
- every `mixing_valve` renders the 3- or 4-way symbol for its kind;
- the diverter renders the 3-way;
- every pump renders a circle with a triangle;
- every tank renders a domed vessel with strata bands;
- the boiler renders a flue and a fire window;
- the heat pump renders a grille;
- the radiator renders fins, and underfloor a serpentine.

Perturbation: the 4-way rendered as a plain box goes red.

**(4) Token-and-voice check**, over every cell's process SVG and KPI strip, in both themes, and over the view's CSS:
1. Paint: every `fill`, `stroke`, `color` and `stop-color` is one of:
   - `none` or `currentColor`;
   - a `var(--hpo-…)` naming a key of `CARD_TOKENS` or `CARD_SCALE_TOKENS` (the allow-list is generated from them);
   - `ramp(t)` for that theme;
   - a `url(#…)` to a clip path.

   No hex, rgb or hsl literal.
2. Type: font sizes 11, 12, 13 or 18, or a `--hpo-text-*` token; weights 400, 500 or 600; no `font-family`.
3. Strokes:
   - widths 1, 1.5, 1.8 or 3.5;
   - 8 only on `.pv-pipe`, 3 only on `.pv-dots`, 14 only on `.pv-halo`;
   - dashes: `12 6` only on `.pv-pipe.est`, `0 16` only on `.pv-dots`; the card's `2 2`, `3 3` and `4 3` elsewhere.
4. Shapes are free: the check reads paint and text, never geometry.
5. Every visible text is `L(key)`, and the key exists in all six languages.
6. Motion:
   - `animation` only on `.pv-dots`;
   - on every `.pv-dots` with |ṁ| ≥ 0.01, measured included;
   - absent below 0.01 and under reduced motion;
   - no other `@keyframes`.
7. Contrast:
   - 11 ramp samples per theme reach 3:1 non-text (D4-criteria P2) against `--hpo-surface`;
   - every text reaches 4.5:1 against its backing. Hero figures are measured on their chip composited over the darkest and the lightest ramp sample.
8. Background:
   - no `<pattern>` element;
   - exactly one background rect, in `--hpo-surface`;
   - no element of a grid class.

Perturbations, each turning (4) red:
- a prototype `TEMP_STOPS` colour on one pipe;
- a 2.5 stroke;
- the literal "Värmepump";
- a static overlay on a measured flowing pipe;
- an animated fan;
- a `<pattern>` grid behind the plant;
- a hero figure without its chip on the hottest ramp sample (light theme).

**Null controls.**
- Setup mode's `setupSvgHtml` output is byte-identical.
- `tilesHtml` output is byte-identical.
- A cell with no optional sensors has zero `measured` labels.

**`tests/card_browser.mjs`**: real Chromium on the owner cell and on mock 2's cell, at desktop and phone width (panning, no text shrink, the strip wrapping), in both themes.

**Reviewer's check without running anything.** `git diff <merge-base>...<head> -- custom_components/heatpump_optimizer/www/` shows:
- no new `CARD_TOKENS` entry;
- no colour literal in the process-view functions, in PROCESS_SYMBOLS or in PROCESS_STROKES;
- no `TEMP_STOPS`;
- no `<pattern>`;
- `@keyframes` only for `.pv-dots`;
- the `.tile` rules untouched apart from the new `.tiles` modifier.

**Mutation targets:**
- the junction sum;
- the lane-reservation check;
- the edge-membership filter;
- the coupling-key template read;
- the buffer presence predicates;
- the `meter_leg` gate;
- the §7c default;
- measured-over-estimate precedence;
- the token allow-list;
- the overlay's motion gate;
- the valve-kind → symbol map;
- the exchanger default;
- the column-collapse shift;
- the bottom-pipe-T against buffer-bottom inlet branch;
- the COP tile's assumed-Q omission;
- the Stored tile's return-probe gate.

**Docs:** `README.md`, `docs/dashboard-card.md`, `docs/img/card/setup-dark.png` and `docs/img/card/setup-light.png`.

**Privacy:** no install-specific value from the prototype or the mockups enters the tree. That covers, by kind: entity ids, the prototype's stored-energy figure, its tank volumes, its building-model constants, its burn-window times and any place name. The (a) null-control scan states these as kinds and loads any literal it needs from the out-of-tree reference at test time, so no literal is committed.

## 7. Hot files, order, and topology consumption

**Order**:
- `after:` R11-OWNER-TOPOLOGY-ROLE-SLOTS and R11-OWNER-TWO-TANK-COUPLING-COP P2.
- Hot files: `topology.py` and the card. The group runs serially after both.
- Overlap admitted: R11-OPTIONS-FLOW-CONSOLIDATION, R11-AI-SETUP-ASSISTANT-P3 and R11-DOCS-TRUTH-AUDIT.
- No grader registers these keys, so there is no p1/p2 split.

**Consumed**: `layout`, `edges`, the present map and `slots`, `zone_emitters`, the volumes and max temperatures, `dhw_source`, `dhw_wood_coil`, and `plant`. A change to any of them is a row here, never a renderer change.

**7a. Slot table.** Keys marked † are provisional rows from the predecessor. The table is unchanged from re-cut 2 except these rows:

| key | consumer; part/port |
|---|---|
| `flow_meter_entity` † | ṁ measured on `plant.meter_leg`: the A (space) leg past the diverter when `CONF_HEAT_METER_SEES_DHW` is off, the common HP supply when it is on. With no diverter the two are one pipe. Outside its leg it is not a measurement. |
| `heat_pump_thermal_power_entity` † | Q for §2a (ii) under the same leg rule; run state; heat_pump |
| `heat_pump_switch_entity`, `heat_pump_defrost_entity`, `heat_pump_online_entity`, `heat_pump_fault_entity`, `compressor_freq_sensor` †, backup/booster/capacity flags † | the run-state `.status-pill` (was "lamp") |
| `buffer_tank_temp_entity` | ramp strip and presence (probe only → small); buffer_tank |

Every other row of re-cut 2's §7a (`git show 1d7240111eec75c1ff5afcf6fc5c25f37e8dbde2:design.md`, §7a) stands verbatim, with "lamp" read as status pill.

**7b and 7c** (same commit) are unchanged, with one addition: `buffer_tank` maps to the header when the buffer is absent.

**Carries**:
- Owed, Carry: R11-OWNER-TWO-TANK-COUPLING-COP (key names; a validity change is a template row).
- Owed, Carry: R11-OUTSIDE-HYBRID-SOURCE (in series on the supply).
- Owed, Carry: R11-OUTSIDE-WOOD-MASONRY-HEATER (maps to room_heat_source).
- Owed, Carry: R11-OWNER-TWO-TANK-COUPLING-COP (item dhw-exchanger-answer). Carry 1's plumbing answers on the setup tab gain *hot-water exchanger* (jacket | coil, separate tank only, missing = coil). If that group hands off without it, this group's P1 adds it through the same `apply_topology` path, and it stays the one stored copy.
- Received: Carry 0 (P1). Carry 1 goes to R11-OWNER-TWO-TANK-COUPLING-COP.


## 8. Mocks: the owner's plant and a contrasting D12 cell, light above, dark below

Both are SVG, built from the band-and-column template with synthetic values. Each is checked headless the way C1 checks: no text box meets another text box, and no pipe centreline comes within 4 px of a text box. Both reported zero. The theme blocks hold the `CARD_TOKENS` literals as `tokenDeclarations` emits them. Everything else is `var(--hpo-…)` or a ramp `color-mix` of two tokens (plant max 80 °C). In the card, the KPI strip is HTML `.tile`s; here it is drawn in SVG only to show placement. Save a block as `.svg` and open it in a browser. The dots move, and stop under reduced motion.

**Mock 1: the owner's plant, by topology only.** The parts and pipes match acceptance (a):
- `two_tank_4way`, tanks joined, inlet at the joining pipe;
- the wood boiler and its charging pump on the wood tank's back face;
- the 4-way drawing both mid ports and the bottom-pipe T, under an actuator;
- diverter A teeing into the buffer mid-port pipe, B to the jacket tank;
- the zone and jacket returns joined by a T into the bottom pipe;
- cold in through the wood coil to the DHW tank;
- two floors: radiators up, underfloor down.

The state: HP on space heating with the boiler burning. The house supply is measured (solid), and the HP leg A is measured on its meter leg. Coupling, valve legs and boiler loop are estimated (dashed). DHW is idle (still, faded).

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 1692" width="1200" height="1692" font-family="system-ui,sans-serif" role="img" aria-label="process view mock, two-tank plant"><style>.light{--hpo-surface:#ffffff;--hpo-surface-2:#f7f9fb;--hpo-divider:#e0e0e0;--hpo-ink:#212121;--hpo-ink-2:#727272;--hpo-accent:#026aa8;--hpo-heat:#d2601f;--hpo-series-outdoor:#3b7dd8;--hpo-ok:#1c7350;--hpo-ok-bg:#e8f1ed;--hpo-warn:#8a5a00;--hpo-warn-bg:#fbf1de}.dark{--hpo-surface:#1c1c1c;--hpo-surface-2:#242a30;--hpo-divider:#3a3a3a;--hpo-ink:#e1e1e1;--hpo-ink-2:#9b9b9b;--hpo-accent:#4fb3f0;--hpo-heat:#d2601f;--hpo-series-outdoor:#4b95e8;--hpo-ok:#1fad6b;--hpo-ok-bg:#1c3027;--hpo-warn:#e3b25a;--hpo-warn-bg:#352c1a}
.bg{fill:var(--hpo-surface)}
.eq{fill:var(--hpo-surface-2);stroke:var(--hpo-ink-2);stroke-width:1.5;stroke-linejoin:round}
.ln{fill:none;stroke:var(--hpo-ink-2);stroke-width:1.5;stroke-linecap:round}
.thin{fill:none;stroke:var(--hpo-divider);stroke-width:1}
.house{fill:var(--hpo-surface-2);stroke:var(--hpo-divider);stroke-width:1.5;stroke-linejoin:round}
.slab{stroke:var(--hpo-divider);stroke-width:3.5}
.p{fill:none;stroke-width:8;stroke-linejoin:round;stroke-linecap:round}
.est{stroke-dasharray:12 6;stroke-linecap:butt}
.still{opacity:.35}
.np{stroke:var(--hpo-ink-2)}
.dots{fill:none;stroke:var(--hpo-surface);stroke-width:3;stroke-linecap:round;stroke-dasharray:0 16;animation:pv linear infinite}
@keyframes pv{to{stroke-dashoffset:-16}}
@media (prefers-reduced-motion:reduce){.dots{animation:none}}
.halo{fill:none;stroke:var(--hpo-surface);stroke-width:14}
.tee{stroke:var(--hpo-surface);stroke-width:1.5}
.port{fill:var(--hpo-surface);stroke:var(--hpo-ink-2);stroke-width:1.5}
.ring{fill:none;stroke:var(--hpo-ok);stroke-width:1.8;opacity:.6}
.vb{fill:var(--hpo-surface-2);stroke:var(--hpo-ink-2);stroke-width:1.5;stroke-linejoin:round}
.vo{fill:var(--hpo-ok-bg);stroke:var(--hpo-ok)}
.pb{fill:var(--hpo-surface);stroke:var(--hpo-ink-2);stroke-width:1.5}
.pt{fill:none;stroke:var(--hpo-ink-2);stroke-width:1.5;stroke-linejoin:round}
.pt.on{fill:var(--hpo-ok);stroke:var(--hpo-ok)}
.coil{fill:none;stroke:var(--hpo-accent);stroke-width:1.8;stroke-linecap:round}
.chip{fill:var(--hpo-surface);opacity:.85}
.plate{fill:var(--hpo-surface);stroke:var(--hpo-divider);stroke-width:1}
.t{font-size:13px;font-weight:600;fill:var(--hpo-ink)}
.c{font-size:11px;fill:var(--hpo-ink-2)}
.v{font-size:12px;font-weight:600;fill:var(--hpo-ink)}
.hero{font-size:18px;font-weight:600;fill:var(--hpo-ink)}
.okt{fill:var(--hpo-ok)}.act{fill:var(--hpo-accent)}
.fire{fill:var(--hpo-heat)}.fire2{fill:var(--hpo-warn)}
.tile{fill:var(--hpo-surface-2)}
.tk{font-size:12px;fill:var(--hpo-ink-2)}.tv{font-size:18px;font-weight:600;fill:var(--hpo-ink)}.tu{font-size:12px;font-weight:500;fill:var(--hpo-ink-2)}.tc{font-size:11px;fill:var(--hpo-ink-2)}
.pill{fill:var(--hpo-ok-bg)}.pillt{font-size:12px;font-weight:500;fill:var(--hpo-ok)}
.pilla{fill:var(--hpo-surface-2)}.pillat{font-size:12px;font-weight:500;fill:var(--hpo-accent)}
text{font-variant-numeric:tabular-nums}
</style><defs><g id="o"><defs><clipPath id="oc1"><path d="M232 208 Q232 182 287.0 182 Q342 182 342 208 V416 Q342 442 287.0 442 Q232 442 232 416Z"/></clipPath><clipPath id="oc2"><path d="M558 208 Q558 182 613.0 182 Q668 182 668 208 V416 Q668 442 613.0 442 Q558 442 558 416Z"/></clipPath><clipPath id="oc3"><path d="M938 596 Q938 576 985.0 576 Q1032 576 1032 596 V680 Q1032 700 985.0 700 Q938 700 938 680Z"/></clipPath></defs><path class="house" d="M840 182 L1012.0 126 L1184 182 V532 H840Z"/><path class="slab" d="M840 357 H1184"/><path class="p est" style="stroke:color-mix(in srgb,var(--hpo-heat) 91%,var(--hpo-series-outdoor))" d="M170 222 L232 222"/><path class="p est" style="stroke:color-mix(in srgb,var(--hpo-heat) 43%,var(--hpo-series-outdoor))" d="M232 412 L170 412"/><path class="p est" style="stroke:color-mix(in srgb,var(--hpo-heat) 86%,var(--hpo-series-outdoor))" d="M342 222 L370 222 L370 152 L530 152 L530 222 L558 222"/><path class="p est" style="stroke:color-mix(in srgb,var(--hpo-heat) 69%,var(--hpo-series-outdoor))" d="M342 317 L424 317"/><path class="p est" style="stroke:color-mix(in srgb,var(--hpo-heat) 50%,var(--hpo-series-outdoor))" d="M558 317 L512 317"/><path class="p est" style="stroke:color-mix(in srgb,var(--hpo-heat) 50%,var(--hpo-series-outdoor))" d="M512 317 L456 317"/><path class="p est" style="stroke:color-mix(in srgb,var(--hpo-heat) 33%,var(--hpo-series-outdoor))" d="M440 492 L440 333"/><path class="p est" style="stroke:color-mix(in srgb,var(--hpo-heat) 37%,var(--hpo-series-outdoor))" d="M558 412 L540 412 L540 492 L512 492"/><path class="p est" style="stroke:color-mix(in srgb,var(--hpo-heat) 37%,var(--hpo-series-outdoor))" d="M512 492 L480 492"/><path class="p est" style="stroke:color-mix(in srgb,var(--hpo-heat) 34%,var(--hpo-series-outdoor))" d="M480 492 L440 492"/><path class="p est" style="stroke:color-mix(in srgb,var(--hpo-heat) 33%,var(--hpo-series-outdoor))" d="M440 492 L385 492"/><path class="p est" style="stroke:color-mix(in srgb,var(--hpo-heat) 40%,var(--hpo-series-outdoor))" d="M385 492 L370 492 L370 412 L342 412"/><path class="p" style="stroke:color-mix(in srgb,var(--hpo-heat) 44%,var(--hpo-series-outdoor))" d="M440 301 L440 108 L800 108 L800 232 L880 232"/><path class="p" style="stroke:color-mix(in srgb,var(--hpo-heat) 44%,var(--hpo-series-outdoor))" d="M800 232 L800 512 L860 512"/><path class="p" style="stroke:color-mix(in srgb,var(--hpo-heat) 33%,var(--hpo-series-outdoor))" d="M1100 232 L1160 232 L1160 512"/><path class="p" style="stroke:color-mix(in srgb,var(--hpo-heat) 30%,var(--hpo-series-outdoor))" d="M1150 512 L1160 512"/><path class="p" style="stroke:color-mix(in srgb,var(--hpo-heat) 31%,var(--hpo-series-outdoor))" d="M1160 512 L1160 740 L930 740"/><path class="p" style="stroke:color-mix(in srgb,var(--hpo-heat) 31%,var(--hpo-series-outdoor))" d="M930 740 L385 740 L385 492"/><path class="p" style="stroke:color-mix(in srgb,var(--hpo-heat) 50%,var(--hpo-series-outdoor))" d="M690 582 L690 564"/><path class="p" style="stroke:color-mix(in srgb,var(--hpo-heat) 50%,var(--hpo-series-outdoor))" d="M674 552 L512 552 L512 317"/><path class="p" style="stroke:color-mix(in srgb,var(--hpo-heat) 37%,var(--hpo-series-outdoor))" d="M480 492 L480 632 L610 632"/><path class="p still" style="stroke:color-mix(in srgb,var(--hpo-heat) 53%,var(--hpo-series-outdoor))" d="M706 552 L930 552 L930 582"/><path class="p still" style="stroke:color-mix(in srgb,var(--hpo-heat) 49%,var(--hpo-series-outdoor))" d="M930 692 L930 740"/><path class="p np still" d="M150 780 L265 780 L265 448"/><path class="p still" style="stroke:color-mix(in srgb,var(--hpo-heat) 29%,var(--hpo-series-outdoor))" d="M305 448 L305 780 L1010 780 L1010 702"/><path class="p still" style="stroke:color-mix(in srgb,var(--hpo-heat) 60%,var(--hpo-series-outdoor))" d="M1010 568 L1010 552 L1100 552"/><path class="dots" style="animation-duration:0.48s" d="M170 222 L232 222"/><path class="dots" style="animation-duration:0.48s" d="M232 412 L170 412"/><path class="dots" style="animation-duration:1.11s" d="M342 222 L370 222 L370 152 L530 152 L530 222 L558 222"/><path class="dots" style="animation-duration:0.83s" d="M342 317 L424 317"/><path class="dots" style="animation-duration:1.00s" d="M558 317 L512 317"/><path class="dots" style="animation-duration:2.00s" d="M512 317 L456 317"/><path class="dots" style="animation-duration:0.71s" d="M440 492 L440 333"/><path class="dots" style="animation-duration:0.42s" d="M558 412 L540 412 L540 492 L512 492"/><path class="dots" style="animation-duration:0.42s" d="M512 492 L480 492"/><path class="dots" style="animation-duration:1.67s" d="M480 492 L440 492"/><path class="dots" style="animation-duration:1.25s" d="M440 492 L385 492"/><path class="dots" style="animation-duration:0.91s" d="M385 492 L370 492 L370 412 L342 412"/><path class="dots" style="animation-duration:0.32s" d="M440 301 L440 108 L800 108 L800 232 L880 232"/><path class="dots" style="animation-duration:0.77s" d="M800 232 L800 512 L860 512"/><path class="dots" style="animation-duration:0.56s" d="M1100 232 L1160 232 L1160 512"/><path class="dots" style="animation-duration:0.77s" d="M1150 512 L1160 512"/><path class="dots" style="animation-duration:0.32s" d="M1160 512 L1160 740 L930 740"/><path class="dots" style="animation-duration:0.32s" d="M930 740 L385 740 L385 492"/><path class="dots" style="animation-duration:0.42s" d="M690 582 L690 564"/><path class="dots" style="animation-duration:0.42s" d="M674 552 L512 552 L512 317"/><path class="dots" style="animation-duration:0.42s" d="M480 492 L480 632 L610 632"/><rect class="eq" x="130" y="142" width="20" height="44" rx="3"/><rect class="eq" x="126" y="136" width="28" height="7" rx="2"/><rect class="eq" x="30" y="182" width="140" height="260" rx="10"/><path class="thin" d="M30 206 H170"/><rect class="eq" style="fill:none" x="46" y="220" width="108" height="56" rx="6"/><rect class="eq" style="fill:none" x="46" y="288" width="108" height="76" rx="6"/><rect class="eq" style="fill:var(--hpo-surface)" x="56" y="298" width="88" height="56" rx="4"/><path class="fire" d="M86.0 352 C80.0 338 91.0 332 91.0 322 C98.0 331 102.0 336 100.0 343 C105.0 336 107.0 327 107.0 320 C118.0 332 120.0 343 114.0 352Z"/><path class="fire2" d="M95.0 352 C92.0 345 98.0 341 100.0 334 C105.0 341 108.0 347 105.0 352Z"/><path class="ln" style="stroke-width:3.5" d="M44 442 v6 M156 442 v6"/><g clip-path="url(#oc1)"><rect x="232" y="182.0" width="110" height="37.7" style="fill:color-mix(in srgb,var(--hpo-heat) 91%,var(--hpo-series-outdoor))"/><rect x="232" y="219.1" width="110" height="37.7" style="fill:color-mix(in srgb,var(--hpo-heat) 86%,var(--hpo-series-outdoor))"/><rect x="232" y="256.3" width="110" height="37.7" style="fill:color-mix(in srgb,var(--hpo-heat) 77%,var(--hpo-series-outdoor))"/><rect x="232" y="293.4" width="110" height="37.7" style="fill:color-mix(in srgb,var(--hpo-heat) 69%,var(--hpo-series-outdoor))"/><rect x="232" y="330.6" width="110" height="37.7" style="fill:color-mix(in srgb,var(--hpo-heat) 57%,var(--hpo-series-outdoor))"/><rect x="232" y="367.7" width="110" height="37.7" style="fill:color-mix(in srgb,var(--hpo-heat) 46%,var(--hpo-series-outdoor))"/><rect x="232" y="404.9" width="110" height="37.7" style="fill:color-mix(in srgb,var(--hpo-heat) 40%,var(--hpo-series-outdoor))"/></g><path class="eq" style="fill:none" d="M232 208 Q232 182 287.0 182 Q342 182 342 208 V416 Q342 442 287.0 442 Q232 442 232 416Z"/><path class="ln" style="stroke-width:3.5" d="M259.5 442 v8 M314.5 442 v8"/><path class="coil" d="M265 448 V402 C250 394 320 390 305 382 C250 374 320 370 305 362 C250 354 320 350 305 342 M305 342 V448"/><g clip-path="url(#oc2)"><rect x="558" y="182.0" width="110" height="37.7" style="fill:color-mix(in srgb,var(--hpo-heat) 54%,var(--hpo-series-outdoor))"/><rect x="558" y="219.1" width="110" height="37.7" style="fill:color-mix(in srgb,var(--hpo-heat) 53%,var(--hpo-series-outdoor))"/><rect x="558" y="256.3" width="110" height="37.7" style="fill:color-mix(in srgb,var(--hpo-heat) 50%,var(--hpo-series-outdoor))"/><rect x="558" y="293.4" width="110" height="37.7" style="fill:color-mix(in srgb,var(--hpo-heat) 46%,var(--hpo-series-outdoor))"/><rect x="558" y="330.6" width="110" height="37.7" style="fill:color-mix(in srgb,var(--hpo-heat) 40%,var(--hpo-series-outdoor))"/><rect x="558" y="367.7" width="110" height="37.7" style="fill:color-mix(in srgb,var(--hpo-heat) 36%,var(--hpo-series-outdoor))"/><rect x="558" y="404.9" width="110" height="37.7" style="fill:color-mix(in srgb,var(--hpo-heat) 34%,var(--hpo-series-outdoor))"/></g><path class="eq" style="fill:none" d="M558 208 Q558 182 613.0 182 Q668 182 668 208 V416 Q668 442 613.0 442 Q558 442 558 416Z"/><path class="ln" style="stroke-width:3.5" d="M585.5 442 v8 M640.5 442 v8"/><rect class="eq" x="610" y="582" width="200" height="110" rx="10"/><circle class="eq" style="fill:var(--hpo-surface)" cx="668" cy="637.0" r="42"/><circle class="thin" cx="668" cy="637.0" r="33"/><circle class="thin" cx="668" cy="637.0" r="23"/><path class="ln" style="fill:var(--hpo-surface-2)" transform="rotate(0 668 637.0)" d="M668 637.0 C661 616.0 676 603.0 686 610.0 C692 618.0 678 629.0 668 637.0Z"/><path class="ln" style="fill:var(--hpo-surface-2)" transform="rotate(120 668 637.0)" d="M668 637.0 C661 616.0 676 603.0 686 610.0 C692 618.0 678 629.0 668 637.0Z"/><path class="ln" style="fill:var(--hpo-surface-2)" transform="rotate(240 668 637.0)" d="M668 637.0 C661 616.0 676 603.0 686 610.0 C692 618.0 678 629.0 668 637.0Z"/><circle class="eq" cx="668" cy="637.0" r="5"/><path class="ln" style="opacity:.6" d="M722 598 H798"/><path class="ln" style="opacity:.6" d="M722 607 H798"/><path class="ln" style="opacity:.6" d="M722 616 H798"/><path class="ln" style="opacity:.6" d="M722 625 H798"/><path class="ln" style="opacity:.6" d="M722 634 H798"/><rect class="plate" x="722" y="658" width="76" height="22" rx="4"/><path class="ln" style="stroke-width:3.5" d="M626 692 v6 M794 692 v6"/><path class="eq" style="fill:var(--hpo-surface-2)" d="M930 592 Q930 568 985.0 568 Q1040 568 1040 592 V684 Q1040 708 985.0 708 Q930 708 930 684Z"/><g clip-path="url(#oc3)"><rect x="938" y="576.0" width="94" height="31.6" style="fill:color-mix(in srgb,var(--hpo-heat) 61%,var(--hpo-series-outdoor))"/><rect x="938" y="607.0" width="94" height="31.6" style="fill:color-mix(in srgb,var(--hpo-heat) 60%,var(--hpo-series-outdoor))"/><rect x="938" y="638.0" width="94" height="31.6" style="fill:color-mix(in srgb,var(--hpo-heat) 57%,var(--hpo-series-outdoor))"/><rect x="938" y="669.0" width="94" height="31.6" style="fill:color-mix(in srgb,var(--hpo-heat) 51%,var(--hpo-series-outdoor))"/></g><path class="eq" style="fill:none" d="M938 596 Q938 576 985.0 576 Q1032 576 1032 596 V680 Q1032 700 985.0 700 Q938 700 938 680Z"/><path class="ln" style="stroke-width:3.5" d="M957.5 708 v8 M1012.5 708 v8"/><rect class="eq" x="880" y="207" width="220" height="50" rx="6"/><rect x="888.0" y="213" width="15.8" height="38" rx="7.9" style="fill:color-mix(in srgb,var(--hpo-heat) 44%,var(--hpo-series-outdoor));opacity:.85"/><rect x="908.8" y="213" width="15.8" height="38" rx="7.9" style="fill:color-mix(in srgb,var(--hpo-heat) 44%,var(--hpo-series-outdoor));opacity:.85"/><rect x="929.6" y="213" width="15.8" height="38" rx="7.9" style="fill:color-mix(in srgb,var(--hpo-heat) 44%,var(--hpo-series-outdoor));opacity:.85"/><rect x="950.4" y="213" width="15.8" height="38" rx="7.9" style="fill:color-mix(in srgb,var(--hpo-heat) 44%,var(--hpo-series-outdoor));opacity:.85"/><rect x="971.2" y="213" width="15.8" height="38" rx="7.9" style="fill:color-mix(in srgb,var(--hpo-heat) 44%,var(--hpo-series-outdoor));opacity:.85"/><rect x="992.0" y="213" width="15.8" height="38" rx="7.9" style="fill:color-mix(in srgb,var(--hpo-heat) 44%,var(--hpo-series-outdoor));opacity:.85"/><rect x="1012.8" y="213" width="15.8" height="38" rx="7.9" style="fill:color-mix(in srgb,var(--hpo-heat) 44%,var(--hpo-series-outdoor));opacity:.85"/><rect x="1033.6" y="213" width="15.8" height="38" rx="7.9" style="fill:color-mix(in srgb,var(--hpo-heat) 44%,var(--hpo-series-outdoor));opacity:.85"/><rect x="1054.4" y="213" width="15.8" height="38" rx="7.9" style="fill:color-mix(in srgb,var(--hpo-heat) 44%,var(--hpo-series-outdoor));opacity:.85"/><rect x="1075.2" y="213" width="15.8" height="38" rx="7.9" style="fill:color-mix(in srgb,var(--hpo-heat) 44%,var(--hpo-series-outdoor));opacity:.85"/><rect class="eq" x="860" y="497" width="290" height="30" rx="4"/><path class="p" style="stroke-width:3.5;stroke:color-mix(in srgb,var(--hpo-heat) 29%,var(--hpo-series-outdoor))" d="M860 507 H1136 a6 6 0 0 1 0 12 H874 a6 6 0 0 0 0 12 H1150"/><path class="halo" d="M440 140 L440 164"/><path class="p" style="stroke:color-mix(in srgb,var(--hpo-heat) 44%,var(--hpo-series-outdoor))" d="M440 140 L440 164"/><path class="dots" style="animation-duration:0.32s" d="M440 140 L440 164"/><path class="halo" d="M512 480 L512 504"/><path class="p" style="stroke:color-mix(in srgb,var(--hpo-heat) 50%,var(--hpo-series-outdoor))" d="M512 480 L512 504"/><path class="dots" style="animation-duration:0.42s" d="M512 480 L512 504"/><path class="halo" d="M1010 728 L1010 752"/><path class="p still" style="stroke:color-mix(in srgb,var(--hpo-heat) 29%,var(--hpo-series-outdoor))" d="M1010 728 L1010 752"/><circle class="tee" cx="512" cy="317" r="7" style="fill:color-mix(in srgb,var(--hpo-heat) 50%,var(--hpo-series-outdoor))"/><circle class="tee" cx="440" cy="492" r="7" style="fill:color-mix(in srgb,var(--hpo-heat) 33%,var(--hpo-series-outdoor))"/><circle class="tee" cx="480" cy="492" r="7" style="fill:color-mix(in srgb,var(--hpo-heat) 37%,var(--hpo-series-outdoor))"/><circle class="tee" cx="385" cy="492" r="7" style="fill:color-mix(in srgb,var(--hpo-heat) 33%,var(--hpo-series-outdoor))"/><circle class="tee" cx="800" cy="232" r="7" style="fill:color-mix(in srgb,var(--hpo-heat) 44%,var(--hpo-series-outdoor))"/><circle class="tee" cx="1160" cy="512" r="7" style="fill:color-mix(in srgb,var(--hpo-heat) 31%,var(--hpo-series-outdoor))"/><circle class="tee" cx="930" cy="740" r="7" style="fill:color-mix(in srgb,var(--hpo-heat) 31%,var(--hpo-series-outdoor))"/><rect class="ring" x="24" y="176" width="152" height="272" rx="14"/><g transform="translate(201 222) rotate(0)"><circle class="pb" r="13"/><path class="pt on" d="M-6 -8 L9 0 L-6 8Z"/></g><circle class="ring" cx="201" cy="222" r="18"/><circle class="port" cx="342" cy="222" r="4"/><circle class="port" cx="342" cy="317" r="4"/><circle class="port" cx="342" cy="412" r="4"/><circle class="port" cx="558" cy="222" r="4"/><circle class="port" cx="558" cy="317" r="4"/><circle class="port" cx="558" cy="412" r="4"/><path class="vb vo" d="M422.0 305 L440 317 L422.0 329Z"/><path class="vb vo" d="M458.0 305 L440 317 L458.0 329Z"/><path class="vb vo" d="M428 299.0 L440 317 L452 299.0Z"/><path class="vb" d="M428 335.0 L440 317 L452 335.0Z"/><circle cx="440" cy="317" r="2.5" style="fill:var(--hpo-ink-2)"/><path class="ln" d="M446 311 L474 282"/><rect class="eq" x="462" y="273" width="24" height="18" rx="4"/><g transform="translate(740 108) rotate(0)"><circle class="pb" r="13"/><path class="pt on" d="M-6 -8 L9 0 L-6 8Z"/></g><circle class="ring" cx="740" cy="108" r="18"/><path class="vb vo" d="M673.5 541 L690 552 L673.5 563Z"/><path class="vb" d="M706.5 541 L690 552 L706.5 563Z"/><path class="vb vo" d="M679 568.5 L690 552 L701 568.5Z"/><circle cx="690" cy="552" r="2.5" style="fill:var(--hpo-ink-2)"/><rect class="ring" x="604" y="576" width="212" height="122" rx="14"/><rect class="tile" x="16" y="12" width="184" height="62" rx="12"/><text class="tk" x="28" y="30">Outdoor</text><text x="28" y="52"><tspan class="tv">−3.5</tspan><tspan class="tu" dx="4">°C</tspan></text><rect class="tile" x="212" y="12" width="184" height="62" rx="12"/><text class="tk" x="224" y="30">Heat output</text><text x="224" y="52"><tspan class="tv">6.1</tspan><tspan class="tu" dx="4">kW</tspan></text><text class="tc" x="224" y="67">calculated</text><rect class="tile" x="408" y="12" width="184" height="62" rx="12"/><text class="tk" x="420" y="30">COP now</text><text x="420" y="52"><tspan class="tv">3.4</tspan><tspan class="tu" dx="4"></tspan></text><text class="tc" x="420" y="67">calculated</text><rect class="tile" x="604" y="12" width="184" height="62" rx="12"/><text class="tk" x="616" y="30">Stored</text><text x="616" y="52"><tspan class="tv">31</tspan><tspan class="tu" dx="4">kWh</tspan></text><text class="tc" x="616" y="67">wood + buffer</text><rect class="tile" x="800" y="12" width="184" height="62" rx="12"/><text class="tk" x="812" y="30">Hot water</text><text x="812" y="52"><tspan class="tv">52</tspan><tspan class="tu" dx="4">°C</tspan></text><text class="tc" x="812" y="67">set 50</text><rect class="tile" x="996" y="12" width="184" height="62" rx="12"/><text class="tk" x="1008" y="30">Indoor</text><text x="1008" y="52"><tspan class="tv">21.4</tspan><tspan class="tu" dx="4">°C</tspan></text><text class="tc" x="1008" y="67">upper zone</text><text class="c" x="474" y="286" text-anchor="middle">M</text><text class="v" x="760.0" y="673" text-anchor="middle">45°</text><text class="t" x="30" y="124">Wood boiler</text><text class="c okt" x="30" y="140">burning</text><rect class="chip" x="66" y="395" width="68" height="38" rx="6"/><text class="hero" x="100" y="414" text-anchor="middle">78°</text><text class="c" x="100" y="428" text-anchor="middle">boiler</text><text class="t" x="232" y="170">Wood tank</text><rect class="chip" x="253" y="205" width="68" height="38" rx="6"/><text class="hero" x="287" y="224" text-anchor="middle">72°</text><text class="c" x="287" y="238" text-anchor="middle">top</text><rect class="chip" x="253" y="300" width="68" height="38" rx="6"/><text class="hero" x="287" y="319" text-anchor="middle">55°</text><text class="c" x="287" y="333" text-anchor="middle">middle</text><text class="c" x="452" y="232">mixing valve</text><text class="v" x="452" y="248">42 %</text><text class="c" x="486" y="248">set</text><text class="t" x="558" y="170">Buffer tank</text><rect class="chip" x="579" y="205" width="68" height="38" rx="6"/><text class="hero" x="613" y="224" text-anchor="middle">48°</text><text class="c" x="613" y="238" text-anchor="middle">top</text><rect class="chip" x="579" y="395" width="68" height="38" rx="6"/><text class="hero" x="613" y="414" text-anchor="middle">34°</text><text class="c" x="613" y="428" text-anchor="middle">bottom</text><text class="c" x="690" y="536" text-anchor="middle">diverter</text><text class="c" x="664" y="544" text-anchor="end">A</text><text class="c" x="716" y="544">B</text><text class="t" x="610" y="718">Heat pump</text><text class="c okt" x="686" y="718">running</text><text class="v" x="570" y="128">supply 41.2° · 0.31 kg/s</text><text class="c" x="570" y="142">measured</text><text class="t" x="880" y="202">Upper zone · radiators</text><text class="hero" x="1150" y="337" text-anchor="end">21.4°</text><text class="c" x="1150" y="351" text-anchor="end">indoor</text><text class="t" x="860" y="382">Lower zone · underfloor</text><text class="hero" x="1150" y="452" text-anchor="end">21.9°</text><text class="c" x="1150" y="466" text-anchor="end">indoor</text><text class="t" x="1050" y="596">Hot water tank</text><text class="c" x="1050" y="612">jacket · idle</text><rect class="chip" x="951" y="620" width="68" height="38" rx="6"/><text class="hero" x="985" y="639" text-anchor="middle">52°</text><text class="c" x="985" y="653" text-anchor="middle">set 50</text><text class="c" x="1104" y="556">to taps</text><text class="c" x="150" y="770">cold in</text><text class="c" x="186" y="492">preheat coil</text><text class="c" x="860" y="824">solid: measured · dashed: estimated · dots move with the flow</text></g></defs><g class="light"><rect class="bg" width="1200" height="836"/><use href="#o"/></g><g class="dark" transform="translate(0 856)"><rect class="bg" width="1200" height="836"/><use href="#o"/></g></svg>
```

**Mock 2: a contrasting cell.**
- `no_valve`, buffer **absent**: the header pair, "no buffer configured";
- no secondary store;
- one zone, underfloor;
- a separate DHW tank with diverter, exchanger answer missing: an inner coil, captioned typical;
- PV on the roof, and a generic room heat source on the floor;
- no flow meter or return probe, so every flow is estimated.

The state: the heat pump charging hot water (accent pill). The house loop is stopped, so its pump is unringed and no dots run on it. The KPI strip has four tiles: no Stored (no store), and no COP (Q assumed). Columns 1–3 and the buffer collapse, and the house section moves left.

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 1600" width="960" height="1600" font-family="system-ui,sans-serif" role="img" aria-label="process view mock, no-buffer plant"><style>.light{--hpo-surface:#ffffff;--hpo-surface-2:#f7f9fb;--hpo-divider:#e0e0e0;--hpo-ink:#212121;--hpo-ink-2:#727272;--hpo-accent:#026aa8;--hpo-heat:#d2601f;--hpo-series-outdoor:#3b7dd8;--hpo-ok:#1c7350;--hpo-ok-bg:#e8f1ed;--hpo-warn:#8a5a00;--hpo-warn-bg:#fbf1de}.dark{--hpo-surface:#1c1c1c;--hpo-surface-2:#242a30;--hpo-divider:#3a3a3a;--hpo-ink:#e1e1e1;--hpo-ink-2:#9b9b9b;--hpo-accent:#4fb3f0;--hpo-heat:#d2601f;--hpo-series-outdoor:#4b95e8;--hpo-ok:#1fad6b;--hpo-ok-bg:#1c3027;--hpo-warn:#e3b25a;--hpo-warn-bg:#352c1a}
.bg{fill:var(--hpo-surface)}
.eq{fill:var(--hpo-surface-2);stroke:var(--hpo-ink-2);stroke-width:1.5;stroke-linejoin:round}
.ln{fill:none;stroke:var(--hpo-ink-2);stroke-width:1.5;stroke-linecap:round}
.thin{fill:none;stroke:var(--hpo-divider);stroke-width:1}
.house{fill:var(--hpo-surface-2);stroke:var(--hpo-divider);stroke-width:1.5;stroke-linejoin:round}
.slab{stroke:var(--hpo-divider);stroke-width:3.5}
.p{fill:none;stroke-width:8;stroke-linejoin:round;stroke-linecap:round}
.est{stroke-dasharray:12 6;stroke-linecap:butt}
.still{opacity:.35}
.np{stroke:var(--hpo-ink-2)}
.dots{fill:none;stroke:var(--hpo-surface);stroke-width:3;stroke-linecap:round;stroke-dasharray:0 16;animation:pv linear infinite}
@keyframes pv{to{stroke-dashoffset:-16}}
@media (prefers-reduced-motion:reduce){.dots{animation:none}}
.halo{fill:none;stroke:var(--hpo-surface);stroke-width:14}
.tee{stroke:var(--hpo-surface);stroke-width:1.5}
.port{fill:var(--hpo-surface);stroke:var(--hpo-ink-2);stroke-width:1.5}
.ring{fill:none;stroke:var(--hpo-ok);stroke-width:1.8;opacity:.6}
.vb{fill:var(--hpo-surface-2);stroke:var(--hpo-ink-2);stroke-width:1.5;stroke-linejoin:round}
.vo{fill:var(--hpo-ok-bg);stroke:var(--hpo-ok)}
.pb{fill:var(--hpo-surface);stroke:var(--hpo-ink-2);stroke-width:1.5}
.pt{fill:none;stroke:var(--hpo-ink-2);stroke-width:1.5;stroke-linejoin:round}
.pt.on{fill:var(--hpo-ok);stroke:var(--hpo-ok)}
.coil{fill:none;stroke:var(--hpo-accent);stroke-width:1.8;stroke-linecap:round}
.chip{fill:var(--hpo-surface);opacity:.85}
.plate{fill:var(--hpo-surface);stroke:var(--hpo-divider);stroke-width:1}
.t{font-size:13px;font-weight:600;fill:var(--hpo-ink)}
.c{font-size:11px;fill:var(--hpo-ink-2)}
.v{font-size:12px;font-weight:600;fill:var(--hpo-ink)}
.hero{font-size:18px;font-weight:600;fill:var(--hpo-ink)}
.okt{fill:var(--hpo-ok)}.act{fill:var(--hpo-accent)}
.fire{fill:var(--hpo-heat)}.fire2{fill:var(--hpo-warn)}
.tile{fill:var(--hpo-surface-2)}
.tk{font-size:12px;fill:var(--hpo-ink-2)}.tv{font-size:18px;font-weight:600;fill:var(--hpo-ink)}.tu{font-size:12px;font-weight:500;fill:var(--hpo-ink-2)}.tc{font-size:11px;fill:var(--hpo-ink-2)}
.pill{fill:var(--hpo-ok-bg)}.pillt{font-size:12px;font-weight:500;fill:var(--hpo-ok)}
.pilla{fill:var(--hpo-surface-2)}.pillat{font-size:12px;font-weight:500;fill:var(--hpo-accent)}
text{font-variant-numeric:tabular-nums}
</style><defs><g id="k"><defs><clipPath id="kc1"><path d="M620 590 Q620 566 680.0 566 Q740 566 740 590 V692 Q740 716 680.0 716 Q620 716 620 692Z"/></clipPath></defs><path class="house" d="M520 210 L730.0 130 L940 210 V490 H520Z"/><path class="p est" style="stroke:color-mix(in srgb,var(--hpo-heat) 53%,var(--hpo-series-outdoor))" d="M250 420 L290 420 L290 356"/><path class="p np est still" d="M290 324 L290 240 L560 240 L560 420 L600 420"/><path class="p est" style="stroke:color-mix(in srgb,var(--hpo-heat) 53%,var(--hpo-series-outdoor))" d="M306 340 L380 340 L380 610 L620 610"/><path class="p np est still" d="M900 420 L920 420 L920 530 L330 530"/><path class="p np est" d="M620 680 L330 680 L330 530"/><path class="p np est" d="M330 530 L330 480 L250 480"/><path class="p np still" d="M860 730 L680 730 L680 714"/><path class="p still" style="stroke:color-mix(in srgb,var(--hpo-heat) 49%,var(--hpo-series-outdoor))" d="M680 566 L680 550 L760 550"/><path class="dots" style="animation-duration:0.45s" d="M250 420 L290 420 L290 356"/><path class="dots" style="animation-duration:0.45s" d="M306 340 L380 340 L380 610 L620 610"/><path class="dots" style="animation-duration:0.45s" d="M620 680 L330 680 L330 530"/><path class="dots" style="animation-duration:0.45s" d="M330 530 L330 480 L250 480"/><path class="eq" d="M600 187 L700 147 L712 159 L612 199Z"/><path class="thin" d="M633 174 L645 186 M666 161 L678 173 M606 193 L706 153"/><rect class="eq" x="40" y="390" width="210" height="120" rx="10"/><circle class="eq" style="fill:var(--hpo-surface)" cx="98" cy="450.0" r="42"/><circle class="thin" cx="98" cy="450.0" r="33"/><circle class="thin" cx="98" cy="450.0" r="23"/><path class="ln" style="fill:var(--hpo-surface-2)" transform="rotate(0 98 450.0)" d="M98 450.0 C91 429.0 106 416.0 116 423.0 C122 431.0 108 442.0 98 450.0Z"/><path class="ln" style="fill:var(--hpo-surface-2)" transform="rotate(120 98 450.0)" d="M98 450.0 C91 429.0 106 416.0 116 423.0 C122 431.0 108 442.0 98 450.0Z"/><path class="ln" style="fill:var(--hpo-surface-2)" transform="rotate(240 98 450.0)" d="M98 450.0 C91 429.0 106 416.0 116 423.0 C122 431.0 108 442.0 98 450.0Z"/><circle class="eq" cx="98" cy="450.0" r="5"/><path class="ln" style="opacity:.6" d="M152 406 H238"/><path class="ln" style="opacity:.6" d="M152 415 H238"/><path class="ln" style="opacity:.6" d="M152 424 H238"/><path class="ln" style="opacity:.6" d="M152 433 H238"/><path class="ln" style="opacity:.6" d="M152 442 H238"/><rect class="plate" x="152" y="476" width="86" height="22" rx="4"/><path class="ln" style="stroke-width:3.5" d="M56 510 v6 M234 510 v6"/><g clip-path="url(#kc1)"><rect x="620" y="566.0" width="120" height="38.1" style="fill:color-mix(in srgb,var(--hpo-heat) 51%,var(--hpo-series-outdoor))"/><rect x="620" y="603.5" width="120" height="38.1" style="fill:color-mix(in srgb,var(--hpo-heat) 49%,var(--hpo-series-outdoor))"/><rect x="620" y="641.0" width="120" height="38.1" style="fill:color-mix(in srgb,var(--hpo-heat) 46%,var(--hpo-series-outdoor))"/><rect x="620" y="678.5" width="120" height="38.1" style="fill:color-mix(in srgb,var(--hpo-heat) 40%,var(--hpo-series-outdoor))"/></g><path class="eq" style="fill:none" d="M620 590 Q620 566 680.0 566 Q740 566 740 590 V692 Q740 716 680.0 716 Q620 716 620 692Z"/><path class="ln" style="stroke-width:3.5" d="M650.0 716 v8 M710.0 716 v8"/><path class="coil" d="M620 610 H650 C700 616 700 628 650 634 C700 640 700 652 650 658 C700 664 700 676 650 680 H620"/><rect class="eq" x="600" y="405" width="300" height="30" rx="4"/><path class="p" style="stroke-width:3.5;stroke:color-mix(in srgb,var(--hpo-heat) 29%,var(--hpo-series-outdoor))" d="M600 415 H886 a6 6 0 0 1 0 12 H614 a6 6 0 0 0 0 12 H900"/><rect class="eq" x="820" y="305" width="60" height="80" rx="6"/><g transform="translate(850 340) scale(2)" style="fill:none;stroke:var(--hpo-accent);stroke-width:.9;stroke-linecap:round;stroke-linejoin:round"><rect x="-4" y="-4" width="8" height="8" rx="1.6"/><circle r="2.2"/><path d="M0-2.2 V0 M1.9 1.1 L0 0 M-1.9 1.1 L0 0"/></g><path class="halo" d="M380 518 L380 542"/><path class="p est" style="stroke:color-mix(in srgb,var(--hpo-heat) 53%,var(--hpo-series-outdoor))" d="M380 518 L380 542"/><path class="dots" style="animation-duration:0.45s" d="M380 518 L380 542"/><circle class="tee" cx="330" cy="530" r="7" style="fill:var(--hpo-ink-2)"/><rect class="ring" x="34" y="384" width="222" height="132" rx="14"/><path class="vb" d="M279 323.5 L290 340 L301 323.5Z"/><path class="vb vo" d="M279 356.5 L290 340 L301 356.5Z"/><path class="vb vo" d="M306.5 329 L290 340 L306.5 351Z"/><circle cx="290" cy="340" r="2.5" style="fill:var(--hpo-ink-2)"/><g transform="translate(450 240) rotate(0)"><circle class="pb" r="13"/><path class="pt" d="M-6 -8 L9 0 L-6 8Z"/></g><rect class="tile" x="16" y="12" width="184" height="62" rx="12"/><text class="tk" x="28" y="30">Outdoor</text><text x="28" y="52"><tspan class="tv">1.0</tspan><tspan class="tu" dx="4">°C</tspan></text><rect class="tile" x="212" y="12" width="184" height="62" rx="12"/><text class="tk" x="224" y="30">Heat output</text><text x="224" y="52"><tspan class="tv">4.8</tspan><tspan class="tu" dx="4">kW</tspan></text><text class="tc" x="224" y="67">assumed</text><rect class="tile" x="408" y="12" width="184" height="62" rx="12"/><text class="tk" x="420" y="30">Hot water</text><text x="420" y="52"><tspan class="tv">44</tspan><tspan class="tu" dx="4">°C</tspan></text><text class="tc" x="420" y="67">set 50</text><rect class="tile" x="604" y="12" width="184" height="62" rx="12"/><text class="tk" x="616" y="30">Indoor</text><text x="616" y="52"><tspan class="tv">21.0</tspan><tspan class="tu" dx="4">°C</tspan></text><text class="v" x="195.0" y="491" text-anchor="middle">47°</text><text class="t" x="40" y="378">Heat pump</text><text class="c okt" x="116" y="378">running</text><rect class="pilla" x="40" y="528" width="144" height="20" rx="10"/><circle cx="50" cy="538" r="3.5" style="fill:var(--hpo-accent)"/><text class="pillat" x="58" y="542">charging hot water</text><text class="c" x="312" y="364">diverter</text><text class="c" x="280" y="316" text-anchor="end">A</text><text class="c" x="310" y="332">B</text><text class="c" x="400" y="270">no buffer configured</text><text class="c" x="468" y="230">stopped</text><text class="t" x="600" y="290">Zone · underfloor</text><text class="hero" x="600" y="462">21.0°</text><text class="c" x="600" y="476">indoor</text><text class="c" x="820" y="295">room heat source</text><text class="c" x="720" y="210">pv</text><text class="t" x="760" y="590">Hot water tank</text><text class="c" x="760" y="606">coil · typical plumbing (not configured)</text><rect class="chip" x="646" y="633" width="68" height="38" rx="6"/><text class="hero" x="680" y="652" text-anchor="middle">44°</text><text class="c" x="680" y="666" text-anchor="middle">set 50</text><text class="c" x="764" y="554">to taps</text><text class="c" x="866" y="734">cold in</text><text class="c" x="40" y="780">every flow here is estimated: no flow meter, no return probe</text></g></defs><g class="light"><rect class="bg" width="960" height="790"/><use href="#k"/></g><g class="dark" transform="translate(0 810)"><rect class="bg" width="960" height="790"/><use href="#k"/></g></svg>
```
