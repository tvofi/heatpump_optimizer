# D12 survey: implemented features that hold only for a subset of installs

Owner order, 2026-12-04, verbatim: "have a seat investigete whether any other
already implemented features are not generalized for all setups, and recommend
any designers needed".

- Baseline: `origin/main` at `9425e7af4f2d80f4562c9d073818686b22ab1eed`.
- Roster read: `handoff/audit-r11-roster`, `dev/programme/rosters/wave-r11-groups.json`
  (198 groups). A group's merge state was taken from merge-commit branch names on
  `origin/main` since 2026-11-10. By that rule 158 are merged and 40 are open.
- Designs read: the `design/*` refs listed by `git ls-remote origin 'refs/heads/design/*'`.
  `R11-OUTSIDE-HYBRID-SOURCE`, `R11-OUTSIDE-COP-SOURCE` and `R11-OWNER-FLOW-METER-HEAT`
  have no design ref yet.
- Harness: `dev/audit/rounds/round11/D12-survey/wood_hp_tank_level.py`. Run it from the
  repo root with `PYTHONPATH=tests/hastub:.`.
- Evidence labels: **MEASURED** means a committed harness produced the number. **READ**
  means a code path was read and traced to its guard. It was not executed.

This is a survey, not a D12 finder round. It did not drive setup plus one coordinator
cycle per `enumerate.py d12-cells` cell, the way D12's method step 2 asks. The
"Coverage" section states what was reached and what was not.

## Combination axes used

These come from D12 and from `const.py` / `config_flow.py`:

| Axis | Levels |
|---|---|
| Buffer | modelled store (`buffer_is_store`); small or absent. There is no "no buffer" toggle: `CONF_BUFFER_TANK_VOLUME` is bounded 10–1500 L, default 35 L (`config_flow.py:1809`, `const.py:1434`), so a buffer-less plant is modelled as 35 L of loop water. |
| Secondary heat | none; wood (separate tank, 4-way valve, two-tank model); wood coil in DHW; generic external heat (the options page offers it only inside the wood block, `config_flow.py:1822-1823`); PV. Gas, district heating and pellet as a priced second source do not exist yet; that is the open request `R11-OUTSIDE-HYBRID-SOURCE`. |
| Mixing valve | throttling mode; non-throttling or absent |
| DHW | none; separate tank with diverter; combi store; wood coil |
| Control surface | on/off switch; space set-point or heat-curve displace or ECL110; frequency; power (`CONF_FREQ_CONTROL_MODE`, `CONF_PUMP_DUTY_MODE`, `CONF_SPACE_SETPOINT_UNIT`) |
| Optional sensors | flow meter; power or energy meter; heat meter or thermal power; supply and return probes; buffer probe; wood probes (top, bottom); valve outlet; outdoor; indoor and room |
| Emitters | underfloor; radiators |
| Zones | one; two |
| Cooling | none (`CONF_NO_COOLING_CIRCUIT`); cooling circuit |

## Gaps (real, not covered)

### G1. Wood detector: the cold side of the mix is fabricated when no buffer probe is mapped (MEASURED)

- **Feature:** external (wood) heat detector, free-heat estimate and the published
  wood-energy-left figure.
- **Where:**
  - `custom_components/heatpump_optimizer/coordinator.py:5166` passes
    `hp_tank_temp=ctx._current_state.buffer_tank_temperature` unconditionally. Its own
    comment at `:5149-5151` says "`hp_tank_temp` is a level, so it keeps the estimate".
  - `external_heat.py:349-376` then uses that value as the measured cold side:
    `denom = obs.wood_top - obs.hp_tank_temp` and
    `fraction = (obs.outlet_temp - obs.hp_tank_temp) / denom`.
- **Hard-coded assumption:** a buffer probe always backs `buffer_tank_temperature`.
  - The detector's own contract (`external_heat.py:335-339`) says the figure is "zero when
    any needed sensor is missing".
  - Without `CONF_BUFFER_TANK_TEMP_ENTITY`, the state field holds the plan's open-loop
    seed (`coordinator.py:2534-2559`, `tank_levels` / `_open_loop_plan_value`), or the
    `ThermalState` default of 40.0 °C (`thermal_model.py:2015`) before any plan exists.
- **Where it misbehaves:** wood furnace with the valve-outlet and wood-top probes mapped,
  but no buffer probe (buffer absent or unprobed). The free heat handed to the optimizer
  and the published `wood_energy_kwh` follow a modelled or default number.
  - The free heat is the solve's free thermal input. A larger value means the plan holds
    the pump back more.
- **Evidence (MEASURED):** `wood_hp_tank_level.py` drives
  `external_heat:ExternalHeatDetector.update` with one active-fire observation: outlet
  50 °C, wood top 75 °C, wood bottom 55 °C, 6 kW space demand.

  | Arm | `hp_tank_temp` | Free heat (kW) | Displacement | `wood_energy_kwh` |
  |---|---|---|---|---|
  | probe | 45.0 | 1.000 | 0.167 | 10.44 |
  | absent | None (the contract) | 0.000 | 0.000 | None |
  | default | 40.0 | 1.714 | 0.286 | 13.34 |
  | open-loop seed | 30.0 | 2.667 | 0.444 | 19.14 |

  Perturbation: passing `None` without a probe zeroes the figure, as the "absent" arm shows.
- **Null control:** correct whenever a buffer probe is mapped, which includes the owner's
  install. It is also inert with no wood furnace, because the detector is gated by
  `wood_furnace_on` and `external_heat_detection_enabled` (`coordinator.py:5019`).
- **Severity:** wrong action or cost. The free heat enters the solve. The published
  wood-energy figure is also wrong.
- **Roster or design cover:** none found. `R11-OUTSIDE-HYBRID-SOURCE` edits
  `external_heat.py` for a priced source, not this input. No brief names `hp_tank_temp`
  (checked by grepping every roster brief).
- **Route:** direct fixer, size S. The harness's "default" arm is the failing test.
  - Pass the level only when the buffer probe reads ok, or when the two-tank model owns
    that state.
  - Otherwise pass `None`, matching the contract.

### G2. Tank standing loss is taken against a fixed 20 °C room for every tank (READ)

- **Feature:** DHW, buffer and wood tank standing-loss physics, and the learners that fit
  tank cooling.
- **Where:**
  - `thermal_model.py:132-136` sets
    `TANK_ROOM_AMBIENT_TEMP: float = DHW_COOLING_REFERENCE_AMBIENT_TEMP` (20.0,
    `const.py:1474`). The comment reads "they are assumed to stand indoors".
  - It is used at 27 sites by `grep -n TANK_ROOM_AMBIENT_TEMP custom_components/heatpump_optimizer/*.py`,
    among them `dhw_planner.py:440,941,1884` and `dhw_learning.py:486,556-557`.
- **Hard-coded assumption:** every tank stands in a heated room at 20 °C. There is no
  option or entity for the plant-room temperature.
- **Where it misbehaves:** a DHW or buffer tank in an unheated cellar, garage or outbuilding,
  or an outdoor buffer. The learned DHW cooling rate and the planned standby loss are
  fitted against the wrong ambient.
  - Read-only arithmetic, not executed: a 55 °C tank in a 10 °C room has a 45 K driving
    difference against the 35 K the model assumes.
- **Null control:** correct for tanks indoors at about 20 °C, the owner's case.
- **Severity:** wrong learned value. It also prices standby on the planner's side.
- **Cover:** none found.
- **Route:** design. See `R11-D12-tank-ambient` below.

### G3. Wood tank with only a top probe: fixed 5 K bulk offset (READ)

- **Where:** `external_heat.py:40-55`, where `wood_mean_temperature` returns `top - 5.0`.
  It feeds `wood_energy_kwh` and the two-tank model's initial state, per the docstring.
- **Assumption:** a top probe reads 5 K above the bulk, whatever the tank size, its
  stratification or the fire's phase.
- **Where it misbehaves:** a wood install with only `CONF_WOOD_TANK_TOP_ENTITY` mapped.
  - Energy left is misstated by (true offset − 5 K) × volume × c_w.
  - Example: on a 1000 L tank, a 2 K error is about 2.3 kWh.
- **Null control:** exact with both probes mapped (`external_heat.py:50-51`).
- **Severity:** degraded. A published estimate and the two-tank seed.
- **Cover:** none.
- **Route:** fold into `R11-D12-wood-plant` below. There is no precise failing test without
  a stratification rule.

### G4. System identification books delivered heat as commanded electric × model COP, never a measured heat source (READ)

- **Where:** `sysid.py:2121-2145`:
  `self.samples[-1].power_kw = max(plan_power_kw, 0.0) * thermal_cop` and
  `self._step_power * thermal_cop`.
  - `sysid.py` reads no heat meter, thermal power or flow-derived heat:
    `grep -n 'heat_meter\|thermal_power\|measured_heat' sysid.py` finds none.
- **Assumption:** delivered heat equals commanded electric power times the modelled COP,
  on every install.
- **Where it misbehaves:** installs with `CONF_HEAT_ENERGY_ENTITY` or
  `CONF_THERMAL_POWER_ENTITY` (or a flow meter with supply and return probes). The
  identified UA and C carry the COP model's error, although a measured heat source exists.
- **Null control:** installs with no heat measurement, where the estimate is the only
  input. The accuracy side already labels metered against estimated heat
  (`accuracy.py:808-879`).
- **Severity:** wrong learned value.
- **Cover:** partly, by `R11-OWNER-FLOW-METER-HEAT` (open, L, design first). Its brief
  ranks measured heat above estimates for the learners and asks, in item (d), about
  heat-loss identification. It does not name `sysid.py`.
- **Route:** finding propagation into that group's design brief, per
  `finding-propagation.md`. Add `sysid.py` to its sibling sites and its matrix. Not a new
  designer.

### G5. Standby against running threshold fixed at 0.25 kW for every pump outside the flow-set-point path (READ)

- **Where:** `draw_range.py:45-46` sets `RUNNING_FLOOR_KW = 0.25`. It is used at
  `draw_range.py:250,736,752,807,1001`.
  - The learned idle floor (`IDLE_MARGIN`, `draw_range.py:84-92,747-752`) applies only to
    installs commanded through a flow set-point.
  - The file's comment at `:85-86` states that idle draw on some pumps sits above the floor.
- **Assumption:** a metered standby, circulation and controller draw is at most 0.25 kW.
- **Where it misbehaves:** an on/off switch or frequency-controlled pump whose meter also
  sees circulation pumps, a crankcase heater or a controller above 0.25 kW. Idle is
  classified as running, and run/stop counts and the draw-range learners take standby as
  a run.
- **Null control:** pumps whose idle draw is under 0.25 kW, and installs on the
  flow-set-point path.
- **Severity:** wrong learned value.
- **Cover:** partly. `R11-OUTSIDE-HONEST-METERED-FLOOR` is merged.
  `R11-OUTSIDE-START-APPROACH` is open, L, design first, and places a learned approach
  term beside `draw_range.py`.
- **Route:** finding propagation into the `R11-OUTSIDE-START-APPROACH` design brief. Add
  the idle-floor rule for every control surface to its matrix. Not a new designer.

### G6. The card's setup diagram draws a "Buffer tank (35 L)" box on a buffer-less install (READ)

- **Where:**
  - `www/heatpump-optimizer-card.js:4465-4476` draws the box unconditionally from
    `topo.buffer || {}`.
  - `topology.py:707-711` always publishes `buffer.volume_l`.
  - `topology.py:521` always draws the `("heat_pump", "buffer_tank")` edge.
- **Assumption:** every plant has a buffer tank.
- **Where it misbehaves:** a plant with no buffer, which the model represents as 35 L of
  loop water. The card shows a box titled as a buffer tank, captioned "too small to store"
  with a valve, or with the no-valve caption without one.
- **Null control:** buffer installs. The wood, DHW and lower-zone boxes are already gated
  (`card.js:4456-4464,4487-4495`).
- **Severity:** cosmetic.
- **Cover:** `R11-SEAM-card` is merged and does not address this.
- **Route:** direct fixer, size S. When `buffer.is_store` is false, label the box by the
  modelled role ("system water") instead of a tank title. The card tests in
  `tests/card.mjs` give the failing test.

Severity count over G1–G6: wrong action or cost 1 (G1); wrong learned value 3 (G2, G4, G5);
degraded or unavailable 1 (G3); cosmetic 1 (G6). Two of the six (G4, G5) are partly covered
and routed by propagation.

## Candidates already covered by an open group (no new work)

- **Generic external heat is inferred as wood.**
  - `wood_fuel.py:75-86`: `wood_furnace_inferred` returns true on `CONF_EXTERNAL_HEAT_*`.
  - The ledger's "saving includes wood" (`wood_fuel.py:95-104`) then applies to a
    non-wood source.
  - The options flow offers the external-heat rows only inside the wood block
    (`config_flow.py:1822-1823`), so a non-wood second source has no slot of its own.
  - Covered by `R11-OUTSIDE-HYBRID-SOURCE` (open, XL, design first, no design ref) and
    `R11-OWNER-WOOD-COST-SAVING` (open, L). The matrix of the hybrid design must include
    "external heat that is not wood" against `wood_furnace_inferred`.
- **Combi baseline standby.** `dhw_planner.py:439-441` books `dhw_store` standby in
  `_baseline_dhw_economics` on a combi store. Covered by `R11-SEAM-combi-split` (open, L),
  whose brief names `_baseline_dhw_economics`.
- **Flow meter read only without a power or frequency signal.** `flow_meter.py:47-80`.
  Covered by `R11-OWNER-FLOW-METER-HEAT` items (a) and (e).

## Leads (not verified far enough to count)

- **L1. Wood mix law against wood layouts.** `external_heat.py:368-372` computes
  displacement as `(outlet − hp_tank) / (wood_top − hp_tank)`. This is a two-tank mix
  through one valve, the 4-way layout.
  - Not checked: whether `CONF_TOPOLOGY_LAYOUT` admits a wood boiler feeding the heat
    pump's own buffer (a single store), or a 3-way valve, and what this law returns there.
  - Owner seat: `R11-D12-wood-plant` below.
- **L2. Two-zone stored energy reads the buffer node with no buffer-presence check.**
  `optimizer.py:6285-6287,6506-6510`. Under two-zone the buffer's thermal mass enters
  stored energy whatever the volume. Not traced to see whether the 35 L floor neutralises
  it.
- **L3. Outdoor reading of 0.0 °C on a missing swap input.** `diagnosis.py:59`
  (`float(inputs.get("outdoor_temp") or 0.0)`). The caller was not traced.

## Non-findings (checked, guarded)

- Quick setup writes `QUICK_SETUP_BUFFER_VOLUME` and the wood volume only on a "yes"
  answer (`quick_setup.py:224-229`). The DHW default `True` (`quick_setup.py:106`) is an
  answered question.
- Buffer, lower-floor and floor-return sensors are off without their probe
  (`_ConfiguredInputMixin`, `sensor.py:1139,1168,1225`).
- The buffer cooling learner skips throttling-valve plants, heated intervals and frozen
  intervals (`coordinator.py:5520-5535`). It runs only with a buffer probe
  (`coordinator.py:6659`).
- Wood physics is gated by `two_tank` and `wood_temp is not None`
  (`thermal_model.py:2523-2548,3936,4587-4589`).
- `flow_meter.py:64-76` returns None with no flow key. `flow_lift.py:86-87` returns None on
  a failed read.
- Cooling writes check `no_cooling_circuit` (`supply_hold.py:203-221,249`).
- Control surface paths:
  - `quiet_windows.py:198-210,407-455`, `running_signal.py`, `pump_arbiter.py:657-667,1714-1718,2020-2028`,
    `pump_signals.py:408-425` and `duty_ledger.py:72-80` are None-safe with power,
    frequency, defrost, fault and booster absent.
  - `setpoint_check.py:162-187` is unit-aware.
- DHW:
  - `boost.py` gates on `has_hot_water()`.
  - `heat_energy.py:586-596,651-668` gates the hot-water bridge on `sees_dhw`.
  - `dhw_planner.py:812` has no coil term without `dhw_coil_active`.
  - `combi_tank_active` requires a store and no coil (`thermal_model.py:316-320`).
- The DHW inlet of 10 °C with zero seasonal amplitude is a default with options
  (`CONF_DHW_INLET_TEMP`, `CONF_DHW_INLET_SEASONAL_AMPLITUDE`, `CONF_DHW_INLET_ENTITY`). It
  is not a hard-coded assumption.
- The frost hold latches on with no outdoor reading (`frost_hold.py:105-107`). This is the
  documented, protective direction.
- The coordinator's DHW, lower-floor, valve and heat-meter paths are config-gated
  (`coordinator.py:696,957,1130,4308-4479,5743-5830,6506-6509,6654,7504`).

## Coverage (the denominator)

- **Enumerator:** `ls custom_components/heatpump_optimizer/*.py` gives 123 entries in the
  package, 107 of them `.py`, plus the card. The axis enumerator is
  `python3 tools/audit/enumerate.py d12-cells` (207 lines, every one `not run`; this survey
  ran no cell).
- **Examined** (keyword-led reads of the sites that name a plant part, not full reads):
  - topology, mixing_valve, flow_meter, flow_lift, supply_hold, thermal_model (buffer,
    wood, valve and tank sections)
  - pump_arbiter, pump_mode, quiet_windows, running_signal, pump_signals, duty_ledger,
    frost_hold, setpoint_check, wear
  - dhw_planner, dhw_learning, dhw_start, draw_range, heat_energy, boost, legionella
  - wood_fuel, external_heat, pv, battery, ledger (wood rows)
  - sysid, accuracy, fabric_learning, learning_freeze, diagnosis
  - coordinator (about 25 of 337 keyword regions), quick_setup, modbus_prefill, sensor
    (1130-1250), the card's setup diagram
- **Not reached:**
  - optimizer.py, apart from two sites
  - config_flow.py, apart from the field table
  - climate.py, binary_sensor.py, switch.py, button.py, diagnostics.py, device_prefill.py
  - whatif.py, price_tiles.py, narrative.py, away.py, presets.py, manual_plan.py,
    comfort_band.py, comfort_floor.py
  - rooms.py, room_history.py, room_record.py, comfort_learning.py, curve_learning.py,
    heat_curve.py, circulation.py, flow_limit.py, flow_anchor.py, slab_seed.py
  - dhw_schedule.py, dhw_draws.py, dhw_charges.py, disinfection.py
  - duty_switch.py, duty_legs.py, defrost.py, off_restore.py, freq_control.py,
    early_cutoff.py, silent_mode.py, power_guard.py, fault_hold.py, runs.py
  - the rest of the card
- **Axes not reached as axes:**
  - control surface (on/off, set-point, frequency, power) inside the optimizer's plan shape
  - radiators against underfloor time constants
  - cooling beyond supply_hold
  - several room sensors against one indoor sensor
- **Recommendation:** a second survey seat over the not-reached list, or a D12 finder
  round driving the 207 `d12-cells` levels through `tests/entities.py` `collect` and one
  coordinator cycle each. This is not a designer.

## Recommended design groups (uncovered gaps, grouped by owning seam)

1. **`R11-D12-tank-ambient`, size M, design first.**
   - Seam: plant model, tank standing loss (`thermal_model.py` owns `TANK_ROOM_AMBIENT_TEMP`).
     Callers: `dhw_planner.py`, `dhw_learning.py`, `fabric_learning.py`, `coordinator.py`,
     with the option row in `config_flow.py` and `const.py`.
   - Why a design: no precise failing test exists until the slot's semantics are decided.
     - Is it one value or per tank? A number, or an entity with a fallback?
     - Do learned rates migrate when the ambient changes?
     - It adds an option, which is a product decision for the owner under D12's trap. It
       touches 27 sites across four modules.
   - Matrix it must cover:
     - tank set: DHW tank, buffer, wood tank, combi store
     - placement: indoors at 20 °C, unheated room, outdoors (an entity following the outdoor
       sensor)
     - with and without each tank
     - learned cooling rate already stored against none
   - Null control: an unset option gives byte-identical goldens.
2. **`R11-D12-wood-plant`, size L, design first.**
   - Seam: external heat (`external_heat.py` owns the detector and `wood_mean_temperature`).
     Callers: `coordinator.py` (observation wiring, `:5140-5170`), `thermal_model.py`
     (`wood_share`, two-tank seed), `topology.py` (wood layouts).
   - Covers G3 and L1, and G1's general rule if G1's direct fix is not landed first.
   - Why a design: the mix law and the bulk estimate depend on the wood layout. There is
     no precise failing test for a layout until the design states which layouts the
     topology admits and what the detector must return in each.
   - Matrix it must cover:
     - wood layout: separate tank and 4-way valve; wood into the heat pump's buffer as a
       single store; separate tank and 3-way valve; wood coil into DHW only
     - buffer probe: mapped, absent
     - valve-outlet probe: mapped, absent
     - wood probes: top and bottom, top only, none
     - two-tank model: on, off
     - DHW: present, absent
     - every combination against no wood, where it must stay inert
   - Sequence: after `R11-OUTSIDE-HYBRID-SOURCE`'s design names how a priced second source
     shares `external_heat.py`.

## Direct-fix list

- **G1 (S).** `coordinator.py:5166` passes `hp_tank_temp` only from a probe that reads ok,
  or from the two-tank model's own state. Failing test:
  `wood_hp_tank_level.py`'s "default" arm. Files: `coordinator.py`, a `tests/` case.
- **G6 (S).** In the card's setup diagram, label the buffer node by its modelled role when
  `buffer.is_store` is false. Files: `www/heatpump-optimizer-card.js`, `tests/card.mjs`.

## Propagations, not designers (to the named open group's brief)

- **G4** goes to `R11-OWNER-FLOW-METER-HEAT`: add `sysid.py`'s heat input
  (`sysid.py:2127,2142`) to its sibling sites and matrix.
- **G5** goes to `R11-OUTSIDE-START-APPROACH`: add the idle-floor rule for every control
  surface (`draw_range.py:45-46,84-92`).
- The hybrid design's matrix gets "external heat that is not wood" against
  `wood_furnace_inferred` (`wood_fuel.py:75-86`).
