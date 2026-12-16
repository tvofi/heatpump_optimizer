# Design: R11-OWNER-SETUP-PROCESS-VIEW: the process view of the configured plant (re-cut 4)

Base `3efca419f5cf325ea99f6190ce0aa23aa48b92f3` (dispatch head; it is its own merge base with `origin/main`), code read there. Starts from the approved design `200aab2d1628ebaebf9aedc92adff010028306b7` and the owner prototype at `d34445d9a6` (ref `reference/r11-process-view-prototype`). This re-cut changes §2b (visual language), alternative 7, control (4) and the reviewer's check. It also answers the four fixer notes of verdict `4d36349c56`. The flow model (§2a), the `plant` contract (§2), the D12 matrix (§5), the evidence plan (§6, apart from (4)) and §7 are kept from 200aab2d. Card line numbers are now at the base. The fixer re-reads them at its merge base. The predecessor's status is unchanged from 200aab2d: R11-OWNER-TOPOLOGY-ROLE-SLOTS has no handoff head, and † rows stay provisional.

## 0. Answers: owner ruling 2026-12-16 ~22:38Z and verdict 4d36349c56

| item | answer | where |
|---|---|---|
| owner: "much closer to the prototype … SCADA-like plant overview … real valve symbols, real but stylized tanks, boilers, heat pump" | §2b is rewritten. The drawing takes the prototype's **layout and symbol set**: the column template, domed tanks with front ports, a boiler cabinet, an outdoor unit, P&ID valves, pump circles, emitters and tag plates. Colour, type, spacing, strokes and wording still come only from card tokens and `STRINGS`. The clauses "no pictorial equipment" and "plain setup box only" are dropped. | §2b, mock (§8) |
| owner: the ruling on the prototype's colours and voice still stands | No `TEMP_STOPS` colour, no prototype hex, no Swedish literal. Control (4) checks tokens and strings and allows the symbol library. | §2b, §6 (4) |
| note measured-overlay-motion | The dash on the **pipe body** marks an estimate, statically. The **flow overlay** is a separate dot train that moves on every pipe with \|ṁ\| ≥ 0.01, measured or estimated. A measured flow is therefore solid and moving. C2/(4) assert this. Perturbation: a static measured overlay goes red. | §2b motion, §6 |
| note buffer-absent-semantics | "absent" means nothing is configured, captioned "no buffer configured", never "no buffer". The quick setup's "no" leaves `DEFAULT_BUFFER_TANK_VOLUME` (35 L), so a fresh install reads **small**. P1-a carries that row. | §2, §5 |
| note svg-status-pill | The status pill is drawn inside the SVG from the tone token pairs (`--hpo-ok`/`-bg`, `--hpo-warn`/`-bg`, `--hpo-crit`/`-bg`, idle `--hpo-ink-2` on `--hpo-surface-2`, accent `--hpo-accent` on `--hpo-surface-2`), as a dot followed by a word. No new tone is added. | §2b |
| note ramp-contrast-samples | (4) samples the ramp at 11 points per theme, not only at its ends. | §6 (4) |

## 1. Scope and size

- **P1, plant vocabulary** (Carry 0). Owner: `custom_components/heatpump_optimizer/topology.py`, a pure function over config called from `describe_setup`. Size **M**. Carry 1 is received by R11-OWNER-TWO-TANK-COUPLING-COP.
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
card: plant + hass.states + slot table ─▶ flows ─▶ geometry ─▶ svg ─▶ setup tab, Process mode
tag click ─▶ existing openPicker ─▶ assign_entity      (plumbing editing: coupling group's P3, Setup mode)
```

Geometry derives from `plant`:
- columns by flow rank;
- DHW above the buffer, and the boiler beside the wood tank;
- supply in a channel's upper lane, return in its lower lane;
- labels in reserved bands;
- ports on tank fronts, Ts as junction dots, and crossings bridged.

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
- **Dropped from the prototype**: the 0.25 kg/s house loop, `upper_share` 0.6, 5 K, the near_full spill, the boiler loop from `rise`, burn detection from history, `SLOT_PATTERNS` and `fallback_entities`, and the `known ? … : true` defaults. No `plant` means no view.
- **Labels**: measured, set, assumed and calculated. `set` is used only for the commanded run state and for the valve position from `mixing_valve_write_entity`. A stopped loop is static. An unknown run state is static and labelled unknown. A pipe with no probe is not temperature-coloured (§2b). An absent optional entity shows the empty plate, never a number.

### 2b. Visual language: the prototype's plant drawing, in the card's tokens and voice

**Sources** (base SHA):
- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`:
  - `CARD_TOKENS` (:7579), `CARD_SCALE_TOKENS` (:7623) and `tokenDeclarations` (:7641);
  - `SERIES_DEFS` (:5007; `outdoor` :5099) and `SETUP_BADGE_GLYPH` (:5745);
  - `.status-pill` tones (:7779-7805), `.dlg-tabs` (:8286) and the `.setup-*` tiers (:8302-8395);
  - `_reducedMotion` (:5525) and the reduced-motion rule (:8079);
  - "a dashed promise and a solid measurement" (:14032);
  - `STRINGS` (:47).
- The prototype `process-view-prototype.js` at `d34445d9a6`, for **geometry and symbol shapes only**: `_mimic`, `LAYOUTS`, `vessel`, `pump`, the valve paths and the outdoor unit.

**Layout: the prototype's SCADA overview, generalised.** One wide canvas, read left to right in flow rank, with the prototype's columns:
1. the secondary source (boiler, or the external-heat mark);
2. the secondary store (wood tank);
3. the coupling and mixing column (4-way, or 3-way, valve between the tanks);
4. the primary store (buffer, or the header pair when it is absent);
5. heat pump and diverter: the outdoor unit below the stores, the diverter above it;
6. consumers on the right: emitters stacked by zone, the DHW tank below them.

Routing:
- the supply header runs along the top lane and the return header along the bottom lane;
- ports sit on tank fronts at top, mid and bottom;
- Ts are dots, and crossings are bridged with a surface-coloured halo;
- tag plates sit in reserved bands beside their part.

An absent column collapses, and the next one moves left. The geometry still derives from `plant` (§2): the prototype's hand-placed coordinates become the template's column widths and lane heights, never per-install placements. On a phone the same canvas pans, with no text shrink, as the brief orders.

**Symbol library** (new top-level PROCESS_SYMBOLS, one entry per part kind, unit-sized paths):
- **valves** in ISO 10628 / P&ID grammar:
  - 2-way bow-tie;
  - 3-way, as bow-tie plus a stem triangle, with ports labelled A, B and AB. It is *diverting* when one AB inlet feeds two outlets (the DHW diverter). It is *mixing* when two inlets meet one outlet (the 3-way shunt). Port roles come from `plant.ports`;
  - 4-way: four triangles meeting at the centre;
  - an actuator box "M" on a stem for a motorised valve.

  The open path's triangles take the `tone-ok` pair, and a closed one the neutral part style.
- **pump**: a circle with an inscribed triangle pointing in the flow direction. Running takes the `tone-ok` pair, stopped the neutral style.
- **tanks**: a vertical vessel with domed ends and front ports. The temperature is shown as horizontal strata clipped to the shell, each painted by the ramp at the height interpolated between probes. A probe-less tank is neutral. The DHW tank draws its variant:
  - jacket: an outer shell around an inner vessel;
  - internal coil: an accent coil at stroke 1.8, as `.setup-pipe.coil-pipe`;
  - combi: a vessel inside the buffer.

  The small buffer is short. The absent buffer is the header pair.
- **wood boiler**: a cabinet with a flue stub, a loading door and a fire door. While burning, the fire door takes `--hpo-heat`. No flame, no glow, no smoke, and nothing animated.
- **heat pump**: an outdoor-unit cabinet with a fan grille (three rings, three blades, static) and a small display plate showing the supply reading.
- **emitters**: a radiator is a panel with vertical fins; underfloor is a slab with a serpentine loop. The fins and loop are ramp-coloured from the supply and floor probes.
- **pv**: a panel grid. **cooling**: a fan-coil box. **external heat**: the `heat_source` badge glyph on a plain cabinet.
- **tag plate**: `--hpo-surface` fill with a `--hpo-divider` stroke 1 and `--hpo-radius-s`. Its caption is at 11 in `--hpo-ink-2`, and its value at 12/600 with tabular numerals. The label (measured, set, assumed or calculated) follows the value in the caption tier.
- **status pill (in SVG)**: a pill-radius rect in the tone's `-bg`, a 3.5 dot and a 12/500 word in the tone colour. The tones are the five `.status-pill` pairs, and nothing else.

`SETUP_BADGE_GLYPH` stays the setup page's vocabulary, and Setup mode is unchanged. The symbols are a second, separate set.

**Colour.** Only `--hpo-*` tokens, which `tokenDeclarations(darkMode)` switches on `hass.themes.darkMode`, never `prefers-color-scheme`. The process SVG sits in `.setup-svg > g`, so it gets the ink rule.
- **Equipment**: fill `--hpo-surface-2`, outline `--hpo-ink-2` at 1.5.
- **Temperature ramp**: linear sRGB between `--hpo-series-outdoor` at 10 °C and `--hpo-heat` at the plant's highest configured max temperature. It is computed in JS from `CARD_TOKENS` for the active theme. `color-mix(in srgb, var(--hpo-heat) p%, var(--hpo-series-outdoor))` is the same value, and either form passes (4). No `TEMP_STOPS` and no `--hpo-temp-*`.
- **A pipe without a probe**: the `.setup-pipe` style (`--hpo-text-2`, 1.5, opacity 0.55).
- **Run states**: the in-SVG pill. Running is `tone-ok`, stopped `tone-idle`, defrost or capacity-limited `tone-warn`, fault or offline `tone-crit`, and DHW charging `tone-accent`.

**Typography.** No font-family. The part title is 13/600, readings 12 tabular with values at 600, and captions 11. Chrome outside the SVG uses `--hpo-text-*` × `--hpo-type-scale`.

**Strokes and spacing.**
- Widths are the card's tiers: 1, 1.5, 1.8 and 3.5. A temperature pipe is 3.5. The overlay dot is 1.8.
- The halo is the one addition: 9, in `--hpo-surface`. It is only behind a bridge, and is drawn as background, not ink.
- Lanes and bands are multiples of `--hpo-space-1…5`. Radii are `--hpo-radius-s`/`-m`/pill.
- Dash patterns are the card's `2 2`, `3 3` and `4 3`, plus the overlay's dot train `0 9` (round caps). That pattern is new, because the moving carrier cannot be a dash once dash means estimate.

**Estimated and moving.** A pipe body whose ṁ is assumed or calculated is dashed `4 3`, keeping the card's "dashed promise, solid measurement". A measured or no-flow pipe body is solid. On every pipe with |ṁ| ≥ 0.01, measured or not, the overlay is a `--hpo-surface` dot train animated by `stroke-dashoffset` at 160·|ṁ| px/s, clamped to [7, 150]. Its direction follows the sign of ṁ. Nothing moves below 0.01 kg/s. Under `_reducedMotion()` and the :8079 rule the dots stay static. No other element moves: fan, pump, flames, glow and smoke are all static or absent.

**Wording.** Every visible string is `L(key)` in all six languages: sentence case for titles and buttons, lower case for in-drawing captions. Reused keys: `setup.not_configured`, `setup.assign` and `setup.buffer_too_small`. New keys:
- part titles: "Wood boiler", "Wood tank", "Buffer tank", "Heat pump", "Hot water tank", "Upper zone", "Lower zone", "mixing valve" and "diverter";
- port and caption words: "top", "bottom", "jacket", "cold in", "hot out", "supply" and "return";
- labels: "measured", "set", "assumed" and "calculated";
- states: "running", "stopped", "defrost", "fault" and "offline";
- captions: "no buffer configured", "no valve to store with" and "typical plumbing (not configured)".

No Swedish literal, and no place name or install value.

**Switch.** Setup | Process reuses `.dlg-tabs`/`.dlg-tab`.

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
5. **A stored DHW answer.** Lost: it would be a second copy of the combi and coil keys.
6. **This group owns the plumbing keys.** Lost: the coupling design is approved and is the keys' only computational reader.
7. **The prototype's palette and voice behind tokens** (`--hpo-temp-*` stops, its literals, its Swedish captions, flame and fan animation). Lost: the owner ruled out its colours and voice (21:17Z, standing at 22:38Z); they would add the card's first colour set outside `CARD_TOKENS` and its first decorative motion. Its **shapes** are taken (22:38Z).
8. **A buffer role from `buffer_is_store` alone.** Lost: it drew every no_valve buffer of 100 L or more as a pipe (verdict ebec17cb64, point 2).
9. **Plain setup boxes with badge glyphs** (re-cut 3). Lost: owner ruling 22:38Z, the plant must read as a SCADA overview with real symbols.

## 4. Sibling sites (commands)

- `python3 tools/audit/enumerate.py d12-cells` × `enumerate.py d12-installs`.
- `grep -rn 'describe_setup(' custom_components/`. Callers are unchanged, because the change is additive.
- `grep -n setup_topology custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`. Only `_setupPageHtml` gains the switch.
- `python3 -c "from custom_components.heatpump_optimizer.topology import ASSIGNABLE_KEYS; print(*ASSIGNABLE_KEYS, sep='\n')"`. Each key maps by §7a or §7c.
- `grep -n 'CONF_HEAT_METER_SEES_DHW' custom_components/heatpump_optimizer/*.py`. `plant.meter_leg` is its only new reader, and `flow_meter.py`'s `metered_run` keeps its own.
- The §2b token set: `grep -n '"--hpo-' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`. Control (4)'s allow-list is generated from `CARD_TOKENS` and `CARD_SCALE_TOKENS`, never typed.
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

Failing tests first.

**P1, in `tests/features.py`:**
- **P1-a**, over every enumerated cell and axis level: `plant` is distinct and complete. Every configured part has a place, every place a pipe of an existing edge, and every edge is in `layout_edges`.
  - Perturbation: drop the cooling part.
  - Buffer perturbation: map pass-through to absent, and the large-without-valve row goes red.
- **Null control**: the keys other than `plant` are byte-identical across cells.
- **Templates**: with the coupling keys absent, the template equals separate.
- **meter_leg** follows the flag. Perturbation: hard-code `a`.
- **Fixture export**: each cell's `plant` as JSON, with `--check`, classified in a measured closure.

**P2, in `tests/card.mjs`:**
- **C1**, over every fixture cell:
  - no label box meets a pipe, sampled every 3 units against boxes widened by 2;
  - no part box overlaps another;
  - the drawn edge set equals `layout_edges`.

  Perturbation: shift one label onto a pipe.
- **C2**: the flow model over every cell × run state (off, space, DHW, defrost, burning, cooling, unknown) sums to zero (to 1e-6) at every junction and tank. Perturbations:
  - drop one segment;
  - with a separate DHW tank, the flag off and DHW charging, the B leg must not be labelled measured. Ignoring `meter_leg` makes this red.
- **C2-s**: one present row and one absent row per §7a key, generated from the table. The meter rows run at both flag levels.
- **C3**, the reference install golden. It is `two_tank_4way` with wood, a separate DHW tank with diverter and wood coil, two zones (radiators upper, floor lower), tanks joined, and the inlet at the joining pipe.
  - **Hydraulics**: one assertion per hydraulics bullet of process-view-REFERENCE.md, as in re-cut 2.
  - **Flows**, on synthetic states only. Each scenario's expected values are written beside its inputs and computed by §2a's rules from the cell's `estimate` defaults. The scenarios: off, space heating with power only, DHW charging with power only, burning with HP on space, pump off, no wood, no DHW with one zone, and each meter scenario below.
  - **Prototype parity**, claimed only where a measurement bypasses every changed estimate:
    - **dhw_B_meter**: 24 L/min, `hot_water` duty, flag **on**. The common and B legs are 24·`WATER_KG_PER_L`/60 kg/s, measured. That equals the prototype's 0.4 kg/s to within the density factor, and the test states the tolerance as that factor.
    - **future_slots**: house flow meter 0.31 kg/s. The house loop is 0.31, measured.
  - Not claimed: `live` (install-specific), `valvepos_pump` (no position key), and every scenario that reads the 0.25/0.6/5 K/near_full/rise estimates.
  - The golden carries synthetic numbers only. It is config-derived, so it is not a claimed fixture.
- **(4) Token-and-voice check** (owner rulings of 21:17Z and 22:38Z), over every fixture cell's process SVG, in both themes, and over the process view's CSS:
  1. Every `fill`, `stroke`, `color` and `stop-color` must be one of:
     - `none` or `currentColor`;
     - `var(--hpo-…)` naming a key of `CARD_TOKENS` or `CARD_SCALE_TOKENS` (the allow-list is generated from them, never typed);
     - a ramp value equal to `ramp(t)` from the two named tokens for that theme;
     - `url(#…)` to a clip path.

     No other hex, rgb or hsl literal is allowed.
  2. Font sizes are 11, 12 or 13, or a `--hpo-text-*` token. Weights are 400, 500 or 600, and no `font-family` appears.
  3. Stroke widths are 1, 1.5, 1.8 or 3.5, and 9 only on .pv-halo. Dash arrays are `2 2`, `3 3` or `4 3`, and `0 9` only on .pv-flow.
  4. **Shapes are free.** Any path from PROCESS_SYMBOLS or `SETUP_BADGE_GLYPH` passes. The check reads paint and text, never geometry.
  5. Every visible text is `L(key)`, with the key present in all six languages.
  6. Motion: an `animation` occurs only on .pv-flow, and on every .pv-flow whose \|ṁ\| ≥ 0.01, measured included. It is absent below 0.01 and under reduced motion. No other `@keyframes` or `animation` occurs.
  7. Ramp contrast: 11 samples per theme reach the D4-criteria P2 non-text ratio of 3:1 against `--hpo-surface`.

  Perturbations, each turning (4) red:
  - a prototype `TEMP_STOPS` colour on one pipe;
  - a 2.5 stroke;
  - the literal "Värmepump";
  - a static overlay on a measured flowing pipe;
  - an animated fan.
- **Symbol presence**, the owner's "real symbols", in C1: every `mixing_valve` part renders the 3- or 4-way valve symbol for its kind, the diverter renders the 3-way, every pump renders a circle with a triangle, and every tank renders a domed vessel. Perturbation: render the 4-way as a plain box and the test goes red.
- **Null controls**: Setup mode's `setupSvgHtml` output is byte-identical, and a cell with no sensors has zero `measured` labels.
- **`tests/card_browser.mjs`**: real Chromium on the reference cell, desktop and phone width (panning, no text shrink), in both themes.

**Reviewer's check for the rulings**, without running anything. `git diff <merge-base>...<head> -- custom_components/heatpump_optimizer/www/` shows:
- no new `CARD_TOKENS` entry;
- no hex, rgb or hsl literal in the process-view functions or in PROCESS_SYMBOLS;
- no identifier `TEMP_STOPS`, and no flame, smoke or glow element;
- `@keyframes` only for .pv-flow.

Symbol paths (valves, tanks, boiler, outdoor unit, pump, emitters) are allowed. Then (4) runs green, and red under each perturbation.

**Mutation targets:**
- the junction sum;
- the lane-reservation check;
- the edge-membership filter;
- the template's read of the coupling keys;
- the buffer presence predicates;
- the `meter_leg` gate;
- the §7c default;
- measured-over-estimate precedence;
- the token allow-list in (4);
- the overlay's motion gate (\|ṁ\| ≥ 0.01, not the label);
- the valve-kind → symbol map (3-way vs 4-way, diverting vs mixing).

**Docs:** `README.md`, `docs/dashboard-card.md`, `docs/img/card/setup-dark.png` and `docs/img/card/setup-light.png`.

**Privacy:** no install-specific value from the prototype enters the tree. That covers entity ids, 47.97 kWh, 750 L, `house_ua_kw_k`, the BURN window and place names.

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
- Received: Carry 0 (P1). Carry 1 goes to R11-OWNER-TWO-TANK-COUPLING-COP.

## 8. Mock: a sample plant, light above, dark below

This is the reference cell's topology with synthetic values: `two_tank_4way`, wood, a separate DHW tank with a diverter, and two zones. The state is HP running on space heating and the boiler stopped. The literals are those of `CARD_TOKENS` and `SERIES_DEFS.outdoor`, in the two theme blocks only, as `tokenDeclarations` emits them. Everything else is `var(--hpo-…)` or a ramp `color-mix` of two tokens. The valve legs are calculated (dashed), and the supply, return and HP loop are measured (solid). Dots move on every flowing pipe and are static under reduced motion. To render, save the block as `.svg` and open it in a browser.

```svg
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 960 1060" width="960" height="1060" font-family="system-ui,sans-serif">
<style>
/* Theme blocks: the literals of CARD_TOKENS / SERIES_DEFS outdoor, as tokenDeclarations(darkMode) emits them. Nothing below names a colour. */
.light{--hpo-surface:#ffffff;--hpo-surface-2:#f7f9fb;--hpo-divider:#e0e0e0;--hpo-ink:#212121;--hpo-ink-2:#727272;--hpo-accent:#026aa8;--hpo-heat:#d2601f;--hpo-series-outdoor:#3b7dd8;--hpo-ok:#1c7350;--hpo-ok-bg:#e8f1ed;--hpo-warn:#8a5a00;--hpo-warn-bg:#fbf1de}
.dark{--hpo-surface:#1c1c1c;--hpo-surface-2:#242a30;--hpo-divider:#3a3a3a;--hpo-ink:#e1e1e1;--hpo-ink-2:#9b9b9b;--hpo-accent:#4fb3f0;--hpo-heat:#d2601f;--hpo-series-outdoor:#4b95e8;--hpo-ok:#1fad6b;--hpo-ok-bg:#1c3027;--hpo-warn:#e3b25a;--hpo-warn-bg:#352c1a}
.bg{fill:var(--hpo-surface)}
.eq{fill:var(--hpo-surface-2);stroke:var(--hpo-ink-2);stroke-width:1.5;stroke-linejoin:round}
.ln{fill:none;stroke:var(--hpo-ink-2);stroke-width:1.5;stroke-linecap:round}
.thin{fill:none;stroke:var(--hpo-ink-2);stroke-width:1}
.pipe{fill:none;stroke-width:3.5;stroke-linejoin:round;stroke-linecap:round}
.est{stroke-dasharray:4 3;stroke-linecap:butt}
.idle{stroke:var(--hpo-ink-2);stroke-width:1.5;opacity:.55}
.flow{fill:none;stroke:var(--hpo-surface);stroke-width:1.8;stroke-linecap:round;stroke-dasharray:0 9;animation:pv 1s linear infinite}
@keyframes pv{to{stroke-dashoffset:-9}}
@media (prefers-reduced-motion:reduce){.flow{animation:none}}
.halo{fill:none;stroke:var(--hpo-surface);stroke-width:9}
.tee{stroke:var(--hpo-surface);stroke-width:1.5}
.port{fill:var(--hpo-surface);stroke:var(--hpo-ink-2);stroke-width:1.5}
.vb{fill:var(--hpo-surface-2);stroke:var(--hpo-ink);stroke-width:1.5;stroke-linejoin:round}
.vb.open{fill:var(--hpo-ok-bg);stroke:var(--hpo-ok)}
.pb{fill:var(--hpo-surface-2);stroke:var(--hpo-ink-2);stroke-width:1.5}
.pb.run{fill:var(--hpo-ok-bg);stroke:var(--hpo-ok)}
.pt{fill:var(--hpo-ink-2)}.pt.run{fill:var(--hpo-ok)}
.plate{fill:var(--hpo-surface);stroke:var(--hpo-divider);stroke-width:1}
.t{font-size:13px;font-weight:600;fill:var(--hpo-ink)}
.r{font-size:12px;fill:var(--hpo-ink);font-variant-numeric:tabular-nums}.r b{font-weight:600}
.c{font-size:11px;fill:var(--hpo-ink-2)}
.pill-ok{fill:var(--hpo-ok-bg)}.pill-ok-t{fill:var(--hpo-ok);font-size:12px;font-weight:500}
.pill-idle{fill:var(--hpo-surface-2)}.pill-idle-t{fill:var(--hpo-ink-2);font-size:12px;font-weight:500}
.coil{fill:none;stroke:var(--hpo-accent);stroke-width:1.8;stroke-linecap:round}
/* temperature ramp: linear between --hpo-series-outdoor (10 °C) and --hpo-heat (plant max, 80 °C here) */
.T20{stroke:color-mix(in srgb,var(--hpo-heat) 14%,var(--hpo-series-outdoor))}.F20{fill:color-mix(in srgb,var(--hpo-heat) 14%,var(--hpo-series-outdoor))}
.T30{stroke:color-mix(in srgb,var(--hpo-heat) 29%,var(--hpo-series-outdoor))}.F30{fill:color-mix(in srgb,var(--hpo-heat) 29%,var(--hpo-series-outdoor))}
.T34{stroke:color-mix(in srgb,var(--hpo-heat) 34%,var(--hpo-series-outdoor))}.F34{fill:color-mix(in srgb,var(--hpo-heat) 34%,var(--hpo-series-outdoor))}
.T38{stroke:color-mix(in srgb,var(--hpo-heat) 40%,var(--hpo-series-outdoor))}.F38{fill:color-mix(in srgb,var(--hpo-heat) 40%,var(--hpo-series-outdoor))}
.T41{stroke:color-mix(in srgb,var(--hpo-heat) 44%,var(--hpo-series-outdoor))}.F41{fill:color-mix(in srgb,var(--hpo-heat) 44%,var(--hpo-series-outdoor))}
.T44{stroke:color-mix(in srgb,var(--hpo-heat) 49%,var(--hpo-series-outdoor))}.F44{fill:color-mix(in srgb,var(--hpo-heat) 49%,var(--hpo-series-outdoor))}
.T45{stroke:color-mix(in srgb,var(--hpo-heat) 50%,var(--hpo-series-outdoor))}.F45{fill:color-mix(in srgb,var(--hpo-heat) 50%,var(--hpo-series-outdoor))}
.T48{stroke:color-mix(in srgb,var(--hpo-heat) 54%,var(--hpo-series-outdoor))}.F48{fill:color-mix(in srgb,var(--hpo-heat) 54%,var(--hpo-series-outdoor))}
.T52{stroke:color-mix(in srgb,var(--hpo-heat) 60%,var(--hpo-series-outdoor))}.F52{fill:color-mix(in srgb,var(--hpo-heat) 60%,var(--hpo-series-outdoor))}
.T56{stroke:color-mix(in srgb,var(--hpo-heat) 66%,var(--hpo-series-outdoor))}.F56{fill:color-mix(in srgb,var(--hpo-heat) 66%,var(--hpo-series-outdoor))}
.T60{stroke:color-mix(in srgb,var(--hpo-heat) 71%,var(--hpo-series-outdoor))}.F60{fill:color-mix(in srgb,var(--hpo-heat) 71%,var(--hpo-series-outdoor))}
.T66{stroke:color-mix(in srgb,var(--hpo-heat) 80%,var(--hpo-series-outdoor))}.F66{fill:color-mix(in srgb,var(--hpo-heat) 80%,var(--hpo-series-outdoor))}
.shade{fill:var(--hpo-surface);opacity:.18}
.inner{fill:var(--hpo-surface);opacity:.82}
.fire{fill:var(--hpo-surface-2)}
</style>
<defs>
 <clipPath id="cw"><path d="M190 140 Q190 110 240 110 Q290 110 290 140 V370 Q290 400 240 400 Q190 400 190 370Z"/></clipPath>
 <clipPath id="cb"><path d="M400 140 Q400 110 450 110 Q500 110 500 140 V370 Q500 400 450 400 Q400 400 400 370Z"/></clipPath>
 <clipPath id="cd"><path d="M750 300 Q750 280 785 280 Q820 280 820 300 V410 Q820 430 785 430 Q750 430 750 410Z"/></clipPath>
 <!-- symbol library (pv-sym-*): P&ID grammar, strokes from the card tiers -->
 <symbol id="valve2" overflow="visible"><path class="vb" d="M-10-7 L0 0 L-10 7Z M10-7 L0 0 L10 7Z"/></symbol>
 <symbol id="pump" overflow="visible"><circle r="12" class="pb run"/><path class="pt run" d="M-5-7 L8 0 L-5 7Z"/></symbol>
 <symbol id="pumpoff" overflow="visible"><circle r="12" class="pb"/><path class="pt" d="M-5-7 L8 0 L-5 7Z"/></symbol>
 <g id="plant">
  <rect class="bg" width="960" height="520"/>
  <!-- ===== pipes ===== -->
  <!-- boiler loop (stopped: static, ramp by probe) -->
  <path class="pipe T60" d="M130 160 H190"/><path class="pipe T38" d="M190 370 H130"/>
  <!-- coupling top / bottom between tanks (calculated: dashed) -->
  <path class="pipe T60 est" d="M290 140 H400"/>
  <path class="pipe T30 est" d="M290 370 H400"/><path class="flow" d="M400 370 H290"/>
  <!-- valve draws: wood mid (calculated) and buffer mid (calculated) -->
  <path class="pipe T45 est" d="M290 255 H333"/><path class="flow" d="M290 255 H333" style="animation-duration:2.2s"/>
  <path class="pipe T38 est" d="M400 255 H357"/><path class="flow" d="M400 255 H357" style="animation-duration:1.4s"/>
  <!-- valve return leg from bottom coupling (calculated) -->
  <path class="pipe T30 est" d="M345 370 V267"/><path class="flow" d="M345 370 V267"/>
  <!-- supply riser and header (measured: solid) -->
  <path class="pipe T41" d="M345 243 V60 H780"/><path class="flow" d="M345 243 V60 H780" style="animation-duration:.5s"/>
  <path class="pipe T41" d="M780 60 V200 H800"/><path class="flow" d="M780 60 V200 H800" style="animation-duration:.9s"/>
  <path class="pipe T41" d="M780 80 H800"/>
  <!-- returns: emitters -> return header -> bottom coupling tee -->
  <path class="pipe T30" d="M930 80 H948 V490 H370 V370"/><path class="flow" d="M930 80 H948 V490 H370 V370" style="animation-duration:.5s"/>
  <path class="pipe T30" d="M930 225 H948"/>
  <!-- heat pump: inlet from buffer bottom, supply to diverter AB, A leg to buffer -->
  <path class="pipe T30" d="M500 370 H545 V415 H560"/><path class="flow" d="M500 370 H545 V415 H560" style="animation-duration:.6s"/>
  <path class="pipe T45" d="M620 360 V312"/><path class="flow" d="M620 360 V312" style="animation-duration:.6s"/>
  <path class="pipe T45" d="M608 300 H530 V200 H500"/><path class="flow" d="M608 300 H530 V200 H500" style="animation-duration:.6s"/>
  <!-- B leg to DHW jacket, and jacket return (no flow, no probe: setup-pipe style) -->
  <path class="pipe idle" d="M632 300 H740"/><path class="pipe idle" d="M740 420 H720 V490"/>
  <!-- potable: cold in, hot out (static) -->
  <path class="pipe T20" d="M890 420 H830"/><path class="pipe T60" d="M785 270 V252 H880"/>
  <!-- bridge: supply riser over top coupling; tees -->
  <path class="halo" d="M345 130 V150"/><path class="pipe T41" d="M345 128 V152"/>
  <circle class="tee F30" cx="345" cy="370" r="4.5"/><circle class="tee F30" cx="370" cy="370" r="4.5"/>
  <circle class="tee F41" cx="780" cy="60" r="4.5"/><circle class="tee F41" cx="780" cy="80" r="4.5"/>
  <circle class="tee F30" cx="948" cy="225" r="4.5"/><circle class="tee F30" cx="720" cy="490" r="4.5"/>
  <!-- ===== equipment ===== -->
  <!-- wood boiler: cabinet, flue, loading and fire doors; not burning -->
  <g><rect class="eq" x="62" y="104" width="16" height="36" rx="2"/>
   <rect class="eq" x="20" y="140" width="110" height="250" rx="6"/>
   <rect class="eq" x="34" y="160" width="82" height="70" rx="4"/>
   <rect class="eq" x="34" y="250" width="82" height="84" rx="4"/><rect class="fire" x="46" y="266" width="58" height="52" rx="3"/>
   <text class="t" x="20" y="92">Wood boiler</text>
   <rect class="pill-idle" x="20" y="400" width="74" height="22" rx="11"/><circle cx="32" cy="411" r="3.5" class="pt"/><text class="pill-idle-t" x="40" y="415">stopped</text></g>
  <use href="#pumpoff" x="160" y="160"/>
  <!-- wood tank, domed, ramp-filled, ports on the front -->
  <g><g clip-path="url(#cw)"><rect class="F66" x="190" y="110.0" width="100" height="41.9"/><rect class="F60" x="190" y="151.4" width="100" height="41.9"/><rect class="F56" x="190" y="192.9" width="100" height="41.9"/><rect class="F52" x="190" y="234.3" width="100" height="41.9"/><rect class="F48" x="190" y="275.7" width="100" height="41.9"/><rect class="F44" x="190" y="317.1" width="100" height="41.9"/><rect class="F38" x="190" y="358.6" width="100" height="41.9"/></g>
   <path class="eq" style="fill:none" d="M190 140 Q190 110 240 110 Q290 110 290 140 V370 Q290 400 240 400 Q190 400 190 370Z"/>
   <rect class="inner" x="205" y="160" width="70" height="44" rx="4"/><text class="r" x="240" y="178" text-anchor="middle"><tspan font-weight="600">66 °C</tspan></text><text class="c" x="240" y="195" text-anchor="middle">top</text>
   <rect class="inner" x="205" y="318" width="70" height="44" rx="4"/><text class="r" x="240" y="336" text-anchor="middle"><tspan font-weight="600">38 °C</tspan></text><text class="c" x="240" y="353" text-anchor="middle">bottom</text>
   <text class="t" x="190" y="100">Wood tank</text></g>
  <!-- buffer tank -->
  <g><g clip-path="url(#cb)"><rect class="F44" x="400" y="110.0" width="100" height="48.8"/><rect class="F44" x="400" y="158.3" width="100" height="48.8"/><rect class="F41" x="400" y="206.7" width="100" height="48.8"/><rect class="F38" x="400" y="255.0" width="100" height="48.8"/><rect class="F34" x="400" y="303.3" width="100" height="48.8"/><rect class="F30" x="400" y="351.7" width="100" height="48.8"/></g>
   <path class="eq" style="fill:none" d="M400 140 Q400 110 450 110 Q500 110 500 140 V370 Q500 400 450 400 Q400 400 400 370Z"/>
   <rect class="inner" x="415" y="234" width="70" height="44" rx="4"/><text class="r" x="450" y="252" text-anchor="middle"><tspan font-weight="600">43 °C</tspan></text><text class="c" x="450" y="269" text-anchor="middle">buffer</text>
   <text class="t" x="400" y="100">Buffer tank</text></g>
  <g class="ports"><circle class="port" cx="290" cy="140" r="3.5"/><circle class="port" cx="290" cy="255" r="3.5"/><circle class="port" cx="290" cy="370" r="3.5"/>
   <circle class="port" cx="400" cy="140" r="3.5"/><circle class="port" cx="400" cy="255" r="3.5"/><circle class="port" cx="400" cy="370" r="3.5"/>
   <circle class="port" cx="500" cy="200" r="3.5"/><circle class="port" cx="500" cy="370" r="3.5"/></g>
  <!-- 4-way mixing valve with actuator -->
  <g><path class="vb" d="M331 245 L345 255 L331 265Z M359 245 L345 255 L359 265Z M335 241 L345 255 L355 241Z M335 269 L345 255 L355 269Z"/>
   <path class="ln" d="M351 249 L366 232"/><rect class="eq" x="360" y="214" width="24" height="18" rx="3"/><text class="c" x="372" y="227" text-anchor="middle">M</text>
   <rect class="plate" x="300" y="16" width="112" height="34" rx="6"/><text class="c" x="308" y="29">mixing valve</text><text class="r" x="308" y="44"><tspan font-weight="600">42 %</tspan> <tspan class="c">set</tspan></text></g>
  <!-- circulation pump + supply plate -->
  <use href="#pump" x="600" y="60"/>
  <rect class="plate" x="556" y="80" width="150" height="34" rx="6"/><text class="c" x="564" y="93">supply · 0.31 kg/s</text><text class="r" x="564" y="108"><tspan font-weight="600">41.2 °C</tspan> <tspan class="c">measured</tspan></text>
  <!-- emitters -->
  <g><rect class="eq" x="800" y="40" width="130" height="64" rx="4"/>
   <path class="pipe T41" style="stroke-width:1.8" d="M812 48 V96 M826 48 V96 M840 48 V96 M854 48 V96 M868 48 V96 M882 48 V96 M896 48 V96 M910 48 V96"/>
   <text class="t" x="800" y="30">Upper zone · radiators</text>
   <text class="r" x="800" y="122">indoor <tspan font-weight="600">21.4 °C</tspan></text></g>
  <g><rect class="eq" x="800" y="170" width="130" height="64" rx="3"/>
   <path class="pipe T38" style="stroke-width:1.8" d="M800 200 H912 a6 6 0 0 0 0-12 H818 a6 6 0 0 1 0-12 H918 M912 200 a6 6 0 0 1 0 12 H818 a6 6 0 0 0 0 12 H930"/>
   <text class="t" x="800" y="160">Lower zone · floor</text></g>
  <!-- heat pump outdoor unit: cabinet, fan grille, blades -->
  <g><rect class="eq" x="560" y="360" width="140" height="100" rx="6"/>
   <circle class="eq" cx="610" cy="410" r="36"/><circle class="thin" cx="610" cy="410" r="26"/><circle class="thin" cx="610" cy="410" r="16"/>
   <path class="ln" d="M610 410 C604 392 618 384 624 392 Z M610 410 C628 410 632 424 622 428 Z M610 410 C598 424 586 418 590 410 Z"/>
   <rect class="eq" x="656" y="374" width="32" height="20" rx="3"/><text class="c" x="672" y="388" text-anchor="middle">45°</text>
   <text class="t" x="560" y="478">Heat pump</text>
   <rect class="pill-ok" x="560" y="486" width="74" height="22" rx="11"/><circle cx="572" cy="497" r="3.5" class="pt run"/><text class="pill-ok-t" x="580" y="501">running</text></g>
  <rect class="plate" x="790" y="446" width="120" height="34" rx="6"/><text class="c" x="798" y="459">power · supply/return</text><text class="r" x="798" y="474"><tspan font-weight="600">1.8 kW</tspan> · 45/38 °C</text>
  <!-- diverter: 3-way, A open (space), B closed -->
  <g><path class="vb open" d="M608 294 L620 300 L608 306Z"/><path class="vb" d="M632 294 L620 300 L632 306Z"/><path class="vb open" d="M614 312 L620 300 L626 312Z"/>
   <text class="c" x="598" y="292" text-anchor="end">A</text><text class="c" x="642" y="292">B</text>
   <text class="c" x="620" y="282" text-anchor="middle">diverter</text></g>
  <!-- DHW tank: jacket shell and inner vessel -->
  <g><path class="eq" d="M740 296 Q740 270 785 270 Q830 270 830 296 V414 Q830 440 785 440 Q740 440 740 414Z"/>
   <g clip-path="url(#cd)"><rect class="F52" x="750" y="280.0" width="70" height="38.0"/><rect class="F52" x="750" y="317.5" width="70" height="38.0"/><rect class="F48" x="750" y="355.0" width="70" height="38.0"/><rect class="F44" x="750" y="392.5" width="70" height="38.0"/></g>
   <rect class="inner" x="755" y="332" width="60" height="40" rx="4"/><text class="r" x="785" y="349" text-anchor="middle"><tspan font-weight="600">52 °C</tspan></text><text class="c" x="785" y="364" text-anchor="middle">hot water</text>
   <text class="t" x="842" y="300">Hot water tank</text><text class="c" x="842" y="316">jacket</text>
   <text class="c" x="892" y="424">cold in</text><text class="c" x="884" y="256">hot out</text></g>
  <circle class="port" cx="740" cy="300" r="3.5"/><circle class="port" cx="740" cy="420" r="3.5"/>
  <!-- outdoor plate and legend -->
  <rect class="plate" x="20" y="460" width="90" height="34" rx="6"/><text class="c" x="28" y="473">outdoor</text><text class="r" x="28" y="488"><tspan font-weight="600">−3.5 °C</tspan></text>
  <text class="c" x="130" y="506">solid = measured flow · dashed = estimated · dots move with flow</text>
 </g>
</defs>
<g class="light"><use href="#plant"/></g>
<g class="dark" transform="translate(0,540)"><use href="#plant"/></g>
</svg>
```
