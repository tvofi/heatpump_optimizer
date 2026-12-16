# Design: R11-OWNER-SETUP-PROCESS-VIEW: the process view of the configured plant (re-cut 2)

Base `7c4763c024278bf0069601d5aa0c47791942471e`; the code is read there. The predecessor R11-OWNER-TOPOLOGY-ROLE-SLOTS has no handoff head. Under the owner's decoupling ruling (2026-12-16 19:30Z) this note designs against its roster brief at `handoff/audit-r11-roster`, cross-checked against its unhanded WIP head `912cca6058` (`handoff-wip/r11-owner-topology-role-slots`), whose rows are provisional. §7 lists every point where the view consumes topology output. Reference: the owner's prototype v4.1.1 and notes at owner commit `d34445d9a6` (process-view-REFERENCE.md, process-view-PREWORK.md, process-view-prototype.js, process-view-flow-test.js, process-view-matrix-test.js), read in full under the orchestrator's CMD 1 (owner order 2026-12-16 20:25Z). The re-cut-1 caveat about no reference read is dropped.

## 0. Answer to verdict 6c0067383e (revise at 6e46279eb3)

| item | answer | where |
|---|---|---|
| 1. Two designs claim the plumbing answers | R11-OWNER-TWO-TANK-COUPLING-COP alone owns them: the *tanks joined* and *pump inlet* keys, their storage through `handle_apply_topology`, the validity rule (offered on `two_tank_4way` only, refused elsewhere, a missing key reads as separate) and the setup-tab editor (its P2 and P3). This group adds no service argument, no option key and no editor. It reads the stored keys through `describe_setup`, and it runs `after:` the coupling group's P2. P1 shrinks to a pure vocabulary function (§1). | §1, §2, §7 |
| 2. DHW heating stored as a second copy | Not stored. Combi and its type are derived from `CONF_DHW_COMBI_TANK_ENABLED`/`CONF_DHW_COMBI_TANK_TYPE`, and the wood preheat coil from `CONF_DHW_WOOD_COIL_ENABLED`, exactly as `describe_setup` already reads them (`dhw_source`, `dhw_wood_coil`). A separate tank is drawn as one indirect-tank symbol (the prototype's jacket). A stored jacket-or-coil answer lost: no model term reads it (alternative 5). | §2, §3 |
| 3. Consumption points named only for ten keys | One slot-keyed table over every slot at the base and in the predecessor's list, with consumer and part/port columns (§7a). A place→part table (§7b). A stated default for any key or place absent from them (§7c). A predecessor addition or re-placement is then one row, never a renderer change. | §7 |
| fixer notes | Cooling is a part, so the perturbation drops that part (cooling-perturbation). `set` labels commanded run state and valve position, never ṁ (set-label-source). The frequency surface reads `compressor_freq_sensor`, a config key at the base that the predecessor's WIP publishes as a slot (frequency-surface). The tests generate one present row and one absent row per §7a key (per-sensor-rows). | §2, §5, §6 |

## 1. Scope and size

- **P1, plant vocabulary** (Carry 0). Owner: `custom_components/heatpump_optimizer/topology.py`, as a pure function over config called from `describe_setup`. Carry 1 is **received by R11-OWNER-TWO-TANK-COUPLING-COP**, not built here: §0 item 1, orchestrator decision 2026-12-16. Size **M**: one pure function, its tests and a fixture export. No schema, service or editor change.
- **P2, process view.** Owner: the card. It only reads `setup_topology` and `hass.states`. Size **L**: renderer, flow model, controls (1)–(3), docs and screenshots.
- P1 lands first, as the first commits of the one PR. P1 alone is within L, so no split is asked. Together the group is above one L (M + L), and the orchestrator decides any split.

## 2. Shape

**P1: an additive `plant` key on `describe_setup`.** It is pure over config. `edges`, `catalog`, `slots` and `positions` stay byte-identical.

- **parts**, each with an id, a kind and kind fields:
  - `heat_pump`;
  - hybrid_source (`CONF_HYBRID_SOURCE_ENABLED`; in series on the HP supply);
  - diverter (only with a separate DHW tank);
  - `buffer_tank`, with role store or system_water from `buffer_is_store`. System water is drawn as a header pipe;
  - `wood_tank`, plus wood_boiler and its charging pump whenever the wood tank is present (the prototype's firebox and flue);
  - `mixing_valve`, drawn 4-way on `two_tank_4way` and 3-way elsewhere, and `slab_shunt`;
  - `dhw_tank`, with variant separate, or the combi type from `CONF_DHW_COMBI_TANK_TYPE` (`internal_coil`, `tank_in_tank`, `external_station`; custom is drawn as internal coil and labelled custom), and a wood preheat coil when `CONF_DHW_WOOD_COIL_ENABLED`;
  - zones, with emitter from `zone_emitters`;
  - room_heat_source (`CONF_EXTERNAL_HEAT_ENABLED` with no wood tank: a heat mark on the zones, no pipe);
  - pv (`CONF_PV_ENABLED`: an electrical line to the heat pump);
  - cooling (`CONF_HEAT_PUMP_MODE_ENTITY` set and `CONF_NO_COOLING_CIRCUIT` false). It is a run-state marker on the zone emitters, with no pipe of its own. It is a **part**, so Carry 0's perturbation drops it.
  - pumps: space circulation, DHW circulation, boiler charging.
- **ports** per part: top, mid, bottom on tank fronts; coil_in and coil_out; a, b and ab on the diverter and valves.
- **pipes**: each `{edge, side: supply|return, from_port, to_port, via}`. Every pipe names the `layout_edges` edge it implements. A part the edges do not name, such as the diverter or a pump, sits only on a pipe of an edge that exists.
- **junctions**: the Ts.
- **rooms**: from `CONF_ROOM_TEMPERATURE_ENTITIES`, drawn as plates on the house band.
- **estimate**: the model's `max_electrical_power`, nominal COP and `emitter_design_delta_t`, never re-derived.

**Plumbing templates: derived, never stored.** Each layout has one template, a function of config. On `two_tank_4way` the template reads the coupling group's two keys. Missing keys read as separate, the coupling group's rule.

- **Joined** (the owner's reference install):
  - a U-shaped top pipe and bottom pipe between the tank fronts;
  - the valve draws from both tanks' mid ports, plus the bottom pipe through a T;
  - diverter port A tees into the buffer's mid port, and port B goes to the DHW jacket;
  - the HP inlet is a T on the bottom pipe when the inlet answer is the joining pipe, otherwise the buffer bottom;
  - the house return and the jacket return join at a T into the bottom pipe.
- **Separate**: no coupling pipes. The house return goes to the buffer bottom, with a T to the wood tank bottom; the HP inlet is the buffer bottom.
- **Every other layout** offers no answer: `apply_topology` refuses one, which is the coupling group's rule.
  - The wood chain is the wood_tank→buffer_tank pipe pair.
  - `no_valve` takes its emitters off the tank.
  - `valve_upper_direct_slab` feeds the lower zone straight from the buffer.
  - `slab_shunt` draws its shunt.
  - A combi draws buffer→dhw per its type.

These fix every wrong drawing PREWORK §3 measured on the prototype. Templates are honest about being typical: the view's legend names the template, for example "typical plumbing (not configured)", wherever no answer configured it.

**P2: the process view** is a `Setup | Process` switch in the setup tab of the expanded dialog, with Setup as the default. Pipeline: `setup_topology.plant` + `hass.states` → the flow model (pure) → the geometry (pure) → the SVG. Each stage is a top-level function the tests call without a DOM, because `tests/dom_stub.mjs` returns a constant rect.

```
options(incl. coupling keys) ─describe_setup─▶ setup_topology.plant (static, recorder-excluded)
card: plant + hass.states + slot table ─▶ flows ─▶ geometry ─▶ svg ─▶ setup tab, Process mode
tag click ─▶ existing openPicker ─▶ assign_entity      (plumbing editing: coupling group's P3, Setup mode)
```

**Carried over from the prototype (visual language):**
- equipment drawn as equipment: the vessel with domed ends, a vertical temperature gradient, a sight-glass level and probe dots; the jacketed tank; the heat pump as an outdoor unit whose fan turns only when it runs; the wood boiler with flames only while burning; pumps with a run ring; the 4-way valve with its actuator; A/B ports lit by position; radiator and underfloor symbols;
- pipes: a dark casing, the warm temperature ramp in light and dark (TEMP_STOPS → `--hpo-temp-*` tokens in `cardStyleBlock`), a front layer with flanges for tank ports, tee dots, bridges;
- flow dashes at a speed of 160·|ṁ| px/s clamped to [7, 150], direction by sign, an arrow on the longest segment, nothing animated below 0.01 kg/s;
- tag plates, the annunciator strip, the flows readout chips.

**Carried over (flow model), re-derived in the card:**
- `_runState` precedence. HP on: duty > flow meter > power or heat; a switch reading off overrides. House loop: meter > pump > supply above indoor + 1 K.
- the `_dhwCharging` rule, never `dhw_heating_active` alone (PREWORK §4);
- `_toKgS` units;
- HP ṁ: meter, else Q/(cp·ΔT) when ΔT ≥ 2 K, else Q/(cp·`emitter_design_delta_t`), clamped [0.03, 1.5];
- valve share f = (Tv−Tr)/(Tsrc−Tr);
- wood first, smoothed over 3 K;
- every other segment by conservation at each T.

**Changed from the prototype:**
- fixed `LAYOUTS` coordinates → placement derived from `plant`: columns by flow rank (sources, diverter, stores, mixing, zones), DHW above the buffer, boiler beside the wood tank, supply in each channel's upper lane and return in its lower lane, labels in reserved bands;
- the junction list hard-coded for one geometry → junctions from `plant`;
- the regex fallback `SLOT_PATTERNS` and card-config `fallback_entities` → the exact §7a table (a regex can bind the wrong entity);
- house loop 0.25 kg/s, `house_ua_kw_k`, `upper_share` 0.6, 750 L and TANK_KWH → `estimate`, volumes from `setup_topology` and `CONF_RADIATOR_POWER_FRACTION`. The house loop is assumed at design heat/(cp·`emitter_design_delta_t`);
- the near-full spill heuristic (x = 0.5·b) is dropped, so the top pipe carries only conservation flow;
- burn detection from history → the `external_heat_entity` state (the setup tab loads no history);
- Swedish literals → `STRINGS` in six languages;
- KPI rings, charts and advice are not carried: they are not the setup view's job;
- prototype defaults that draw every part when no edges are present (`known ? … : true`) → nothing invented: no `plant`, no view.

**Labels.** Every ṁ is labelled `measured`, `assumed` or `calculated`. `set` labels only commanded values: the run state from the integration's HP command, and the valve position from `mixing_valve_write_entity`. A stopped loop draws static. An unknown run state draws static and labelled unknown. Defrost keeps the direction and cools the colour. Reduced motion shows static chevrons, using `_reducedMotion()`. A pipe with no probe gets neutral hatching, never an interpolated colour. An absent optional entity shows an empty plate ("not assigned", which opens the picker for an admin), never a number.

## 3. Alternatives, and why each lost

1. **Grow `setupSvgHtml` into the P&ID.** Lost: it has cosmetic `positions` and the #403 tidy search, with no ports or lanes, and the null control needs it byte-identical.
2. **Geometry in Python.** Lost: label widths depend on `STRINGS` and the browser font.
3. **The flow model in the coordinator.** Lost: it would lag `hass.states` and add recorder payload, and the coordinator orchestrates rather than computes.
4. **Separate packaging** (a Lovelace card or a second integration). **Recommendation: in-card.**
   - A non-optimizer install has no `setup_topology` and would need a new configuration model.
   - `describe_setup`, `assign_entity` and `apply_topology` would become a cross-repository API.
   - HACS ships integrations and frontend plugins in separate categories, which means two installs and two release trains.
   - `tests/card.mjs` and the D12 enumerator would not reach it, and the `STRINGS` six-language rule would split.
   - What would change this: demand from non-optimizer users, or a second integration publishing an equivalent plant.
5. **A stored DHW answer (jacket, coil or combi).** Lost: it would be a second copy of the combi and coil keys (verdict point 2), and jacket versus coil on a separate tank is read by no model term. If the owner wants it, it is an additive key in the coupling group's storage and validity path, refused under combi.
6. **This group owns the plumbing keys** (verdict option b). Lost: the coupling design is approved and its model is the keys' only computational reader, so moving ownership would re-cut an approved design to serve a drawing.

## 4. Sibling sites (commands)

- **Cells:** `python3 tools/audit/enumerate.py d12-cells` × `enumerate.py d12-installs`. The P1 test enumerates the product itself.
- **Readers of `describe_setup`:** `grep -rn 'describe_setup(' custom_components/`. All are unchanged, because `plant` is additive.
- **Card readers of `setup_topology`:** `grep -n setup_topology custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`. Only `_setupPageHtml` changes, gaining the switch.
- **Slots:** `python3 -c "from custom_components.heatpump_optimizer.topology import ASSIGNABLE_KEYS; print(*ASSIGNABLE_KEYS, sep='\n')"` at the fix head. Every printed key must have a §7a row, or fall to the §7c default; the test asserts that.
- **Coupling keys:** whatever names the coupling group's P2 merges; `describe_setup` is their only reader in this group.
- **Bug classes** (`dev/audit/config/bugclasses.json`): `N-untranslated-splice`, `N-copy-style`, `N-comment-style`, the card clipping class (`node tests/card_browser.mjs`), and `P1` on `_slot_extras`.

## 5. D12 matrix (re-measure at the merge base)

Null control on every row: the `plant`-less keys are byte-identical.

| axis level | drawing | flows | test |
|---|---|---|---|
| buffer store / system water | tank with front ports / header pipe | decoupled at the tank / one loop | P1-a, C2 |
| two_tank_4way × joined/separate × inlet | template §2 | conservation at each T | P1-a, C2, C3 |
| secondary: none / wood + tank / wood folded / generic external / PV / hybrid | none / boiler + tank + 4-way / chain into buffer / heat mark / panel + line / series box | — / wood first / while burning / none / none / HP loop through it | P1-a, C2 |
| mixing valve: throttling / absent | 3-way or 4-way / direct | f measured by position (none published) or calculated / — | C2 |
| DHW: none / separate + diverter / combi × 4 types / wood coil | — / diverter + indirect tank / buffer→dhw per type / preheat coil in the wood tank | — / diverter follows duty / potable static / potable static | P1-a, C2 |
| control surface: on/off, set-point/curve, power, frequency | lamp only | run state from switch or power; frequency from `compressor_freq_sensor` if the merged predecessor publishes it, otherwise the row is **unreached** (no slot) | C2 |
| emitters floor / radiators; zones one / two | symbol by `zone_emitters`; one or two branches + T | split by `CONF_RADIATOR_POWER_FRACTION` (assumed), or meters | C1, C2 |
| cooling none / circuit | — / cooling part on the emitters | ramp reversed, same direction | P1-a (perturbation) |
| **each §7a key present / absent** (one generated row per key) | plate filled / empty | that key's consumer moves from its estimate to measured / back | C2-s |
| no optional sensor at all | plates empty | zero `measured` labels | null |

**Not reached:**
- masonry heater: no key; R11-OUTSIDE-WOOD-MASONRY-HEATER's key maps to room_heat_source;
- potable draw: no signal exists;
- valve position feedback: no key at the base or in the predecessor's WIP. Its row is added when one lands (§7c).

## 6. Evidence plan

Failing tests first.

- **P1, in `tests/features.py`:**
  - P1-a, over every enumerated cell and axis level: `plant` is distinct and complete. Every configured part has a place, every place a pipe of an existing edge, and every pipe's edge is in `layout_edges`. Perturbation: drop the cooling part.
  - Null control: `edges`, `slots` and `render_text_summary` are byte-identical across cells.
  - Templates: `two_tank_4way` with the coupling keys absent equals separate. The test is red if the template reads anything but those keys.
  - A fixture export writes each cell's `plant` as JSON for the card tests, with a `--check` drift mode, and the file is classified in a measured closure (`tests/entities.py`).
- **P2, in `tests/card.mjs`:**
  - **C1**, over every fixture cell: no label box meets a pipe lane, no part box overlaps another, and the drawn edge set equals `layout_edges`. The method is carried from process-view-flow-test.js: each pipe path is sampled every 3 units against label boxes widened by 2. Perturbation: shift one label onto a pipe.
  - **C2**: the flow model over every cell × run state (off, space, DHW, defrost, burning, cooling, unknown) sums to zero (to 1e-6) at every junction and tank. Perturbation: drop one segment.
  - **C2-s**: one row per §7a key, generated from the table itself, present then absent.
  - **C3**, the golden. The reference install: `two_tank_4way`, wood, a separate DHW tank with diverter and wood coil, two zones (radiators upper, floor lower), tanks joined, inlet at the joining pipe. Its pipe graph is asserted against each hydraulics bullet of process-view-REFERENCE.md, one assertion per bullet: U-shaped top and bottom pipes on the fronts, the valve on both mid ports plus the bottom-pipe T, A into the buffer mid, B to the jacket, the HP inlet T, the return and jacket T, the coil preheat, and the boiler top in and bottom out. Its flows for the eight scenarios of process-view-flow-test.js (live, burning A, DHW B metered, valve position + pump, pump off, no wood, no DHW one zone, future slots) use synthetic states and are pinned to the prototype's `_flowModel` outputs on the same inputs. The fixer records those once by running the owner's file outside the tree. The golden carries only synthetic numbers and the outputs. It is config-derived, so it is not a claimed fixture.
  - Null controls: Setup mode's `setupSvgHtml` output is byte-identical, and a cell with no sensors has zero `measured` labels.
  - `tests/card_browser.mjs`: a real-Chromium DOM sample on the reference cell, at desktop and phone width (panning, no text shrink).
- **Mutation targets:**
  - the junction sum;
  - the lane-reservation check;
  - the edge-membership filter;
  - the template's read of the coupling keys;
  - the §7c default branch;
  - the measured-over-estimate precedence.
- **Docs:** `README.md`, `docs/dashboard-card.md`, `docs/img/card/setup-dark.png` and `docs/img/card/setup-light.png`.
- **Privacy:** nothing from the prototype that is install-specific enters the tree. That covers entity ids, the 47.97 kWh constant, 750 L, `house_ua_kw_k`, the BURN window and the Swedish place names.

## 7. Hot files, order, and topology consumption

**Order.** `after:` R11-OWNER-TOPOLOGY-ROLE-SLOTS (slots) and R11-OWNER-TWO-TANK-COUPLING-COP P2 (keys; C3 needs the joined answer). Its P3 editor shares the card but not the Process mode. Hot files: `topology.py` and the card, so this group runs serially after both. Overlap admitted: R11-OPTIONS-FLOW-CONSOLIDATION, R11-AI-SETUP-ASSISTANT-P3, R11-DOCS-TRUTH-AUDIT. No grader registers these keys, so there is no p1/p2 split for that reason.

**Where the view consumes topology output:**
- `layout` and `edges`: pipe membership;
- the present map and `slots`: §7a;
- `zone_emitters`;
- the wood and buffer volumes and max temperatures;
- `dhw_source` and `dhw_wood_coil`;
- `plant` (including the coupling keys, read only through `describe_setup`).

A change to any of these after the merge is a row in a table below, or in the `plant` template. It is never a renderer change.

**7a. Slot table** (one card constant). Columns: slot key → consumer; part/port. Lamp means annunciator; plate means a tag plate only. Keys marked † are rows in the predecessor's WIP and are provisional.

| key | consumer; part/port |
|---|---|
| `outdoor_temp_entity` | lamp; outdoor |
| `solar_radiation_entity`, `pv_production_entity` | plate; pv run state (>0); pv |
| `indoor_temp_entity` | plate; house-run fallback; upper zone |
| `lower_floor_temp_entity` | plate; lower zone |
| `floor_return_temp_entity` | colour + Tr fallback; lower-zone return port |
| `heat_pump_switch_entity` | lamp; run state (off overrides); heat_pump |
| `heat_pump_power_entity` | run state (>0.05 kW); lamp value; heat_pump |
| `heat_pump_energy_entity`, `house_power_entity` | plate; heat_pump |
| `heat_pump_mode_entity` | run state (diverter fallback, cooling); heat_pump |
| `heat_pump_defrost_entity` | run state defrost; lamp; heat_pump |
| `heat_pump_online_entity`, `heat_pump_fault_entity` | lamp; heat_pump |
| `flow_meter_entity` † | ṁ measured, HP loop; HP supply pipe |
| `heat_pump_supply_temp_entity` †, `heat_pump_return_temp_entity` † | colour, ΔT, diverter rule; HP supply / return port |
| `heat_pump_thermal_power_entity` † | ṁ assumed (Q/cp·ΔT); run state; heat_pump |
| `heat_pump_duty_entity` † | run state (decides HP on and diverter); heat_pump, diverter |
| `compressor_freq_sensor` † | run state (>0); lamp; heat_pump |
| `heat_pump_heat_energy_entity` †, `heat_pump_cop_entity` † | plate; heat_pump |
| backup heater, DHW booster and capacity-limited flags † | lamp; heat_pump |
| `house_flow_meter_entity` † | ṁ measured, house loop; house supply pipe |
| `house_supply_temp_entity` † | colour; Tv when no valve outlet; house supply pipe |
| `house_return_temp_entity` † | colour; Tr; house return pipe |
| `space_circulation_pump_entity` † | house-loop run state; space pump |
| `indoor_humidity_entity` †, `buffer_room_temp_entity` † | plate; upper zone / buffer_tank |
| `buffer_tank_temp_entity` | colour, vessel gradient; buffer_tank |
| `mixing_valve_target_entity` | plate; mixing_valve |
| `mixing_valve_write_entity` † | valve position `set`; actuator |
| `dhw_temp_entity` | colour, diverter rule; dhw_tank |
| `vvc_pump_entity` † | DHW circulation run state; DHW pump |
| `dhw_inlet_entity` † | colour; DHW cold port |
| `dhw_disinfection_switch_entity` † | lamp; dhw_tank |
| `external_heat_entity` | burning run state, flames; wood_boiler |
| `wood_tank_top_entity`, `wood_tank_bottom_entity` | colour, gradient, f; wood_tank top / bottom |
| `valve_outlet_temp_entity` | colour; Tv; mixing_valve outlet |

**7b. Place → part**, for tag plates:

| place | part |
|---|---|
| outdoor | ambient band at the heat pump |
| heat_pump | heat_pump |
| buffer_tank | buffer_tank, or the header when system water |
| wood_tank | wood_tank |
| wood_valve | as `describe_setup` re-homes it: mixing_valve on `two_tank_4way`, else wood_tank |
| mixing_valve | mixing_valve |
| slab_shunt | slab_shunt |
| dhw_tank | dhw_tank |
| upper_zone | upper zone |
| lower_zone | lower zone |
| floor_loop | lower-zone return port |

**7c. Default.** A slot key absent from 7a gets a plate at its place's part, and nothing else consumes it. A place absent from 7b goes to the elsewhere band the setup page already uses (#546). A test asserts that every `ASSIGNABLE_KEYS` key resolves by 7a or 7c, and its perturbation is an unmapped place.

**Carries.**
- Owed, Carry: R11-OWNER-TWO-TANK-COUPLING-COP. Its key names are the only source the `plant` template reads. A change to its validity rule is a template row here.
- Owed, Carry: R11-OUTSIDE-HYBRID-SOURCE. The source is in series on the supply.
- Owed, Carry: R11-OUTSIDE-WOOD-MASONRY-HEATER. Its key maps to room_heat_source.
- Received: Carry 0 (P1). Carry 1 goes to R11-OWNER-TWO-TANK-COUPLING-COP, by the orchestrator's re-cut-2 decision.

**Routed and unchanged:** control (3)'s reference-notes question is `decision: owner`, left as written in re-cut 1. The owner's CMD 1 has since supplied the notes at `d34445d9a6`, and C3 now pins against them.
