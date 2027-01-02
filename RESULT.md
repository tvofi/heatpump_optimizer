Design done: f118441ebad459581172ae2176ff6c3877ecd286
R13-SEAM-POWER-LOOP, round 3, on refs/heads/design/r13-power-loop, a fast-forward from 828b056ad5. Note: dev/audit/rounds/round13/DESIGN/r13-power-loop/design.md; its first list, *Changed since 05ec43724dbe*, is what the reviewer needs to read.
Tree of the spike: refs/heads/design/r13-power-loop-wip, c15f954e13.

The blocking point, a plan on a held level that tells the running pump to speed up: solved in solve_lead.py by three rules, none of which reads the solve's time.
1. Until the plan lands, heating that runs counts at the level the pump holds, not at what the old plan asked.
2. The level stands only where that run reaches the landing; where the plan in force stops heating or charges hot water before, the solve is the house's own, as today.
3. On a level, heating keeps the mean it was booked at; the part that is gone is not made up. Counting alone was not enough: a plan booked at 2.15 on a level of 1.6 still asked 4.01.

Measured at solves of 5, 60, 180 and 400 s
- One solve, 3.2 kW held, 0.6 asked before, floor and radiators: most asked over the level 0.00 kW; before, 1.73 (4.93 asked).
- Closed loops, 1 day, plan landing that much later, floor, radiators, buffer and heavy house, solve minutes 5 and 10: landings on a level that ask over both level and booking 0 of 118; before, 27 of 85 at 60 s and over. Radiators with hot water, 180 and 400 s: 0 of 20; before 6 of 22.
- kWh over the plan, main / before / now: 60 s 32.3 / 16.1 / 15.7; 180 s 42.3 / 14.7 / 13.2; 400 s 36.4 / 15.2 / 17.0. At 400 s the rules gain nothing in kWh or cost over round 2.
- Cost against main: sums -0.92 of 168 (5 s), -0.53 of 155, -2.32 of 172, -3.30 of 160; single rows -3.22 to +0.33. Compressor starts rise: 12 to 16, 16 to 17, 12 to 21, 20 to 25. No hour under a minimum temperature.
- Null control: with no lead time every value equals the former tree, on a day with 3 solves on a level. The nine pins of solve_lead hold, two stand-ins given the new field.
- Architecture score 0.0000; tests/structure.py: no row over its budget.

The roster's carry of 8 points is answered in a section of its own.

Decided in the owner's place: nothing.

Open
- The second solve where a plan on a level goes under the minimum, and the learners' control, are designed and not in the spike, as before.
- Not run with a slow solve: a second heat source, one tank for both, two zones, a valve. Not run: the full test suites and the gate.
