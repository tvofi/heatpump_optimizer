Design review: revise 9d7cc1a68a738f7b5cf59577ee92fba6650f1c04: a house behind a valve with weaker emitters than configured is made worse beyond noise, and the shift of C14 is counted twice through the learned flow curve

Round 3. Read: the umbrella and parts 1 and 2 at this head, `answers.md`, the spike and its tables, against the code at 4a44a6f34277cbe03b5208247b718418bf136c6e. Part 3 has not changed since eb8931858b and was not re-opened. Both points of round 2 are resolved as they were put. Two points remain. The shape stands: the ceiling as the unknown, one opening law, one physics, one shift.

## The two points of round 2

| point | state | where seen |
|---|---|---|
| 1 one physics for both plans | resolved | C7, C8, C13; part 1 Shape 1 and 7. `day.txt`, column `again`: 0.00 in all 42 cells. Found setpoints are in every arm, and today's code runs on the same plant with the same learned loss |
| 2 heat or water | resolved for the direct command | C14, part 1 Shape 3, part 2 Shape 11. `day.txt`: small emitter found at the wanted temperature, 317.85 with today's command, 114.32 with the shift. Limited command (`edge`, `edge-2h`): 0 of 112 cells worse than today's code. Point 2 below is a sibling the note missed |

The eight points of round 1 stay resolved. The author's counts are right: 5 of 252 cells in `loop-2h.txt` and 0 of 112 in `edge-2h.txt` are worse than today's code by more than 1, the largest +4.09.

## Revise

1. `architecture-unsound` - design.md, "What the spike shows" point 5, and the matrix row "a model that is wrong: loss, mass, emitter strength": one of the five cells left is a repeatable loss, and it is larger than the note says.
   - The note leaves open whether the five are real at the product's half hour. They were run again with the spike unchanged: other weather (outdoor -1.7 to +1.8 K, sun 0.8 to 1.4 times, price peak 2.3 to 4.0), the same for plan, plant and every arm. Seed 0 is the note's own weather and gives its figures to 0.01. J, rule minus today's code:

   | cell, all behind the valve | every 2 h, 9 weathers: mean (standard error), worse by more than 1 | every half hour, 5 weathers: mean (standard error), largest |
   |---|---|---|
   | equal rooms, at wanted, leaky light | -3.8 (3.8), 4 of 9 | -3.8 (6.2), +4.8 |
   | sun in one room, 1 K over, emitters -15 % | +1.6 (0.5), 6 of 9 | +1.6 (1.2), +4.5 |
   | one room wanted at 17, at wanted, leaky light | -6.2 (3.8), 3 of 9 | -4.9 (5.4), +1.1 |
   | one small emitter, open, emitters -15 % | +4.3 (2.0), 6 of 9 | +8.6 (4.4), +20.8 (1.7 %) |
   | one small emitter, at wanted, leaky light | -4.8 (4.3), 3 of 9 | -7.5 (9.1), +3.3 |

   - Control: the same five with the right model lose in 0 of 45 runs, means -6.5 to -95.5.
   - So three of the five are no loss on average. The two with emitters weaker than the model's are. The small emitter is worst in the two coldest weathers, +17.4 and +20.8 at the half hour, and there the time under the wanted temperature rises too, by 0.41 and 0.36 Kh. Planning more often does not cure it.
   - Part 1 says itself that emitter strength has no learner, so such a house stays wrong. By the owner's order no row may get worse beyond noise. By the note's own words a row that fails sends the design back. Waiting for `tests/room_plant.py` would build part 1 on a row already seen to fail.
   Fix: say which step makes the loss behind the valve, the ceilings or the pump planned again on the warmer tank, and change that step by a general rule. No threshold for this house and no case for it. Then run these cells over several weathers, at the half hour, and give the mean and its spread for each cell instead of one weather. If only a condition the product can read separates such a house, name it as E5 and E6 do; the house then stays as today.
   Carry: R13-PER-ROOM-SOLVER-ALLOC
2. `class-open` - design.md C14, "must not count a closed room twice", and part-1-solver.md Shape 3 and Sibling sites: the note removes the shift from the measured inlet in `_map_inputs`, but the measured supply is learned from as well.
   - `coordinator.py` `_fold_flow_lift` (928) ends in `_flow_bias.observe(supply, curve)`: the measured supply less the weather curve. Of the conditions before it none names a shift. `flow_lift.py` `FlowCurveBias` averages it, a tenth per sample after the first five, capped only where the supply would pass 75 degrees, and stores it across restarts. In a controlled house with a supply sensor and no tank, it learns the mean shift as if the weather curve had risen.
   - `thermal_model.py` `curve_flow_temp` (2971) returns the curve plus that figure. It is read in three places this design relies on. (a) Shape 3 takes it as the least supply and as the base of the COP ratio, so steps with every circuit open are priced too dear, and the first plan with them. (b) Today's plan and the saving's reference are priced on it when `flow_curve_cop` is on. (c) `pump_arbiter.py` `_flow_target` (824) writes it as the hold, max(curve, `FLOW_HOLD_C`), in comfort mode and in the fallback.
   - By (c) comfort mode does not "keep today's command", and after control ends "shift 0, today's command" holds only once the learner has forgotten.
   - The spike cannot show it: its pump has no learned curve.
   Fix: one rule for every reader of measured water. What a controlled house adds is taken off before the water is compared with today's curve or map: the sample is supply less the shift in force. Put the learner under Sibling sites with its owner. Test: a loop with rooms closed leaves the learned figure where the all-open house has it, and the hold after control ends is today's. Mutation: feed the unreduced supply. Say for each other reader of measured water or of the written setpoint why it is unmoved: the measured-COP reference (`coordinator.py` 1385) and `draw_range.py`, which stores the written setpoint.
   Carry: R13-PER-ROOM-ACTUATION-CLIMATE

## Decisions, no revise points

- decision: owner. The four items under "Decisions pending owner confirmation" in design.md are still open; no fixer is dispatched before the rulings are quoted.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- decision: owner. If no general rule cures point 1: whether a house whose model is wrong counts as a row that may not get worse, given what the same house gains with a right model (95 in J on average in the spike). As the order stands it counts, and this review applies it so.
  Carry: R13-PER-ROOM-SOLVER-ALLOC
- decision: orchestrator. This was the third note. By the contract the designer now re-cuts to the smallest shape a fixer can start from. Point 2 is contained and can travel as a carry; point 1 decides whether houses behind a valve are in that shape.
  Carry: R13-PER-ROOM-SOLVER-ALLOC

## Notes for the fixer

- With `space_setpoint_power_feedback` on, `_feedback` reads the target only in the first 5 minutes of a pass and afterwards moves its own figure by 0.2 K a minute. A room that closes in the middle of a pass therefore does not raise the setpoint "in the same call", as part 2's evidence asks: 5 K takes 25 minutes. Move the running figure by the change of the shift, or word the test for it.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- The displacement's clip (`coordinator.py` 6800) also serves boost, the manual plan and the climate entity. C14 lets those keep today's command, so the shift must be added for the plan's step only and not at the clip for every caller.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- The peak guard's nudge and the comfort learner's bias are applied before that clip. `room_left` must be measured from the figure after both.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- Minimum flow and a pump told a water temperature are never run together in the spike: `flow` uses a pump that fixes heat, and `loop` has no minimum flow. `tests/room_plant.py` needs the pair, because the lift of C9 changes the shift of C14 in the same call.
  Carry: R13-PER-ROOM-SOLVER-ALLOC
- Evidence, "Noise: the spread of the null pair over seeds": two arms without slots in the same weather differ by exactly 0. Say which two runs make the null pair, or any rise counts as worse.
  Carry: R13-PER-ROOM-SOLVER-ALLOC
- Copying the wanted temperature beats the rule in the two houses short of heat, by up to 48 in J.
  Carry: dismissed: known consequence of C3, stated in the note

## Not checked

No product test was run: there is no code. The figures come from the designer's own plant, not from an independent one, with its four rooms, two days and no hot water or starts. The weathers were drawn at random and are few and uneven in effect, so the standard errors are indicative. Point 2 is read from the code and has no measured size. The mock pictures and part 3 were not re-opened. Helpers read the tables, the spike and most code sites for this reviewer; the lines behind point 2 (c) and the end of `_fold_flow_lift` were read here directly.
