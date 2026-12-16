# Design: R11-OWNER-SETUP-PROCESS-VIEW: the process view of the configured plant (re-cut 3)

Base `1d7240111eec75c1ff5afcf6fc5c25f37e8dbde2`, the design head this re-cut starts from. The code is read at `7c4763c024278bf0069601d5aa0c47791942471e`, the base's merge base with main. The predecessor R11-OWNER-TOPOLOGY-ROLE-SLOTS has no handoff head. Under the owner's decoupling ruling (2026-12-16 19:30Z) this note designs against its roster brief at `handoff/audit-r11-roster`, cross-checked against its unhanded WIP head `912cca6058`, whose rows are provisional (†, §7a). Reference: the owner's prototype and notes at owner commit `d34445d9a6`. Per the owner ruling of 2026-12-16 21:17Z, this note takes only the prototype's **flow model and part semantics**. Its visual language is replaced by §2b, derived from the card.

## 0. Answer to verdict ebec17cb64 (revise at 1d7240111e) and the owner ruling

| item | answer | where |
|---|---|---|
| 1. C3's flow golden cannot be recorded and contradicts §2 | C3's flows are pinned on synthetic states. Their expected values are computed from this note's own rules (§2a), written into the test beside each input. Prototype parity is claimed only where a measurement bypasses every changed estimate: **dhw_B_meter**, with `CONF_HEAT_METER_SEES_DHW` on, and **future_slots** on the house loop only. Each is listed with its value. `live` is dropped. `valvepos_pump` is dropped too: the base has no valve-position key. | §6 C3 |
| 2. A buffer drawn absent when it is configured | The vessel is drawn from configured volume and presence. `buffer_is_store` only labels it, and never removes the tank. Four predicates (absent, small, pass-through, store), four matrix rows. | §2 parts, §5 |
| 3. Where the flow meter sits | The part/port of `flow_meter_entity` and of `heat_pump_thermal_power_entity` is a function of `CONF_HEAT_METER_SEES_DHW`. Off, it is the A (space) leg past the diverter. On, it is the common HP leg. Outside that leg the value is not a measurement of the pipe. The flag gets a D12 row with both levels and a C2 perturbation. | §7a, §5, §6 |
| note hp-mdot-no-q | HP on, no meter, no Q: Q = `max_electrical_power`·`cop_nominal_floored`, the model's design power (`thermal_model.py`, `flow_target_for_indoor`). Then ṁ = Q/(cp·`emitter_design_delta_t_floored`), labelled assumed. With a power reading, the power reading replaces `max_electrical_power`. | §2a |
| note boiler-loop-mdot | While burning, the boiler loop takes the same design ṁ, labelled assumed. It is a closed loop wood_boiler↔wood_tank, so its value enters no other balance. | §2a |
| note design-heat-formula | The tree has no design-heat-demand function. The assumed house loop is the design power above over cp·`emitter_design_delta_t_floored`. | §2a |
| owner ruling 21:17Z | The "carried over (visual language)" list is deleted. §2b derives colours, type, icons, spacing, motion and wording from the card's tokens, setup-page rules and `STRINGS`. It names each source and gives a check that rejects anything else (control (4)). | §2b, §6 |

Verdicts 6c0067383e points 1–3 stay resolved, as ebec17cb64 recorded: the plumbing keys belong to R11-OWNER-TWO-TANK-COUPLING-COP, the DHW kind is derived, and §7a–c is unchanged in form.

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
    - **absent**: `CONF_BUFFER_TANK_VOLUME` is not in the options and `CONF_BUFFER_TANK_TEMP_ENTITY` is unset. A quick setup that answers "no buffer" writes no volume (`quick_setup.py`). It is drawn as a header pipe pair with the caption "no buffer configured". The `buffer_tank` edges map to the header.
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

### 2b. Visual language: derived from the card, never from the prototype

**Sources read.** All are at the code SHA above. Line numbers are re-read by the fixer at its merge base.
- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`:
  - `CARD_TOKENS` (:7483), `CARD_SCALE_TOKENS` (:7525), `tokenDeclarations` (:7545) and `cardStyleBlock` (:7567);
  - the setup-page rules `.setup-svg` … `.setup-value` (:8206-8292) and `.status-pill` with its tones (:7683-7709);
  - `.dlg-tabs`/`.dlg-tab` (:8190-8204);
  - `SETUP_BADGE_GLYPH` (:5649), `_reducedMotion` (:5429) and the reduced-motion rule (:7983);
  - `setupSvgHtml` (:6758) and `_setupPageHtml` (:19085);
  - `SERIES_DEFS` (:4911; `outdoor` :5003), and the chart's dash meaning, "a dashed promise and a solid measurement" (:13936-13947);
  - `STRINGS` (:47; the `setup.*` keys :673-791, `replay.measured`, `advisor.estimated`).
- `docs/dashboard-card.md` (:408, em sizing and the single font size).
- `dev/governance/dimensions/criteria/D4-criteria.md` (P2 contrast, P3 one look).

**Theme.** Light and dark come from `hass.themes.darkMode` through `tokenDeclarations`, never `prefers-color-scheme` (the card's own refusal, :18709). The process SVG sits in a `.setup-svg > g`, so it inherits the setup page's ink rule: `--hpo-ink`/`--hpo-ink-2` on `--hpo-surface-2`.

**Colour.** Only `--hpo-*` tokens, plus one derived ramp:
- **Parts**: the setup card primitive, `.setup-box` (`--hpo-surface-2` fill, `--hpo-divider` stroke 1). A tank is that box in tall proportion. Its temperature is an inner strip at the probe heights, painted by the ramp.
- **Temperature ramp**: a linear interpolation between exactly two existing tokens of the active theme. Cold is `--hpo-series-outdoor` (the card's temperature blue). Hot is `--hpo-heat`. The domain is 10 °C to the plant's highest configured max temperature. It is computed in JS from `CARD_TOKENS` for the current darkMode, and introduces no literal. The prototype's TEMP_STOPS and `--hpo-temp-*` are not built. Cooling needs no reversed ramp, because the colour follows the probe.
- **Pipe without a probe**: the `.setup-pipe` style (`--hpo-text-2`, stroke 1.5, opacity 0.55), the setup page's own uncoloured pipe.
- **Run state and alarms**: `.status-pill` tones, never lamps. `tone-ok` for running, `tone-idle` for stopped, `tone-warn` for defrost or capacity-limited, `tone-crit` for fault or offline, and `tone-accent` for DHW charging.

**Typography.** No font-family: the card inherits HA's. SVG text uses the setup tiers: part title 13/600 (`.setup-title`), readings 12 tabular-nums (`.setup-slot`) with value weight 600 (`.setup-value`), captions and flow labels 11 (`.setup-slot.lead`). Muted text is `--hpo-text-2`. Chrome outside the SVG is sized by `--hpo-text-*` × `--hpo-type-scale`.

**Icons.** Part identity is the `.type-badge` disc: 18 units, rim 1, glyph stroke 1.5 in `--hpo-accent`, round caps, no fill. Existing `SETUP_BADGE_GLYPH` keys are reused. Parts without one (pump, diverter, radiator, floor, pv, cooling) get new keys in the same grammar and the same map. The view adds no `ha-icon`, no mdi and no pictorial equipment: no fan, flames, flue, domed ends, sight glass or flanges.

**Spacing and strokes.**
- Lanes, label bands and gaps are multiples of `--hpo-space-1`…`5` (4/8/12/16/24) in SVG units.
- Stroke widths come only from the card's tiers: 1 (outline), 1.5 (icon and uncoloured pipe), 1.8 (coil) and 3.5 (the setup editor's pipe). A temperature-coloured pipe is 3.5.
- Radii: `--hpo-radius-s`/`-m` and pill.
- Dash patterns come only from the card's set: `2 2`, `3 3`, `4 3`. **Dashed means estimated**, as the chart already uses it (:13936). An assumed or calculated ṁ's flow overlay is dashed. A measured one is solid.

**Motion.** The card has no animation today: only 0.15 s and 120 ms transitions gated by `_reducedMotion`. The flow overlay is the one new motion, and the brief orders it:
- a linear `stroke-dashoffset` on the existing dash pattern, at 160·|ṁ| px/s clamped to [7, 150];
- direction by sign;
- none below 0.01 kg/s;
- with reduced motion (`_reducedMotion()` and the :7983 rule), the same dashes, static.

Nothing else moves.

**Wording** (`STRINGS`, six languages, the card's voice):
- buttons and switch labels in sentence case ("Setup", "Process");
- in-diagram captions lower-case and terse, like `setup.not_configured`;
- the empty plate reuses `setup.not_configured` ("not configured"), and the admin action reuses `setup.assign` ("Assign");
- the small buffer reuses `setup.buffer_too_small`;
- new keys for the labels: "measured" (as `replay.measured`, lower-cased), "set", "assumed", "calculated", "no buffer configured", "no valve to store with" and "typical plumbing (not configured)";
- no Swedish literal or place name from the prototype.

**Switch.** Setup | Process reuses the `.dlg-tabs`/`.dlg-tab` tablist pattern: role tablist, `.active`, and the focus-visible ring. It does not add a segmented control.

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
7. **The prototype's visual language behind tokens** (`--hpo-temp-*` stops, pictorial equipment). Lost: the owner ruled it out on 2026-12-16. It would also add the card's first colour set that is not in `CARD_TOKENS`, and its first decorative animation.
8. **A buffer role from `buffer_is_store` alone.** Lost: it drew every no_valve buffer of 100 L or more as a pipe (verdict ebec17cb64, point 2).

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
| buffer small (< `BUFFER_STORE_MIN_VOLUME`, or probe only) | short vessel, `setup.buffer_too_small` | one loop through the vessel | P1-a, C2 |
| buffer large, no throttling valve | full vessel, "no valve to store with" | one loop through the vessel (pass-through) | P1-a, C2 |
| buffer store (`buffer_is_store`) | full vessel | decoupled at the tank, sum zero | P1-a, C2 |
| two_tank_4way × joined/separate × inlet | template §2 | conservation at each T | P1-a, C2, C3 |
| secondary: none / wood + tank / wood folded / generic external / PV / hybrid | none / boiler + tank + 4-way / chain into buffer / heat mark / pv part / series part | — / wood first, boiler loop assumed / while burning / none / none / HP loop through it | P1-a, C2 |
| mixing valve throttling / absent | 3- or 4-way / direct | f calculated, position `set` / — | C2 |
| DHW none / separate + diverter / combi × 4 types / wood coil | — / diverter + tank / buffer→dhw per type / preheat coil | — / diverter follows duty / potable static / potable static | P1-a, C2 |
| `CONF_HEAT_METER_SEES_DHW` off / on (with a separate DHW tank) | meter plate on the A leg / on the common leg | DHW charging: off → A leg measured ≈ 0, B and common assumed or calculated; on → common and B measured | C2, C2-s |
| control surface on/off, set-point/curve, power, frequency | pill only | run state from switch or power; frequency from `compressor_freq_sensor` once the predecessor publishes it, otherwise **unreached** | C2 |
| emitters floor / radiators; zones one / two | badge by `zone_emitters`; one or two branches + T | split by `CONF_RADIATOR_POWER_FRACTION` (assumed), or meters | C1, C2 |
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
- **(4) Visual-language check**, the owner ruling's control. Over every fixture cell's process SVG and the process view's CSS rules:
  1. every `fill`, `stroke`, `color` and `stop-color` is `none`, `currentColor`, `var(--hpo-…)` naming a key of `CARD_TOKENS` or `CARD_SCALE_TOKENS`, or a ramp value equal to the ramp function of the two named tokens for that theme. No other hex, rgb or hsl literal is allowed;
  2. every font-size is in {11, 12, 13} or a `--hpo-text-*` token. Weights are in {400, 500, 600}, and no `font-family` appears;
  3. stroke widths are in {1, 1.5, 1.8, 3.5}, and dash arrays in {`2 2`, `3 3`, `4 3`};
  4. every glyph is a `SETUP_BADGE_GLYPH` key;
  5. every visible text is `L(key)` with the key present in all six languages;
  6. motion exists only on overlays with |ṁ| ≥ 0.01, and none under reduced motion. No `@keyframes` or `animation` outside the flow overlay.

  Perturbations: a prototype TEMP_STOPS colour in one pipe, a 2.5 stroke, and a literal "Värmepump" each turn it red. It runs in both themes, and the ramp endpoints meet D4-criteria P2's non-text contrast against `--hpo-surface`.
- **Null controls**: Setup mode's `setupSvgHtml` output is byte-identical, and a cell with no sensors has zero `measured` labels.
- **`tests/card_browser.mjs`**: real Chromium on the reference cell, desktop and phone width (panning, no text shrink), in both themes.

**Reviewer's check for the ruling**, without running anything: `git diff <merge-base>...<head> -- custom_components/heatpump_optimizer/www/` shows these three things:
- no new `CARD_TOKENS` entry;
- no hex literal in the process-view functions;
- no identifier among TEMP_STOPS, flame, fan, flue or sight-glass.

New `SETUP_BADGE_GLYPH` keys are allowed. Then control (4) runs green, and goes red under its perturbations.

**Mutation targets:**
- the junction sum;
- the lane-reservation check;
- the edge-membership filter;
- the template's read of the coupling keys;
- the buffer presence predicates;
- the `meter_leg` gate;
- the §7c default;
- measured-over-estimate precedence;
- the token allow-list in (4).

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
