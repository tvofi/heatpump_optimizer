# D12 survey, pass 2: the axes and modules pass 1 did not reach

Probe seat `probe-r11-d12-survey-p2`, read-only, at `2d6151ee6755c3b477828f2bac966286e4f02a7f`.
Owner order (tvofi, 2026-12-05), quoted from the brief: "Generality should have no gaps when the round closes".

**Where this lands.** This seat's role contract is a read-only probe: it changes no tracked file and pushes
to no ref but its return ref. So this file and its harnesses (Appendix A) travel on
`handoff-body/r11-d12-survey-p2`, not as a commit on `survey/r11-d12-generalization-p2`. The brief also
asked for that commit, so it is left to a seat that may write the branch:
`pending owner confirmation`. The harnesses are copied here byte for byte, so that seat can commit them as
`dev/audit/rounds/round11/D12-survey-p2/<name>` unchanged.

- Pass 1: `dev/audit/rounds/round11/D12-survey/SURVEY.md` at `645103d8`. G1–G6 and L1–L3 are not
  re-reported here. Where pass 2 adds a matrix row to one of them, the row is under Propagations.
- **Evidence labels.** MEASURED means a harness below or a committed round-11 harness produced the number at
  this head. READ means a site was read and traced, but nothing executed it.
- **Machine.** A cloud container with 4 vCPU and `OPENBLAS_CORETYPE=Haswell`, checked by
  `tools/audit/seat/cloud-setup.sh --check` = OK. Every count is exact. Every wall-clock figure is
  provisional.

## Method

1. **The 207 `d12-cells` levels**, one setup plus one full coordinator cycle each, using round 11's committed
   D12 drivers re-run at this head:
   - `dev/audit/rounds/round11/D12/s2/cells.py` drives the 133 entity and option levels. Each level is a
     reference plant less the slot, or a minimal plant plus the slot. Each run is one
     `_async_update_data` with the real solver, all six platforms' `async_setup_entry`, and every entity
     property.
   - `dev/audit/rounds/round11/D12/s1/cells.py --cell` drives the other 68 levels one by one: climate,
     modulation, emitter, units, era, structure, foundation, house size, tank volume, language, operation
     mode, price shape, and the two network sources.
   - The six `surface` and `ha_version` lines cannot be driven here. Coverage gives the reason for each.
2. **The control-surface, cooling, emitter, room and DHW axes inside the plan and the writers.** New
   harnesses (Appendix A), plus round 11's `s3/surfaces.py`, `s3/modulation.py`, `s3/duties.py`,
   `s3/counter_spans.py`, `s3/repairs_surfaces.py`, `s2/two_zone_auto.py` and `s1/plan_zone.py`,
   re-run at this head.
3. **Every module pass 1 listed as not reached** was read in full by four parallel read-only readers:
   - `optimizer.py`
   - the room, curve, emitter and comfort modules
   - the duty, DHW, cooling and external-heat modules
   - the platforms, `config_flow.py` and the card

   Each candidate they raised was then either executed here (the four gaps below) or kept as a lead with
   its reason.

## Gaps

### P2-G1. With no indoor sensor, the house state is a constant 21.0 °C that the solve, the room lift and the pump rail read as measured (MEASURED)

- **Claim:** on an install with no `CONF_INDOOR_TEMP_ENTITY`, `state.room_temperature` is never written,
  so it stays at the `ThermalState` default of 21.0. Every reader takes it as the house:
  - **The solve's start state.** Measured: `plan_room0=21.0` in every arm with no indoor sensor.
  - **`rooms.resolve`'s `house_c`.** The room list's own `house_unknown` gate (`rooms.py:277`) fires only
    on a non-finite value, so it never fires.
  - **The space-pump "zone near floor" rail** (`coordinator.py:4505-4508`) and **the curve learner's
    miss** (`coordinator.py:9001-9005`).
  - **The published `reading_ok.upper_floor_temperature` is False** in the same cycle. So the coordinator
    knows the value is not a reading and plans on it anyway.
- **Evidence:**
  - `coordinator.py:6474-6477` assigns `state.room_temperature` only when `indoor.ok`.
  - Buffer and slab fall back to the plan's open-loop trajectory (`coordinator.py:2477-2519`). The room
    has no fallback.
  - `coordinator.py:6169-6170` passes `state.room_temperature` to `rooms.resolve`.
  - `config_flow.py:1664` leaves the indoor slot optional, and `s2/cells.py` level
    `CONF_INDOOR_TEMP_ENTITY=absent` publishes a plan (`ok`). The install is supported.
- **Harness:** `rooms_no_indoor.py`. Two room climates with targets of 22 °C, lift enabled, single zone,
  two real cycles each. Instrumented symbols: `heatpump_optimizer.rooms:resolve` (spied, unmodified) and
  `HeatPumpOptimizerCoordinator._optimization_result`.

  | Arm | Indoor sensor | Rooms (°C) | `house_c` | Lift (K) | `reading_ok` | Plan room₀ | Planned space kWh |
  |---|---|---|---|---|---|---|---|
  | no_indoor | none | 20.0 / 21.5 | 21.0 | 1.0 | False | 21.0 | 42.75 |
  | **null control** indoor_21 | 21.0 | 20.0 / 21.5 | 21.0 | 1.0 | True | 21.0 | 42.75 |
  | indoor_19 | 19.0 | 20.0 / 21.5 | 19.0 | 0.0 | True | 19.0 | 46.94 |
  | no_indoor_rooms_cold | none | 17.0 / 17.5 | 21.0 | 1.0 | False | 21.0 | 42.75 |
  | no_indoor_rooms_warm | none | 22.5 / 23.0 | 21.0 | 0.0 | False | 21.0 | 35.87 |

- **Perturbation:**
  - A real indoor reading moves the plan: 19 °C gives +4.19 kWh and a start of 19.0.
  - With no indoor sensor, rooms 4 K colder than another arm leave the start state at 21.0. They move the
    plan only through the lift, which is capped at 1.0 K (`ROOM_LIFT_CAP_C`). The cold-room arm plans the
    same 42.75 kWh as the 20/21.5 arm. A house actually at 17 °C is planned as if it were at 21 °C.
  - The null control reproduces the defect arm's numbers with `reading_ok` True. That shows the number is
    the 21.0 constant, not a reading.
- **Severity:** high. Comfort goes wrong silently on the room-thermometer install with no single indoor
  sensor. It is bounded only where the room list exists, through the 1 K lift.
- **Owning seam:** the cycle's input read (`coordinator._update_current_state`, `coordinator.py:6468-6520`)
  and the room list (`rooms.py`).
- **Route:** design, size M. What the house state is with no indoor sensor is a product decision:
  - the room-list summary (`rooms.summarize`, which has a quorum rule)
  - the open-loop plan value, as buffer and slab already use
  - or a named refusal

  Each option changes the climate entity's availability (`climate.py:131`, which is unavailable without the
  reading today) and the curve learner's evidence.
- **Matrix:** listed under Recommended design groups.

### P2-G2. "Save as my schedule" in the card's what-if editor switches hot water on for an install that has none (MEASURED)

- **Claim:**
  - The card draws the hot-water window editor and the hot-water-minimum control whatever the published
    topology says. The what-if panel is gated only on `config.what_if`
    (`heatpump-optimizer-card.js:13212`), and `laneSpecs()` always returns the `dhw` lane (`:11948`).
  - Its save calls `apply_schedule` with `dhw_windows` and `dhw_min_temperature` (`:13876-13884`).
  - `services.handle_apply_schedule` (`services.py:1090-1230`) writes `dhw_windows` into the entry's
    options. On an entry with no explicit `dhw_enabled`, the presence rule
    `thermal_model.dhw_enabled_from_config` (`thermal_model.py:1180-1193`) then reads the key as a
    configured tank, and the solve plans a hot-water tank the install does not have.
  - The options flow refuses exactly this write for exactly this entry (`config_flow.py:2570-2590`, "used
    to plan a tank the entry never had"). The service has no such guard.
- **Harnesses:**
  - `apply_schedule_dhw.py` drives the real `handle_apply_schedule` with the card's payload. Instrumented:
    `heatpump_optimizer.services:handle_apply_schedule`, `thermal_model:dhw_enabled_from_config` and
    `ThermalParameters.from_config(...).dhw_enabled`.

    | Arm | DHW before | DHW after | Model `dhw_enabled` |
    |---|---|---|---|
    | presence_entry (no DHW key) | 0 | **1** | **1** |
    | **null control** explicit_off (`dhw_enabled: False`) | 0 | 0 | 0 |
    | perturbation no_windows_field (card payload less `dhw_windows`) | 0 | 0 | 0 |
    | dhw_entry (180 L tank) | 1 | 1 | 1 |

    `RESULT phantom_dhw_flips=1`.
  - `dhw_absent_card.mjs` renders the shipped card over the 337 plant states that round-11 `s1/cells.py
    --dump` published (`dev/audit/rounds/round11/D12/s1/out/dump/states.json`) and reads the markup:
    - `plants_dhw_absent=134`
    - `dhw_controls_without_dhw=134`
    - `dhw_plants_with_controls=203` (of 203; the null control)
    - Caveat: those states were published at `92d38ecb`. The card is this head's, and the gate it lacks is
      in the card (READ at `:13212`, `:11948`).
- **Severity:** high. A user's what-if save on a tank-less install makes the plan heat a tank that does not
  exist. That is wrong money, and a DHW channel the pump arbiter then actuates.
- **Owning seam:** `services.py` (`handle_apply_schedule`), with the card's what-if panel as its caller.
- **Route:** direct fix, size S.
  - The service applies the options flow's presence-pair rule (`config_flow._DHW_PRESENCE_PAIR_DEFAULTS`
    over an entry with no hot water). It drops, or refuses, `dhw_windows` and `dhw_min_temperature` there.
  - The card hides the hot-water group and lane when `setup_topology.dhw` is false.
  - Failing test: `apply_schedule_dhw.py` arm `presence_entry` must read `dhw_after=0`. The card half needs
    a `tests/card.mjs` check that `wi-win-start` and `slots.lane_dhw` are absent under `dhw:false`.

### P2-G3. Three actuator writers act while the pump's mode reads cooling, against the stated policy (MEASURED)

- **Claim:** `supply_hold.py:3-5` states it: while the mode reads cooling, "cooling is the user's season, as
  every other writer keeps its hands off it". The supply switch and the space set-point honour that, and so
  do the arbiter (`pump_arbiter.py:1213,1358`) and the early cut-off (`early_cutoff.py:229`). Three writers
  do not:
  - **The space circulation pump.** It is switched **off** on the cooling circuit: `pump_schedule.space_pump_should_run`, `pump_schedule.py:81-115`, has no mode input, and its caller is `coordinator._async_drive_pumps`, `coordinator.py:4461-4515`.
  - **The ECL110 heat-curve displace publish.** `async_publish_current_action`, `coordinator.py:7471-7474`, gates only on MODE_OFF and a stale plan, and `heat_curve.publish` checks only the fault hold.
  - **The mixing-valve `smart_write` target.**
- **Harnesses:**
  - `cooling_writers.py` uses the round-11 `s3/surfaces.py` plant and surface cells. It adds a Tuya-style
    mode select, outdoor 24 °C and indoor 24.5 °C, and runs two real `_async_update_data` cycles per arm.
    It counts the service calls production made to each writer. A Tuya select's own option writes are
    excluded.

    | Writer | Writes, mode "Cool" | Writes, mode "Heating" (null control) |
    |---|---|---|
    | space circulation pump | **1** | 1 |
    | heat curve, ECL110 set topic | **2** | 2 |
    | mixing valve smart_write | **1** | 1 |
    | supply switch | 0 (guarded) | 2 |
    | space set-point number | 0 (guarded) | 1 |
    | heat-curve number offset | 0 | 0 (not live in this plant: unproven either way, READ only) |
    | frequency control | 0 | 0 (not live: unproven, READ only; `_commanded_split` zeroes space in cooling, `coordinator.py:4925-4930`) |

    `RESULT writers_acting_in_cooling=3`.
  - `cooling_space_pump.py` is the minimal arm. It runs one input cycle plus `_async_drive_pumps` on an
    idle plan. With mode "Cooling" and a cooling circuit, `turn_off` is sent to the space pump: 1 write,
    reason "provably idle and warm; trimming pump losses".
- **Perturbation:** the mode select is the axis. A fix gating each writer on `pump_arbiter.cooling_mode`
  moves the "Cool" column to 0 and leaves the "Heating" column.
- **Severity:** high for the circulation pump. It stops the circuit that carries the cooling, on a
  cooling-circuit install, on every warm idle step. Medium for the displace and the valve: writes the user's
  season was promised it would not get.
- **Owning seam:** actuation writes (`coordinator.py` `_async_drive_pumps` and
  `async_publish_current_action`; `heat_curve.publish`; the valve write).
  `R11-SEAM-actuation-writes` and `R11-OWNER-COOLING-GUARD` are merged. The guard covered the switch only
  (its brief: "no switch-on while the mode reads cooling").
- **Route:** direct fix, size M. The policy is already stated, so no product decision is needed.
  - One predicate, `cooling_mode`, is read by every writer that `off_restore.register_consumer` registers.
  - Failing test: `cooling_writers.py` `writes[cool]` is 0 for each writer whose `writes[heat]` > 0.
  - The rule that enumerates the seams: `grep -n register_consumer custom_components/heatpump_optimizer/*.py`.
- **Not part of this gap:**
  - Without a mode entity, cooling is invisible (`pump_arbiter.py:2042-2050`). That is inherent, a product
    request.
  - The frequency writer under cooling+DHW (`COOLDHW`) is READ only. See leads.

### P2-G4. The card's setup diagram labels the zone emitters from the box's position, not from the configured emitter (MEASURED)

- **Claim:**
  - `SETUP_PLACE_TYPE` (`heatpump-optimizer-card.js:3286-3295`) types `upper_zone` as "radiator" and
    `lower_zone` as "slab".
  - The two-zone box title is "Lower floor (slab)" (`:712`, `:4494`).
  - `topology.describe_setup` publishes no emitter (`topology.py:586-720`). Yet the model derives different
    physics from `upper_floor_emitter` / `lower_floor_emitter` (`presets.py:221-245`, `:373-395`): slab mass
    0.14–14.0 and `radiator_power_fraction` 0.0–1.0 across the six cells.
  - The single-zone house, modelled from the lower answer (`en.json:68`), is drawn as a "radiator circuit"
    whatever that answer is.
- **Harness:** `emitter_topo.py` writes production's derived preset (`config_flow._derive_preset`) and
  `topology.describe_setup` for each cell. `emitter_card.mjs` renders the shipped card's setup page from
  that and reads each zone box's type disc and title.

  | Cell | Mismatches |
  |---|---|
  | one zone, lower floor | 1: "House = radiator" |
  | one zone, lower radiators | 0 |
  | two zone, floor / floor | 1 |
  | two zone, floor / radiators | 2 |
  | **null control** two zone, radiators / floor (the shipped answers) | 0 |
  | two zone, radiators / radiators | 1 |

  `RESULT badge_mismatch_total=5`. Perturbation: the emitter answer moves the model and not the picture.
- **Severity:** cosmetic. The picture contradicts the model on the most common single-zone layout, underfloor.
- **Owning seam:** topology (`describe_setup`) plus the card's setup diagram.
- **Route:** direct fix, size S, folded with pass 1's G6 (the same diagram, a plant part the topology does
  not publish).
  - `describe_setup` publishes each zone's emitter, and the card types the box from it.
  - Failing test: `emitter_card.mjs` reaches 0.

Severity count over P2-G1 to P2-G4: high 3 (G1, G2, G3); cosmetic 1 (G4).

## Recommended design groups

### `R11-D12-no-indoor-house`, size M, design first (P2-G1)

- **Seam:** the cycle's input read (`coordinator._update_current_state`) owns `state.room_temperature`.
- **Readers to cover:**
  - `rooms.resolve` / `floor_limits`
  - the space-pump rail (`coordinator.py:4505`)
  - the curve learner's comfort evidence (`coordinator.py:8970-9021`)
  - `away.estimate_recovery_hours` (`away.py:282`)
  - the climate entity's availability (`climate.py:131`)
  - the solve's start state
- **Why a design:** what the house is with no indoor sensor (room summary, open-loop trajectory, or a named
  refusal) is a product decision, and it moves a published entity's availability.
- **Matrix:**
  - indoor sensor: mapped / absent / mapped but stale
  - room list: none / one room / several rooms (quorum met, quorum not met)
  - lift: on / off
  - zones: one / two (a two-zone install gates the lift, `rooms.py:214`)
  - away: on / off
  - curve learner: on / off
  - space circulation pump: mapped / absent
  - climate entity: read (availability)
- **Null control:** with an indoor sensor mapped, goldens are byte-identical (the `indoor_21` arm here).
- **Perturbation:** cold against warm rooms with no indoor sensor must move the start state.

No other new designer is needed. P2-G2, P2-G3 and P2-G4 are direct fixes. The leads below either go into
open groups' briefs or are out of dimension.

## Direct-fix list

1. **P2-G2 (S).**
   - Files: `services.py` (the presence-pair rule from `config_flow.py:2570-2590`, shared rather than
     copied), the card's what-if panel and lane specs, and `tests/` cases.
   - Failing test: `apply_schedule_dhw.py` arm `presence_entry`.
2. **P2-G3 (M).**
   - Files: `coordinator.py` (`_async_drive_pumps`, `async_publish_current_action`), `heat_curve.py`, the
     valve write, and `tests/` cases.
   - Failing test: `cooling_writers.py`, with `writers_acting_in_cooling` reaching 0 and the heat column
     unchanged.
3. **P2-G4 (S).**
   - Files: `topology.py`, `www/heatpump-optimizer-card.js`, `tests/card.mjs`.
   - Failing test: `emitter_card.mjs`.
   - Land it with pass 1's G6 in one fixer.

## Propagations (into the named open group's brief, by `finding-propagation.md`)

- **`R11-OUTSIDE-HYBRID-SOURCE`** (open, XL, design first). Pass 1 already routed "external heat that is not
  wood" here. Add these matrix rows:
  - **A numeric external-heat entity is tested `> 30.0` as a flue temperature** (`coordinator.py:5092-5095`),
    although the slot offers any `sensor` (`config_flow.py:1831`). A boiler's kW or W power sensor, or a
    0/1 numeric, is misread: a 12 kW reading is "off" and a 31 W standby is "on". A False override is
    authoritative (`external_heat.py:266-270`). READ.
  - **The detector's "compressor off" inference** (`external_heat.py:224-234,311-315`) sees no backup
    heater, booster or disinfection signal. With no power sensor, a booster heating the tank reads as a
    fire. READ.
  - **The downstream wood-only sites a generic source inherits:** `coordinator.py:9880` `wood_heated`
    tagging into `ledger.py:211-229`, `topology.py:605-612` drawing a wood tank, `sensor.py:573`
    `saving_includes_wood`, and the detector sized by `wood_tank_volume_l` (`coordinator.py:5016-5023`).
    READ.
- **Pass 1 G6 direct fixer:** fold in P2-G4 (above).

## Leads (not verified to a finding's bar; owner seat named)

1. **The curve learner on an install with no heat-curve surface.** `config_flow.py:1956` offers it
   unconditionally, the bias is applied only in the ECL110 publish (`coordinator.py:7448`), and a bias is
   learned and published that nothing applies. Owner: `curve_learning.py` / `heat_curve.py`. Hygiene.
2. **The peak guard engages with no lever.** With no DHW and no curve surface it latches and publishes
   `peak_guard_suppressing=True` while changing nothing (`power_guard.py`, `coordinator.py:8494-8594`).
   Owner: `power_guard.py`.
3. **The slab seed accepts a floor-return probe on a radiator loop.** The 12 K bound
   (`slab_seed.py:598`) clears a 30–33 °C low-temperature radiator return. This needs a floor-return probe
   mapped on a radiator install. Owner: `slab_seed.py`.
4. **The two-zone published lower set-point uses `span + 1.0` K** (`optimizer.py:3964-3966`). It is
   published only (`entity.py:143`) and is slab-specific on a radiator lower floor. Owner: `optimizer.py`.
   Low.
5. **The silent-mode cap below `p_min` on a clamped (on/off) install.** `caps()` gives
   `max(fraction, 0.6) × p_max` (`silent_mode.py:438`), and `_onto_band` raises a sub-floor value to
   `p_min` above that cap. Whether a capacity-limited pump's own floor drops in silent mode is a product
   question. Owner: `silent_mode.py` / `runs.py`.
6. **The frequency map folds hot-water and space samples into one kW/Hz per decile**
   (`freq_control.py:146-175`). This is a D2/D0 lead, not D12.
7. **A heat/cool thermostat contributes no target to the room lift** (`inputs.py:1385-1387`; the target is
   `target_temp_low`). Silent and safe. Owner: `inputs.py` / `rooms.py`.
8. **`room_history` verdicts assume a fast emitter** (`room_history.py:316-342`). A slab room reads
   `no_response`. Diagnostics only.
9. **Card, D4 carries:**
   - advisor opt-in rows for wood and frequency on installs without them (`card:10585,10808`)
   - legend chips for absent series (`card:9597`)
   - ungated `dhw_*` climate attributes, plus `ExternalHeatBinarySensor` and `ExternalHeatIgnoreBlockSwitch`
     enabled by default with no external heat (`climate.py:268-273`, `binary_sensor.py:244`,
     `switch.py:249`)
10. **A midnight-wrapping hot-water window** is split into two draw labels (`dhw_draws.py:179`). This is a
    D14 lead, not an install axis.
11. **Ground-source pumps.** The defrost derate and the COP learner's frost-band refusal
    (`coordinator.py:5283-5286`, `defrost.py:105-111`) assume an air evaporator. `docs/configuration.md:213`
    names ground source only in a COP help line, and there is no source-type slot. By D12's trap that is a
    product request, not a gap.

## Non-findings (checked and guarded; the denominator)

**Prior round-11 D12 findings, re-measured at this head, all fixed:**

| Finding | Harness | Result at this head |
|---|---|---|
| D12-s3-01, a declared on/off compressor planned as modulating | `s3/modulation.py` | `on_off_cells_failing=0` and `switch_setpoint_on_off_cells_failing=0` over 10 grid cells; null arms `modulating_sub_min_total=81` |
| D12-s3-02, the DHW set-point Fix above the entity max | `s3/repairs_surfaces.py` | `bad_fix_writes=0` of 12 |
| D12-s3-03, a mode-less counter-metered DHW charge folded as space | `s3/counter_spans.py --no-mode` | `inflated_spans_folded=0`, `bad_spans=0` |
| D12-s1-02 / D12-s2-01, `two_zone_mode` auto inventing a zone | `s2/two_zone_auto.py` | `invented_zone_cells=0` of 47 single-zone cells; null `null_ref_two_zone=1` |
| D12-s1-01, a single-zone plan publishing two floors | `s1/plan_zone.py` | `zone_rows=0`; control `control_two_zone_rows=96` |

**The control surface inside the plan shape.** MEASURED by `surface_clamp.py`: 7 surfaces × 3 declarations
= 21 cells, reading `clamp_planned_levels`, `can_duty_cycle` and `plan_writes_power`.
- `on_off` clamps on every surface (7/7).
- `modulating` never clamps (7/7).
- `auto` clamps switch+setpoint only. Switch-only, set-point-only, displace and switch+displace stay
  unclamped. This is design choice #1955, `thermal_model.py:1379-1398`: "a write surface that is not exactly
  a power switch plus a setpoint is not known to be unable to". The user declaration overrides it.
- A frequency sensor alone reads as modulating.
- A frequency write sets `plan_writes_power` (3/3 cells).

`s3/surfaces.py` (MEASURED, 32 cells: switch ×3 domains, space set-point ×4, DHW set-point ×4, Tuya and
Modbus mode selects, ECL110 set and legacy topics, number offset, input_number offset, persistent curve,
on_off/modulating/auto, frequency none/observe/control/control-evidenced, counter DHW spans, short boost,
circulation ×2, silent switch, disinfection switch, valve smart_write):
- `fail_count=0`
- reference arm `fail_count=0`
- sub-minimum steps: on_off 0, modulating 2, auto 2

`s3/duties.py` (MEASURED): `bad_commands=0` of 120 arbiter commands.

The ECL110 displace constants (`optimizer.py:6577-6620`) are in °C of curve shift against a range
configured in °C (`config_flow.py:1885`). The units agree, and the output is clipped to the configured range.

**The emitter axis in the model** (MEASURED, `emitter_topo.py`). Radiators against underfloor moves the
derived slab mass (14.0 / 0.28 single zone; 10.85 / 0.14 two zone) and `radiator_power_fraction` (0.0, 0.5,
1.0). The optimizer reads only those parameters, and no emitter constant is hard-coded in it. That is READ:
the optimizer reader's grep for `CONF_*_EMITTER` finds none.

**Cooling beyond `supply_hold`.**
- MEASURED: the supply switch and the space set-point hold in cooling (table in P2-G3).
- READ:
  - The optimizer has no cooling model. A cooling mode blocks the space channel (`optimizer.py:4486-4496,4676`).
  - `pump_signals.py:545-551` freezes the learners in cooling.
  - `supply_hold.py:286` returns the mode to heating only when the install declares no cooling circuit.

**Rooms.** READ:
- No room list: `published` returns `{}`, and the gate reads `no_rooms` (`rooms.py:111,274`).
- The quorum rule (`rooms.py:81-83`).
- A thermostat in off or cooling mode is excluded (`rooms.py:162-164`).
- The lift is gated off on two-zone, economy, away, an open window and a manual pin (`rooms.py:214-217`).
- The lift is band-limited (`rooms.py:310-324`).

**DHW absent.**
- MEASURED by `s2/cells.py`: every DHW-slot level runs `ok` on the minimal (no-DHW) plant.
- READ:
  - The `DHWEntityMixin` gates on the DHW plan, schedule, cost, energy, advisor, boost and block entities.
  - `set_boost dhw` is refused (`services.py:699-706`).
  - The optimizer routes to `_optimize_space_only` (`optimizer.py:4554,4652`).
  - The VVC loop runs unscheduled (`coordinator.py:4478-4484`).
  - The card's setup box and pipes are gated on `topo.dhw`.

**Combi store.**
- MEASURED by `s2/cells.py`: `combi_tank` external_station, internal_coil and tank_in_tank are `ok`.
- READ:
  - `combi_tank_active` requires a store and no coil (`thermal_model.py:315-320`).
  - The DHW learner is skipped on combi (`coordinator.py:6651`).

**PV.**
- MEASURED: the `CONF_PV_PRODUCTION_ENTITY` and `CONF_PV_EXPORT_PRICE_ENTITY` levels, absent and present,
  are `ok` (`s2/cells.py`).
- READ: `_energy_cost_fn` falls back to grid-only (`optimizer.py:4200-4207`), and `pv_enabled` gates the
  PV sensors (`sensor.py:2238`).

**Two zones.** MEASURED: the `two_zone_mode` levels are `ok`, and `invented_zone_cells=0` (above).

**Every optional sensor absent in turn.** MEASURED by `s2/cells.py`: 133 cells, `fail_cells=0`
(`fail_setup=0`, `fail_cycle=0`, `fail_plan=0`, `fail_entities=0`, `fail_invent=0`). There are 3 named
refusals:
- `CONF_PRICE_ENTITY=absent`: "Price entity is empty", the documented refusal.
- `price_source=tibber` and `solar_source=open_meteo`: `s2/cells.py` does not patch the HTTP fetch, so
  these stop there. `s1/cells.py` drives both to a published plan (`PASS`).

**The remaining 68 levels.**
- MEASURED by `s1/cells.py --cell`, one process per level: 62 `PASS` with `fail_runs=0`, 2 runs each.
  - climate ×5, compressor_modulation ×3, emitter ×2, energy_unit ×3, era ×5, flow_unit ×8,
    foundation ×3, language ×3, operation_mode ×5, power_unit ×4, price_shape ×8, structure ×4,
    temperature_unit ×7, `price_source=tibber`, `solar_source=open_meteo` (s1 patches the fetches)
- That harness `SKIP`s the 6 `house_size` and `tank_volume` levels at this head. `house_size.py` drives
  them: one setup, one full cycle and every sensor entity each.
  - `fail_cells=0` of 6. Planned space kWh: house min 0.48, default 33.65, max 77.95; tank 50 / 200 /
    1500 L publish a DHW plan.
  - Perturbation `--break-plan`: `fail_cells=6`.

**The setup flow.** READ: it requires only the name, a price source and the weather entity
(`config_flow.py:1343-1353`). Every DHW-, wood- and zone-only row carries its `when=` gate.

## Coverage (the denominator)

- **Enumerator:** `python3 tools/audit/enumerate.py d12-cells`. It prints 207 lines at this head: 201
  `level` lines and 6 `surface` lines.
- **Level lines reached:** 199 of 201. All 199 are usable apart from the one named refusal
  (`CONF_PRICE_ENTITY=absent`). The two `ha_version` levels are not reached.
- **Driven:**
  - 133 entity and option levels: `s2/cells.py`
  - 68 other levels: `s1/cells.py --cell` (62 run), plus `house_size.py` (6)
  - 32 control-surface cells: `s3/surfaces.py`, plus the reference arm
  - 21 surface × modulation cells: `surface_clamp.py`
  - 10 modulation grid cells: `s3/modulation.py`
  - 7 cooling writers × 2 modes: `cooling_writers.py`
  - 6 emitter cells: `emitter_topo.py` / `emitter_card.mjs`
  - 5 room/indoor arms: `rooms_no_indoor.py`
  - 4 DHW apply arms: `apply_schedule_dhw.py`
  - 337 card plant states: `dhw_absent_card.mjs`
- **Read in full, no longer not reached** (pass 1's list): `optimizer.py`, `climate.py`,
  `binary_sensor.py`, `switch.py`, `button.py`, `diagnostics.py`, `device_prefill.py`, `whatif.py`,
  `price_tiles.py`, `narrative.py`, `away.py`, `presets.py`, `manual_plan.py`, `comfort_band.py`,
  `comfort_floor.py`, `rooms.py`, `room_history.py`, `room_record.py`, `comfort_learning.py`,
  `curve_learning.py`, `heat_curve.py`, `circulation.py`, `flow_limit.py`, `flow_anchor.py`, `slab_seed.py`,
  `dhw_schedule.py`, `dhw_draws.py`, `dhw_charges.py`, `disinfection.py`, `duty_switch.py`, `duty_legs.py`,
  `defrost.py`, `off_restore.py`, `freq_control.py`, `early_cutoff.py`, `silent_mode.py`, `power_guard.py`,
  `fault_hold.py`, `runs.py`, and `config_flow.py`'s step logic. The card was searched for plant-part
  rendering (DHW, wood, PV, zone, rooms, cooling, buffer, frequency), not read line by line.
- **Axes pass 1 did not reach:** control surface inside the plan, radiators against underfloor, cooling
  beyond `supply_hold`, several room sensors against one indoor sensor. All four were driven, as above.
- **Not reached, each with its reason:**
  - **`level ha_version_floor=2025.6.0` and `level ha_version_typed=2026.11.3`:** the test stub is one Home
    Assistant, not a version. These need a real HA install per version, which `tests/ha_contract.py` covers
    for the floor version in CI, not here.
  - **`surface blueprint` ×5:** round 11's `D12/s1/blueprints.py` drives them. They were not re-run, because
    no pass-2 axis reaches a blueprint (they read the published entities that `s2/cells.py` showed usable).
  - **`surface card`:** driven only for the DHW and emitter axes (`dhw_absent_card.mjs`,
    `emitter_card.mjs`). The full card-per-plant run (`s1/card_cells.mjs`) was not re-run.
  - **The heat-curve number offset and frequency control under cooling:** the harness's heating null arm
    made no write either, so the cooling arm proves nothing. READ only (see P2-G3).
  - **The card's chart, history and tooltip code** beyond the DHW and setup-diagram lines.

## Appendix A: harnesses

Run each from the repo root at `2d6151ee`. Set `HPO_PLANDATA` to a private temp directory first.

### `rooms_no_indoor.py`

```python
#!/usr/bin/env python3
"""D12-p2 room-sensor axis: several room thermometers and NO indoor sensor -- the room lift runs on a fabricated house.

Metric (one line): per arm, the house_c handed to heatpump_optimizer.rooms:resolve inside one real
HeatPumpOptimizerCoordinator._async_update_data cycle, the HeldLift it returns (lift_c, gate), and the
published reading_ok flag for the indoor reading.
Count key: the arguments and return value production passes through rooms.resolve (spied, unmodified).
rooms.resolve's own contract gates "house_unknown" when house_c is not finite (rooms.py:277); with no indoor
sensor the coordinator passes state.room_temperature, the 21.0 dataclass default (thermal_model.py ThermalState).
Arms (two room climates, targets 22 C, reading 20.0 and 21.5; lift enabled; single zone):
  no_indoor          CONF_INDOOR_TEMP_ENTITY unset -> defect: house_c=21.0 (no measurement), a non-zero lift
  indoor_21          indoor sensor reading 21.0 -> null control: the same lift, now on a real reading
  indoor_19          indoor sensor reading 19.0 -> the lift moves with the real house (shows house_c is read)
Arms no_indoor_rooms_cold/_warm: rooms at 17.0-17.5 vs 22.5-23.0 with no indoor sensor -- the solve's start
state (plan_room0) and planned energy must move with the house if the rooms are read as the house.
Perturbation: the indoor reading moves the lift (19.0 vs 21.0); with no sensor nothing can move it, and the
contract's house_unknown gate never fires.
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/rooms_no_indoor.py"""
import asyncio, importlib.util, logging, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from harness import FakeState
from heatpump_optimizer import const as c, rooms
logging.disable(logging.CRITICAL)
seen = []
orig = rooms.resolve
def spy(readings, previous, gated, config, house_c, start_time):
    out = orig(readings, previous, gated, config, house_c, start_time)
    seen.append((house_c, out))
    return out
rooms.resolve = spy
def room(v):
    return FakeState("heat", attributes={"current_temperature": v, "temperature": 22.0, "hvac_action": "heating"})
def arm(indoor, r1=20.0, r2=21.5):
    cfg = {**S.GEN_BASE, c.CONF_ROOM_TEMPERATURE_ENTITIES: ["climate.r1", "climate.r2"], c.CONF_ROOM_LIFT_ENABLED: True,
           "target_temperature": 22.0, "min_temperature": 20.0, "max_temperature": 23.5}
    states = {**S.GEN_STATES, "climate.r1": room(r1), "climate.r2": room(r2)}
    if indoor is None:
        cfg.pop(c.CONF_INDOOR_TEMP_ENTITY); states.pop("sensor.indoor")
    else:
        states["sensor.indoor"] = S.T(indoor)
    hass, coord = S.build(cfg, states, entry_id=f"rooms_{indoor}")
    seen.clear()
    data = asyncio.run(coord._async_update_data())
    data = asyncio.run(coord._async_update_data())
    h, lift = seen[-1] if seen else (None, None)
    ok = ((data or {}).get("reading_ok") or {}).get("upper_floor_temperature")
    res = coord._optimization_result
    room0 = round(res.room_temp_trajectory[0], 2) if res and res.room_temp_trajectory else None
    kwh = round(sum(res.power_schedule) * coord._ctx._opt_config.dt_hours, 2) if res else None
    return h, lift, ok, room0, kwh
ARMS = (("no_indoor", None, 20.0, 21.5), ("indoor_21", 21.0, 20.0, 21.5), ("indoor_19", 19.0, 20.0, 21.5),
        ("no_indoor_rooms_cold", None, 17.0, 17.5), ("no_indoor_rooms_warm", None, 22.5, 23.0))
for name, ind, r1, r2 in ARMS:
    h, lift, ok, room0, kwh = arm(ind, r1, r2)
    print(f"CELL {name}\thouse_c={h}\tlift_c={getattr(lift, 'lift_c', None)}\tgate={getattr(lift, 'gate', None)}"
          f"\tindoor_reading_ok={ok}\tplan_room0={room0}\tplan_space_kwh={kwh}")
```

### `apply_schedule_dhw.py`

```python
#!/usr/bin/env python3
"""D12-p2 DHW-absent axis: the card's "Save as my schedule" turns hot water on for an install without it.

Metric (one line): per arm, dhw_enabled = thermal_model.dhw_enabled_from_config over the entry's effective
config (data | options) AFTER services.handle_apply_schedule ran with the card's payload
(heatpump-optimizer-card.js:13876-13884: day hours, dhw_windows, comfort, target, dhw_min_temperature);
also ThermalParameters.from_config(...).dhw_enabled, the flag the solve reads.
Count key: the entry options production wrote and the model flag production derives from them.
Arms:
  presence_entry     no DHW key at all (an entry the presence rule reads as no hot water; config_flow.py:2570-2590
                     guards exactly this entry against presence keys) -> the defect: dhw_enabled flips True
  explicit_off       dhw_enabled False stored (the wizard's explicit answer) -> null control, stays False
  no_windows_field   presence_entry, the card payload without dhw_windows -> perturbation, stays False
  dhw_entry          a hot-water install (tank 180 L) -> stays True (the feature)
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/apply_schedule_dhw.py"""
import asyncio, sys
sys.path[:0] = ["tests", "custom_components"]
import harness  # noqa
from harness import FakeEntry, FakeHass, FakeServiceCall
from homeassistant.config_entries import ConfigEntryState
from heatpump_optimizer import const as C, services, thermal_model as tm
BASE = {"tibber_token": "x", "weather_entity": "weather.home", "target_temperature": 21.0,
        "min_temperature": 19.0, "max_temperature": 23.0, C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"}
CARD = {"day_start_hour": 6, "day_end_hour": 22, "dhw_windows": "06:00-08:30, 17:00-22:00",
        "comfort_temp_day": 21.0, "target_temperature": 21.0, "dhw_min_temperature": 42.0}
def arm(data, payload):
    hass = FakeHass()
    entry = FakeEntry(data=dict(data), entry_id="e1")
    entry.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)
    before = tm.dhw_enabled_from_config({**entry.data, **entry.options})
    err = None
    try:
        asyncio.run(services.handle_apply_schedule(hass, FakeServiceCall(C.DOMAIN, "apply_schedule", dict(payload))))
    except Exception as e:  # a refusal is a guarded outcome
        err = type(e).__name__
    eff = {**entry.data, **entry.options}
    return before, tm.dhw_enabled_from_config(eff), tm.ThermalParameters.from_config(eff).dhw_enabled, err
ARMS = {
    "presence_entry": (BASE, CARD),
    "explicit_off": ({**BASE, C.CONF_DHW_ENABLED: False}, CARD),
    "no_windows_field": (BASE, {k: v for k, v in CARD.items() if k != "dhw_windows"}),
    "dhw_entry": ({**BASE, C.CONF_DHW_TANK_VOLUME: 180.0}, CARD),
}
flips = 0
for name, (data, payload) in ARMS.items():
    b, a, model, err = arm(data, payload)
    flips += (not b) and a
    print(f"CELL {name}\tdhw_before={int(b)}\tdhw_after={int(a)}\tmodel_dhw_enabled={int(model)}\trefused={err}")
print(f"RESULT phantom_dhw_flips={flips} count")
```

### `dhw_absent_card.mjs`

```javascript
// D12-p2 DHW axis on the card: the what-if editor offers hot-water controls on an install with no hot water.
// Metric (one line): dhw_controls_without_dhw = plants whose published setup_topology says dhw=false and whose
// expanded card still renders a hot-water window editor (`wi-win-start`/"Hot water windows") or a hot-water
// minimum control (`wi-dhw-min`), on any dialog page; dhw_plants_with_controls is the null control.
// Count key: the card's rendered markup over the entity states real cells published (s1/cells.py --dump),
// and the topology production published (describe_setup), never a fixture.
// Command (repo root): node <dir>/dhw_absent_card.mjs dev/audit/rounds/round11/D12/s1/out/dump/states.json
import fs from "fs";
import path from "path";
const { makeCardContext, loadCard, buildCard, collect, CARD_PATH } = await import(path.resolve("tests/card_rig.mjs"));
const plants = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const src = fs.readFileSync(CARD_PATH, "utf8");
const PAGES = ["plan", "setup", "advisor", "health", "savings"];
let noDhw = 0, noDhwBad = 0, dhw = 0, dhwCtl = 0; const ex = [];
for (const [plant, states] of Object.entries(plants).sort()) {
  if (!states) continue;
  const topo = Object.values(states).map((s) => s && s.attributes && s.attributes.setup_topology).find(Boolean);
  if (!topo) continue;
  const { ctx } = makeCardContext();
  let html = "";
  try {
    const Card = loadCard(ctx, src);
    const c = buildCard(Card, JSON.parse(JSON.stringify(states)));
    if (c._onCardClick) c._onCardClick({});
    for (const p of PAGES) { c.dialog.page = p; c._render(); html += collect(c.shadowRoot).join(""); }
  } catch (e) { continue; }
  const ctl = /wi-win-start|wi-dhw-min|Hot water windows/.test(html);
  if (topo.dhw) { dhw += 1; dhwCtl += ctl; } else { noDhw += 1; if (ctl) { noDhwBad += 1; if (ex.length < 3) ex.push(plant); } }
}
console.log(`RESULT plants_dhw_absent=${noDhw} count`);
console.log(`RESULT dhw_controls_without_dhw=${noDhwBad} count`);
console.log(`RESULT plants_dhw_present=${dhw} count`);
console.log(`RESULT dhw_plants_with_controls=${dhwCtl} count`);
console.log(`EXAMPLES ${ex.join(" | ")}`);
```

### `cooling_writers.py`

```python
#!/usr/bin/env python3
"""D12-p2 cooling axis beyond supply_hold: which actuator writers act while the pump's mode reads cooling.

Metric (one line): per writer surface, writes = service calls (MQTT publishes included) to that writer's
configured entity/topic in one real HeatPumpOptimizerCoordinator._async_update_data cycle, with the
pump's mode select reading "Cool" (cooling-circuit install, no_cooling_circuit False) against "Heating".
Count key: FakeHass.services.calls production made, never the config.
supply_hold.py:3-5 states the policy: while the mode reads cooling "every other writer keeps its hands off".
A writer with writes[cool] > 0 breaks it; writes[heat] > 0 is the null control (the writer is live).
Plant: dev/audit/rounds/round11/D12/s3/surfaces.py GEN_BASE + that file's surface cells, outdoor 24 C,
indoor 24.5 C, a Tuya-style mode select. Command (repo root):
  PYTHONPATH=tests/hastub python3 <dir>/cooling_writers.py
Perturbation: the select's state "Cool" <-> "Heating" (the axis); a fix gating the writer on
pump_arbiter.cooling_mode moves writes[cool] to 0 and leaves writes[heat]."""
import asyncio, importlib.util, logging, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); sys.argv_saved = sys.argv; spec.loader.exec_module(S)
from harness import FakeState
from heatpump_optimizer import const as c
logging.disable(logging.CRITICAL)
WRITERS = {
    "space_circulation_pump": "circulation:space_pump_switch",
    "heat_curve_number_offset": "heat_curve:number_offset",
    "heat_curve_ecl110_topic": "heat_curve:ecl110_set_topic",
    "mixing_valve_smart_write": "mixing_valve:smart_write_number",
    "frequency_control": "frequency:control_evidenced",
    "space_setpoint_number": "space_setpoint:number",
    "supply_switch": "switch:switch",
}
TUYA = ["Heating", "DHW", "Heating + DHW", "Cool", "Cool + DHW"]
def run(cell, mode):
    extra_cfg, extra_states, surface, _ = S.CELLS[cell]
    cfg = {**S.GEN_BASE, **extra_cfg, c.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
           c.CONF_PUMP_DUTY_MODE: extra_cfg.get(c.CONF_PUMP_DUTY_MODE, "control")}
    states = {**S.GEN_STATES, **{k: FakeState(v.state, attributes=dict(v.attributes)) for k, v in extra_states.items()},
              "sensor.outdoor": S.T(24.0), "sensor.indoor": S.T(24.5),
              "select.hp_mode": FakeState(mode, attributes={"options": TUYA})}
    hass, coord = S.build(cfg, states, entry_id=f"cw_{cell}_{mode}")
    if cell == "frequency:control_evidenced":
        coord._freq_map.buckets = {d: [0.04, 50] for d in range(10)}
        coord._freq_last_write = None
    asyncio.run(coord._async_update_data())
    asyncio.run(coord._async_update_data())  # a second cycle: transitions a first refresh skips
    target = surface[5:] if surface.startswith("mqtt:") else surface
    n = 0
    for dom, svc, p in hass.services.calls:
        p = p or {}
        if (dom == "mqtt" and p.get("topic") == target) or p.get("entity_id") == target:
            if dom == "select":
                continue
            n += 1
    return n
tot = 0
for w, cell in WRITERS.items():
    cool, heat = run(cell, "Cool"), run(cell, "Heating")
    tot += cool > 0
    print(f"CELL {w}\twrites[cool]={cool}\twrites[heat]={heat}")
print(f"RESULT writers_acting_in_cooling={tot} count")
```

### `cooling_space_pump.py`

```python
#!/usr/bin/env python3
"""D12-p2 cooling axis: the space circulation pump is switched off while the heat pump cools.

Metric (one line): off_writes = homeassistant.turn_off calls on the configured space circulation pump
that one real coordinator input cycle + HeatPumpOptimizerCoordinator._async_drive_pumps makes, per arm.
Count key: the service calls production sends (FakeHass.services.calls), never the config.
Instrumented: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._async_drive_pumps ->
pump_schedule:space_pump_should_run -> circulation:command.
Arms (summer: outdoor 24 C, indoor 24.5 C, no plan heat):
  cool          mode select reads "Cooling", cooling circuit (no_cooling_circuit False, the default) -> the defect
  heat          mode select reads "Heating" (null control: trimming an idle heating loop in summer is the feature)
  cool_nocirc   mode "Cooling" on an install declared no_cooling_circuit (supply_hold returns it to heating)
Perturbation: mode "Cooling" -> "Heating" must not change the count if cooling were honoured; a fix that
reads the pump mode moves `cool` to 0 and leaves `heat` at 1.
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/cooling_space_pump.py"""
import asyncio, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
import harness  # noqa
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import const as C
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

def arm(mode_state, no_circ):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("24.5", unit="°C"))
    hass.states.set("sensor.outdoor", FakeState("24.0", unit="°C"))
    hass.states.set("switch.space_pump", FakeState("on"))
    hass.states.set("select.hp_mode", FakeState(mode_state, attributes={"options": ["Heating", "Cooling", "Hot water", "Off"]}))
    cfg = {C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           C.CONF_SPACE_PUMP_ENTITY: "switch.space_pump", C.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
           C.CONF_NO_COOLING_CIRCUIT: no_circ}
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    from types import SimpleNamespace
    from homeassistant.util import dt as dt_util
    from datetime import timedelta
    now = dt_util.now()
    # an idle plan: 8 steps of zero space and DHW power starting at this step (the summer plan)
    coord._optimization_result = SimpleNamespace(
        power_schedule=[0.0] * 8, dhw_power_schedule=[0.0] * 8,
        timestamps=[now + timedelta(minutes=15 * i) for i in range(8)])
    coord._plan_is_stale = lambda *a, **k: False  # a fresh plan; staleness is not the axis
    async def run():
        await coord._update_current_state()
        await coord._async_drive_pumps()
    asyncio.run(run())
    offs = [c for c in hass.services.calls if c[1] == "turn_off" and (c[2] or {}).get("entity_id") == "switch.space_pump"]
    return len(offs)

res = {"cool": arm("Cooling", False), "heat": arm("Heating", False), "cool_nocirc": arm("Cooling", True)}
for k, v in res.items():
    print(f"RESULT off_writes[{k}]={v} count")
```

### `emitter_topo.py`

```python
#!/usr/bin/env python3
"""D12-p2 emitter axis, step 1: production describe_setup + derived model for each emitter cell.
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/emitter_topo.py OUT.json
Prints, per cell, the derived preset (presets.derive via config_flow._derive_preset, the questionnaire's
own path) and the published setup_topology (topology.describe_setup) the card draws."""
import json, sys
sys.path[:0] = ["tests", "custom_components"]
import harness  # noqa
from heatpump_optimizer import config_flow as cf, topology, presets
from heatpump_optimizer import const as C
CELLS = {}
for zones in ("one", "two"):
    for up in presets.EMITTERS:
        for lo in presets.EMITTERS:
            if zones == "one" and up != presets.EMITTER_RADIATORS:
                continue  # single zone reads the lower answer alone (en.json:68)
            ans = {C.CONF_UPPER_EMITTER: up, C.CONF_LOWER_EMITTER: lo}
            cur = {"two_zone_mode": "on" if zones == "two" else "off"}
            if zones == "two":
                cur.update({"upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0,
                            "upper_floor_heat_loss": 0.08, "lower_floor_heat_loss": 0.07})
            derived = cf._derive_preset(ans, cur)
            cfg = {**cur, **derived, **ans}
            CELLS[f"{zones}_zone upper={up} lower={lo}"] = {
                "emitters": {"upper": up, "lower": lo}, "two_zone_cfg": zones == "two",
                "derived": derived, "topo": topology.describe_setup(cfg, "en")}
json.dump(CELLS, open(sys.argv[1], "w"), default=str)
for k, v in CELLS.items():
    print("CELL", k, "two_zone=", v["topo"]["two_zone"], "slab_mass=", v["derived"].get("slab_thermal_mass"),
          "rad_frac=", v["derived"].get("radiator_power_fraction"))
```

### `emitter_card.mjs`

```javascript
// D12-p2 emitter axis, step 2: the shipped card's setup diagram for each emitter cell.
// Metric (one line): badge_mismatch = zone boxes whose type disc / accessible name says an emitter
// ("radiator" / "slab") other than the one the cell configured for that zone (single zone: the lower answer).
// Count key: the card's rendered <g class="type-badge" data-type=...> and box title, from describe_setup's
// published topology (emitter_topo.py), never the harness's config.
// Command (repo root): node <dir>/emitter_card.mjs <dir>/emitter_topo.json
// Null control: two_zone upper=radiators lower=floor (the shipped default answers) -> 0.
import fs from "fs";
import path from "path";
const RIG = path.resolve("tests/card_rig.mjs");
const { makeCardContext, loadCard, buildCard, collect, CARD_PATH, DEFAULT_SPACE, DEFAULT_DHW, planStates } = await import(RIG);
const cells = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const src = fs.readFileSync(CARD_PATH, "utf8");
const want = { floor: "slab", radiators: "radiator" };
let total = 0;
for (const [name, cell] of Object.entries(cells)) {
  const { ctx } = makeCardContext();
  const Card = loadCard(ctx, src);
  const states = {
    [DEFAULT_SPACE]: { state: "1.0", attributes: { setup_topology: cell.topo } },
    [DEFAULT_DHW]: { state: "0.0", attributes: {} },
  };
  const c = buildCard(Card, states);
  c._onCardClick && c._onCardClick({});
  c.dialog.page = "setup";
  c._render();
  const page = collect(c.shadowRoot).join("\n");
  const groups = page.split("<g>").slice(1).filter((g) => /class="setup-box"/.test(g));
  const rows = [];
  let mism = 0;
  for (const g of groups) {
    const title = (/<text class="setup-title"[^>]*>([^<]*)</.exec(g) || [])[1];
    const type = (/data-type="([a-z_]+)"/.exec(g) || [])[1];
    let zone = null;
    if (title === "House") zone = "lower";       // single zone is modelled from the lower answer
    if (title === "Upper floor") zone = "upper";
    if (title && title.startsWith("Lower floor")) zone = "lower";
    if (!zone) continue;
    const expect = want[cell.emitters[zone]];
    const bad = type !== expect || (/slab/i.test(title) && expect !== "slab");
    if (bad) mism += 1;
    rows.push(`${title}=${type}${bad ? `(configured ${cell.emitters[zone]})` : ""}`);
  }
  total += mism;
  console.log(`CELL ${name}\tbadge_mismatch=${mism}\t${rows.join(", ")}`);
}
console.log(`RESULT badge_mismatch_total=${total}`);
```

### `surface_clamp.py`

```python
#!/usr/bin/env python3
"""D12-p2 control-surface x modulation matrix: does the solve clamp planned levels to {0} U [p_min, p_max]?
Metric: per cell, OptimizationConfig.from_mapping(cfg).clamp_planned_levels (the flag the solve reads,
optimizer.py:2917) and InstallCapability.can_duty_cycle / plan_writes_power (thermal_model.py:1379-1409).
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/surface_clamp.py
Count key: the production flag, never the config."""
import itertools, sys
sys.path[:0] = ["tests", "custom_components"]
import harness  # noqa
from heatpump_optimizer import const as C, thermal_model as tm
from heatpump_optimizer.optimizer import OptimizationConfig
SURF = {
    "switch": {C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"},
    "switch+setpoint": {C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp", C.CONF_SPACE_SETPOINT_ENTITY: "number.sp"},
    "setpoint": {C.CONF_SPACE_SETPOINT_ENTITY: "number.sp"},
    "switch+displace": {C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp", C.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.d"},
    "displace": {C.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.d"},
    "switch+setpoint+freq_observe": {C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp", C.CONF_SPACE_SETPOINT_ENTITY: "number.sp",
                                     C.CONF_COMPRESSOR_FREQ_ENTITY: "sensor.f", C.CONF_FREQ_CONTROL_MODE: "observe"},
    "switch+setpoint+freq_control": {C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp", C.CONF_SPACE_SETPOINT_ENTITY: "number.sp",
                                     C.CONF_COMPRESSOR_FREQ_ENTITY: "number.f", C.CONF_FREQ_CONTROL_MODE: "control"},
}
for (s, cfg), mod in itertools.product(SURF.items(), ("auto", "on_off", "modulating")):
    c = {**cfg, C.CONF_COMPRESSOR_MODULATION: mod}
    cap = tm.probe_install(c)
    print(f"CELL {s:32s} {mod:10s} clamp={int(OptimizationConfig.from_mapping(c).clamp_planned_levels)} "
          f"can_duty_cycle={int(cap.can_duty_cycle())} writes_power={int(cap.plan_writes_power())}")
```

### `house_size.py`

```python
#!/usr/bin/env python3
"""D12-p2 house_size and tank_volume levels (objective.json population: heated area 20/140/1000 m2 paired with heat loss
0.01/0.15/1.0 kW/K), and tank_volume (DHW tank 50/200/1500 L), which s1/cells.py SKIPs at this head.
A tank level also checks the DHW plan is published (dhw_power_schedule non-empty). One setup + one full cycle each.
Metric (one line): per level, usable = the cycle returns a payload, a plan is published
(_optimization_result.power_schedule non-empty, every step finite, within [0, p_max]), and every sensor
platform entity evaluates native_value without raising; fail_cells counts levels not usable.
Count key: production's payload, OptimizationResult and entity properties.
Null control: the default level. Perturbation: --break-plan clears the plan after the cycle; fail_cells must
rise to 6. Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/house_size.py [--break-plan]"""
import asyncio, importlib.util, logging, math, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from heatpump_optimizer import const as c, sensor
logging.disable(logging.CRITICAL)
LEVELS = {"house_size=min": (20, 0.01, None), "house_size=default": (140, 0.15, None), "house_size=max": (1000, 1.0, None),
          "tank_volume=min": (140, 0.15, 50.0), "tank_volume=default": (140, 0.15, 200.0), "tank_volume=max": (140, 0.15, 1500.0)}
fails = 0
for name, (area, loss, tank) in LEVELS.items():
    cfg = {**S.GEN_BASE, c.CONF_HEATED_AREA: area, c.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: loss}
    if tank is not None:
        cfg[c.CONF_DHW_TANK_VOLUME] = tank
    why = []
    try:
        hass, coord = S.build(cfg, dict(S.GEN_STATES), entry_id=f"hs_{name.replace('=', '_')}")
        data = asyncio.run(coord._async_update_data())
        if "--break-plan" in sys.argv:
            coord._optimization_result = None
        res = coord._optimization_result
        if not isinstance(data, dict): why.append("no payload")
        if res is None or not res.power_schedule: why.append("no plan")
        else:
            pm = coord._ctx._thermal_params.max_electrical_power
            bad = [p for p in res.power_schedule if not math.isfinite(p) or p < -1e-9 or p > pm + 1e-6]
            if bad: why.append(f"{len(bad)} steps outside [0,{pm}]")
            if tank is not None and not res.dhw_power_schedule: why.append("no DHW plan")
        coord.data = data
        from harness import FakeEntry
        entry = FakeEntry(data=cfg, entry_id=f"hs_{name.replace('=', '_')}"); entry.runtime_data = coord
        added = []
        asyncio.run(sensor.async_setup_entry(hass, entry, added.extend))
        for e in added:
            e.hass = hass
            try:
                e.native_value; getattr(e, "extra_state_attributes", None)
            except Exception as err:
                why.append(f"{type(e).__name__} raised {type(err).__name__}")
        kwh = round(sum(res.power_schedule) * coord._ctx._opt_config.dt_hours, 2) if res else None
    except Exception as err:
        why.append(f"raised {type(err).__name__}: {err}"); kwh = None
    fails += bool(why)
    print(f"CELL {name}\t{'ok' if not why else 'FAIL ' + '; '.join(why[:3])}\tplan_space_kwh={kwh}")
print(f"RESULT fail_cells={fails} count")
```

