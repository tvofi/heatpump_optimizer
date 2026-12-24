Design review: revise 759bdfd6906240d42a2646928d05da1b137956b1 class-open

Group R12-SEAM-actuation-feedback, part 2. Read at that commit against base ae0c5f19. The rule itself is right and I want it kept: on a Return set-point, write today's open-loop target until the meter has counted the booked kWh, then write the gate, and only where the gate is not above the room. It has one owner, no pump-size constant, and it changes only what the findings name. Three points must change in the note before a fixer starts.

1. The solver does not see the surplus on every installation, and the rule makes that worse. The note says "the solver starts from the measured room and the metered draw, so it has already seen the surplus". In the code:
   - The room is measured (coordinator.py house_level). Heat still in the floor is not in it yet.
   - The floor is advanced by _propagated_slab with coord._measured_power, one meter reading taken once per cycle (line 6554), times the whole cycle, 30 minutes by default. It is not the interval's draw.
   - The interval's heat is known where a heat counter is read (interval_space_heat_kw), and the floor itself is measured where a floor-return sensor is read (slab_seed.py). A buffer with no probe follows the plan's own trajectory.
   While a pump draws steadily, one reading is a fair guess. Under this rule a run draws hard first and then rests, so the reading is either the full draw or nothing. On the note's own second set, entity minimum 15, four of its cells, each run read at six places in the half hour (ev/seen.py, ev/seen.txt), the draw the solver would be told, as a share of the draw:

   | rows | main: median, told under half | proposal: median, told under half |
   |---|---|---|
   | 1-hour runs, pump 5 | 1.02, 5 of 96 | 1.46, 24 of 96 |
   | 1-hour runs, pump 8 | 1.03, 4 of 96 | 1.27, 16 of 96 |
   | 1-hour runs, pump 6b | 1.02, 4 of 96 | 1.40, 24 of 96 |
   | 3-hour runs, all three | 1.00 to 1.01, none | 0.89 to 1.04, none |

   A solver told nothing books the heat again; one told half too much takes away heat the house never got. The note's CREDIT=1 and CREDIT=0 rows cover neither. The same reading goes to _interval_space_power, which the house's heat-loss learner and the lower zone's replay use, and to the accuracy record's drawn power and cost. The note's row "slab replay, _interval_space_power: read the meter, which this rule requires: no change" is therefore wrong.
   Wanted: name the owner of the draw's mean over a cycle and have these readers use it, or limit the rule to installations with a heat counter or a floor-return sensor and say how many are left out. Then the 24 re-solve rows again with what the solver is really told, at several reading times within the cycle, the house's 0.5 K included.

2. The slow-meter rule is missing. It is ruled to ship with this part: two slow gaps in the meter's reports suspend the loop, and it returns only after two hours of fast ones. The note measures slow meters for the new rule but does not say what becomes of the loop that stays, where the gate is above the room and on Flow. Wanted: a line under "Shape" with its owner, its state and its test.

3. The row for pass_origin says draw_range.py "learns from sweeps only". It does not: coordinator.py line 9610 calls draw_range.fold every cycle, and an interval whose held command is the gate is an idle reading (is_idle_reading), other intervals feed the window or the run's approach. A run that rests and starts again within one cycle can then give a full draw as an idle reading, or a zero as a run's draw, and the idle figure sets what counts as running (running_kw). Wanted: that reader in the table with what it does in a cycle that holds both, and a test.

Asked of this review, and answered.
- The bar. "At most main's kWh" and "nearer the plan" contradict each other where main draws less than booked. Wanted wording: at most the larger of main's and the booked, plus a few minutes' draw, and nearer the booked than main. Starts as the note has them, per row. The house at most 0.5 K under the plan's stays.
- A rest of over 4 hours. I found no new hazard. The step still heats in the plan, so the power switch stays on and the pump keeps its own frost protection and defrost. The value written is the one every idle step writes, close to the frost hold's own. Hot water and disinfection have their own duty and set-point. The circulation pump follows the plan and keeps running, which costs its own power only. The frequency watchdog judges only a reported frequency in the running range, so a resting compressor does not trip it.
- 0.32 K under the plan on the 4 kW pump. No correction is owed. The synthetic pump makes heat from its draw without standby while its meter shows both. In the product the booked kW, the learned draw range and the learned COP are all on the meter's own figure, so standby is on both sides. The fixer keeps the book on the same reading as running_kw.
- Flow stays out: ruled. #4402, #4403 and #4747 stay open, and the pull request's body says so.

Notes for the fixer.
- The hot-water leg inside a run is neither in the prototype nor measured: a test with a leg before the kWh are in, and one after. Carry: R12-SEAM-actuation-feedback (item 1)
- A solve landing after the run is done and before it ends: the book starts empty, so a rest can end in a second start. Pin the number of starts. Carry: R12-SEAM-actuation-feedback (item 2)
- pump_arbiter.py is also changed by R12-MOVE-M2-SOLVE-PIPELINE part 4, in the step tail. Build after it. Carry: R12-SEAM-actuation-feedback (item 3)
- The structure budgets are not measured, and the old loop stays beside the new rule. Measure before the handoff. Carry: R12-SEAM-actuation-feedback (item 4)

Not checked: the note's 120 rows were not run again, and nothing here was read on a real pump. ev/seen.py models one reading per cycle and not the slab replay itself.
