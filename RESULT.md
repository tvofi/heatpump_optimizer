Fix review: request-changes e803a8d39c4501b571c394154faa886718d260a3

Two blocking findings, one cause: beside unmeasured emitters the loss is still learned wrong in some kinds of house, and rooms go under a minimum v12.0.0 held. All figures are my own closed loops: production's solver, replay and folds on a real house in the head's physics, minimum 18.0 C (`loop.py`, `settle.py`, NUMBERS.txt).

**F1, blocking. Radiators over floor heating, emitters at the pump's rating, tank probed.** 5 kW, 0.15 kW/K, manual valve, -4 C. Coldest room a day, six days:
- v12.0.0: 18.0 each day, loss 1.0. Head: 18.2, 17.7, 17.6, 17.6, 17.5, 17.5; loss x0.50, lower floor's ratio x3.0 for a true 1.0 and 1.0. Without a thermometer downstairs: 18.2, 17.1, 17.2, 17.5, 17.7, 17.8; loss x0.83.
- Cause: `thermal_learning.replay_step` takes the sum from the tank but splits it between the floors by the believed circuits; the house scale is folded on the upper room alone (`fabric_learning.house_loss_terms`). Control: same house, loss held at 1.0: 18.3.
- Radiators and a floor loop in one zone, -12 C: loss x0.67, 17.9 for 18.0. Fan convectors over floor: loss x0.76, ratio x1.6 (learner only). Two alike kinds learn 1.0.
- Body ("comes out at the house's own") and docs/how-it-works.md:505 ("does not rely on either figure") are false here.
- Tried: loss and ratio never under the configured figure while unmeasured. With both floors measured 18.5 to 18.7 C, 31 a day (loss held 28, v12.0.0 24). Without a thermometer downstairs still 17.7, so that house needs its own cure: there the modelled lower floor is off too.
Carry: R13-EMITTER-KNOWN

**F2, blocking. No tank probe, emitters stronger than the first figure** (the builder's open loss). It does not stop at 0.2 K.
- Kinds: radiators and fan convectors, one zone or two, over four pumps and losses; not floors alone. After 20 days and still falling: radiators x0.74 to 0.84, fan convectors x0.82 to 0.94, radiators over floor x0.36 to 0.56 with the ratio at its cap. v12.0.0 learns 1.0 in the five two-floor kinds I ran there.
- Coldest room with that month's loss, v12.0.0 18.0 in all: radiators 17.7 at -4 and -12 C; 0.30 kW/K 17.3; radiators on both floors, 3 kW, 17.6; radiators over floor 17.0. Floor over radiators holds 18.6.
- A cheap rule exists: keep the learned loss from falling under the configured one while there is neither probe nor measured strength. One zone of radiators with the loss at 1.0: 18.2 and 18.3 C for 3 % more money than v12.0.0 at -4 C. Its price: a house better than configured is not learned until it is measured. So it is a block.
Carry: R13-EMITTER-KNOWN

**Asked first: radiators at -12 C.** Gone for one kind throughout the house. Emitters at the first figure: 17.3 on v12.0.0, 18.0 here, 70 a day for 120. At the rating: 18.0 there, 18.7 here. Written valve, first figure: 10.6 C on v12.0.0 on day three; at -4 C 13.1 there, 18.0 here. Mild and changing weather and hot water: no room under 18.0, hot water the same.

**Tank balance as new work.** One zone: loss 1.00 to 1.02 with a probe of half or whole degrees on 500 to 1000 l (0.94 at worst: 1000 l, whole degrees). No open-window alarm. Hot water drawn from the same tank, two tanks and a slab around the valve are left out (read, and my mutants die).
- N1. A 35 l tank, half-degree probe, at the rating: x0.87 and falling; F2's rule would cover it. Carry: R13-EMITTER-KNOWN
- N2. Nothing bounds the heat at 0: a tank 5 K warmer than believed in a quarter takes 15 kW out of the room in the replay. A bound would bias coarse probes. Carry: dismissed: linear both ways, so it averages out
- N3. Until measured, emitters at the rating cost more at near equal warmth: radiators 15 to 21 %, fan convectors 16 %, floors 0 to 6 %, rooms up to 0.8 K warmer. A tank cooler than its curve already shows the strength without an outlet sensor. Carry: R13-NZONE-ROOM-LAW
- N4. Body names no file for "0.00 and 16.54 kWh booked"; I could not derive it. `r13_loop_reading_null.py`, six houses without a valve: none moves. Carry: R13-EMITTER-KNOWN
- N5. Mutants of mine: 18 of 20 die. Dropping `signals().defrosting` in `observe_valve_shift` passes guard pins and features_model; the basis step was not run. Carry: R13-EMITTER-KNOWN
- N6. handoff-wip/r13-learn-evidence 8efefaa3be conflicts in learning_freeze.py, entities.py, features_model.py and the ledger; its -wip tip merges clean. The three places have not moved on either; if they do, read `load`, `observe_valve_shift`, `_apply_replay_open` again. Carry: R13-SEAM-LEARN-EVIDENCE

**Null control.** 26 houses without a valve (groups, mixed zone, combi, wood, still fans, closed and half-open loops, 20 l; hot water on and off): walk, replay and return reading the base's to the bit, and the plan. A floor that fits its pump too, behind a valve.
**Goldens.** Five of nine captured on both trees: each claimed figure reproduces. Hotter water for weaker emitters; the baseline rises with it, 127.8 to 172.5 where the slab drinks around the valve.
**Decided in the owner's place.** At once: first days after the update, loss x3.0 stored: radiators 76, 46, 40, 41, 39 a day (v12.0.0 66, 59), rooms 18.6 and up; over floor 106, 46, 27, 32, 28. N3 is no block: the other error leaves rooms at 10.6 C. His rule of 24 December reads "never", so he should see N3.
**Changes what a home has:** yes: a new question (whose loop the return sensor is in), hotter water behind a valve, one restart of the learned loss's count.
Docs: start figure, caps, loop question, loss count | emitter, nameplate, rated, 12 K, radiator loop, return sensor | how-it-works.md:505 (F1)
Not run: pictures of the form and card, closed loops of zone groups, cooling, a wrong COP.
