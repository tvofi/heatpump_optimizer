Design review: revise 7c813fbe29c34519ccc11e7b9680de6eed8b4ca3: architecture-unsound and class-open: the valve writer keeps the pump's figure beside a direct slab, one-zone radiators lose their loop's drop, and Part 2's upper slab is missing from every stored-heat reader

Reviewed: `design.md` and `proto/` at 7c813fbe29c34519ccc11e7b9680de6eed8b4ca3, the tip the inbox named; f38d68d1, which the job was cut for, was interim. Base: dc1c212439389e7d4ab7e29e49026b847fb2b64c (v11.0.8). Paths are under `custom_components/heatpump_optimizer/`.

**The note's figures stand on that base.** `start.py`, `combos.py`, `learn.py` and `zones.py` (all four combinations) print their committed `.out` files line for line. The four-combination defect of section 4 is real: with floor / floor the upper floor gets 0.00 of the heat, with radiators / radiators the lower floor gets 0.00.

## Revise

1. **Part 1, architecture-unsound: the writer and the plan part ways on a valve with a direct slab.** Section 1 keeps the last branch of `flow_target_for_indoor` (`thermal_model.py:3476`) at "the owner's no-valve figure: same number". That branch also serves a throttling valve when `slab_fed_direct` is true (the test at `thermal_model.py:3472`), and `_command_valve_target` (`coordinator.py:7570`) writes its result to the valve. The plan takes its curve from `two_zone_flow_set` (`valve_store.py:723`), which does move. Measured with section 2's example house on layout `valve_upper_direct_slab`, target 21 °C:

   | Outdoor | Written and planned today | Planned with Part 1's values | Still written |
   |---|---|---|---|
   | 10 °C | 22.5 | 25.9 | 22.5 |
   | 0 °C | 23.8 | 30.3 | 23.8 |
   | -15 °C | 25.9 | 36.9 | 25.9 |

   The two agree today. After Part 1 the plan counts on water 11 K hotter than the valve is told to pass, so the rooms get less heat than planned: the harm this part is there to stop. Null control: without the direct slab both read 41.4 at -15 °C. Fix wanted: the last branch reads the no-valve figure only when no valve throttles, and the owner's value otherwise; `sysid.py:289` reads the same function. Add a test that written and planned flow are equal on this layout.
   Carry: R12-OWNER-EMITTER-CONDUCTANCE

2. **Part 1, architecture-unsound: the first value for one-zone radiators leaves out the loop in series.** Section 2 subtracts what the slab needs "for a floor" only. A one-zone radiator house still feeds its radiators through the slab node, with the small transfer `presets.derive` stores (0.002 kW/K per m²), and `valve_flow_set` puts it in series (`valve_store.py:262-264`). Computed with that function, loop from `presets.derive`'s constant, gains 0:

   | House | Design heat | Room gets at 55 °C | Curve at -15 °C, today | Curve at -15 °C, new |
   |---|---|---|---|---|
   | 120 m², 0.12 kW/K | 4.3 kW | 2.5 kW | 42.2 | 78.9 |
   | 150 m², 0.18 kW/K | 6.5 kW | 3.6 kW | 47.5 | 82.5 |
   | 200 m², 0.35 kW/K | 12.6 kW | 6.0 kW | 62.0 | 92.4 |

   The first value is meant to give 0.85 of the design heat at 55 °C; here it gives 0.48 to 0.58, and the plan asks for 79 to 92 °C water at -15 °C to hold the target. Fix wanted: choose the value so that emitter and loop in series give the intended output, say what happens when the loop alone is too weak for that, and add a one-zone radiator row to `start.py` and to Part 1's failing test. Part 1 thus needs `lower_floor_emitter` in `ThermalParameters` for one zone, which section 2 says for one zone and section 4 places in Part 2: state it in Part 1.
   Carry: R12-OWNER-EMITTER-CONDUCTANCE

3. **Part 2, class-open: the upper slab has no value in the plan.** Section 4 moves the upper floor's emitter mass out of its air into the new `upper_slab_temperature`. For `optimizer.py` its table names only `_thermostat_demand_two_zone` and the slab headroom. These also hold exactly one, lower, slab and are not named:
   - `optimizer.py:3996-4000`, the end-of-horizon stores, and `_stored_thermal_energy` (`optimizer.py:6503`)
   - `_held_zones` (`optimizer.py:1040`), and `_settlement_schedule` with its `trajectories` tuple (`optimizer.py:924`, `:4167`, `:5803`, `:6053`)
   - `battery.py:287`, the slab component of the virtual battery
   - `thermal_model.py:648`, the envelope's heat capacity
   - `direct_limits` (`valve_store.py:224-225`), which bounds the radiator share by the upper air and the rest by the slab

   Today that mass is credited, in `upper_floor_thermal_mass`. As written, Part 2 would make heat in an upper floor-heating slab worth nothing at the horizon's end and in the savings row. Fix wanted: name each site with its treatment, and add a test that the same heat in either slab is credited alike, each to its own floor's cap.
   Carry: R12-OWNER-EMITTER-CONDUCTANCE

## Checked against the owner's order

- Free choice per zone: carried, all four combinations and mixed zones (section 4).
- One learner per zone: carried, for one and two zones and for groups (section 5).
- Today's one- and two-zone model first, one copy shared with zone groups: carried (sections 8 and 10).
- Part 1 small and able to land alone: yes, once points 1 and 2 are cured. Both stay inside its files.
- **Shared code.** R12-NZONE-LEARNER's open part (f988e0f2) does share code with Part 1, as the note says: `_held_groups` in `sysid.py` uses `valve_ua(p)`, and `replay_params` in `zone_learning.py` divides `emitter_design_delta_t`. R12-NZONE-CONFIG-FLOW (f756df06) shares none with Part 1: against batch D (c74c9d8a) it leaves `valve_store.py`, `thermal_model.py` and `sysid.py` alone. Its edge is on Part 2. So Part 1 needs an edge to the learner only.
- Owner seam: `valve_store.py` is right.

## Notes for the fixer (not revise points)

- Section 7 calls any golden that moves without a valve a defect. Section 4 says Part 2 moves houses without a valve in three combinations. Limit the first sentence to Part 1.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- A stored share of 0 or 1 from an old combination stays when only the emitter answer is changed later, and then no longer equals the setup's number for the new combination, so section 4 keeps it as the user's. Test an answer changed after setup.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- Parts 2 and 3 change labels, the slab sensor and the learner rows on the card. If a box or a diagram changes shape, light and dark, desktop and mobile previews are due for each setup before that part is approved.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- `zones.py` needs the combination as its argument (`rad/slab`, `slab/slab`, `rad/rad`, `slab/rad`), and the file does not say so.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- Item oec-1 is addressed to "batch D", which is no roster group; name the group that takes it. The note says size L, the roster XL.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE

Not checked: any product test suite, the solver, the effect of point 1 or 2 on a full plan, and the size of the lost credit in point 3, which was read from the code and not measured. No seat token count is reported by this harness.
