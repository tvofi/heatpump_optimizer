Design review: revise 17a62c144455bc16f87b85794facaec0ad3b57dd class-open

Group R11-OWNER-FLOW-METER-HEAT, round 1. Read `design.md` from a detached worktree at 17a62c1444; checked it against the tree at f213fba0a2 (the note's base). Also read the predecessor PR #4013 at its current head 60b3ea44a9, which leaves `flow_meter.py` alone and changes `thermal_model.py` only in the COP law, and `design/r11-outside-cop-source` 37fdcb7a13. Every other `design/*` note was grepped for `flow_meter`, `simulate_step`, `wood_share`, `InstallCapability`, `probe_install`, `measured_heat`, `read_heat_output_kw`, `thermal_output_kw` and `CONF_FLOW_METER`. Only `design/r11-outside-hybrid-source` 4f7c96badd claims a seam this note also claims. The harness reported no token count.

Accepted as sound: the P1 rank, with the power/frequency exclusion at `flow_meter.py:70-74` deleted and `measured_heat` widened instead of a new flag at each site. Also accepted: the one-source-per-install invariant, and `running` passed into `thermal_output_kw`, which keeps `flow_meter` free of Home Assistant imports. The sibling grep reproduces: every site it lists is covered.

## Revise points

1. class-open: design.md, "(c) Zero and low flow" and the combination matrix row "flow sees DHW (meter ahead of diverter)". Placement (b) never says whether the meter sits before or after the heat pump's DHW diverting valve. The matrix carries only the meter-ahead-of-diverter case. Owner ruling (e) names this combination: "the heat pump's DHW diverting valve (the flow meter seeing DHW cycles)". Put the meter on the space side of a diverter (the heat-pump-to-buffer loop that (b) itself prescribes) and every DHW run reads flow 0 with `running_now` True. The guard then reads `None` and raises `flow_absent_while_running` on every hot-water cycle: a false fault on a healthy plant. Fix wanted:
   - add the meter-behind-diverter row to the matrix;
   - state both placements in (b), the docs and `strings.json`;
   - gate the `running is True` branch on the cycle's space mode. A DHW-mode cycle whose space-side flow is under `FLOW_MIN_KG_S` reads 0.0 space heat, or `None` with no input problem, and the note says which;
   - name where the mode comes from at the call site. `pump_signals.read` runs after `observe_water` at `coordinator.py:6595` (`coordinator.py:6614`), so the note must say whether the call moves or reads the previous cycle's signals;
   - add that case to the failing test.
2. harness: design.md, "Shape, P2 (item d)": "Why: the measurement" and its table. The note's own threshold for significance is "the house meter returns it within 1 %", and no measured row meets it on a topology where P2 adds anything:
   - (i) R1 is direct with no buffer, and the matrix's own row calls the house meter "redundant" there because both meters read the same water. Unseen water-borne heat between the two meters has no physical place on R1, so R1's -6.25 → 0.00 row shows nothing about P2.
   - (ii) R2's house-meter arm "feeds the existing measured-heat input". The note's Alternatives rejects that very input "on every valve or buffer install ... that input enters at the buffer", and R2 has a 200 L buffer. Either R2's arm measures a mechanism the note rejects, or the rejection is wrong.
   - (iii) R3 is the owner's buffer, wood tank and valve topology. Its only row with a house-meter arm reads -0.50 → 0.00, under the 5 % bar. The two rows over the bar (-8.71, +10.72) have no house-meter arm, and the note itself calls them "a prediction until P2's emitter input exists".
   - (iv) The harness is not in the tree and the table has no enumerator, so no seat can reproduce a figure.

   Fix wanted:
   - commit the replay harness under `dev/audit/harnesses/` on the design branch;
   - prototype the emitter-node input inside the harness (no production code) and measure the R3 slab +20 % and emitter ΔT ×1.3 rows with the house-meter arm;
   - drop R1 as evidence, or name the heat source that enters between the meters on it;
   - make R2's arm use the input P2 actually adds.

   If R3 does not come back within 1 %, record the refusal with those numbers, as owner ruling (d) requires. Do not build P2 on the routed "P2 stops and reports".
3. architecture-unsound: design.md, "Shape, P2" (the `simulate_step` house-side keyword "replacing the valve law, `wood_share` and the buffer's emitter draw"). The approved `design/r11-outside-hybrid-source` (4f7c96badd, verdict b1dd93f5df) re-cuts the same emitter node behind a valve. Its D2 store share f and source heat q − f·q sit in `_single_valve_rates`, `_valve_two_zone_delivery` and the inlined batch branch, and it adds its own `simulate_step` keyword and ledger attribute. This note names neither that design nor those three functions in its hot files. A house meter after the mixing valve sees the hybrid source's heat. The hybrid design's D8 refuses `Sample.METERED_SPACE_HEAT` because "the meter's place relative to the source is not known", and this meter's place is known. Fix wanted:
   - name the serial order against R11-OUTSIDE-HYBRID-SOURCE;
   - name the one owner of the emitter-node law;
   - state the composition: at a step where both keywords are set, which wins, and how measured house heat divides between store share and source heat;
   - add the three valve-delivery functions to the hot files.

## Notes for the fixer

- `flow_meter.py:66` branches on `cap.measured_heat` to read `CONF_THERMAL_POWER_ENTITY`. Once `measured_heat` includes `flow_heat`, that branch has to key on the thermal entity, or a flow-only install reads an unset entity and gets `None`. Carry: R11-OWNER-FLOW-METER-HEAT (item n1)
- Installs that already carry a flow key without power or frequency also change behaviour, not only power-and-flow ones:
  - `replay_freeze` now lifts `UNMETERED_POWER_FREEZE` for them (its docstring at `flow_meter.py:95` says it does not);
  - `_async_earn_heat_basis` re-anchors;
  - `cop_sample(None)` turns from `False` to `None`.
  The note's release-note line and null control both leave this set out. Carry: R11-OWNER-FLOW-METER-HEAT (item n2)
- An idle compressor with the circulation pump running still has flow at or above `FLOW_MIN_KG_S` and a drop at or below zero, so it reads `None`, which now means refused. The same idle compressor with the pump stopped reads 0.0. Make the idle reading consistent, or state why the two differ. Carry: R11-OWNER-FLOW-METER-HEAT (item n3)
- `tests/golden/config_flow.json:1071` seeds `flow_meter_entity`. Check whether the seeded config carries both probes before the three-key save rule re-records it. Carry: R11-OWNER-FLOW-METER-HEAT (item n4)

## Decisions still routed (unchanged, owner)

- Thermal power entity ranks above flow-derived heat (note default).
- P2's valve-row prediction. Revise point 2 replaces this with a measurement.
