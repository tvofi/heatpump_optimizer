# D12 survey, pass 3: the items pass 2 left open

Probe seat `probe-r11-d12-survey-p3`, read-only, at `004f30d3f57ac9e9c82076b3eeba6d30821c2e62`.
Owner order (tvofi, 2026-12-05), quoted from the brief: "Generality should have no gaps when the round closes".

**Where this lands.** Pass 2 handled the same conflict the same way. This seat's role contract is a
read-only probe: it changes no tracked file and pushes to no ref but its return ref. So this report and
its harnesses (Appendix A) travel on `handoff-body/r11-d12-survey-p3`. They are not a commit on
`survey/r11-d12-generalization-p3`. The brief also asked for that commit, so it is left to a seat that may
write the branch: `pending owner confirmation`. The harnesses are copied here byte for byte. That seat can
commit each one unchanged as `dev/audit/rounds/round11/D12-survey-p3/<name>`.

- **Not re-reported:** pass 1's G1–G6 (`645103d8`) and pass 2's P2-G1..G4 (`3a1d9496`). Where pass 3 adds
  a row to one of them, the row is under Propagations.
- **Evidence labels.** MEASURED means a harness below or a committed round-11 harness produced the number at
  this head. READ means a site was read and traced, but nothing executed it.
- **Machine.** A cloud container with 4 vCPU and `OPENBLAS_CORETYPE=Haswell`.
  `tools/audit/seat/cloud-setup.sh --check` = OK. Every count is exact. Every CPU figure is provisional.
- **Harness template.** Every Python harness builds its plant with round 11's
  `dev/audit/rounds/round11/D12/s3/surfaces.py` `build` and drives real `_async_update_data` cycles.
  Each counts what production sent (`FakeHass.services.calls`) or published (coordinator data and learner
  state). Run from the repo root: `PYTHONPATH=tests/hastub python3 <dir>/<name>`.

## Gaps

### P3-G1. On a two-zone install with no indoor sensor, the lower-floor loss learner learns from the 21.0 °C stand-in (MEASURED, item 6)

- **Claim:** `coordinator._async_learn_lower_floor_loss` (`coordinator.py:5740-5826`) replays the lower
  zone over each interval, starting the upper zone at the house state.
  - With no indoor sensor, that state is the 21.0 °C constant (P2-G1).
  - The replay's predicted lower temperature is coupled to it through `inter_zone_transfer`
    (`thermal_model.py:4257`).
  - The residual against the real lower-floor sensor drives the Newton step (`coordinator.py:5790`,
    `:5807`).
  - No gate stops this. The learner checks only `two_zone_enabled` and the lower-floor sensor
    (`coordinator.py:5768`). Its `_learning_frozen(CONF_INDOOR_TEMP_ENTITY, …)` call (`:5770`) lets an
    unconfigured slot through by design (`thermal_model.py:1610-1616`).
  - It never calls `learner_room_unread`, which freezes the house learner (`coordinator.py:5616`).
  - The wrong ratio is saved, published as `lower_floor_loss_ratio` (`coordinator.py:7751`,
    `sensor.py:2083`) and read by the solve.
- **Harness:** `lower_floor_no_indoor.py`.
  - It runs 96 real `_update_current_state` cycles of 0.5 h each, which run `_async_learn_lower_floor_loss`.
  - The plant is a frozen copy of the coordinator's own model at steady state under P kW, at −3 °C. Its
    true ratio is 1.0, and its sensors read the plant's true temperatures.
  - `--solve` then runs one real cycle at the learned ratio and one at 1.0.
  - **Metric:** `lower_floor_loss_ratio` after 96 cycles, plus the accepted updates
    (`_lower_floor_loss_samples`). The true value is 1.000.

  | Arm (two zones, lower-floor sensor unless stated) | P=1.15 (upper 18.77 °C) | P=1.29 (21.17 °C) | P=1.43 (23.58 °C) | Updates |
  |---|---|---|---|---|
  | indoor sensor mapped (**null control**) | 1.0005 | 1.0000 | 0.9999 | 95 |
  | no indoor sensor | **1.5995** | 0.9576 | **0.4416** | 95, every replay starting at 21.0 |
  | no indoor, room list mapped reading the true upper | 1.5995 | 0.9576 | 0.4416 | 95 |
  | no indoor, no lower-floor sensor | 1.0000 | 1.0000 | 1.0000 | 0 (gate at `:5768`) |
  | indoor, no lower-floor sensor | 1.0000 | 1.0000 | 1.0000 | 0 |

  The P=1.43 column was re-run by this seat: identical. The other two columns are the measuring
  sub-probe's numbers, from the same harness.
- **What reaches the plan (`--solve`):**
  - P=1.43, no indoor: the published ratio is 0.442 and the model's lower-floor U is 0.0309, against a
    true 0.0700. Planned space heat is 9.761 kWh, against 17.969 at ratio 1, so **46 % less**.
  - P=1.15, no indoor: 38.39 against 31.41 kWh, so **22 % more**.
  - Null control (indoor) at P=1.43: 11.179 against 11.135 kWh.
- **Perturbation:**
  - P moves the true upper temperature. The ratio's error tracks the sign and size of
    (21.0 − true upper): +0.60, −0.04 and −0.56.
  - Removing the indoor sensor alone moves the ratio from 0.9999 to 0.4416.
  - The learner moves at its trust-region limit (`learner_newton_step`, `thermal_model.py:3066`), so
    about 48 h is enough to get there.
- **Room-list axis:** a mapped room list does not act as the indoor measurement. The result is
  byte-identical, because the room list feeds `rooms.record`'s side table (`coordinator.py:6593`) and the
  replay still starts at 21.0.
- **Severity:** high. A wrong learned parameter is persisted and published, and it moves the plan's
  energy by −46 % or +22 %: wrong comfort or wrong money, silently. It is bounded only by
  `LOWER_FLOOR_LOSS_RATIO_MIN/MAX`.
- **Rule that enumerates the seams:** every learner that reads `_current_state.room_temperature` or the
  replay's upper start:
  `grep -n "_replay_step\|room_temperature" custom_components/heatpump_optimizer/coordinator.py`.
  Each one must be gated by `thermal_model.learner_room_unread`, or by the group's room-evidence
  replacement.
- **Owner:** `coordinator.py` `_async_learn_lower_floor_loss`.
  **Group: fold into `R11-D12-no-indoor-learners`.** This is the fourth room-reading learner left out of
  `learner_room_unread`, beside the house learner (`:5616`), `_record_accuracy` (`:9771`) and sysid
  (`sysid.py:1752`). The design note at `0a128b28` raised it as unmeasured. This measurement closes that.

### P3-G2. The peak guard engages and publishes "suppressing" on an install where it has no lever (MEASURED, lead 2)

- **Claim:** the guard has exactly two levers:
  - DHW suppression: `ThermalState.peak_guard_active`, `coordinator.py:6106`, read by
    `dhw_planner.py:1233`.
  - The 2 °C displace nudge: `async_publish_current_action`, `coordinator.py:7474`, which reaches only
    the ECL110 topics and `CONF_HEAT_CURVE_DISPLACE_ENTITY` (`heat_curve.py:279-310`).

  Registration checks only that the guard is enabled and that a meter exists (`coordinator.py:8504-8512`),
  and the option is offered unconditionally (`config_flow.py:1917`). So an install with no DHW and no
  curve surface latches the guard. It then publishes `peak_guard_suppressing=True` (`coordinator.py:7868`,
  `payload.py:918`, and the `comfort_at_risk` event's data, `notifier.py:137`), while nothing is held back.
  - `docs/automations.md:147` documents that field as "the peak guard is holding heating back".
  - The option text promises it "holds back electric hot water and nudges the heat curve down"
    (`strings.json:1450`, `docs/configuration.md:1337`).
- **Harness:** `peak_guard_lever.py`. Instrumented: `coordinator:HeatPumpOptimizerCoordinator._on_power_event`,
  which calls `power_guard:GuardState.update`. Two 6 kW house events over a 2.3 kW fuse, against a quiet
  0.5 kW run, then the next real cycle.
- **Metric:** effect = the multiset difference of actuator service calls between the engaged run and the
  quiet run. The flag is `data["peak_guard_suppressing"]`.

  | Arm | Flag | Effect |
  |---|---|---|
  | no DHW, no curve surface (supply switch and flow set-point present) | True | **0** |
  | + ECL110 `/set` topic (null control) | True | 3 (displace 1 instead of 3) |
  | + offset number entity (null control) | True | 1 |
  | + DHW tank, no curve surface (null control) | True | 2 (first-2 h DHW plan 5.6 → 2.8 kWh) |

  `RESULT suppressing_published_with_no_effect=1`. This seat re-ran the harness: identical.
- **Perturbation:** adding any one lever moves the effect from 0 to 1–3, while the flag stays True.
- **Room-list axis:** `--rooms` gives identical results.
- **Severity:** medium. A published value and a documented event field state an action that does not
  happen, and the guard is offered on an install where it cannot act.
- **Rule that enumerates the seams:** every reader of the guard's state:
  `grep -n "peak_guard\.\(suppressing\|active\)\|peak_guard_active" custom_components/heatpump_optimizer/*.py`.
- **Owner:** `coordinator.py` `_async_setup_peak_guard` and `_async_peak_guard_transition`
  (`8494-8626`), and `power_guard.py`.
  **Group: new `R11-D12-peak-guard-lever`, size S.** No open group fits.

### P3-G3. A clamped (on/off) compressor plans above the silent-mode ceiling when its floor is above it (MEASURED, lead 5)

- **Claim:** `silent_mode.caps()` sets the ceiling at `max(fraction, 0.6) × p_max` (`silent_mode.py:438`).
  - In `optimizer._projection` (`optimizer.py:532-543`), the clamped branch is `_realize_draw(True, …)`,
    which calls `thermal_model._onto_band` (`:1717`).
  - `_onto_band` raises every sub-floor step to `p_min` and ignores the per-step cap. `_stage_box`
    (`optimizer.py:639`) does the same for DHW.
  - Where `p_min` is above the cap, the plan runs over the ceiling. Nothing reports it:
    `predictive_info.power_cap_breach_c` is 0.0 in every arm.
  - `docs/configuration.md:1340` states the contract: "Inside those hours the plan's power ceiling is this
    share of the maximum".
  - `_run_plans`' docstring (`optimizer.py:559`) says "a cap under the floor [is] held by every mask".
    The duty-cycle branch holds it. The clamped branch does not.
- **Harness:** `silent_cap_onoff.py`. Instrumented: `silent_mode:compose`/`caps`, then
  `optimizer:_realize_draw`. Setup: the surfaces.py GEN plant plus a metered surface, silent window
  00:00–23:59, fraction 0.6, `p_max` 3.5 kW, so the cap is 2.1 kW.
- **Metric:** the number of published plan steps (space + DHW) inside the window whose total exceeds the
  cap.

  | Arm | Steps over the cap | Max total |
  |---|---|---|
  | on_off, `p_min` 3.0 | **67/96** | 3.30 kW |
  | on_off, `p_min` 2.2 | 68/96 | 2.98 kW |
  | on_off, `p_min` 1.2 (perturbation) | 0 | 2.10 kW |
  | modulating, `p_min` 3.0 (**null control**) | 0 | 2.10 kW |
  | on_off, `p_min` 3.0, no silent window (reference) | 49 | 3.50 kW |

  This seat re-ran the harness: identical.
- **`--nodhw`:** with `p_min` 3.0, the plan publishes 60 space steps at 2.1 kW. Those are below `p_min`,
  which the on/off band {0} ∪ [p_min, p_max] does not allow. So one of the two contracts breaks either way.
- **Perturbation:** lowering `p_min` from 3.0 to 1.2, or switching on_off to modulating, takes 67 to 0.
- **Room-list axis:** `--rooms` gives identical results.
- **Severity:** medium. The plan is wrong, but only on clamped installs with `p_min` above 0.6 × `p_max`
  and a silent window configured.
- **Rule that enumerates the seams:** every per-step cap the clamped projection must honour:
  `grep -n "power_caps_extra\|caps(" custom_components/heatpump_optimizer/optimizer.py custom_components/heatpump_optimizer/silent_mode.py`.
  The same bypass very likely reaches the fuse guard's and the capacity envelope's caps when they fall
  below `p_min`. That is READ only, not measured.
- **Owner:** `optimizer.py` `_projection` / `_stage_box`, and `thermal_model._onto_band`.
  **Group: new `R11-D12-clamped-caps`, size M, design first.** No open group fits. The design must first
  rule which contract wins when cap < `p_min`: the ceiling (switch the step off, as the duty branch does)
  or the compressor floor (refuse the window, with a notice).

### P3-G4. On a no-DHW install, panning the card's chart into history adds a "DHW heating" series and tooltip row (MEASURED, item 2)

- **Claim:** `HistorySource.absorb` (card `:7578`) writes `dhw_power = 0` for every action row that
  carries `power_kw`. `HeatPumpActionSensor` always publishes that attribute. So on a no-DHW install,
  panning into the past gives `dhw_slots` data, and every past hover adds "DHW heating: 0 kW".
  The live chart is clean.
- **Harness:** `chart_parts.mjs`, on this head's fresh `cells.py --dump` (337 plants). It freezes the clock
  at the plan's first step and opens the dialog's plan page. It hovers every forecast step plus a 9-px
  sweep through the real `_onPointerMove`, then pans 12 h back through a stubbed `hass.callApi` history
  built from each plant's own states, and hovers the past.
- **Metric:** for each part, the plants without that part where it is drawn or named (live / history),
  plus the plants with that part where it renders live (null control).
- **Result:** DHW `invented_history` = **134 of 134** no-DHW plants; `invented_live` = 0; throws 0.
  - Null control: DHW present renders live on 203 of 203.
  - Perturbation `--arm gate-dhw-hist` (an in-memory gate on a published DHW forecast) moves 134 to 0
    and leaves present at 203 of 203.
- **Severity:** low. The 0 kW row is not numerically false, but it names a channel the install lacks.
- **Owner:** the card's `HistorySource.absorb`.
  **Group: new `R11-D12-card-chart-parts`, size S** (together with P3-G5). `R11-D12-card-buffer-label`
  (#4116) owns the setup diagram, which is another mechanism, so this does not fold in there.

### P3-G5. The card's live tank-temperature point falls back to a suffix scan and shows another entity's value (MEASURED, item 2)

- **Claim:** `_buildSeries` reads the tank probe through `plan.statNumber("_dhw_temperature")`.
  - That calls `PlanSource.statEntity` (card `:7169-7213`). After the prefix derivation fails, it falls
    back to scanning every `sensor.*_dhw_temperature` with no shape check.
  - This integration's own tank sensor is not created, or is registry-disabled, without hot water or
    without a probe (`entity.py` `DHWEntityMixin`). So any other entity with that suffix is read. A second
    optimizer entry's sensor would be, or a heat-pump integration's `*_dhw_temperature`.
  - `overlayDhwDisplay` then draws a "DHW tank temperature" point and tooltip row with that value.
  - The card's own history path states the rule this breaks (`HistorySource.entityIds`, card
    `:7340-7353`): "The two optional probes have no shape a foreign thermometer lacks, so they are never
    scanned for."
- **Harness:** `chart_parts.mjs --arm registry`. It drops this integration's sensors that read
  unavailable, as the registry does, and adds a foreign `sensor.vp_dhw_temperature` = 48.5.
- **Metric:** plants that show the foreign value as their tank. Arm `registry`:
  `foreign_probe_dhw_absent` = **134 of 134** no-DHW plants, and `foreign_probe_dhw_present` = 12 DHW plants
  with no probe.
  - Arm `none`: 0 and 1. The 1 is a DHW plant whose dump already carries a non-optimizer `*_dhw_temperature`.
    That is READ, not separately traced.
- **Perturbation:** `--arm registry-noscan` disables the scan for this suffix in memory and moves the
  counts to 0 and 1. `invented_live` for the other parts is unchanged.
- **Severity:** medium. The card shows a wrong value: another entity's temperature, labelled as this
  install's tank. It needs a foreign entity with that suffix, which is common on heat-pump integrations.
- **Rule that enumerates the seams:** every `statNumber(` / `statEntity(` call whose suffix has no shape
  check: `grep -n "statNumber(\|statEntity(" custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`.
- **Owner:** the card's `PlanSource.statEntity` / `_buildSeries`.
  **Group: `R11-D12-card-chart-parts`, size S**, with P3-G4.

### P3-G6. The curve learner runs and publishes a bias on an install with no heat-curve surface (MEASURED, lead 1)

- **Claim:** `curve_learning_enabled` is offered unconditionally (`config_flow.py:1956`, no `when=`).
  - `_track_curve_comfort` (`coordinator.py:8970-9021`) learns with no surface check.
  - The bias is applied only in `async_publish_ecl110_command` (`coordinator.py:7448-7449`), whose only
    sink is `heat_curve.publish` (the ECL110 topics or the curve entity).
  - With neither configured, the learner walks the bias down. It publishes the bias as
    `data["heat_curve"]["bias_k"]` (`coordinator.py:7821`) and, on a comfort miss, logs
    "Comfort miss … with curve bias … applied; bias reset to 0" (`curve_learning.py:112`). Nothing ever
    applied it.
- **Harness:** `curve_learner_no_surface.py`. It feeds 22 comfortable days through the real
  `_track_curve_comfort`, then runs a real cycle and `async_publish_current_action`, with the bias as
  learned and with it zeroed.
- **Metric:** the learned `bias_k`, and the change the bias makes to what production sends.

  | Arm | `bias_k` | Applied to a write |
  |---|---|---|
  | no curve surface | −1.4 | 0 (no write either way) |
  | no curve surface, room list mapped | −1.4 | 0 |
  | offset number entity (**null control**) | −1.4 | −1 K (written −1 instead of 0) |

  `RESULT learned_unapplied_arms=2`.
- **Perturbation:** `--learning-off` gives `learned_unapplied_arms=0` and `null_offset_applied_k=0`.
- **Severity:** low, hygiene. A learner runs and publishes a correction for a plant part the install
  does not have, and its log claims the correction was applied.
- **Rule that enumerates the seams:** every reader of `curve_learning_enabled`:
  `grep -n "curve_learning_enabled" custom_components/heatpump_optimizer/*.py`.
- **Owner:** `coordinator.py` `_track_curve_comfort` and the `config_flow.py` row.
  **Group: new `R11-D12-curve-learner-surface`, size S.** No open group fits.

## Voided leads

- **Lead 3: the slab seed accepts a floor-return probe on radiators.** VOID: reachable, but by design, and
  its effect is bounded.
  - `CONF_FLOOR_RETURN_TEMP_ENTITY` carries no `when=` (`config_flow.py:1669`), so a radiator install can
    map it. The seed ignores the emitter (`coordinator.py:6491-6494`; `thermal_model.py:5033-5036`).
  - On a radiator install the "slab" store is the radiator loop by design (`presets.py:150-157`,
    `:216-218`). Its derived mass is 0.28 kWh/K, against 14.0 on a floor install, and return + 1 is a fair
    reading of the loop's mean.
  - Harness `slab_seed_emitter.py`, room 20.4 °C, outdoor −3 °C. A 30 °C probe cuts the floor install's
    24 h plan by 28.6 kWh (to 0; the null control, where the seed is the slab), and the radiator plan by
    only 1.05 kWh (4.3 %).
  - Probes of 33, 36 and 40 °C are refused on both emitters: `floor_return_implausible` is raised and the
    plan equals the no-probe plan.
  - Perturbation `--bound 30` (the 12 K bound raised by monkeypatch): the radiator plan moves 1.43, 1.66
    and 2.08 kWh, and the floor plan drops to 0.
  - `--outdoor -15` and `--rooms` show the same pattern.
  - Residual, hygiene and off-label: the `floor_return_implausible` wording on a radiator return mapped
    into a floor-only field. That is D4 or D5 wording, not D12.
- **Lead 4: the two-zone published lower set-point `span + 1.0`.** VOID for D12: the formula never reads
  the emitter.
  - `Optimizer._zone_setpoints` (`optimizer.py:3968-3988`) is published only. It goes through
    `entity.py:129-145` to the climate entity and two sensors.
  - Harness `lower_setpoint_emitter.py` wraps the real `_zone_setpoints`. The maximum of
    (lower set-point − `max_temp`) is +0.90 K on floor (the null control) and +1.00 K on radiators, and
    the 0.1 K difference comes from the power schedules.
  - Perturbation `--max 25`: 1.00 K on both. `--rooms` gives identical results.
  - Carry to D2/D17, not D12: on every two-zone plant the published `lower_floor_setpoint` reaches 1.0 K
    above the user's `max_temperature`, through an undocumented constant. Display only, medium-low.

## Recommended groups

| Group | Gaps | Size | Combination matrix (each row tested) | Null control |
|---|---|---|---|---|
| `R11-D12-no-indoor-learners` (fold-in) | P3-G1 | as designed | indoor {mapped, absent} × lower-floor sensor {mapped, absent} × room list {absent, mapped} × zones {one, two} × true upper {below, at, above 21.0} | indoor mapped: ratio within 1e-3 of truth; one zone: learner never runs |
| `R11-D12-peak-guard-lever` (new) | P3-G2 | S, direct fix | DHW {absent, present} × curve surface {none, ECL110 set, ECL110 legacy, number offset, persistent} × meter {absent, present} | any lever present: effect > 0 and flag True, exactly as before; guard disabled: byte-identical |
| `R11-D12-clamped-caps` (new) | P3-G3 | M, design first | modulation {on_off, modulating, auto + switch & set-point} × p_min {below, above the cap} × cap source {silent window, fuse guard, capacity envelope} × DHW {absent, present} | modulating and on_off with p_min below the cap: plan byte-identical; no silent window: goldens unchanged |
| `R11-D12-card-chart-parts` (new) | P3-G4, P3-G5 | S, direct fix | DHW {absent, present} × probe {mapped, absent} × foreign `*_dhw_temperature` {absent, present} × view {live, history pan} | DHW present with probe: rendered_live 203/203 unchanged; card_cells `card_fail_plants=0` |
| `R11-D12-curve-learner-surface` (new) | P3-G6 | S, direct fix | curve surface {none, ECL110 set, ECL110 legacy, number offset, input_number offset, persistent} × learning {on, off} × room list {absent, mapped} | a surface present: the bias reaches the write as before (−1 K in the offset arm) |

## Direct-fix list

- **P3-G2 `R11-D12-peak-guard-lever`.** The failing test is `peak_guard_lever.py`
  `suppressing_published_with_no_effect` = 0. The fix gates registration, or the published flag, on a
  lever existing (a DHW plan or a curve surface), with a config notice like the existing "dormant" warning.
  Check that the option row is not offered without a lever.
- **P3-G4 + P3-G5 `R11-D12-card-chart-parts`.** The failing tests are `chart_parts.mjs`
  `invented_history` = 0 for DHW on no-DHW plants (gate `dhw_power` on a DHW plan), and
  `foreign_probe_dhw_absent` = 0 and `foreign_probe_dhw_present` = 0 under `--arm registry` (no suffix scan
  for the optional probes, the rule `HistorySource.entityIds` already states).
- **P3-G6 `R11-D12-curve-learner-surface`.** The failing test is `curve_learner_no_surface.py`
  `learned_unapplied_arms` = 0, with `null_offset_applied_k` still −1.
- P3-G1 is not a direct fix: it folds into the designed group. P3-G3 needs a design first.

## Propagations (into the named open group's brief, by `finding-propagation.md`)

- **`R11-D12-cooling-writers` (#4114): item 1, the heat-curve number offset and frequency control under
  cooling** (MEASURED, `cooling_writers_live.py`).
  - Pass 2's arm was vacuous for a second reason besides the plant: `surfaces.py` starts the offset entity
    at −3, which is the plan's own target on this plant, so the entity arm "holds" and writes in neither
    mode. With the entity reading +4, the heating arm writes.
  - At `004f30d3`, outdoor −3 °C, indoor 20.4 °C:

    | Writer | Writes, Heating | Writes, Cool |
    |---|---|---|
    | number offset | 1 | **1** |
    | input_number offset | 1 | **1** |
    | persistent curve | 1 | **1** |
    | frequency control | 1 | **0 (guarded)** |
    | valve `smart_write` (positive control) | 1 | 1 |
    | space set-point (positive control) | 1 | 0 |

    `RESULT writers_acting_in_cooling=4`, `vacuous_cells=0`. The pattern is the same with `--rooms` and at
    outdoor 24 °C / indoor 24.5 °C; at the summer point the frequency arm is vacuous, so the winter point
    is the measurement.
  - **The same harness at that group's handoff head `3b2cdf00`:** `writers_acting_in_cooling=0`,
    `vacuous_cells=0`, and every heating arm still writes. The fix closes all three curve kinds.
  - Rows for the group's matrix:
    - "curve surfaces present" must enumerate number offset, input_number offset and persistent, each as
      its own row.
    - Each row must start the entity off the plan's target. Otherwise the row is vacuous, as pass 2's was.
  - Frequency control in Cool is guarded at this head (`_commanded_split` zeroes space). That supports the
    group's `FREQUENCY_RESTORE cooling=False` disposition for Cool. Cool + DHW remains the group's lead.
- **`R11-D12-no-indoor-learners`:** P3-G1 above, plus one unverified lead on the lower-floor-sensor axis.
  - With the indoor sensor mapped and no lower-floor sensor, the house learner's `house_heat_loss_scale`
    drifts to 0.81 over 96 cycles at all three powers (`lower_floor_no_indoor.py`, arm
    `indoor_no_lower`). The null control (lower sensor mapped) holds it at 1.000.
  - Suspected cause: the modelled lower zone stands in as a room temperature (`coordinator.py:6506`,
    `:6682`) and is replayed through the coupling term.
  - Not measured to the bar. It is the same class, so the group's matrix should carry the lower-floor
    sensor {mapped, absent} axis.

## Non-findings (checked and guarded; the denominator)

- **Item 2, `card_cells.mjs` over every plant** (MEASURED). On this head's fresh
  `cells.py --quiet --dump`, plus `--decl`:
  - `card_runs=337`, `card_fail_plants=0`, `card_single_zone_plants=140`,
    `card_zone_traces_on_single_zone=0`.
  - Perturbation `--poison sensor.heat_pump_optimizer_plan_space_heating`: `card_fail_plants` stays 0.
    Every attribute read the folded card and the dialog pages make is guarded, so that metric's
    perturbation is not reachable by attribute poisoning. The zone metric's perturbation is
    `chart_parts.mjs --arm poison-zone`, which moves zone `invented_live` from 0 to 140 of 140.
- **Item 2, the chart, history and tooltip code per plant part** (MEASURED, `chart_parts.mjs`, 337 plants,
  0 throws in 5 arms).

  | Part | Plants without it: invented live / history | Plants with it: rendered live |
  |---|---|---|
  | DHW | 0 / 134 (P3-G4) | 203/203 |
  | zones | 0 / 1 | 197/197 |
  | wood | 0 / 0 | 202/202 |
  | PV | 0 / 0 | 1/2 |
  | buffer, frequency, cooling, rooms | 0 / 0 | not drawn by design: `SERIES_DEFS` (card `:2638-2823`) has no series for them |

  - The single zone history hit is `two_zone_mode=off [reference]`, which maps a lower-floor probe. The
    chart draws that real sensor as "Lower floor", which is not invented.
  - Cooling shows only as the space-blocked note.
  - The PV "present, not rendered" cell is the lead under Carry.
- **Item 5, `surface blueprint` ×5** (MEASURED). `blueprints.py` on the fresh dump: `bp_pairs=1011`,
  `bp_fail_pairs=0`, `bp_event_misses=0`, `bp_fail_blueprints=0`.
  - Round 11's perturbation `--drop-attr cheaper_windows` is vacuous at this head: `bp_fail_pairs` stays 0,
    because `binary_sensor.heat_pump_optimizer_wood_cheaper` reads `unavailable` on all 337 plants, so the
    attribute check is skipped.
  - The live perturbation `--drop-attr manual_override` gives `bp_fail_pairs=337` and
    `bp_fail_blueprints=1`.
  - **The wood-ready arm**, as round 11 ran it: `cells.py --quiet --wood-ready --dump` over the 9 wood
    levels (`fail_cells=0`, `cpu_s=280.4` provisional) puts `wood_cheaper` live. `blueprints.py` then gives
    `bp_pairs=64` and `bp_fail_pairs=0`, and `--drop-attr cheaper_windows` gives `bp_fail_pairs=16` and
    `bp_fail_blueprints=1`. So the wood blueprint's own reads are live and covered.
- **Item 1, frequency control under cooling** (MEASURED): guarded, 1 write in Heating and 0 in Cool on the
  same plant.
- **Pass 1/2 levels re-run in passing:** the fresh dump ran 193 cells (338 runs, 14 skipped by design) with
  `fail_cells=1`, the documented `CONF_PRICE_ENTITY=absent` refusal ("Price entity is empty").
  `cpu_s=6329.1` (provisional, `load1=1.00`, `thread_factor=1.000`).

## Carry (outside this pass's six items; never dropped)

- **Carry: PV present renders nothing.** `CONF_PV_PRODUCTION_ENTITY=present [reference]` publishes
  `pv_surplus` null on all 96 steps, on both the round-11 dump and this head's fresh dump (PV rendered live
  on 1 of 2 plants with PV). Owner: the coordinator's PV seam. A lead for D12 pass 4 or the PV owner, not
  measured to the bar.
- **Carry: lead 4's +1.0 K above `max_temperature`.** For D2/D17 (above).
- **Carry: D4.** The current quarter-hour step drops out of the chart window once now passes its start
  (`buildSeries` filters `t < windowStart`, card `:6537`).
- **Carry: D5.** `tests/finite_boundary.py` `_native_alias_check`'s docstring calls the supported floor
  2025.2.0, while `hacs.json` declares 2025.6.0.

## Coverage (the denominator)

- **Enumerator:** `python3 tools/audit/enumerate.py d12-cells`. It prints 207 lines at this head: 201
  `level` lines and 6 `surface` lines. Pass 3's universe is the six brief items plus the room-list axis.
  The enumerator lists no room-list level, so this seat drove that axis by hand.
- **Item 1, the heat-curve number offset and frequency control under cooling.** Reached, MEASURED.
  - `cooling_writers_live.py`: 6 writers × {Heating, Cool}, at four plant points (default, `--rooms`,
    summer, `--offset-reading -3` to reproduce the vacuity).
  - `vacuous_cells=0` at the default point. Every verdict stands on a heating arm that writes.
  - The same harness was run at `3b2cdf00`, the cooling-writers fix head.
- **Item 2, the full card-per-plant run and the chart, history and tooltip code.** Reached, MEASURED.
  - `card_cells.mjs` over all 337 plants of this head's fresh dump.
  - `chart_parts.mjs` × 5 arms over the same 337 plants, for each of DHW, wood, PV, zones, rooms, cooling,
    buffer and frequency.
  - Buffer, frequency, cooling and rooms have no chart series by design. Those cells are 0 invented, with
    no present arm to render.
  - The rooms cell is thin: the dump's plants carry no room list (`present=0`), because the enumerator has
    no room-list level. The card draws no room series anywhere (`SERIES_DEFS`), so no room cell can invent
    one.
- **Item 3, `level ha_version_typed=2026.11.3`.** Reached, READ. **A test-infrastructure gap, not a
  generality gap.**
  - `tests/requirements-typing.txt:1422` pins `homeassistant==2026.11.3` for the `typing` job
    (`.github/workflows/tests.yml:777-850`), which is a required context
    (`tools/policy/fixtures/required-contexts.json:55`, `tests / typing`). That job runs mypy against real
    2026.11.3 type information: a static check, not a runtime check.
  - At runtime, `nightly-ha` (`tests.yml:1470-1503`, `nightly.yml:569-591`, composite action
    `.github/actions/nightly-ha/action.yml:50-74`) runs two images. One is `floor`, resolved from
    `hacs.json` (2025.6.0). The other is `stable`, a floating tag. No arm is pinned to 2026.11.3, so it is
    exercised at runtime only while `stable` happens to be a 2026.11.x release.
  - `tests/finite_boundary.py` `_native_alias_check` models 2026.11's climate native-name change against
    stub base classes. `tests/ha_contract.py` reads upstream at the floor only (`UPSTREAM = "2025.6.0"`,
    `:67`).
  - **What would cover it:** a third `nightly-ha` matrix arm, `image: typed`, resolved by the composite
    action from `tests/requirements-typing.txt`, the same way `floor` is resolved from `hacs.json`.
  - Why this is not D12: the integration has no install-visible behaviour that branches on this exact
    version, and the 2026.11 API change has a pinned stub check. Owner: the CI lane owner (`tests.yml` /
    `nightly.yml`, code-owned policy). It is not one of the D12 groups.
- **Item 4, pass 2's Leads 1–5.** All reached, MEASURED.
  - Lead 1 → P3-G6.
  - Lead 2 → P3-G2.
  - Lead 3 → VOID.
  - Lead 4 → VOID (D2/D17 carry).
  - Lead 5 → P3-G3.
- **Item 5, `surface blueprint` ×5.** Reached, MEASURED. `blueprints.py` was run once on the fresh dump
  (1011 pairs), plus the wood-ready arm (64 pairs) with live perturbations.
- **Item 6, the two-zone, no-indoor `_async_learn_lower_floor_loss`.** Reached, MEASURED → P3-G1.
  - 5 arms × 3 powers, including the null control with the indoor sensor mapped and the room-list arm.
- **The room-list axis (`CONF_ROOM_TEMPERATURE_ENTITIES` present / absent), driven by hand:**

  | Item | Room-list result |
  |---|---|
  | 1 (`--rooms`) | identical verdicts |
  | Lead 1 (`nosurf_rooms`) | identical |
  | Lead 2 (`--rooms`) | identical |
  | Lead 3 (`--rooms`) | identical |
  | Lead 4 (`--rooms`) | identical |
  | Lead 5 (`--rooms`) | identical |
  | Item 6 | `no_indoor_rooms`: byte-identical to no indoor; the room list is not the indoor measurement |
  | Item 2 | the card has no room series |
  | Item 5 | no blueprint reads a room entity |

- **Not reached:** none of the six items or the room-list axis. Out of this pass's scope, and kept
  for the next pass:
  - `level ha_version_floor=2025.6.0`: CI's `nightly-ha` floor arm covers it, and this seat has no Home
    Assistant image.
  - The leads under Carry.
- **Comms:** the heartbeat ran, and `handoff-wip/r11-d12-survey-p3-comms` was live. The inbox stayed
  empty.

## Appendix A: harnesses

Each one is committed unchanged as `dev/audit/rounds/round11/D12-survey-p3/<name>` by a seat that may
write the branch. They were run from the repo root with `PYTHONPATH=tests/hastub` (Python) or
`HPO_PLANDATA=<private dir>` (node).

### `cooling_writers_live.py`

```python
#!/usr/bin/env python3
"""D12-p3 item 1: the heat-curve number offset and frequency control under cooling, on a plant whose
heating arm DOES write (pass 2's cooling_writers.py arm was vacuous: its heating null made no write).

Metric (one line): writes[arm] = service calls production made to the writer's configured entity in two
real HeatPumpOptimizerCoordinator._async_update_data cycles, select writes excluded.
Count key: FakeHass.services.calls (what production sent), never the config.
Arms per writer, same plant, same outdoor/indoor (the --outdoor/--indoor pair, default -3 / 20.4):
  heat   mode select "Heating"  -> must be > 0, else the writer's cell is VACUOUS and reports no verdict
  cool   mode select "Cool"     -> supply_hold.py:3-5 policy says 0
Room-list axis: --rooms adds CONF_ROOM_TEMPERATURE_ENTITIES (two thermostats) to every arm.
Plant: dev/audit/rounds/round11/D12/s3/surfaces.py GEN_BASE + that file's surface cells + a Tuya-style mode select.
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/cooling_writers_live.py [--outdoor X --indoor Y] [--rooms] [--offset-reading R]
Perturbation: the select state is the axis; a fix gating the writer on pump_arbiter.cooling_mode moves
writes[cool] to 0 and leaves writes[heat]."""
import asyncio, importlib.util, logging, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
argv = sys.argv[1:]
def opt(n, d):
    return float(argv[argv.index(n) + 1]) if n in argv else d
OUT, IND, ROOMS = opt("--outdoor", -3.0), opt("--indoor", 20.4), "--rooms" in argv
# --offset-reading R: the curve-offset entities' starting state. Surfaces.py starts them at -3, which is the
# plan's own target on this plant, so the arm "holds" and writes nothing in either mode (vacuous); +4 owes a write.
OFFR = opt("--offset-reading", 4.0)
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from harness import FakeState
from heatpump_optimizer import const as c
logging.disable(logging.CRITICAL)
WRITERS = {
    "heat_curve_number_offset": "heat_curve:number_offset",
    "heat_curve_input_number_offset": "heat_curve:input_number_offset",
    "heat_curve_number_persistent": "heat_curve:number_persistent",
    "frequency_control": "frequency:control_evidenced",
    # pass 2's live writers, re-run as the harness's own positive control
    "mixing_valve_smart_write": "mixing_valve:smart_write_number",
    "space_setpoint_number": "space_setpoint:number",
}
TUYA = ["Heating", "DHW", "Heating + DHW", "Cool", "Cool + DHW"]
def run(cell, mode):
    extra_cfg, extra_states, surface, _ = S.CELLS[cell]
    cfg = {**S.GEN_BASE, **extra_cfg, c.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
           c.CONF_PUMP_DUTY_MODE: extra_cfg.get(c.CONF_PUMP_DUTY_MODE, "control")}
    states = {**S.GEN_STATES, **{k: FakeState(v.state, attributes=dict(v.attributes)) for k, v in extra_states.items()},
              "sensor.outdoor": S.T(OUT), "sensor.indoor": S.T(IND),
              "select.hp_mode": FakeState(mode, attributes={"options": TUYA})}
    if ROOMS:
        cfg[c.CONF_ROOM_TEMPERATURE_ENTITIES] = ["climate.r1", "climate.r2"]
        for r, t in (("climate.r1", IND - 0.3), ("climate.r2", IND + 0.2)):
            states[r] = FakeState("heat", attributes={"current_temperature": t, "temperature": 21.0})
    for k in ("number.curve_off", "input_number.curve_off"):
        if k in states:
            states[k] = FakeState(str(int(OFFR)), attributes=dict(states[k].attributes))
    hass, coord = S.build(cfg, states, entry_id=f"cwl_{cell}_{mode}_{ROOMS}")
    if cell == "frequency:control_evidenced":
        coord._freq_map.buckets = {d: [0.04, 50] for d in range(10)}
        coord._freq_last_write = None
    asyncio.run(coord._async_update_data())
    if cell == "frequency:control_evidenced":
        coord._freq_last_write = None
    asyncio.run(coord._async_update_data())
    target = surface
    calls = [(d, s, (p or {}).get("value", (p or {}).get("temperature"))) for d, s, p in hass.services.calls
             if (p or {}).get("entity_id") == target and d != "select"]
    return len(calls), calls[:3]
viol = vac = 0
for w, cell in WRITERS.items():
    heat, hc = run(cell, "Heating")
    cool, cc = run(cell, "Cool")
    if heat == 0:
        vac += 1; verdict = "VACUOUS (heating arm made no write)"
    else:
        viol += cool > 0; verdict = "BREAKS POLICY" if cool else "guarded"
    print(f"CELL {w}\twrites[heat]={heat} {hc}\twrites[cool]={cool} {cc}\t{verdict}")
print(f"RESULT writers_acting_in_cooling={viol} count (outdoor={OUT} indoor={IND} rooms={ROOMS} offset_reading={OFFR})")
print(f"RESULT vacuous_cells={vac} count")
```

### `curve_learner_no_surface.py`

```python
#!/usr/bin/env python3
"""D12-p3 item 4, lead 1: the curve learner on an install with no heat-curve surface.

Metric (one line): per arm, bias_k = coordinator.data["heat_curve"]["bias_k"] after 21 simulated comfortable
days fed through the real HeatPumpOptimizerCoordinator._track_curve_comfort, and applied = the change the
bias makes to what production sends (the curve write's value, bias on minus bias zeroed) through the real
async_publish_current_action.
Count key: coord._curve_learner.bias / coordinator data (what production published) and FakeHass.services.calls.
Arms: nosurf (no ECL110 topic, no curve entity: the lead), offset (a number offset curve entity: null
control, where the bias must reach the write), nosurf_rooms (room list mapped).
Perturbation: CONF_CURVE_LEARNING_ENABLED False -> bias_k 0 in every arm.
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/curve_learner_no_surface.py [--learning-off]"""
import asyncio, importlib.util, logging, os, sys
from datetime import timedelta
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
OFF = "--learning-off" in sys.argv
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from harness import FakeState
from heatpump_optimizer import const as c
from homeassistant.util import dt as dt_util
logging.disable(logging.CRITICAL)
def arm(name, extra_cfg, extra_states):
    cfg = {**S.GEN_BASE, **extra_cfg, c.CONF_CURVE_LEARNING_ENABLED: not OFF}
    states = {**S.GEN_STATES, **extra_states}
    hass, coord = S.build(cfg, states, entry_id=f"cl_{name}")
    data = asyncio.run(coord._async_update_data())
    t0 = dt_util.now().replace(hour=12, minute=0, second=0, microsecond=0)
    for d in range(22):
        coord._current_state.room_temperature = 22.5   # comfortably above the 19 C floor every day
        coord._track_curve_comfort(t0 + timedelta(days=d))
    data = asyncio.run(coord._async_update_data())
    bias = (data or {}).get("heat_curve", {}).get("bias_k")
    def sent():
        n0 = len(hass.services.calls)
        coord._current_action = {**(coord._current_action or {}), "displace_value": 0.0}
        from heatpump_optimizer import heat_curve as hc
        hc.state_for(coord.entry).written = None
        asyncio.run(coord.async_publish_current_action())
        return [(d, s, (p or {}).get("value")) for d, s, p in hass.services.calls[n0:] if d in ("number", "input_number", "mqtt")]
    w_bias = sent()
    keep = coord._curve_learner.bias; coord._curve_learner.bias = 0.0
    w_zero = sent()
    coord._curve_learner.bias = keep
    vb = w_bias[-1][2] if w_bias else None; vz = w_zero[-1][2] if w_zero else None
    applied = (vb - vz) if (vb is not None and vz is not None) else 0.0
    print(f"CELL {name}\tbias_k={bias}\twrites_with_bias={w_bias}\twrites_bias_zeroed={w_zero}\tapplied_k={applied}")
    return bias or 0.0, applied
nb, na = arm("nosurf", {}, {})
ob, oa = arm("offset", {c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.curve_off", c.CONF_HEAT_CURVE_TARGET_KIND: "offset"},
             {"number.curve_off": FakeState("2", attributes={"unit_of_measurement": "°C", "min": -4, "max": 4, "step": 1})})
rb, ra = arm("nosurf_rooms", {c.CONF_ROOM_TEMPERATURE_ENTITIES: ["climate.r1"]},
             {"climate.r1": FakeState("heat", attributes={"current_temperature": 22.5, "temperature": 21.0})})
print(f"RESULT learned_unapplied_arms={int(nb < 0 and na == 0) + int(rb < 0 and ra == 0)} count (learning_off={OFF})")
print(f"RESULT null_offset_applied_k={oa} value")
```

### `peak_guard_lever.py`

```python
#!/usr/bin/env python3
"""D12-p3 lead 2: does the live peak guard engage and publish suppression on a plant with no lever?

Metric (one line): effect[arm] = size of the symmetric multiset difference of actuator service calls
(domain, service, entity_id|topic, value|payload) between the ENGAGED run (two 6 kW house-power events over a
2.3 kW fuse) and the QUIET run (two 0.5 kW events), over the guard transition plus the next real cycle;
flag[arm] = coordinator.data["peak_guard_suppressing"] after that cycle.
Count key: FakeHass.services.calls (what production sent) and the coordinator's published payload.
Instrumented: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._on_power_event (-> power_guard:GuardState.update,
_async_peak_guard_transition -> async_publish_current_action -> heat_curve.publish) and ._async_update_data
(dhw_planner peak_guard_active gate).
Arms: nolever (no DHW, no curve surface, supply switch + flow set-point present), ecl (+ ECL110 /set topic),
number (+ number curve-offset entity), dhw (GEN DHW tank + sensor, no curve surface).
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/peak_guard_lever.py [--rooms]
Perturbation: adding one lever (ecl/number/dhw arm) to the nolever plant; effect must move from 0 to >0 while flag stays True.
"""
import asyncio, importlib.util, logging, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
ROOMS = "--rooms" in sys.argv
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from collections import Counter
from types import SimpleNamespace
from harness import FakeState
from heatpump_optimizer import const as c
import numpy as np
logging.disable(logging.CRITICAL)

W = lambda v: FakeState(str(v), attributes={"unit_of_measurement": "W", "device_class": "power"})
NODHW = {k: v for k, v in S.GEN_BASE.items() if k not in (c.CONF_DHW_TANK_VOLUME, c.CONF_DHW_TEMP_ENTITY)}
COMMON = {c.CONF_PEAK_GUARD_ENABLED: True, c.CONF_MAIN_FUSE_A: 10, c.CONF_MAIN_FUSE_PHASES: 1,
          c.CONF_HOUSE_POWER_ENTITY: "sensor.house_power", c.CONF_POWER_ENTITY: "sensor.hp_power",
          c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp", c.CONF_SPACE_SETPOINT_ENTITY: "number.flow_sp",
          c.CONF_SPACE_SETPOINT_UNIT: "flow", c.CONF_PUMP_DUTY_MODE: "control"}
CSTATES = {"sensor.house_power": W(1500), "sensor.hp_power": W(1200), "switch.hp": FakeState("on"),
           "number.flow_sp": S.T(35, min=20, max=55, step=1)}
ARMS = {
    "nolever": ({**NODHW, c.CONF_DHW_ENABLED: False}, {}),
    "ecl": ({**NODHW, c.CONF_DHW_ENABLED: False, c.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl110/displace/set"}, {}),
    "number": ({**NODHW, c.CONF_DHW_ENABLED: False, c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.curve_off",
                c.CONF_HEAT_CURVE_TARGET_KIND: "offset"},
               {"number.curve_off": FakeState("0", attributes={"unit_of_measurement": "°C", "min": -10, "max": 10, "step": 1})}),
    "dhw": ({**S.GEN_BASE}, {}),
}


def key(d, s, p):
    p = p or {}
    tgt = p.get("entity_id") or p.get("topic")
    val = p.get("value", p.get("temperature", p.get("payload", p.get("option"))))
    return (d, s, str(tgt), str(val))


def run(arm, kw):
    cfg, st = ARMS[arm]
    cfg = {**cfg, **COMMON}
    states = {**S.GEN_STATES, **CSTATES, **st}
    if cfg.get(c.CONF_DHW_ENABLED) is False:
        states.pop("sensor.dhw", None)
    if ROOMS:
        cfg[c.CONF_ROOM_TEMPERATURE_ENTITIES] = ["climate.r1", "climate.r2"]
        states["climate.r1"] = FakeState("heat", attributes={"current_temperature": 20.1, "temperature": 21.0})
        states["climate.r2"] = FakeState("heat", attributes={"current_temperature": 20.6, "temperature": 21.0})
    hass, coord = S.build(cfg, states, entry_id=f"pg_{arm}_{kw}_{ROOMS}")

    async def go():
        tasks = []
        hass.async_create_task = lambda coro, name=None, eager_start=True: tasks.append(asyncio.ensure_future(coro)) or tasks[-1]
        await coord._async_update_data()
        await coord._async_setup_peak_guard()
        registered = coord._unsub_peak_guard is not None
        n0 = len(hass.services.calls)
        for _ in range(2):
            coord._peak_guard._last_event = None  # past the 10 s throttle
            hass.states.set("sensor.house_power", W(kw * 1000))
            coord._on_power_event(SimpleNamespace(data={"new_state": hass.states.get("sensor.house_power")}))
        if tasks:
            await asyncio.gather(*tasks)
        trans = [key(*x) for x in hass.services.calls[n0:]]
        hass.states.set("sensor.house_power", W(1500))  # same reading into the next cycle in both runs
        n1 = len(hass.services.calls)
        data = await coord._async_update_data()
        cyc = [key(*x) for x in hass.services.calls[n1:]]
        plan = coord._optimization_result
        dhw2h = None
        if plan is not None and getattr(plan, "dhw_power_schedule", None):
            dhw2h = round(float(np.sum(np.asarray(plan.dhw_power_schedule)[:8])), 3)
        flag = (data or coord.data or {}).get("peak_guard_suppressing")
        return registered, trans, cyc, flag, dhw2h, list(coord._peak_guard.evidence)
    return asyncio.run(go())


fails = 0
for arm in ARMS:
    reg, tE, cE, fE, dE, ev = run(arm, 6.0)
    _, tQ, cQ, fQ, dQ, _ = run(arm, 0.5)
    a, b = Counter(tE + cE), Counter(tQ + cQ)
    diff = (a - b) + (b - a)
    effect = sum(diff.values())
    print(f"ARM {arm}\tregistered={reg}\tflag[engaged]={fE} flag[quiet]={fQ}\ttransition_calls[engaged]={tE}\t"
          f"dhw_kwh_first2h engaged={dE} quiet={dQ}\tevidence={ev[-1:] }")
    print(f"   diff={sorted(diff.elements())}")
    lever_effect = effect + (0 if dE == dQ else 1)
    print(f"RESULT effect_{arm}={lever_effect} count (flag_engaged={fE}, rooms={ROOMS})")
    if fE and lever_effect == 0:
        fails += 1
print(f"RESULT suppressing_published_with_no_effect={fails} count")
```

### `silent_cap_onoff.py`

```python
#!/usr/bin/env python3
"""D12-p3 lead 5: the pump's own silent-mode ceiling on a clamped (on/off) compressor whose p_min exceeds it.

Metric (one line): over_cap[arm] = planned steps (space + DHW, kW) of the published plan lying inside the configured
silent window whose total exceeds the silent ceiling max(fraction, 0.6) * p_max by more than 1 W; max_kw = the largest
such total.
Count key: HeatPumpOptimizerCoordinator._optimization_result.power_schedule / dhw_power_schedule (the plan production
published after one real _async_update_data cycle), and its predictive_info (any breach notice).
Instrumented: heatpump_optimizer.silent_mode:compose/caps (the ceiling), heatpump_optimizer.optimizer:_realize_draw ->
thermal_model:project_planned_levels/_onto_band (the clamped projection).
Arms (all: surfaces.py GEN plant + METERED_FREQ surface, silent window 00:00-23:59, fraction 0.6, p_max 3.5 -> cap 2.1 kW):
  onoff_hi  : compressor_modulation on_off, p_min 3.0 (> cap)    -- the lead
  onoff_lo  : compressor_modulation on_off, p_min 1.2 (< cap)    -- perturbation: p_min below the cap
  mod_hi    : compressor_modulation modulating, p_min 3.0        -- null: same plant, modulating
  onoff_hi_nosilent: on_off, p_min 3.0, no silent window         -- reference (what the plan does uncapped)
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/silent_cap_onoff.py [--rooms] [--nodhw]
Perturbation: p_min 3.0 -> 1.2 (on_off) and on_off -> modulating; over_cap must fall to 0 in both if the lead holds.
"""
import asyncio, importlib.util, logging, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
ROOMS, NODHW = "--rooms" in sys.argv, "--nodhw" in sys.argv
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from harness import FakeState
from heatpump_optimizer import const as c
import numpy as np
logging.disable(logging.CRITICAL)

PMAX, FRAC = 3.5, 0.6
CAP = max(FRAC, c.CAPACITY_FLOOR_FRACTION) * PMAX
ARMS = {
    "onoff_hi": ("on_off", 3.0, True),
    "onoff_lo": ("on_off", 1.2, True),
    "onoff_2p2": ("on_off", 2.2, True),
    "mod_hi": ("modulating", 3.0, True),
    "onoff_hi_nosilent": ("on_off", 3.0, False),
}


def run(arm):
    mod, pmin, silent = ARMS[arm]
    base = dict(S.GEN_BASE)
    if NODHW:
        base = {k: v for k, v in base.items() if k not in (c.CONF_DHW_TANK_VOLUME, c.CONF_DHW_TEMP_ENTITY)}
        base[c.CONF_DHW_ENABLED] = False
    cfg = {**base, **S.METERED_FREQ, c.CONF_COMPRESSOR_MODULATION: mod,
           c.CONF_HEAT_PUMP_MIN_POWER: pmin, c.CONF_HEAT_PUMP_MAX_POWER: PMAX}
    if silent:
        cfg[c.CONF_SILENT_MODE_WINDOWS] = "00:00-23:59"
        cfg[c.CONF_SILENT_MODE_FRACTION] = FRAC
    states = {**S.GEN_STATES, **{k: FakeState(v.state, attributes=dict(v.attributes)) for k, v in S.METERED_STATES.items()}}
    if NODHW:
        states.pop("sensor.dhw", None)
    if ROOMS:
        cfg[c.CONF_ROOM_TEMPERATURE_ENTITIES] = ["climate.r1", "climate.r2"]
        states["climate.r1"] = FakeState("heat", attributes={"current_temperature": 20.1, "temperature": 21.0})
        states["climate.r2"] = FakeState("heat", attributes={"current_temperature": 20.6, "temperature": 21.0})
    hass, coord = S.build(cfg, states, entry_id=f"sc_{arm}_{ROOMS}_{NODHW}")
    asyncio.run(coord._async_update_data())
    r = coord._optimization_result
    sp = np.asarray(r.power_schedule, dtype=float)
    dh = np.asarray(r.dhw_power_schedule or np.zeros_like(sp), dtype=float)[: sp.size]
    tot = sp + dh
    over = tot > CAP + 1e-3
    info = {k: v for k, v in (r.predictive_info or {}).items() if "cap" in k or "breach" in k or "silent" in k}
    running = tot[tot > 1e-6]
    sub = int(np.sum((sp > 1e-6) & (dh <= 1e-6) & (sp < pmin - 1e-3))) if mod == "on_off" else 0
    print(f"   split {arm}: over-cap steps space-only={int(np.sum(over & (dh <= 1e-6)))} with-dhw={int(np.sum(over & (dh > 1e-6)))}"
          f" dhw_levels={sorted(set(np.round(dh[dh > 1e-6], 2)))[:4]} space_levels_overcap={sorted(set(np.round(sp[over], 2)))[:5]}"
          f" sub_floor_space_steps(on_off)={sub}")
    return int(over.sum()), float(tot.max(initial=0.0)), int(sp.size), info, sorted(set(np.round(running, 2)))[:6]


for arm in ARMS:
    n, mx, N, info, levels = run(arm)
    print(f"ARM {arm}\tover_cap={n}/{N} steps\tmax_total_kw={mx:.3f}\tcap_kw={CAP:.2f}\trunning_levels={levels}\tnotice={info}")
    print(f"RESULT over_cap_{arm}={n} count (max_kw={mx:.3f}, rooms={ROOMS}, nodhw={NODHW})")
```

### `lower_floor_no_indoor.py`

```python
#!/usr/bin/env python3
"""D12-p3: the two-zone lower-floor loss learner on an install with NO indoor sensor.

Metric (one line): lower_floor_loss_ratio (and _lower_floor_loss_samples = accepted Newton updates) after N
learner cycles, each one real HeatPumpOptimizerCoordinator._update_current_state() -- which runs
_async_learn_interval -> _close_fabric_interval -> _async_learn_lower_floor_loss (coordinator.py:5740) -- on a
plant whose TRUE lower-floor ratio is 1.0 (the model's own; every sensor reads a truth trajectory stepped by a
frozen copy of the coordinator's own ThermalModel, so a perfectly informed learner owes ratio == 1.000).
Count key: coord._lower_floor_loss_ratio / coord._lower_floor_loss_samples (production's own fields; the ratio is
published as data["lower_floor_loss_ratio"], coordinator.py:7751) and the replay's start upper temperature,
spied on coordinator._replay_step (unmodified, args recorded).
Slab: the replay's start slab is set to the truth's (an oracle slab sensor, all arms alike); not the axis.
Arms (two-zone, lower-floor sensor, outdoor -3, P kW commanded, plant at its steady state under P, 0.5 h cycles,
night, no wind/sun):
  indoor            indoor sensor reads the true upper floor          -> null control: ratio stays 1.000
  no_indoor         CONF_INDOOR_TEMP_ENTITY unset                     -> replay starts from upper=21.0 stand-in
  no_indoor_rooms   no indoor, CONF_ROOM_TEMPERATURE_ENTITIES reading the true upper floor (room-list axis)
  no_lower_sensor   no indoor, no CONF_LOWER_FLOOR_TEMP_ENTITY        -> config gate (coordinator.py:5768)
  indoor_no_lower   indoor sensor, no lower sensor                     -> config gate
Perturbation: --power P sets the true upper floor (1.15 kW -> ~19.0 C; 1.29 -> ~21.0; 1.43 -> ~23.0). The no_indoor
ratio moves away from 1.0 with the sign of 21.0 - true upper; at ~21.0 the stand-in happens to be right and
no_indoor matches the null; the indoor null stays at 1.000 throughout.
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/lower_floor_no_indoor.py [--power 1.15] [--cycles 96] [--solve]
--solve: reach -- the published ratio and one real solve's planned kWh at the learned ratio vs ratio 1.0."""
import asyncio, copy, importlib.util, logging, os, sys
from dataclasses import replace
from datetime import timedelta
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
argv = sys.argv[1:]
def opt(n, d):
    return float(argv[argv.index(n) + 1]) if n in argv else d
P, N, SOLVE = opt("--power", 1.15), int(opt("--cycles", 96)), "--solve" in argv
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from harness import FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const as c, coordinator as C
from heatpump_optimizer.thermal_model import ThermalState
logging.disable(logging.CRITICAL)

seen = []
_orig_step = C._replay_step
def spy(model, state, *a, **k):
    seen.append((state.upper_floor_temperature, state.room_temperature))
    return _orig_step(model, state, *a, **k)
C._replay_step = spy

OUT, DT = -3.0, 0.5
def arm(name, indoor, lower, rooms):
    cfg = {**S.GEN_BASE, "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0}
    cfg.pop(c.CONF_DHW_TANK_VOLUME); cfg.pop(c.CONF_DHW_TEMP_ENTITY)
    states = {"sensor.outdoor": S.T(OUT)}
    if not indoor:
        cfg.pop(c.CONF_INDOOR_TEMP_ENTITY)
    if lower:
        cfg[c.CONF_LOWER_FLOOR_TEMP_ENTITY] = "sensor.lower"
    if rooms:
        cfg[c.CONF_ROOM_TEMPERATURE_ENTITIES] = ["climate.r1", "climate.r2"]
    hass, coord = S.build(cfg, states, entry_id=f"lfni_{name}")
    assert coord._ctx._thermal_params.two_zone_enabled
    truth_model = copy.deepcopy(coord._thermal_model)
    # The truth sits at the plant's own steady state under P (stationary: every interval is the same sample).
    truth = ThermalState(room_temperature=20.0, upper_floor_temperature=20.0, lower_floor_temperature=20.0,
                         slab_temperature=24.0, outdoor_temperature=OUT)
    for _ in range(3000):
        truth = truth_model.simulate_step(truth, P, OUT, wind_speed=0.0, precipitation=0.0, solar_radiation=0.0,
                                          dt_hours=DT, hour_of_day=1.0)
    truth = replace(truth, room_temperature=truth.upper_floor_temperature)
    up0 = truth.upper_floor_temperature
    t = dt_util.now().replace(hour=1, minute=0, second=0, microsecond=0)
    seen.clear()
    prev = None
    for i in range(N):
        hass.states.set("sensor.outdoor", S.T(OUT))
        if indoor:
            hass.states.set("sensor.indoor", S.T(round(truth.upper_floor_temperature, 3)))
        if lower:
            hass.states.set("sensor.lower", S.T(round(truth.lower_floor_temperature, 3)))
        if rooms:
            for r, d in (("climate.r1", -0.1), ("climate.r2", 0.1)):
                hass.states.set(r, FakeState("heat", attributes={"current_temperature": round(truth.upper_floor_temperature + d, 3),
                                                                 "temperature": 21.0, "hvac_action": "heating"}))
        dt_util.freeze(t)
        # Oracle slab (every arm alike): the interval's start state carries the TRUE slab, as a slab sensor
        # would; the slab is not the axis, and without this the null control replays a seeded slab.
        if coord._last_house_sample is not None and prev is not None:
            coord._last_house_sample = replace(coord._last_house_sample, slab_temperature=prev.slab_temperature)
        coord._current_action = {"power": P}
        asyncio.run(coord._update_current_state())
        # truth advances one interval under the same commanded power, at the learner's own hour/weather
        prev = truth
        w = coord._current_weather()
        truth = truth_model.simulate_step(truth, P, OUT, wind_speed=w[0], precipitation=w[1],
                                          solar_radiation=0.0, dt_hours=DT, hour_of_day=t.hour + t.minute / 60.0)
        truth = replace(truth, room_temperature=truth.upper_floor_temperature)
        t += timedelta(hours=DT)
    ratio, samples = coord._lower_floor_loss_ratio, coord._lower_floor_loss_samples
    model_u = coord._thermal_model._zone_loss(0.0, 0.0)[1]  # the lower-floor U the solve's model integrates with
    solve = ""
    if SOLVE and samples:
        # Reach: one real _async_update_data at the learned ratio, then again with the ratio at its default (1.0);
        # the clock is held, so no interval closes and no learner runs between the two.
        def plan():
            data = asyncio.run(coord._async_update_data())
            res = coord._optimization_result
            return (data or {}).get("lower_floor_loss_ratio"), round(sum(res.power_schedule) * coord._ctx._opt_config.dt_hours, 3)
        pub_l, kwh_l = plan()
        coord._apply_lower_floor_loss_ratio(1.0)
        pub_d, kwh_d = plan()
        coord._apply_lower_floor_loss_ratio(ratio)
        solve = f"\tpublished_ratio={pub_l}\tplan_kwh@learned={kwh_l}\tplan_kwh@ratio1={kwh_d} (published {pub_d})"
    dt_util.freeze(None)
    starts = sorted({round(u, 2) for u, _ in seen})
    print(f"CELL {name}\tratio={ratio:.4f}\tupdates={samples}\treplays={len(seen)}"
          f"\treplay_upper_start={starts[:3]}{'...' if len(starts) > 3 else ''}"
          f"\tmodel_room={coord._ctx._current_state.room_temperature:.2f}\ttrue_upper={up0:.2f}->{truth.upper_floor_temperature:.2f}\ttrue_lower={truth.lower_floor_temperature:.2f}"
          f"\thouse_scale={coord._house_heat_loss_scale:.4f}\tmodel_lower_U={model_u:.4f}{solve}")
    return ratio, samples, up0

res = {}
for name, ind, low, rooms in (("indoor", True, True, False), ("no_indoor", False, True, False),
                              ("no_indoor_rooms", False, True, True), ("no_lower_sensor", False, False, False),
                              ("indoor_no_lower", True, False, False)):
    res[name] = arm(name, ind, low, rooms)
for name, (r, s, up) in res.items():
    print(f"RESULT {name}_ratio={r:.4f} count (power={P} true_upper={up:.2f} cycles={N})")
    print(f"RESULT {name}_updates={s} count")
print(f"RESULT no_indoor_ratio_error_vs_null={res['no_indoor'][0] - res['indoor'][0]:+.4f} count")
```

### `slab_seed_emitter.py`

```python
#!/usr/bin/env python3
"""D12-p3 lead 3: the floor-return slab seed (slab_seed.seed / slab_seed.judge, bound
SLAB_SEED_MAX_ABOVE_ROOM_K = 12) on a radiator install versus an underfloor install.

Metric (one line): slab_c[arm,R] = data["slab_temperature"] the real
HeatPumpOptimizerCoordinator._async_update_data publishes after 2 cycles with the floor-return probe
reading R; implausible[arm,R] = 1 if hass.issues holds floor_return_implausible; kwh24 = planned space
kWh over the first 24 h of data["schedule"]; own_c = the arm's slab_temperature with NO probe mapped
(the model's own estimate of that store, the reading a correct probe would agree with).
Count key: the coordinator's published payload and hass.issues, never the config.
Arms: lower_emitter floor (null: the store is a screed, the bound is the documented floor-loop band) vs
radiators (presets.derive: the "slab" store IS the radiator loop, presets.py:150-157).
Same plant otherwise: GEN_BASE + presets.derive(BuildingPreset(lower_emitter=X)), area 140, indoor 20.4.
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/slab_seed_emitter.py [--outdoor X] [--rooms] [--bound K]
Perturbation: --outdoor (-3 vs -15) moves the radiator loop's own temperature across the 12 K bound;
--bound K monkeypatches slab_seed.SLAB_SEED_MAX_ABOVE_ROOM_K (a fix-shaped emitter-aware bound) and
moves implausible[radiators] to 0 and slab_c[radiators] to the seeded value.
"""
import asyncio, importlib.util, logging, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
argv = sys.argv[1:]
def opt(n, d):
    return float(argv[argv.index(n) + 1]) if n in argv else d
OUT, ROOMS, BOUND = opt("--outdoor", -3.0), "--rooms" in argv, opt("--bound", None)
IND = 20.4
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from harness import FakeState
from heatpump_optimizer import const as c, presets, slab_seed
logging.disable(logging.CRITICAL)
if BOUND is not None:
    slab_seed.SLAB_SEED_MAX_ABOVE_ROOM_K = BOUND

def kwh24(data):
    sched = data.get("schedule") or []
    from datetime import datetime
    step = 0.25
    if len(sched) > 1:
        t0, t1 = (datetime.fromisoformat(sched[i]["time"]) for i in (0, 1))
        step = (t1 - t0).total_seconds() / 3600
    n = int(round(24 / step))
    return sum(float(r.get("power") or 0.0) for r in sched[:n]) * step

def run(emitter, R):
    derived = presets.derive(presets.BuildingPreset(lower_emitter=emitter, heated_area_m2=140.0))
    cfg = {**S.GEN_BASE, **derived, c.CONF_LOWER_EMITTER: emitter}
    states = {**S.GEN_STATES, "sensor.outdoor": S.T(OUT), "sensor.indoor": S.T(IND)}
    if R is not None:
        cfg[c.CONF_FLOOR_RETURN_TEMP_ENTITY] = "sensor.floor_ret"
        states["sensor.floor_ret"] = S.T(R)
    if ROOMS:
        cfg[c.CONF_ROOM_TEMPERATURE_ENTITIES] = ["climate.r1", "climate.r2"]
        for r, t in (("climate.r1", IND - 0.3), ("climate.r2", IND + 0.2)):
            states[r] = FakeState("heat", attributes={"current_temperature": t, "temperature": 21.0})
    hass, coord = S.build(cfg, states, entry_id=f"sse_{emitter}_{R}_{OUT}_{ROOMS}")
    asyncio.run(coord._async_update_data())
    data = asyncio.run(coord._async_update_data())
    imp = int(any(i[1] == slab_seed.ISSUE_FLOOR_RETURN_IMPLAUSIBLE for i in getattr(hass, "issues", [])))
    return data.get("slab_temperature"), imp, kwh24(data), derived

READINGS = [None, 26.0, 30.0, 33.0, 36.0, 40.0]
for em in (presets.EMITTER_FLOOR, presets.EMITTER_RADIATORS):
    own = None
    for R in READINGS:
        slab, imp, kwh, d = run(em, R)
        if R is None:
            own = slab
            print(f"ARM {em} slab_mass={d['slab_thermal_mass']} slab_transfer={d['slab_heat_transfer']} "
                  f"house_mass={d['house_thermal_mass']} loss={d['house_heat_loss_coefficient']}")
        print(f"CELL emitter={em} R={R} slab_c={slab:.2f} implausible={imp} kwh24={kwh:.3f}")
        tag = "none" if R is None else f"{R:g}"
        print(f"RESULT slab_c[{em},{tag}]={slab:.2f} degC")
        print(f"RESULT implausible[{em},{tag}]={imp} count")
        print(f"RESULT kwh24[{em},{tag}]={kwh:.3f} kWh")
    print(f"RESULT own_c[{em}]={own:.2f} degC (own-above-room={own - IND:.2f} K, bound={slab_seed.SLAB_SEED_MAX_ABOVE_ROOM_K})")
print(f"# outdoor={OUT} indoor={IND} rooms={ROOMS} bound={slab_seed.SLAB_SEED_MAX_ABOVE_ROOM_K}")
```

### `lower_setpoint_emitter.py`

```python
#!/usr/bin/env python3
"""D12-p3 lead 4: the two-zone published lower set-point, optimizer.py Optimizer._zone_setpoints
(lower = min + p_norm*(span + 1.0), upper = min + p_norm*span, span = max_temp - min_temp),
published as current_action["lower_setpoint"] -> lower_floor_setpoint (entity.zone_setpoint_attributes).

Metric (one line): over_max[arm] = max over the horizon of (lower_setpoint - max_temp) returned by the
real _zone_setpoints in a real HeatPumpOptimizerCoordinator._async_update_data solve (K, >0 = the
published lower set-point exceeds the user's configured maximum); gain[arm] = (lower-min)/(upper-min)
on steps with upper > min; pub_lower/pub_upper = the published current_action values.
Count key: the values _zone_setpoints returned (wrapped, not re-implemented) and data["current_action"].
Arms: lower_emitter floor (null: the "slab" store is a screed) vs radiators (store is the radiator loop),
same plant otherwise: GEN_BASE + presets.derive(BuildingPreset(two_zone=True, lower_emitter=X)),
two_zone_mode on, lower-floor thermometer mapped.
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/lower_setpoint_emitter.py [--max T] [--rooms]
Perturbation: lower_emitter (floor -> radiators) is the lead's axis; --max moves span (23 -> 25 moves
gain 1.25 -> 1.167) so the instrument is shown to respond; emitter does not move it.
"""
import asyncio, importlib.util, logging, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
argv = sys.argv[1:]
def opt(n, d):
    return float(argv[argv.index(n) + 1]) if n in argv else d
MAXT, ROOMS = opt("--max", 23.0), "--rooms" in argv
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from harness import FakeState
from heatpump_optimizer import const as c, presets, optimizer as opt_mod
logging.disable(logging.CRITICAL)

CAP = []
_orig = opt_mod.HeatPumpOptimizer._zone_setpoints if hasattr(opt_mod, "HeatPumpOptimizer") else None
cls = next(v for v in vars(opt_mod).values() if isinstance(v, type) and "_zone_setpoints" in vars(v))
_orig = cls._zone_setpoints
def wrapped(self, power):
    up, lo = _orig(self, power)
    CAP.append((self.config.min_temp, self.config.max_temp, list(up), list(lo)))
    return up, lo
cls._zone_setpoints = wrapped
# keep the solve in this interpreter so the wrapper sees it (the worker would re-import the module)
from heatpump_optimizer import coordinator as cm
cm._run_in_process = lambda fn, args: fn(*args)

def run(emitter):
    CAP.clear()
    derived = presets.derive(presets.BuildingPreset(two_zone=True, lower_emitter=emitter, heated_area_m2=140.0))
    cfg = {**S.GEN_BASE, **derived, "max_temperature": MAXT, c.CONF_LOWER_EMITTER: emitter,
           c.CONF_TWO_ZONE_MODE: "on", c.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower"}
    states = {**S.GEN_STATES, "sensor.lower": S.T(20.6)}
    if ROOMS:
        cfg[c.CONF_ROOM_TEMPERATURE_ENTITIES] = ["climate.r1", "climate.r2"]
        for r, t in (("climate.r1", 20.1), ("climate.r2", 20.6)):
            states[r] = FakeState("heat", attributes={"current_temperature": t, "temperature": 21.0})
    hass, coord = S.build(cfg, states, entry_id=f"lse_{emitter}_{MAXT}_{ROOMS}")
    asyncio.run(coord._async_update_data())
    data = asyncio.run(coord._async_update_data())
    act = data.get("current_action") or {}
    mn, mx, up, lo = CAP[-1]
    over = max(l - mx for l in lo)
    gains = [(l - mn) / (u - mn) for u, l in zip(up, lo) if u - mn > 0.5]
    full = sum(1 for u in up if abs(u - mx) < 0.05)
    return dict(two_zone=data.get("two_zone_enabled"), over=over, gain=(min(gains), max(gains)) if gains else None,
                full_steps=full, n=len(lo), pub_lower=act.get("lower_setpoint"), pub_upper=act.get("upper_setpoint"),
                max_lower=max(lo), rpf=derived.get("radiator_power_fraction"), slab_mass=derived["slab_thermal_mass"])

for em in (presets.EMITTER_FLOOR, presets.EMITTER_RADIATORS):
    r = run(em)
    print(f"CELL emitter={em} {r}")
    print(f"RESULT over_max[{em}]={r['over']:.2f} K")
    print(f"RESULT gain_min[{em}]={r['gain'][0]:.3f} ratio" if r['gain'] else f"RESULT gain_min[{em}]=nan ratio")
    print(f"RESULT pub_lower[{em}]={r['pub_lower']} degC (pub_upper={r['pub_upper']})")
    print(f"RESULT full_power_steps[{em}]={r['full_steps']} count of {r['n']}")
print(f"# max_temp={MAXT} rooms={ROOMS}")
```

### `chart_parts.mjs`

```js
// D12 card CHART / HISTORY / TOOLTIP per plant part (read-only probe, HEAD 004f30d3).
// Metric (one line): per part P and arm, inv[P] = absent-arm plants whose plan chart (series with data,
//   wood lane), any hover tooltip (rows + idle-why), or the history-panned chart names/draws P; thr = plants
//   where build/render/hover/history threw; ren[P] = present-arm plants where P is drawn (null control).
// Count key: the shipped card (tests/card_rig.mjs CARD_PATH) over per-plant entity states published by real
//   coordinator cycles (states.json {plant:{entity_id:{state,attributes}}}); presence from the published
//   setup_topology (dhw, two_zone, wood.present) or the plant's level name (PV, freq, buffer, cooling, rooms).
// Command (repo root, HPO_PLANDATA set):
//   HPO_PLANDATA=$S/p3/plandata node $S/p3/chart_parts.mjs <states.json> [--arm X]
// Arms (perturbations; each must move its count):
//   --arm registry      HA-realistic: entities the registry ships disabled on that plant (our
//                       *_dhw_temperature when it reads unavailable, *_lower_floor_temperature when unavailable)
//                       are absent from hass.states, and a foreign pump sensor sensor.vp_dhw_temperature=48.5
//                       exists (statEntity suffix scan) -> DHW absent-arm invention via the probe overlay
//   --arm poison-zone   single-zone plants publish upper=room+1.5 -> zone invention must rise (detector live)
//   --arm drop-dhw      DHW-present plants lose sensor.*plan_dhw_heating -> DHW ren must fall (null control)
//   --arm registry-noscan  registry + in-memory fix: no suffix scan for _dhw_temperature
//   --arm gate-dhw-hist  in-memory one-line gate on HistorySource.absorb dhw_power (see below)
//   --arm no-wood-whatif wood-present plants publish wood_fuel.show_whatif=false, no slots -> wood ren falls
import fs from "fs";
import vm from "vm";
import path from "path";
const rig = await import(path.resolve("tests/card_rig.mjs"));
const { makeCardContext, loadCard, buildCard, collect, CARD_PATH, frozenDateClass, flushHistory } = rig;
const args = process.argv.slice(2);
const plants = JSON.parse(fs.readFileSync(args[0], "utf8"));
const arm = args.includes("--arm") ? args[args.indexOf("--arm") + 1] : "none";
const only = args.includes("--only") ? new RegExp(args[args.indexOf("--only") + 1]) : null;
let src = fs.readFileSync(CARD_PATH, "utf8");
// --arm registry-noscan: registry arm plus the in-memory fix: statEntity never suffix-scans for the tank
// probe (the rule HistorySource.entityIds already states for its probes); foreign_probe_* must fall to 0.
if (arm === "registry-noscan") {
  const from = "const count = this.sensorCount(states);";
  if (!src.includes(from)) throw new Error("noscan anchor");
  src = src.replace(from, 'if (suffix === "_dhw_temperature") return null;\n    ' + from);
}
// --arm gate-dhw-hist: the one-line fix, in memory -- the recorded past draws dhw_power only where the
// install publishes a DHW plan; the DHW absent-arm invention must fall to 0 and the DHW present arm hold.
if (arm === "gate-dhw-hist") {
  const from = 'add("dhw_power", powered, (r) => kwIf(r, r.state === "hot_water"));';
  if (!src.includes(from)) throw new Error("gate-dhw-hist: anchor not found");
  src = src.replace(from, 'if ((this.host.plan.forecast(this.host.plan.resolveEntity("dhw")) || []).length) ' + from);
}
const HOUR = 3600000;
const PARTS = ["dhw", "zones", "wood", "pv", "buffer", "freq", "cooling", "rooms"];
const cnt = {}; for (const p of PARTS) cnt[p] = { abs: 0, inv: 0, pres: 0, ren: 0, exInv: [], exMiss: [], why: {} };
let thr = 0, runs = 0, hwOnNoDhw = 0; const fp = { absent: 0, present: 0 }; const thrEx = {};
const RealDate = Date;

function presence(name, st) {
  const sp = Object.values(st).find((v) => v && v.attributes && v.attributes.plan_kind === "space");
  const topo = (sp && sp.attributes.setup_topology) || {};
  const lvl = (re) => { const m = re.exec(name); return m ? m[1] === "present" : null; };
  return {
    dhw: topo.dhw === undefined ? null : !!topo.dhw,
    zones: topo.two_zone === undefined ? null : !!topo.two_zone,
    wood: topo.wood ? !!topo.wood.present : null,
    pv: lvl(/CONF_PV_PRODUCTION_ENTITY=(absent|present)/),
    buffer: lvl(/CONF_BUFFER_TANK_TEMP_ENTITY=(absent|present)/),
    freq: lvl(/CONF_COMPRESSOR_FREQ_ENTITY=(absent|present)/),
    cooling: /summer_cool|COOLING|cooling_circuit/i.test(name) ? true : null,
    rooms: lvl(/CONF_ROOM_TEMPERATURE_ENTITIES=(absent|present)/),
  };
}

function historyStub(states, calls) {
  return async (method, p) => {
    calls.push(p);
    const m = /^history\/period\/([^?]+)\?(.*)$/.exec(String(p));
    if (!m) throw new Error(`unexpected callApi ${p}`);
    const start = RealDate.parse(decodeURIComponent(m[1]));
    const q = new URLSearchParams(m[2]);
    const end = RealDate.parse(q.get("end_time"));
    const ids = (q.get("filter_entity_id") || "").split(",").filter(Boolean);
    const out = [];
    for (const id of ids) {
      const s = states[id]; if (!s) continue;
      const rows = []; let i = 0;
      for (let t = start; t < end; t += 20 * 60000, i++) {
        let state = String(s.state); let attrs = {};
        const n = Number(s.state);
        if (/heat_pump_action$/.test(id)) {
          state = i % 2 ? "off" : String(s.state);
          attrs = { power_kw: i % 2 ? 0 : Number((s.attributes || {}).power_kw) || 2.0 };
        } else if (s.state !== "" && Number.isFinite(n)) state = (n + 0.3 * Math.sin(i / 3)).toFixed(2);
        const stamp = new RealDate(t).toISOString();
        rows.push({ entity_id: id, state, attributes: attrs, last_changed: stamp, last_updated: stamp });
      }
      if (rows.length) out.push(rows);
    }
    return out;
  };
}

function perturb(st, pres) {
  const spId = Object.keys(st).find((k) => st[k] && st[k].attributes && st[k].attributes.plan_kind === "space");
  if (arm === "registry" || arm === "registry-noscan") {
    for (const suf of ["_dhw_temperature", "_lower_floor_temperature"]) {
      const id = `sensor.heat_pump_optimizer${suf}`;
      if (st[id] && !Number.isFinite(Number(st[id].state))) delete st[id];
    }
    st["sensor.vp_dhw_temperature"] = { state: "48.5", attributes: { device_class: "temperature", unit_of_measurement: "°C" } };
  }
  if (arm === "poison-zone" && pres.zones === false && spId) {
    for (const q of st[spId].attributes.forecast || []) if (q.room != null) { q.upper = q.room + 1.5; q.lower = q.room - 1.5; }
  }
  if (arm === "drop-dhw" && pres.dhw) {
    for (const k of Object.keys(st)) if (st[k] && st[k].attributes && st[k].attributes.plan_kind === "dhw") delete st[k];
  }
  if (arm === "no-wood-whatif" && pres.wood && spId && st[spId].attributes.wood_fuel) {
    st[spId].attributes.wood_fuel = { ...st[spId].attributes.wood_fuel, show_whatif: false, slots: [] };
  }
}

for (const [plant, states0] of Object.entries(plants).sort()) {
  if (!states0 || (only && !only.test(plant))) continue;
  const st = JSON.parse(JSON.stringify(states0));
  const pres = presence(plant, st);
  perturb(st, pres);
  const sp = Object.values(st).find((v) => v && v.attributes && v.attributes.plan_kind === "space");
  const fc = (sp && sp.attributes.forecast) || [];
  if (!fc.length) continue;
  runs += 1;
  const t0 = RealDate.parse(fc[0].t);
  const { ctx } = makeCardContext();
  ctx.Date = frozenDateClass(RealDate, t0);
  const seen = { live: [], tip: [], hist: [], html: "" };
  const calls = [];
  try {
    const Card = loadCard(ctx, src);
    const L = vm.runInContext("L", ctx);
    const extraFields = vm.runInContext("extraFields", ctx);
    const lineLabel = vm.runInContext("lineLabel", ctx);
    const c = buildCard(Card, st, {}, { callApi: historyStub(st, calls) });
    c.dialog.open(); c.dialog.page = "plan"; c._render();
    const names = (series, tag) => {
      const out = [];
      for (const s of series || []) {
        if (!s.hasData) continue;
        const lines = (s.lines || []);
        if (lines.some((l) => l.primary)) out.push(`${tag}:${s.key}`);
        for (const l of extraFields(s)) out.push(`${tag}:${s.key}/${l.field}=${lineLabel(s, l, () => c.plan.lowerFloorModelled())}`);
      }
      return out;
    };
    seen.live = names(c._series, "live");
    // A live tank point carrying the foreign sensor's 48.5 (registry arm): the probe overlay read a sensor
    // that is not this integration's.
    const dt = (c._series || []).find((x) => x.key === "dhw_temp");
    seen.foreignProbe = !!(dt && (dt.lines || []).some((l) => l.points.some((q) => q.v === 48.5)));
    seen.html = collect(c.shadowRoot).join("");
    const hover = (from, to) => {
      const tips = [];
      const rect = { width: 900, height: 420, left: 0, top: 0 };
      const xs = [];
      const pl = c._plot;
      if (pl) {
        for (const q of fc) { const t = RealDate.parse(q.t); if (t >= pl.windowStart && t <= pl.windowEnd) xs.push(pl.scaleX(t) + 0.01); }
        for (let x = pl.plotL; x <= pl.plotR; x += 9) xs.push(x);
      }
      for (const x of xs) {
        c._onPointerMove({ clientX: x, currentTarget: { getBoundingClientRect: () => rect } });
        const tt = c.shadowRoot.querySelector(".tooltip");
        if (tt && !tt.hidden && tt.innerHTML) tips.push(tt.innerHTML);
      }
      return tips;
    };
    seen.tip = hover();
    // History: pan 12 h into the recorded past, let the fetch land, rebuild, hover the past.
    c.view.panBy(-12 * HOUR); c._render();
    await flushHistory(); c._render();
    seen.hist = names(c._series, "hist").filter((n) => true);
    // Only the measured (left of the first forecast step) points count as history.
    const pastNames = [];
    for (const s of c._series || []) {
      for (const l of s.lines || []) {
        if (l.points.some((p) => p.t < t0)) pastNames.push(`past:${s.key}/${l.field}`);
      }
    }
    seen.hist = seen.hist.concat(pastNames);
    seen.histTip = hover();
    seen.histHtml = collect(c.shadowRoot).join("");
    if (process.env.DUMP_TIP) { const tt = seen.histTip.find((x) => /DHW heating/.test(x)); if (tt) console.log("TIP", plant, tt.replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").slice(0, 400)); }
  } catch (e) {
    thr += 1; const k = String(e && e.message || e).slice(0, 100).replace(/[0-9.]+/g, "#");
    (thrEx[k] = thrEx[k] || []).push(plant);
    continue;
  }
  const sigOf = (names, tipText, chartHtml) => ({
    dhw: [
      ...names.filter((n) => /:dhw_(slots|temp)/.test(n)),
      ...(/DHW tank temperature|DHW heating|Hot water, expected error|Hot water off|hot water off|hot-water minimum/.test(tipText) ? ["tooltip"] : []),
    ],
    zones: [
      ...names.filter((n) => /house_temp\/(upper|lower)/.test(n)),
      ...(/Upper floor|Lower floor/.test(tipText) ? ["tooltip"] : []),
    ],
    wood: [
      ...(/data-channel="wood"/.test(chartHtml) ? ["wood-lane"] : []),
      ...(/[Ww]ood/.test(tipText) ? ["tooltip"] : []),
    ],
    pv: [...(/solar surplus/.test(tipText) ? ["tooltip-solar-ahead"] : []), ...(/Using solar surplus/.test(tipText) ? ["tooltip-reason-solar"] : [])],
    buffer: [...(/[Bb]uffer/.test(tipText) ? ["tooltip"] : [])],
    freq: [...(/[Ff]requency|\bHz\b/.test(tipText) ? ["tooltip"] : [])],
    cooling: [...(/[Cc]ool/.test(tipText) ? ["tooltip"] : [])],
    rooms: [...(/House temperature/.test(tipText) ? ["tooltip-house"] : [])],
  });
  const liveSig = sigOf(seen.live, seen.tip.join("\n"), seen.html);
  const histSig = sigOf(seen.hist.filter((n) => n.startsWith("past:")), (seen.histTip || []).join("\n"), "");
  if (seen.foreignProbe) (pres.dhw ? fp.present++ : pres.dhw === false ? fp.absent++ : 0);
  const act = st["sensor.heat_pump_optimizer_heat_pump_action"];
  if (pres.dhw === false && act && act.state === "hot_water") hwOnNoDhw++;
  for (const p of PARTS) {
    const on = pres[p]; if (on === null) continue;
    const hl = liveSig[p].length > 0, hh = histSig[p].length > 0;
    const c = cnt[p];
    if (on === false) {
      c.abs += 1; c.invLive = (c.invLive || 0) + hl; c.invHist = (c.invHist || 0) + hh;
      if (hl || hh) { c.inv += 1; if (c.exInv.length < 2) c.exInv.push(`${plant} <live:${[...new Set(liveSig[p])].join(",")} hist:${[...new Set(histSig[p])].join(",")}>`);
        for (const s of new Set(liveSig[p])) c.why["live " + s] = (c.why["live " + s] || 0) + 1;
        for (const s of new Set(histSig[p])) c.why["hist " + s] = (c.why["hist " + s] || 0) + 1; }
    } else {
      c.pres += 1;
      if (hl) c.ren += 1; else if (c.exMiss.length < 3) c.exMiss.push(plant);
    }
  }
}
for (const [k, ps] of Object.entries(thrEx)) console.log(`THROW ${ps.length} ${k} e.g. ${ps.slice(0, 2).join(" | ")}`);
for (const p of PARTS) {
  const c = cnt[p];
  console.log(`RESULT part=${p} arm=${arm} absent=${c.abs} invented=${c.inv} invented_live=${c.invLive || 0} invented_history=${c.invHist || 0} present=${c.pres} rendered_live=${c.ren}`);
  if (c.inv) console.log(`  INV ${p}: ${JSON.stringify(c.why)} e.g. ${c.exInv.join(" | ")}`);
  if (c.pres && c.ren < c.pres) console.log(`  MISS ${p}: e.g. ${c.exMiss.join(" | ")}`);
}
console.log(`RESULT foreign_probe_dhw_absent=${fp.absent} foreign_probe_dhw_present=${fp.present} arm=${arm}`);
console.log(`RESULT action_hot_water_on_no_dhw=${hwOnNoDhw}`);
console.log(`RESULT runs=${runs} throws=${thr} arm=${arm}`);
```
