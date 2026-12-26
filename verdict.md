Design review: revise 13d3703a2a52565b8757109b44d96bc4360ab0eb: E8 gates on buffer_is_store, leaving throttling-valve houses with buffer_tank_volume under 100 L unguarded while zone_physics runs _valved_flows

Round 4 (re-cut). Read: `design.md`, `answers.md`, `part-1-solver.md`, `part-2-actuation.md`, `part-3-flow-card.md`, `recut-valve.txt`, `loop-2h.txt`, `edge-2h.txt`, `loop.txt`, `edge.txt`, and `spike.py` at `13d3703a2a52565b8757109b44d96bc4360ab0eb`, against `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`, v11.3.1) and prior verdict `6cbc24e86c3ea975bd7099d43166a183559c2cf7`. Base drift recorded by the recut (`68cabfb91f` removing `ZoneActuationSlot` from `zone_groups.py`) matches `origin/main`.

## The two revise points of `6cbc24e86c3ea975bd7099d43166a183559c2cf7`

| point | state | where verified |
|---|---|---|
| 1 weaker emitters behind a valve (`architecture-unsound`) | diagnosis and `direct` table split verified; **E8 guard predicate unsound against `origin/main`** (see Revise 1) | `recut-valve.txt` §2 isolates `nc-P` (`one small emitter`: mean `+3.33`, SE `2.43`, max `+20.88`, `5/9 > 1`; `pr-P`: `-0.61`, `0/9 > 1`; `F-P`: `0.00`) and `F-P` (`sun in one room`: `+2.91`, SE `0.57`, max `+6.40`, `8/9 > 1`; `R-F`: `-1.72`, `1/9 > 1`). Independent parse of the spike tables confirms `loop-2h.txt` `direct` `0/168` `R-P > 0.00` (max `+0.00`), `valve` `5/84` `R-P > 1.00` (max `+4.09`), `edge-2h.txt` `0/112` `R-P > 0.00` (max `-5.51`), `loop.txt` `direct` `1/168` `R-P > 1.00` (`+2.17`, `sun, evening fire | direct | 1 K over | heat | tight heavy`) and `valve` `5/84` `R-P > 1.00` (max `+9.32`), `edge.txt` `0/112` `R-P > 0.00` (max `-5.79`). |
| 2 `FlowCurveBias` / `_fold_flow_lift` (`class-open`) | resolved | `design.md:124`, `part-1-solver.md:48`, and `part-2-actuation.md:39,52-57,88` apply `measured_water - shift_in_force` at `pump_arbiter._map_inputs`, `flow_anchor.note` (via `pump_arbiter._note_served`), and `coordinator._fold_flow_lift` (`coordinator.py:929`, call at `991`) -> `FlowCurveBias.observe` (`flow_lift.py:391`), keeping `thermal_model.curve_flow_temp` (`thermal_model.py:2922`) unpolluted. Test and mutation (`feed the unreduced supply` and unreduced `inlet_c`) are specified. Unmoved rationales for `_watch_lift` (`coordinator.py:1363`, `last_supply_c` at `1391`), `_cop_reference_curve` (`coordinator.py:4690`, calls at `4722,4729-4730`), `draw_range.py` (`PassRecord.written_c` at `168`, `takes_ceiling` at `527`, `is_idle_reading` at `1059`, `MapRows` at `224`), and `flow_lift.fold_charge` (`flow_lift.py:422`, `last_supply_c` at `429`) match the tree. |

All `origin/main` line numbers cited by the recut match `d8f38327b87267b91f14ac81d5583ce166e986e0` (`coordinator.py:929,1363,1391,4690,6615`, `thermal_model.py:2922`, `pump_arbiter.py:806`).

## Revise

1. `architecture-unsound` - `design.md:95,120,147,196`, `part-1-solver.md:11,35`, and `part-3-flow-card.md:66`: E8 is defined as `not (buffer_is_store and mixing_valve.is_throttling)`, which lets throttling-valve houses with a small buffer tank (`buffer_tank_volume < 100.0` L, including the default `35.0` L) pass into Part 1 even though `simulate_nzone` runs `_valved_flows`.
   - At `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`), `thermal_model.py:295-306` defines `buffer_is_store` as `mixing_valve.is_throttling(self.mixing_valve_mode) and self.buffer_tank_volume >= BUFFER_STORE_MIN_VOLUME` (`const.py:1507`: `100.0` L; `const.py:1495`: `DEFAULT_BUFFER_TANK_VOLUME = 35.0` L; docstring at `thermal_model.py:301`: "The physics stay modelled either way"). `process_plant.py:66-70` likewise distinguishes `BUFFER_ABSENT`/`BUFFER_SMALL` from `BUFFER_STORE` without clearing `is_throttling`.
   - `config_flow.py:1753,1759` and `3720-3740` place no refusal on `mixing_valve_mode` in `THROTTLING_MODES` (`manual`, `smart_read`, `smart_write`) combined with `buffer_tank_volume < 100.0` L.
   - Every physics and bias gate checks `mixing_valve.is_throttling(p.mixing_valve_mode)` alone, never `buffer_is_store`: `zone_physics.py:123` (`nzone_substeps`), `zone_physics.py:299,316-318` (`simulate_nzone` selecting `_valved_flows` vs `_unvalved_flows`), `valve_store.py:818` (`metered_step`), `thermal_model.py:1119` (`cop_flow_carnot`), `thermal_model.py:3999`, `coordinator.py:980` (`_fold_flow_lift`), and `zone_learning.py:211`.
   - Under E8 as written, a house with `manual`/`smart_read`/`smart_write` and a `35` L (or `< 100` L) buffer passes E8; Part 1 adds thermostat openings only to `_unvalved_flows` (never reached by `simulate_nzone` on that house), leaves `_valved_flows` and `nzone_valve_delivery` untouched, and computes `command_shift` from the unvalved `circuit_supply` formula on a plant with `cop_flow_carnot = True` and `_fold_flow_lift` skipped.
   - `design.md` contradicts itself between row `mixing valve` (`143`: `none: as no_valve. The rest: T throttled_valve (E8 in first cut)`) and row `buffer` (`147`: `absent or small (< store size): as no_valve. Store size with throttling valve: T throttled_valve (E8)`).
   - Fix: define E8 as `not mixing_valve.is_throttling(p.mixing_valve_mode)` at `design.md:95,120,147,196`, `part-1-solver.md:11,35`, and `part-3-flow-card.md:66`, and align `design.md:147` so small-buffer installs with a throttling valve read `T throttled_valve` (and only `mixing_valve_mode == none` reads `as no_valve`). Keep `part-1-solver.md:35`'s invariant ("Behind a throttling valve, `room_ceilings` is None and `command_shift` is None") matching the exact predicate used by `zone_physics.py:299`.
   Carry: R13-PER-ROOM-SOLVER-ALLOC

## Decisions, no revise points

- decision: owner. Owner decisions 1-4 in `design.md:225-232` remain open ("valve" mode stays unactuated; 2 h minimum after a manual change; `min_flow_share` required without a store tank; E7 7 of 10 shadow days). No fixer is dispatched before the rulings are quoted.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- decision: owner / orchestrator. Wrong-model rows count as rows that may not get worse, and this re-cut defers throttling-valve houses under E8 until `R13-VALVE-UA-LEARN` lands (`design.md:233`, `answers.md:41-44`).
  Carry: R13-PER-ROOM-SOLVER-ALLOC

## Notes for the fixer

- `coordinator.py:929` (`_fold_flow_lift`, called at `coordinator.py:8724`) pairs `last_supply_c` with the closing interval's `pending["split"]` and `pending["flow_command"]`. Store that interval's `shift_in_force` in `pending` too and subtract the closing interval's shift rather than the current cycle's; otherwise the shift leaks into `FlowCurveBias` on the exact cycle control ends or a room opens or closes.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- `flow_lift.py:395` checks `if measured_supply > FLOW_SUPPLY_MAX_C: return` on its argument. Check physical `supply > FLOW_SUPPLY_MAX_C` before subtracting `shift_in_force`, so an implausible reading above `75` °C cannot slip past the cap once reduced.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- Additional `_flow_inlet_c` / `last_supply_c` / publisher sibling sites verified on `origin/main` (none listed explicitly in `part-2-actuation.md`):
  - `pump_arbiter.py:1256` (`_hold_sweep`) and `pump_arbiter.py:1264` (`sweep_band_k`) call `_floor_on_c(inp, _flow_inlet_c(inp))` unreduced; `sysid.py:1942-1943` disables `sysid` only when `plant.nzone_active and plant.several_zones`, so a single-room controlled house could start a sweep with `sweep_floor_c` unreduced while `_flow_target` adds the shift on top. Subtract `shift_in_force` there or gate sweeps while a shift is active.
  - `pump_arbiter.py:736` (`_full_draw_c`), `pump_arbiter.py:887` (`_feedback` -> `_feedback_bounds`), `pump_arbiter.py:1296` (`_pass_record` -> `draw_range.PassRecord.inlet_c`), `pump_arbiter.py:1589` (`_report_write` -> `duty_switch.SwitchContext.inlet_c`), and `coordinator.py:978` (`fold_coupling`) read physical water temperatures against physical ceilings/hysteresis/commands or coupled two-tank rates and stay unmoved.
  - `pump_arbiter.py:1294` (`_pass_record`) records `m.floor_c` into `draw_range.PassRecord.floor_c` (only written to the row at `draw_range.py:208`). Note whether downstream analysis expects unshifted or shifted `floor_c`.
  - `coordinator.py:4722` (`space_reference_cop` when `observed=False`) falls back to `model.compute_cop(outdoor_c)` (unshifted `curve_flow_temp`) even when rooms are closed without a flow meter or COP sensor; document or carry that limitation.
  - `coordinator.py:6631` (`async_publish_current_action`) is also called from `climate.py:262` and `coordinator.py:7713` (`_async_peak_guard_transition`), in addition to `_async_step_tail` (`coordinator.py:6655`) where `_overlay_boost` runs. Confirm boost, manual plan, and climate-entity calls stay unshifted, not just `async_publish_ecl110_command`'s clip.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- `recut-valve.txt` §3 (`valve_ua` learning at `0.5` h) is exploratory background, not proof that `R13-VALVE-UA-LEARN` clears all round-3 cells: it ran only 3 seeds on a different RNG draw than `6cbc24e86c`, held the mixing-valve curve exact (`cl_fixed`), omitted `one room wanted at 17 | leaky light` and `one small emitter | at wanted | leaky light`, left `equal rooms | at wanted | leaky light` at mean `+0.91`, SD `7.19`, max `+5.59`, and its generator script is not committed on `design/r13-per-room` (`spike.py` contains no `valve_ua`/`cl_fixed`/`lem` code). Commit the harness and re-run all 5 cells across the full weather set before lifting E8.
  Carry: R13-VALVE-UA-LEARN
- Existing carries from `6cbc24e86c` remain active: `space_setpoint_power_feedback` (`rec.w_c` adjusted by `delta_shift` clamped to `_feedback_bounds`, or test worded for the 25-minute ramp); displacement clip serving boost/manual/climate; `room_left` measured after `PEAK_GUARD_DISPLACE_NUDGE_C` and `_curve_learner.bias`.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- Existing carries from `6cbc24e86c` remain active: `tests/room_plant.py` pairing C9 (`floor > 0`) with a water-commanding pump (C14), and explicit paired-null noise definition (`today` vs `today` is `0.00`; noise floor is spread of `rule(no-op, equal rooms) - today` over weather seeds). Also run closed-loop 30-minute multi-weather checks on `direct` wrong-model rows, since `loop-2h.txt` and `edge-2h.txt` are single-weather 2 h runs and `loop.txt` (6 h) had `1/168` direct cell at `+2.17`.
  Carry: R13-PER-ROOM-SOLVER-ALLOC
- `68cabfb91f` on `origin/main` removed `ZoneActuationSlot` from `zone_groups.py`; restore it before Part 1.
  Carry: R12-NZONE-CONFIG-FLOW
- Copying the wanted temperature beats the rule in the two houses short of heat, by up to 48 in J.
  Carry: dismissed: known consequence of C3

## Not checked

No product test was run: there is no production code on the design ref. `recut-valve.txt` §2 and §3 numbers were read directly, not re-executed (the §3 script is absent from `design/r13-per-room`). `loop-2h.txt`, `edge-2h.txt`, `loop.txt`, and `edge.txt` were parsed and recounted directly. Mock images and unchanged card visuals in `part-3-flow-card.md` were not re-opened beyond line `66` (E8 wording).
