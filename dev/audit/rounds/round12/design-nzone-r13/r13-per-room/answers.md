# Reconciled provenance (2026-12-27): source `design/r13-per-room-r5` `50a19362678f029a540afa6ae3e907241fd0f29c`, reconciled against `origin/main` `5058e9d1086f91df5e33afec140ce3120f1197e2`; historical round 3–5 record below with updated line pins.

# Round 3: the two points of 6fac5bf384ca44c8b8c9b1bee6fb651c900015e5

Round 2's eight answers are in this file at eb8931858bf1509b6c889594a3b5fe62d284e74c; the review found them resolved.

| point | answer | where |
|---|---|---|
| 1 one physics for both plans | C13: the first plan has the thermostat law and every thermostat at the setpoint it reports or was found at; the candidate differs only in our ceilings. A silent thermostat is planned at its last reported setpoint and counts 0 in C9: two figures, stated apart. Found setpoints are a start of the descent, and so are our rooms open, and today's plan starts both. | design.md C7, C8, C13; part 1 Shape 1, 5, 7; day.txt, `loop.txt` |
| 2 heat or water | C14: one rule for all surfaces, `fixes` and `room_left`. The command is today's plus the difference between the water the open circuits and all circuits need for the planned heat, within the scale of today's command; the plan refuses what the scale cannot carry. The functions are `circuit_supply` and `command_shift` (part 1), added at `_flow_target` and at the displacement's clip (part 2). | design.md C14; part 1 Shape 3; part 2 Shape 11; day.txt, `loop.txt`, edge.txt |

**What the reviewer's two houses do now** (two days, no tank, water commanded, found at the wanted temperature, right model; first plan / rule): leaky room 746.2 / 746.2, today's code 1150.9; small emitter 255.3 / 255.3, today's code 897.9. With a wrong model they are never worse than today's code either (`loop.txt`, loop-2h.txt, no tank). So neither needs a condition that switches control off. The rule gains nothing over the first plan there: the gain is C14's command and one physics.

**What is left.** Planned every 2 hours, 5 of 364 cells are worse than today's code by more than 1, at most +4.1 (1.0 %), all behind a valve and all with a model 15 % wrong; none with a right model. `design.md`, point 5 of the spike, says what that means for part 1.

**Changed beyond the two points, and why.** With both cured, some cells with a wrong model still lost. The lower bound of a command (C3) moved from the room's minimum to its wanted temperature. That replaces a bound and adds no rule; it gives away the gain that came from holding other rooms cool. A flow setpoint reads the measured inlet, so C14 now says how a closed room is not counted twice there.

**Notes taken in:** the batched gradient first (part 1 Shape 5); empty bounds (C3); a missing curve (part 1 Shape 3); a thermostat's unit and step, a separate room sensor, the validator's bound (part 2 Shape 12). The two dismissed ones stay dismissed.

**Open as they were:** the four owner decisions.

**Not shown by the spike:** hot water, starts, a series source, a wood tank as its own store, circuits past the valve, a meter's correction, a flow setpoint that follows the inlet, a real house. Those rows are owed by the new room plant test module under `tests/` (module name room_plant) in part 1.

---

# Re-cut (round 4): answers to round 3 verdict `6cbc24e86c3ea975bd7099d43166a183559c2cf7`

Coordinator ruling applied: re-cut to the smallest shape a fixer can start from, keeping the approved shape (ceiling as unknown, one opening law, one physics, one shift). Wrong-model houses count as rows that may not get worse. Re-cut adds **E8** (`not mixing_valve.is_throttling(p.mixing_valve_mode)`, reason `throttled_valve`; corrected in round 5 from `buffer_is_store and mixing_valve.is_throttling` to match `zone_physics.py:299` `throttled = mixing_valve.is_throttling`) so Part 1 starts on `direct` (non-throttled) houses only, where loop-2h.txt has **0 of 168 cells above `0.00`** and edge-2h.txt has **0 of 112 cells above `1.00`** (worst `-5.5`).

Base SHA drift recorded: the verdict read Batch D (`4a44a6f34277cbe03b5208247b718418bf136c6e`, not an ancestor of `origin/main`). `origin/main` is `d8f38327b87267b91f14ac81d5583ce166e986e0` (v11.3.1), where commit `68cabfb91f` removed idle `ZoneActuationSlot` from `zone_groups.py`.

## Revise points

| point | disposition | where |
|---|---|---|
| 1 `architecture-unsound` (valve, wrong model) | Diagnosed exact step (`nc-P` ceilings alone in `one small emitter`, `F-P` in `sun in one room`; unlearned `valve_ua` absorbed into `z`). Exploratory 3-seed run (recut-valve.txt §3, `cl_fixed`, distinct RNG draw, harness not committed, two round-3 cells omitted) shows both `emitters -15%` cells near zero at 2 h and 0.5 h, while `equal rooms \| valve \| at wanted \| leaky light` (`err=(1.15, 0.85)`) still hits `+5.59` at 0.5 h (mean `+0.91`, SD `7.19`); not proof to lift E8. Because no `valve_ua` learner exists at `origin/main` or `4a44a6f342`, `buffer_tank_temp_entity` is optional, and Part 1 does not touch `coordinator.py`/`store.py`, re-cut puts all throttling-valve houses (`mixing_valve.is_throttling(p.mixing_valve_mode)`) behind **E8 (`throttled_valve`)** until `R13-VALVE-UA-LEARN` commits the harness and clears all 5 round-3 cells across the full weather set. Carry: R13-PER-ROOM-SOLVER-ALLOC | `design.md` point 5, C10 (E8), C13, D12, Alternatives, Carries; `part-1-solver.md` Shape 4; `part-3-flow-card.md`; recut-valve.txt |
| 2 `class-open` (`FlowCurveBias` double-counts shift) | Carried with one general rule: **measured water less `shift_in_force`** before any comparison with today's curve or map (`pump_arbiter._map_inputs`, `flow_anchor.note` `space_inlet`, `coordinator._fold_flow_lift` -> `FlowCurveBias.observe(supply - shift_in_force, curve)`). Unmoved readers documented with rationale: `_watch_lift` (`1363`/`1391` at `4a44a6f342`), `_cop_reference_curve` (`4831` at `4a44a6f342`, `4690` at `origin/main`), `draw_range.py` (`written_c`), `flow_lift.fold_charge`. Test and mutation specified. Carry: R13-PER-ROOM-ACTUATION-CLIMATE | `design.md` C14, Carries; `part-2-actuation.md` Shape 11, Readers table, Evidence |

## Decisions

- Owner decisions 1–4 remain open; no fixer dispatches before rulings are quoted.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- Wrong-model rows behind a valve: resolved by coordinator ruling — wrong-model houses count as rows that may not get worse; E8 keeps throttling valves as today until `R13-VALVE-UA-LEARN` lands.
  Carry: R13-PER-ROOM-SOLVER-ALLOC
- Orchestrator re-cut after 3rd revise: smallest shape = `direct` houses only, E8 `throttled_valve`, Point 2 and notes carried.
  Carry: R13-PER-ROOM-SOLVER-ALLOC

## Notes for the fixer

- `space_setpoint_power_feedback`: move `rec.w_c` by `delta_shift` after `FEEDBACK_START_HOLD` (5 min), or word the test for the 25-minute ramp.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- Displacement clip (`async_publish_ecl110_command`, `6800` at `4a44a6f342`, `6615` at `origin/main`): apply shift for the plan's step only, never inside the clip shared by boost, manual plan and climate entity.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- `room_left` order: measure `room_left` after `PEAK_GUARD_DISPLACE_NUDGE_C` and `_curve_learner.bias`.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- Minimum flow (C9) + water-fixing pump (C14): the new room plant test module under `tests/` (module name room_plant) must run both together because C9's lift changes C14's shift in the same call.
  Carry: R13-PER-ROOM-SOLVER-ALLOC
- Paired null definition for Noise: deterministic `today` vs `today` on the same weather seed differs by `0.00`; the noise floor of the new path is the spread of `rule(no-op, equal rooms) - today` on the same weather seed across weather seeds.
  Carry: R13-PER-ROOM-SOLVER-ALLOC
- Copying wanted temperature beats the rule in the two houses short of heat, by up to 48 in J.
  Carry: dismissed: known consequence of C3
- Repo drift: `68cabfb91f` on `origin/main` removed `ZoneActuationSlot` from `zone_groups.py`.
  Carry: R12-NZONE-CONFIG-FLOW
- Follow-up learner to lift E8 (`buffer_tank_temp_entity` required): scalar `valve_ua` from buffer tank energy residual, verified at 30 min across multiple weathers including `equal rooms | leaky light`.
  Carry: R13-VALVE-UA-LEARN

---

# Round 5: answers to round 4 verdict `ef8b1df72d8145cf4c05e05b785ee9712996b95a`

| point | disposition | where |
|---|---|---|
| 1 `architecture-unsound` (E8 guard predicate) | Redefined E8 from `not (buffer_is_store and mixing_valve.is_throttling)` to `not mixing_valve.is_throttling(p.mixing_valve_mode)` matching `zone_physics.py:299` `throttled = mixing_valve.is_throttling` on `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`), and aligned the `buffer` and `hot water` rows plus Part 1/Part 3 so small-buffer installs (`< 100.0` L, including default `35.0` L) with a throttling valve read `T throttled_valve` and only `mixing_valve_mode == none` reads `as no_valve`. Carry: R13-PER-ROOM-SOLVER-ALLOC | dev/audit/rounds/round12/design-nzone-r13/r13-per-room/design.md (C9, C10 E8, C14, D12, rules table); part-1-solver.md (Shape, Invariants, Evidence, D12); part-3-flow-card.md (Setup table); answers.md (Re-cut round 4 intro) |
| Fixer notes & sibling sites | Folded into `part-2-actuation.md`: closing-interval `pending["shift_in_force"]` at `coordinator.py:928` `_fold_flow_lift` (called at `8723`); physical `supply > FLOW_SUPPLY_MAX_C` (`75.0` °C) checked before subtracting shift in force (`flow_lift.py:79,395`); `_hold_sweep` (`pump_arbiter.py:1245`, body `1256`) and `sweep_band_k` (`pump_arbiter.py:1259`, body `1264`) subtract shift or gate sweeps (since `sysid.py:1942-1943` skips only `several_zones`); `async_publish_current_action` (`coordinator.py:6630`) callers `climate.py:262`, `coordinator.py:7712`, `_async_step_tail` (`6654`); unmoved sibling rationales (`pump_arbiter.py:719` body `736` `_full_draw_c`, `874` body `887` `_feedback`, `1294,1296` `_pass_record`, `1564` body `1589` `_report_write`; `coordinator.py:977` `fold_coupling`, `4721` `space_reference_cop`); `R13-VALVE-UA-LEARN` separation note (recut-valve.txt §3 exploratory 3-seed run only). Carry: R13-PER-ROOM-ACTUATION-CLIMATE | `part-2-actuation.md` Shape 11, Readers table, Evidence, Separation from `R13-VALVE-UA-LEARN` |

