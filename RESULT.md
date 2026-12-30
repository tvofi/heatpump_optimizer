repair-before-tag

Late review of #5016 (merged head f83a840f65150640480972c3573caf4beed09d33, merge 812c03f1a3, parent before it 55c2b7f008), judged on main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1. Lines are main's. Harnesses are in `harness/`, their output in `out/`.

Finding 1 is the one to repair before the tag. Its repair is a few lines, but over half of the plans are made on a false reading in the houses it reaches. In closed loop the rooms did not get colder, so the harm is wrong plans and cost, not a cold house. Whoever weighs the tag should know that.

## Findings, worst first

### 1. A standing loop's cold probe lowers the valve curve of the whole plan
`valve_store.py:1603` `observe_valve_shift`; taken by `coordinator.py` each cycle into `valve_curve_shift_k`.

- What happens: with every room under the target, any outlet reading 2 K or more under the tank is taken as the valve regulating. The function never asks whether water moves. While the space pump stands, the probe cools to room temperature, and the plan runs its 24 h with a curve 6 to 11 K too low.
- Which houses: valve mode `manual` or `smart_read`, an outlet or house-supply sensor, a tank sensor, no zone groups. The target compared with is `mixing_valve_target`, or the comfort ceiling where that is unset, so the rooms are nearly always under it. The integration makes the condition itself when it switches the space pump off in idle slots. That needs an outdoor temperature above freezing; under it the pump always runs. A pump stopped by something else gives it at any temperature.
- The number, one plan followed for 24 h, judged in the plant with the right curve (`solve_shift.py`, one zone, 500 l tank):

| Outdoor | Shift | Heating planned | House, coldest |
|---|---|---|---|
| 5 °C | 0 (right) | 8.1 kWh | 20.07 °C |
| 5 °C | -6.6 K | 3.5 kWh | 19.30 °C |
| -8 °C | 0 (right) | 33.6 kWh | 19.53 °C |
| -8 °C | -11.1 K | 13.2 kWh | 17.01 °C |

  Two zones at -8 °C: 35.6 to 19.5 kWh, coldest 19.50 to 17.75 °C. Null: a running loop with the outlet on the curve gives shift 0 and the same plan.
- The number, closed loop (`loop_shift.py`, 54 h, a new plan each hour, the product's own pump rule):

| Outdoor | Arm | Plans with a false shift | Cost | Stored heat, end less start | Coldest |
|---|---|---|---|---|---|
| 3 °C | product | 28 of 54 | 21.75 | -0.7 kWh | 19.67 °C |
| 3 °C | shift held at 0 | 0 of 54 | 22.33 | +4.3 kWh | 19.66 °C |
| 7 °C | product | 30 of 54 | 14.03 | -1.3 kWh | 19.79 °C |
| 7 °C | shift held at 0 | 0 of 54 | 12.87 | -2.7 kWh | 19.78 °C |

  The pump rule starts the pump when a room nears its floor, and that ends the error, so comfort is equal. Cost is 9 % higher at 7 °C. At 3 °C it is lower by 0.58, with 5 kWh less heat left in the house. One plant and one price curve: the cost figures are indications.
- It outlasts the pause: while the tank stays under the curve, the last negative shift is kept in part (`sticky.py`: -3 K for as long as it was run, 8 h).
- Design section 7 does not mention a standing loop. Section 6 voids the same reading for the emitter learner, and the learner does ask (`emitter_learning.py:382`). No test drives a stopped pump into the shift.
- Repair: small. Return 0 where `slab_seed.loop_stopped(reader)` holds; `mutant.py` shows -6.7 K becoming 0 with the pump off and unchanged with it on. It also needs a rule for the time the probe takes to warm after a start, and for a house flow meter that reads zero. A failing test with the pump off belongs with it.

Carry: R12-OWNER-EMITTER-P3

### 2. A floor with two kinds of emitter: its sizes and what is learned never reach the plan
`emitters.py:440` `evidence_stay` returns `several_kinds`; `emitters.py:507` then uses the nameplate.

- What happens: the form this pull request adds takes several kinds and a size for each. For such a floor the conductance stays the nameplate's, learned or not: 0.9333 kW/K in every row (`sizes.py`). With one kind, a learned factor of 0.5 gives 0.0765. On two zones, one mixed floor holds both floors at the nameplate.
- Which houses: any with a valve and two kinds on a floor. They keep the fault the group was opened for, emitters several times too strong. It is no worse than before the merge; the setting is new there.
- Claims it breaks: `docs/configuration.md:1456`, "the per-zone emitter learner adapts each floor's strength"; `emitter_learning.py` docstring, "any mix of emitter kinds within a zone"; design section 6, one factor per zone with the entered proportions kept. `tests/features_model.py:13812` pins the present behaviour.
- Repair: medium, since each such row needs its plan compared before and after. Correcting the doc line alone is small.

Carry: R12-OWNER-EMITTER-P3

### 3. Without a power meter, a pump that runs unseen teaches emitters that are too weak
`thermal_learning.py:627`: with no measured power, "off" is what the plan commanded.

- What happens: the tank's balance then lacks heat that went in. Before the merge such a house did not learn and said `no_pump_heat`; that check was removed.
- Which houses: valve, tank and outlet sensors, neither a power nor a heat meter, and a pump that also runs on its own account.
- The number (`hidden.py`, true factor 0.30): floor heating with 3 kW unseen for 10 % of the day learns 0.118, at 30 % it learns 0.100, the lowest allowed. With 1.5 kW for 30 % it learns 0.198, and radiators 0.222. Null, nothing unseen: 0.285 and 0.276. No reason is reported.
- What it costs: planning with 0.1 where 0.3 is true uses 13.1 instead of 9.3 kWh a day at 5 °C, and 49.0 instead of 45.4 at -8 °C (`solve_learned.py`).
- Repair: small. Count a window as pump-off only where a meter or a running signal says so, else report the missing input.

Carry: R12-OWNER-EMITTER-P3

### 4. Diagnostics no longer say why a house stays at the nameplate
`emitter_learning.py:643`; `evidence_stay` has no reader outside `emitters.py`.

- What happens: a combi store, a second source, two floors with no answer and a house without a valve all read `collecting`. Before the merge each read its own reason (`upgrade_view.py`, both trees). Once windows exist, such a house shows `source: learned` with a value the plan does not use (`sizes.py`).
- The design asks for the reason in diagnostics. The checks that a stay is named over the learner's own reason were removed.
- Repair: small.

Carry: R12-OWNER-EMITTER-P3

### 5. Note: a house flow meter that reads zero does not stop the learner
`emitter_learning.py:382` asks only the pump entity. Design section 6 also names the house flow meter. `nzone.py`: meter at 0, water still counted as moving. Repair: small, with finding 1.

Carry: R12-OWNER-EMITTER-P3

### 6. Note: `states_disagree` can be reported on a value that is right
`emitter_learning.py:737` keeps the leftovers of the first windows, measured before the value had moved. With a true factor of 0.15 and a long tank cycle it held for 166 of 336 h while the learned value was 0.150 (`grid.py`). It clears itself. Repair: small.

Carry: R12-OWNER-EMITTER-P3

### 7. Note: most of the coordinator's budget gain is deleted blank lines
`max_class_loc` went from 5527 to 5469. Of those 58 lines 48 are blank (`pins_gaming.py`), so ten lines of code left the class. `tests/structure_budgets.json` records the full figure.

Carry: R12-SEAM-structure-counters-F

### 8. Note: the pull request's text says "Red checks: None"
At the merged head every test, typing, coverage, mutation and governance check was cancelled about a minute after the merge. `validate-hacs` and `nightly-status` were red. No gate had finished there.

Carry: dismissed: already merged, nothing left to repair in the text

### 9. Note, not from #5016: six red checks in `tests/features_model.py` on main
At the merge of #5016 the whole script passes, 1145 checks. On main six fail. Four are there at 78d4d388f6 (#5026) and not at 2ac50c3b08 (#5023): two reader censuses and two hybrid-source checks. In one of these, the single-zone step, the tank reads 1.871826 where 2.968303 is wanted. The other two came later in the script than my runs of those merges reached, so their pull request is not established: "a direct slab sums the floors' losses" (01808f99c1 removed that branch) and "no function outside the named few reads the one slab a house may not have". The brief lists this script's "seams" as known; please check that it means the hybrid-source values as well.

Carry: dismissed: outside this review, reported to the orchestrator

## What held

- Lost or doubled work: no whole definition from another merge was lost in f83a840f65, b19993f480, ec07cff09b, 19163107c8, 815c833146 or 2b5de4288a (`defs.py`). The names that are gone are the replaced `emitter_evidence` module and helpers of rewritten functions. I read the dropped lines of f83a840f65 and b19993f480 (`lines.py`) and saw nothing reverted. That is a reading, not a proof.
- The learner with a heat meter: within 2 % of the truth at 15 minute cycles for factors 0.15 to 2.0, radiators and floor, also with 0.5 K tank steps, 0.1 K noise and sun. The 4 to 11 % offset in the 5 minute rows includes my plant's own time rounding, so it is no finding.
- Two zones, 21 days, with the daily room source: total strength within 7 %. The split is weaker: 0.68 for a true 0.40 in one row, reported as `total_only`. The design's 0.1 per floor is stated on its own rows, which I did not rerun.
- Upgrade: a stored `emitter_evidence` position of 0, 0.5 or 1 gives the same conductance after the upgrade. Nine damaged store records load without a crash.
- `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched by the pull request.
- Tests: `tests/features_model.py` passes whole at the merge (1145 checks). `tests/guard_pins.py` (1029 checks) and `tests/features_surface.py` pass on main.

## Not covered

- The other test scripts the learner reaches: features, features_cycle, features_plan, features_inputs, config_flow_steps, entities, golden, finite_boundary, card.
- The gate, `env_drift.py --all`, the mutation proofs and the 900 or so ledger files.
- The learner on three or more zone groups; the changed `sysid.py` fits; wood, room and hybrid sources with the learner; cooling.
- The card and the forms in a browser, and the translations.
- The structure and architecture-score figures beyond finding 7.
- No run used a full coordinator: finding 1 calls the product's sample, solve and pump rule from a harness, with a simulated house.
