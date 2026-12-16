# Design: R11-OWNER-SETUP-PROCESS-VIEW: the process view of the configured plant

Base `7c4763c024278bf0069601d5aa0c47791942471e` (origin/main at dispatch). The predecessor R11-OWNER-TOPOLOGY-ROLE-SLOTS has no handoff head. Its fixer was dispatched at 19:34Z under the owner's decoupling ruling (2026-12-16 19:30Z), so this note designs against the slot list in that group's roster brief, at `handoff/audit-r11-roster`. §7 names every point where the view consumes those slots.

**Reference not read.** The owner's prototype and reference notes are on the owner's machine, at the path in the architect note. Neither this cloud seat nor any branch on origin carries a copy. The visual language below comes from the brief's own words. Control (3) is stated so that the owner checks its golden against the reference notes at the code-owner review. Record: *no reference read: owner report*. The fixer is bound the same way unless they run where the folder exists.

## 1. Scope is two concerns: split it (design-review step 6)

The roster sizes this group L. Its brief and carries hold two concerns, each with its own owning module (fixer.md step 17: one owner per concern):

- **P1, plant vocabulary** (seam: setup topology). Owner: `custom_components/heatpump_optimizer/topology.py`. It calls `ThermalParameters` and `services.py` `SERVICE_SCHEMA_APPLY_TOPOLOGY`. Scope: Carry 0 (every supported cell gets a drawing) and Carry 1 (plumbing answers stored through `apply_topology`), plus the setup tab's answer editor in the card.
- **P2, process view** (seam: card setup page). Owner: the card. It only reads `setup_topology` and `hass.states`. Scope: renderer, flow model, controls (1)–(3), docs and screenshots.

P2 runs `after:` P1. Built as one L group, the diff would carry a new Python vocabulary, a schema change, a card editor, a renderer and a solver in one review. **Proposal to the orchestrator:** cut P1 into its own group with `roster_edit.py append-group`, and keep this group as P2. Should that be refused, the note still holds, and P1's diff lands first as the earlier commits of one PR.

## 2. Shape

**P1: describe_setup gains an additive `plant` key.** `describe_setup` stays pure over config. `edges`, `catalog`, `slots` and `positions` stay byte-identical, so the existing setup page and `render_text_summary` do not change. Shape:

- `parts`: one entry per part, with an id, a kind and kind fields:
  - heat_pump;
  - hybrid_source (in series on the heat-pump supply, `CONF_HYBRID_SOURCE_ENABLED`);
  - diverter (separate DHW tank);
  - buffer_tank, with role `store` or `system_water` from `buffer_is_store`. A small or absent buffer is drawn as a header pipe, never as a tank;
  - wood_tank;
  - dhw_tank, with variant `separate`, or a combi type from `CONF_DHW_COMBI_TANK_TYPE`: internal coil, tank in tank, external station, or custom drawn as internal coil and labelled;
  - mixing_valve, slab_shunt;
  - zone, with emitter from `_zone_emitters` or positional;
  - room_heat_source (`CONF_EXTERNAL_HEAT_ENABLED` without a wood furnace; no pipe; a heat mark on the zones);
  - pv (`CONF_PV_ENABLED`; an electrical line to heat_pump, no pipe);
  - pumps (space, DHW circulation).
- `ports`: named per part (`top`, `bottom`, `coil_in`, `coil_out`, `a`, `b`, `ab`).
- `pipes`: each `{edge: [from, to], side: supply|return, from_port, to_port, via: [junction ids]}`. **Every pipe names the `layout_edges` edge it implements.** Parts a layout edge does not name are drawn only on a pipe of an edge that exists, for example the diverter on heat_pump→dhw_tank and heat_pump→buffer_tank.
- `junctions`: the Ts.
- `cooling`: `CONF_HEAT_PUMP_MODE_ENTITY` set and `CONF_NO_COOLING_CIRCUIT` false. It is a run state on the same emitter pipes; no separate circuit key exists.
- `rooms`: `CONF_ROOM_TEMPERATURE_ENTITIES`, drawn as tags on the house band, with no zone assignment, since config holds none.
- `plumbing`: Carry 1's answers, each with its layout default:
  - tank coupling: separate, or parallel by a top and a bottom pipe;
  - heat-pump inlet: buffer bottom, or the bottom coupling pipe;
  - DHW heating: jacket, coil or combi.
- `estimate`: the model's own `max_electrical_power`, its nominal COP and `emitter_design_delta_t`, never re-derived.

Plumbing answers are stored in entry options by a new optional `plumbing` argument of `apply_topology`, validated server-side against the per-answer vocabulary. The card's setup tab edits them through the same call it already makes, at the card's `apply_topology` call site in `LayoutEditor`. R11-OWNER-TWO-TANK-COUPLING-COP reads the same stored options key, never a copy.

**P2: the process view** is a second mode of the setup tab: a `Setup | Process` switch above the existing diagram, with Setup the default. Data flow: `setup_topology.plant` + `hass.states` → `plantFlows()` (pure) → `plantGeometry()` (pure) → `plantSvg()`. Each stage is a top-level function the tests call without a DOM. That matters because `tests/dom_stub.mjs` returns a constant rect, so geometry must be asserted on the computed boxes and not on the DOM.

```
coordinator ──describe_setup(config)──▶ setup_topology.plant (static, recorder-excluded)
card: plant + hass.states ─▶ plantFlows ─▶ plantGeometry ─▶ plantSvg ─▶ setup tab, Process mode
          tag click ─▶ existing openPicker ─▶ assign_entity        plumbing panel ─▶ apply_topology{plumbing}
```

**Geometry rules.** No hand placement; stored `positions` stay the Setup mode's own.

- Columns, left to right, by flow rank: sources (outdoor, PV, heat pump, hybrid), then diverter, then stores, then mixing, then zones.
- Stores stack: DHW above the buffer, the wood tank below it.
- Tank ports sit on the tank's front, hot ports top and cold ports bottom.
- Supply pipes run in the upper lane of each channel and returns in the lower lane, orthogonally.
- A branch point is a junction dot. A crossing is bridged on the pipe drawn later.
- Labels and tag plates go in reserved bands, never in a pipe lane.
- On a phone the viewBox keeps its scale and the container pans; text never shrinks below the scale the desktop view uses.

**Flow model** (`plantFlows`, the only source of both the numbers and the animation):

- Each pipe's mass flow is labelled `measured`, `set`, `assumed` or `calculated` by precedence:
  - measured: a flow meter slot (`flow_meter_entity` on the heat-pump loop, `house_flow_meter_entity` on the house loop);
  - set: an integration command (`heat_pump_on` on `HeatPumpActionSensor`, the valve write, the plan's active DHW flag);
  - assumed: rated thermal output divided by cp·ΔT, with ΔT measured when supply and return are both mapped, else `emitter_design_delta_t`. A zone split follows `CONF_RADIATOR_POWER_FRACTION`, and the 4-way valve draws wood first;
  - calculated: the remainder by conservation, or a mixing ratio from three measured temperatures.
- The run state picks which loops flow: the served duty (`pump_mode.served_duty`) routes the diverter, defrost keeps the direction and cools the colour, an off pump or heat pump stops its loop.
- An unknown run state draws the loop static and labelled `unknown`. Nothing moves without flow.
- Mass is conserved at every junction and tank by construction: the solver assigns loop flows, then branches.
- Animation is a dash offset, its speed proportional to |ṁ| and clamped, its direction the sign. Under `prefers-reduced-motion` it is static chevrons, using the card's existing `_reducedMotion()`.
- Colour comes from the nearest mapped probe on the pipe's run, through a light and a dark temperature ramp (new `--hpo-temp-*` tokens in `cardStyleBlock`). No probe means neutral hatching, never an interpolated colour.

**Degrading.** An absent optional entity shows its tag plate empty ("not assigned"; for an admin it opens the picker), never a number. An inferred value carries its A or C label. A part the config omits is not drawn.

## 3. Alternatives, and why each lost

1. **Grow the existing `setupSvgHtml` diagram into the P&ID.** Lost: its geometry is a column layout under saved cosmetic `positions` plus the #403 tidy search, which has no ports or lanes, and the null control requires that output byte-identical.
2. **Geometry computed in Python.** Lost: label widths depend on the card's translated `STRINGS` and the browser font, and the card owns every other drawing.
3. **Flow model in the coordinator, published per cycle.** Lost: the coordinator orchestrates and does not compute (step 17), the per-cycle attribute would lag `hass.states`, and it would add recorder payload. The model reads only states the card already reads (`slotLive`).
4. **Packaging as a separate Lovelace card or integration.** Lost, so the recommendation is **in-card**:
   - **Who could use it:** a non-optimizer install has no `setup_topology` and would need a new configuration model, which makes it a new product.
   - **Coupling:** the view consumes `describe_setup`'s `plant`, the role slots, `assign_entity` and `apply_topology` editing, which would become a cross-repository API with its own versioning.
   - **Distribution:** HACS ships an integration and a frontend plugin as separate categories, and the card ships today inside the integration under `www/`, so a split adds a second install step and a release train.
   - **Tests:** `tests/card.mjs` and the D12 enumerator would not reach a second repository.
   - **Strings:** `STRINGS` holds all six languages in one file.
   - **Load cost:** the card is one hand-edited file with no build step. The renderer adds to it. If its size ever matters, a lazily loaded second file under `www/` keeps the in-integration packaging.
   - **What would change this:** demand from non-optimizer users, or a second integration publishing an equivalent plant description.

## 4. Sibling sites (commands)

- **Cells:** `python3 tools/audit/enumerate.py d12-cells | grep -E '^level (layout|combi_tank|emitter|two_zone_mode|mixing_valve_mode)='` × `enumerate.py d12-installs`. The P1 test enumerates the product itself; no hand list.
- **Readers of `describe_setup`:** `grep -rn 'describe_setup(' custom_components/`, which returns coordinator, `config_flow.py` and `render_text_summary`. All stay byte-identical because `plant` is additive.
- **Card readers of `setup_topology`:** `grep -n setup_topology custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`. Each is unchanged except `_setupPageHtml`, which gains the mode switch.
- **`POSITION_PLACES`:** unchanged; no new part is slot-homed (#546).
- **Bug classes over the seam** (`dev/audit/config/bugclasses.json`):
  - `N-untranslated-splice` and `N-copy-style`: every new string in all six languages;
  - `N-comment-style`;
  - the card-UI clipping class, through `node tests/card_browser.mjs`;
  - `P1`, on `_slot_extras`.

## 5. D12 matrix

Each row is expected drawing / flows. Null control for every row: the `plant`-less keys are byte-identical.

| axis level | drawing | flows |
|---|---|---|
| buffer: store (≥ `BUFFER_STORE_MIN_VOLUME`, throttling) | tank, four front ports | HP loop and house loop decoupled at the tank |
| buffer: small or absent (`system_water`) | header pipe, no tank | one loop, HP to house |
| secondary heat: none | no wood or room heat source | — |
| secondary heat: wood with separate tank (`two_tank_4way`) | wood tank → valve port B | wood-first draw, assumed unless three temperatures are measured |
| secondary heat: wood folded (other layouts) | wood tank → buffer | flows while `external_heat` is on |
| secondary heat: generic external heat | room_heat_source mark | no pipe flow |
| secondary heat: PV | panel, electrical line | none hydronic |
| secondary heat: hybrid | series source on the supply | the HP loop passes through it |
| mixing valve: throttling | 3-way, or 4-way on `two_tank_4way` | mix ratio C/A |
| mixing valve: absent (`no_valve`) | direct | — |
| DHW: none | no tank, no diverter | — |
| DHW: separate tank | diverter + tank coil | diverter follows duty |
| DHW: combi (each type) | buffer→DHW per type | potable side static (no draw signal) |
| DHW: wood coil | wood tank → DHW | static (potable) |
| emitters: floor, radiators | zone symbol by answer | assumed spread `emitter_design_delta_t` |
| zones: one, two | one or two zone branches + T | split by radiator fraction (A) or meters (M/C) |
| cooling: none, a circuit | cooling mark on the emitters | cooling run state reverses the ramp, same direction |
| control surface: on/off, set-point/curve, frequency, power | HP lamp only | `set` from `heat_pump_on`, and from frequency or power where mapped |
| each optional sensor present / absent | tag filled / empty | M where a meter exists, else A/C |
| `slab_shunt` (unselectable) | drawn from the catalog | flows as `valve_upper_direct_slab` plus a shunt |

**Not reached:**
- a masonry heater: no config key exists. `room_heat_source` takes it once R11-OUTSIDE-WOOD-MASONRY-HEATER adds one;
- potable draw: no draw signal exists.

## 6. Evidence plan

Each control is written failing first.

- **P1, in `tests/features.py`:**
  - a test over every enumerated cell and axis level asserting a distinct, complete `plant`: every configured part has a place, and every place has a pipe of an existing edge. Perturbation: drop the cooling part, and it goes red;
  - a null-control test: `edges`, `slots` and `render_text_summary` are byte-identical across all cells against the base, since `plant` is additive;
  - a plumbing test: change one answer, call `apply_topology`, and find the option and `plant` changed; without the service it goes red. An untouched entry keeps its options;
  - a fixture-generation step that writes the `plant` of every cell as JSON for P2, with a `--check` drift mode. The new file is classified in a measured closure (`tests/entities.py`).
- **P2, in `tests/card.mjs`:**
  - control (1), over every fixture cell: `plantGeometry` has no label box intersecting a pipe lane, no part box overlapping another, and the drawn edge set equal to the cell's `layout_edges`. Perturbation: shift one label onto a pipe;
  - control (2): `plantFlows` over every cell × run state (off, space, DHW, defrost, wood, cooling, unknown) sums to zero at each junction and tank. Perturbation: drop one segment's flow;
  - null controls: `setupSvgHtml` output is byte-identical in Setup mode, and a cell with no optional sensors has zero `measured` labels;
  - control (3), the reference install (`two_tank_4way` + wood coil + separate DHW with diverter + two zones): its `plantGeometry` and `plantFlows` output pinned as a JSON golden beside the card tests. It is config-derived, not a solver float, so not a claimed fixture. It uses the registry's synthetic values and copies nothing install-specific.
  - `tests/card_browser.mjs`: real-Chromium overlap on the reference cell and one phone width.
- **Mutation targets:**
  - the junction sum in `plantFlows`;
  - the lane-reservation check in `plantGeometry`;
  - the edge-membership filter;
  - the plumbing default function in `topology.py`.
- **Docs:** `README.md`, `docs/dashboard-card.md`, `docs/img/card/setup-dark.png` and `docs/img/card/setup-light.png`.

## 7. Hot files, serial position, carries

**Hot files and position.** The hot files are `topology.py` and the card. Both are shared with the predecessor, so this group runs serially after it. P1 starts from main once the predecessor merges. Overlap is admitted with R11-OPTIONS-FLOW-CONSOLIDATION, R11-AI-SETUP-ASSISTANT-P3 and R11-DOCS-TRUTH-AUDIT. No grader changes, so no p1/p2 split.

**Points that consume the predecessor's slots.** Each goes through one card lookup table keyed by slot key, so a slot change after the merge is a one-row delta:

| consumer | slot keys |
|---|---|
| colour | `heat_pump_supply_temp_entity`, `heat_pump_return_temp_entity`, `house_return_temp_entity` |
| flow | `flow_meter_entity`, `house_flow_meter_entity`, `heat_pump_thermal_power_entity` |
| run state | `heat_pump_duty_entity`, `space_circulation_pump_entity`, `vvc_pump_entity`, `mixing_valve_write_entity`, and the valve position feedback key if the predecessor adds one |
| tag plates | every slot's `place` |

**Carries.**
- Owed. Carry: R11-OWNER-TWO-TANK-COUPLING-COP. It reads the stored plumbing options key that P1 names, never a copy.
- Owed. Carry: R11-OUTSIDE-HYBRID-SOURCE. Its plumbing position is fixed as series on the supply; it changes only by that group's own answer.
- Owed. Carry: R11-OUTSIDE-WOOD-MASONRY-HEATER. Its config key maps to `room_heat_source`.
- Received: Carry 0 and Carry 1, both in P1.
