Design review: approve 50a19362678f029a540afa6ae3e907241fd0f29c

Round 5 (delta design review). Read: `git diff 13d3703a2a52565b8757109b44d96bc4360ab0eb 50a19362678f029a540afa6ae3e907241fd0f29c` (`answers.md`, `design.md`, `part-1-solver.md`, `part-2-actuation.md`, `part-3-flow-card.md`; 55 insertions, 37 deletions), full `recut-valve.txt`, `answers.md`, `part-2-actuation.md`, and affected sections of `design.md`, `part-1-solver.md`, and `part-3-flow-card.md` at `50a19362678f029a540afa6ae3e907241fd0f29c`, against prior verdict `ef8b1df72d8145cf4c05e05b785ee9712996b95a` and `origin/main` at `cc12b094e7bc6aa5122aec52faf375711f35118a` (`d8f38327b87267b91f14ac81d5583ce166e986e0..cc12b094e7bc6aa5122aec52faf375711f35118a` changes only `tools/ci/selftest_closures.json`, zero product code diff).

## Round 4 revise point (`ef8b1df72d8145cf4c05e05b785ee9712996b95a`)

| point | state | where verified |
|---|---|---|
| 1 `architecture-unsound` (E8 predicate gated on `buffer_is_store`) | resolved | E8 is now `not mixing_valve.is_throttling(p.mixing_valve_mode)` matching `zone_physics.py:299` regardless of `buffer_tank_volume` across `design.md:95,120,147,155,196,240`, `answers.md:26,71`, `part-1-solver.md:11,35,52,67`, `part-2-actuation.md:61`, and `part-3-flow-card.md:65,66`. Small-buffer (`< 100.0` L, default `35.0` L, `const.py:1495,1507`) throttling-valve installs read `T throttled_valve`, with `room_ceilings` and `command_shift` both `None`. `git grep -n buffer_is_store 50a19362678f029a540afa6ae3e907241fd0f29c` returns only `answers.md:26,71` (change record) and `design.md:79` (C9's own `buffer_is_store` rule with explicit parenthetical noting E8 defers all `mixing_valve.is_throttling` installs in this first cut). No leftover `buffer_is_store` E8 contradictions remain in the tree. |

## Verification summary

- **E8 predicate vs `origin/main` (`cc12b094e7bc`)**: `mixing_valve.py:42-47,62-64,77-79` defines `MODES = ("none", "manual", "smart_read", "smart_write")`, `THROTTLING_MODES = {"manual", "smart_read", "smart_write"}`, and `is_throttling(mode)` returning `(mode or MODE_NONE) in THROTTLING_MODES`. `zone_physics.py:299` selects `_valved_flows` vs `_unvalved_flows` on `mixing_valve.is_throttling(p.mixing_valve_mode)`. `thermal_model.py:295-306` defines `buffer_is_store` with `BUFFER_STORE_MIN_VOLUME = 100.0` L (`const.py:1507`) and `DEFAULT_BUFFER_TANK_VOLUME = 35.0` L (`const.py:1495`).
- **Cited `origin/main` lines and symbols in `part-2-actuation.md`**: all match `cc12b094e7bc`: `coordinator.py:929` (`def _fold_flow_lift`), `coordinator.py:8724` (call site passing `pending["split"]`; `pending.get("flow_command")` at `8727`), `coordinator.py:980` (`is_throttling` and `not two_zone_enabled`), `coordinator.py:978` (`fold_coupling`), `flow_lift.py:79` (`FLOW_SUPPLY_MAX_C = 75.0`), `flow_lift.py:391,395` (`def observe`, `if measured_supply > FLOW_SUPPLY_MAX_C:`), `flow_lift.py:422,429` (`def fold_charge`, `last_supply_c`), `pump_arbiter.py:1256` (`_hold_sweep`), `pump_arbiter.py:1264` (`sweep_band_k`), `sysid.py:1942-1943` (`plant.nzone_active and plant.several_zones`), `pump_arbiter.py:736` (`_full_draw_c`), `pump_arbiter.py:887` (`_feedback`), `pump_arbiter.py:1294,1296` (`_pass_record`, `m.floor_c` and `_flow_inlet_c(inp)`), `draw_range.py:168,208,224,527,1059`, `pump_arbiter.py:1589` (`_report_write`), `coordinator.py:1363,1391` (`_watch_lift`), `coordinator.py:4690,4722,4729-4730` (`_cop_reference_curve`), `flow_meter.py:327,342-343` (`space_reference_cop`), `coordinator.py:6615,6631,6646,6655,7713`, `coordinator.py:5309,5542`, and `climate.py:262`. Full grep of `last_supply_c`, `_flow_inlet_c`, and `async_publish_current_action` on `origin/main` finds no unlisted sibling site.
- **`R13-VALVE-UA-LEARN` separation (`part-2-actuation.md:102`, `design.md:40,212,260`, `answers.md:34,72`)**: accurately reflects `recut-valve.txt` §3 (3 seeds, distinct RNG draw from `6cbc24e86c`, `cl_fixed`, omits `one room wanted at 17 | leaky light` and `one small emitter | at wanted | leaky light`, `equal rooms | at wanted | leaky light` mean `+0.91`, SD `7.19`, max `+5.59`; `git grep -n -E 'valve_ua|cl_fixed|\blem\b' 50a19362678f029a540afa6ae3e907241fd0f29c -- spike.py` returns zero matches). All prior carries remain intact.
- **Privacy**: `ref_privacy.py guard` and `body-lines` on `13d3703a2a52..50a19362678f` pass cleanly with zero local paths, account names, or forbidden trailers.

## Decisions, no revise points

- decision: owner. Owner decisions 1-4 in `design.md:225-232` remain open ("valve" mode stays unactuated; 2 h minimum after a manual change; `min_flow_share` required without a store tank; E7 7 of 10 shadow days). No fixer is dispatched before the rulings are quoted.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- decision: owner / orchestrator. Wrong-model rows count as rows that may not get worse, and throttling-valve houses remain deferred under E8 until `R13-VALVE-UA-LEARN` lands (`design.md:233`, `answers.md:41-44`).
  Carry: R13-PER-ROOM-SOLVER-ALLOC

## Notes for the fixer

- `design.md:147,155` and `part-3-flow-card.md:65` write `mixing_valve_mode == none` in prose; implement the exact `not mixing_valve.is_throttling(p.mixing_valve_mode)` check (`mixing_valve.py:77-79`), which also treats `None` as `"none"`.
  Carry: R13-PER-ROOM-SOLVER-ALLOC
- `part-2-actuation.md:54` allows either subtracting `shift_in_force` in `_hold_sweep` / `sweep_band_k` (`pump_arbiter.py:1256,1264`) or gating sweeps while a shift is active. If taking the subtract branch rather than gating, verify whether a change in `shift_in_force` mid-sweep invalidates the cached `held.sweep_floor_c`.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- Existing carries carried forward unchanged: `space_setpoint_power_feedback` (`rec.w_c` adjusted by `delta_shift` after `FEEDBACK_START_HOLD`, or test worded for the 25-minute ramp); displacement clip serving boost/manual/climate (`coordinator.py:6615,6631,6655,7713`, `climate.py:262`); `room_left` measured after `PEAK_GUARD_DISPLACE_NUDGE_C` and `_curve_learner.bias`; closing-interval `pending["shift_in_force"]` at `coordinator.py:929,8724` and physical `supply > FLOW_SUPPLY_MAX_C` (`75.0` °C) guard before subtraction at `flow_lift.py:79,395`; `draw_range.PassRecord.floor_c` (`pump_arbiter.py:1294`, `draw_range.py:208`) expected shifted vs unshifted semantics; `space_reference_cop` fallback when `observed=False` (`coordinator.py:4722`, `flow_meter.py:342-343`).
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- Existing carries carried forward unchanged: `tests/room_plant.py` pairing C9 (`floor > 0`) with a water-commanding pump (C14); explicit paired-null noise definition (`today` vs `today` is `0.00`; noise floor is spread of `rule(no-op, equal rooms) - today` over weather seeds); closed-loop 30-minute multi-weather checks on `direct` wrong-model rows (`loop.txt` 6 h had `1/168` direct cell at `+2.17`); `hub_solve_writes` base measurement before comparison.
  Carry: R13-PER-ROOM-SOLVER-ALLOC
- `R13-VALVE-UA-LEARN` must commit the `valve_ua` harness (absent from `spike.py`) and re-run all 5 round-3 cells across the full weather set at 30 min (including `equal rooms | leaky light`, `one room wanted at 17 | leaky light`, and `one small emitter | at wanted | leaky light`) before lifting E8.
  Carry: R13-VALVE-UA-LEARN
- `68cabfb91f` on `origin/main` removed `ZoneActuationSlot` from `zone_groups.py`; restore it before Part 1.
  Carry: R12-NZONE-CONFIG-FLOW
- Copying the wanted temperature beats the rule in the two houses short of heat, by up to 48 in J.
  Carry: dismissed: known consequence of C3

## Not checked

No product test was run: there is no production code on the design ref. `recut-valve.txt`, `loop-2h.txt`, `edge-2h.txt`, `loop.txt`, and `edge.txt` were not re-executed (`recut-valve.txt` §3's script is absent from `design/r13-per-room-r5`; round 4 independently parsed and recounted the spike tables). Mock images and unchanged card visuals in `part-3-flow-card.md` were not re-opened beyond lines `3,65-66`.
