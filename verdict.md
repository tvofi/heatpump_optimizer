Design review: revise 65fbeed8a16a73c1b56125ba2640adf87d9c97ee architecture-unsound

Reviewed: `design.md` at 65fbeed8a16a73c1b56125ba2640adf87d9c97ee, base `fa4cebecc8`. Paths without a folder are in `custom_components/heatpump_optimizer/`. Two points to fix, both small. The direction is right: one list, the step repaired first, four parts.

## Revise

1. **Part 4 drops the learned strength of each emitter circuit** (`design.md` section 1, and section 7 "after emitter part 2 only `legacy_zone_groups` learns the new emitters"). `two_zone_uas` is where the emitter branch gives radiators and floor their own conductance. Part 4 deletes it and sends two-floor houses through the zone engine, which takes the total times `emitter_share` at three places (`valve_store.py` 383, 1199, 1259). These three still read so in the open emitter part 2 snapshot (1e047a5b3d), and the emitter design itself hands them on as a carry. Measured on that snapshot, a default two-floor house behind a valve, radiators / floor in kW/K:

   | `emitter_evidence` | two-floor step | zone engine |
   |---|---|---|
   | 0 | 0.467 / 0.700 | 0.467 / 0.700 |
   | 0.5 | 0.159 / 0.477 | 0.255 / 0.382 |
   | 1 | 0.054 / 0.326 | 0.152 / 0.228 |

   So a house that has learned its emitters gets radiators 2.8 times too strong, and the floor 0.7 times. The spike cannot show it, because main has no `emitter_circuits` yet. Fix wanted: name `emitter_circuits` as the per-zone source of conductance for the draw, the curve, the equilibrium and `nzone_substeps`; say which group makes that change; add a matrix row for a two-floor house at evidence 0.5 and 1, old step against new.
   Carry: R12-ONE-ENGINE (item emitter-circuits)

2. **"Byte-identical, every row" is not true of part 1 as shaped** (section 4; `thermal_model.py` `zone_loss_bases`, `house_heat_loss_base`). `house * share / shares` does not always return the share. Over 4,000 random two-floor houses and the default, the zones' losses differ from the ones the step uses today in 639, and `house_heat_loss_base` in 279. Over 2,000 one-zone houses that base differs in 129. Each is one unit in the last place (3e-16 relative). The default house is equal, so the goldens and the planned failing test would both miss it. Fix wanted: take a legacy zone's loss as its own weight, which the docstring of `legacy_zone_groups` already says it is; or state the last-bit tolerance and why it is harmless. Add a check over random houses, not the default alone.
   Carry: R12-ONE-ENGINE (item part1-identity)

## Decisions, not revise points

3. decision: owner. The brief wants every row byte-identical and the roster wants plans within -0.09 to +0.72 %. The first cannot hold for part 4. The one-number rule of 25 December is the later order, and the note follows it. Confirm that it replaces both.
   Carry: R12-ONE-ENGINE (item acceptance-rule)
4. decision: owner. Solve time is 1.75 to 1.78 times today's if R12-ONE-ENGINE-CPU does not win it back. Question 2 needs an answer before part 4 starts. Parts 1 to 3 do not wait for it.
   Carry: R12-ONE-ENGINE-CPU (item exact-step-time)
5. decision: orchestrator. Splitting the roster's one pull request into four. I recommend it: only part 4's learner rows need the engine.
   Carry: R12-ONE-ENGINE (item four-parts)

## Notes for the fixer

6. Install 33, which the note says was not run again, is now settled: with five price variants both houses the table marks worse are equal. Install 33: +0.038 on the mean, ranges overlap (today 28.385 to 28.452, exact 28.412 to 28.520). `row 66`: +0.038, ranges overlap. With two variants they read as worse; use five for the 995 houses owed.
   Carry: R12-ONE-ENGINE (item five-variants)
7. The note has no before and after for part 3. I ran all 16 houses with an active direct slab, exact step, three variants. Each curve's plan in its own plant: 13 equal, 1 better, 2 marked worse (821, 829; both with a large buffer). That compares two plants, so I played both plans in one fixed plant for four large- or uncertain-spread houses (813, 821, 825, 829), under each curve in turn: 8 of 8 equal. So the plans are not worse; the predicted cost of the plant is what moves. The other 12 were not cross-played. Part 3's claim must judge both plans in one plant.
   Carry: R12-ONE-ENGINE (item part3-one-plant)
8. The zone law's curve is exact for a direct slab only while the tank is at the curve. With a hotter tank both laws put the house mean over its target, the zone law by 0.7 K more (house 807, -15 °C, tank 35 °C, target 23: 24.8 today, 25.5 after). This follows from one rule for every circuit and I do not ask for a special case. Say it in the docstring.
   Carry: R12-ONE-ENGINE (item part3-docstring)
9. Part 2 breaks two existing checks in `tests/features_surface.py` the note does not list. One reads `s_inv` (10488 to 10493). The other is the 32-room energy balance: it charges the loss at the air at the end of the step, which is true of backward Euler only. Its residual goes from 1e-11 to 0.044 kWh with the exact step. That is no lost energy; the check must take the loss over the step.
   Carry: R12-ONE-ENGINE (item part2-balance-check)
10. More places name removed functions than section 7 lists: `tools/audit/classes/p2_fact_twice.py` reads `emitter_delivery` (488 to 496, 641, 718), `tests/mutation_survivors.json`, the mutation ledger, and comments in `sysid.py` 840, `optimizer.py` 1132, `dhw_planner.py` 831, `flow_lift.py` 114 and `heat_price.py` 44. The class check changes with part 4, so name how it is split if a pinned job reads it.
   Carry: R12-ONE-ENGINE (item sibling-names)
11. `topology.py` 1613 also calls `simulate_step` in a loop over steps (the advisor's replay) and is missing from the list in section 6. The calls found in `sysid.py` and `coordinator.py` are single ones, whose callers were not traced here.
   Carry: R12-ONE-ENGINE-CPU (item scalar-loops)
12. The matrix has no row for actuators, and combi stores were not compared. Both are acceptable now: the engine does not read which actuator writes, and part 4 waits for the layered store. Name the actuators as "same, not read". Combi rows, the 995 houses and the closed-loop lives stay conditions of part 4's merge, and closed plans for zone groups of part 2's.
   Carry: R12-ONE-ENGINE (item matrix-gates)

## Checked and confirmed

- `read_duel.py` on the committed outputs gives the note's figures: 7 / 62 / 1 and 2 / 67 / 1, sums +2.18 and +0.65, medians 0.0128, 0.0133, 0.0012 K. The seven flagged houses give 2 worse for the released step and 0 for the exact one.
- `step_laws.py` rerun: smallest coefficient -4.8e-11, drift 7.3e-11, group errors 0.0318 to 0.0000 K without a valve and 0.0133 to 0.0152 with one. One scalar step costs 51 and 6.6 times today's here (note: 58 and 7.6).
- `cut.py` on a clean base: 73 lines in, 1,235 out, 1,162 net. Architecture score +4.38, no metric up.
- Rows the note has at 0 compared: room heat, external heat and a learned lower-floor ratio, with and without a valve, one and two zones, both engines at 30 s. No room differs by more than 0.0007 K. The unvalved one-zone tank differs by 4.7 K, as section 3 says.
- The curve at -15 °C is 27.1 today and 28.6 by the zone law for house 807; the note's 27.4 and 29.0 are for a plant it does not name.

Not run: any product test, the 62-plant comparison itself (its script is not on the ref), the golden CPU table, second source, metered heat, humidity, combi stores.

`run/` holds the scripts and rows of points 1, 2, 7 and 9.
