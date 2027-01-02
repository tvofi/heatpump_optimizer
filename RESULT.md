Design done: 05ec43724dbec5442b00df608f9b541544ac77cc
R13-SEAM-POWER-LOOP, round 2, on refs/heads/design/r13-power-loop, a fast-forward from 39bbaaeb0a. It answers the review beb7cb094c.
Note: dev/audit/rounds/round13/DESIGN/r13-power-loop/design.md. The plan's safe default alone (ADR-R13-002): no new write under the water.
Tree of the spike: refs/heads/design/r13-power-loop-wip, d9b0230845, on the write door at cac7ac6edc; read against its head ef20ecc172 and main 4989674191.

1. A limit under the held level. A solve takes the level up only where no step of its horizon is limited under it, asked of the solver's own predicate. Otherwise it is today's solve.
   One winter day, 3.2 kW held, limit 3.0 kW all day, kWh of heating today / round 1 / now: floor 15.8 / 0.0 / 15.8; two zones 24.7 / 0.0 / 24.7; radiators with hot water 10.7 / 0.0 / 10.7 (the tank 5.7 / 0.0 / 5.7).
   In all eleven kinds of house the limited plan is today's, step for step. The review's floor house with 2.5 kW at night, closed loop: 17.5 kWh, equal to main in every quarter of an hour; round 1 gave 16.1.
   Under a limit over the level the fix still works: radiators at 4.0 kW, 5.1 to 2.5 kWh over the plan, 0 h under the minimum.
2. Long-lived answers. The solves of the fuse advisor and of the 75 % tile never carry a level, and the advisor asks nothing while the plan in force is on one. On the real coordinator 0 of 10 checks fail; round 1's shape fails 3.
3. The missing houses. Second heat source, wood stove with a four-way valve, one tank for both: limited to 3.0 kW they plan 35.9, 11.4 and 12.4 kWh, as today; round 1 planned 0.0. Their closed loops equal main.

Run: one-solve table (spike/limits.txt), closed loops (spike/rows.txt), null houses, tests/structure.py (no row over its budget), architecture score 0.0000, the finder's harness (mean 0.960 kW at 1 K, as today; 0.120 over what the next solve may book).
Null houses and the finder's harness ran before the last code commit, which only moved where the plan's stamp is read.
Live reviewer: probe/pre-t-par-e-power-loop (be0ac8523b) holds an empty tree, read at 01:18Z, 01:34Z and 01:36Z. There was no objection to answer.

Open
- A house limited under the level anywhere in the horizon gains nothing from this fix. That is for R13-CAPS-AND-FLOORS.
- On a level the coldest planned zone moves by -0.22 to +0.12 K. Two zones at 4.0 kW plan 16.84 for a minimum of 17.0; their closed loop held no level and kept 17.02, as today.
- The three houses of point 3 hold next to no level in the closed loop (1 of 132 solves): only the one-solve table shows one there. The new rows are one solve minute each.
- Not run: solar collectors, an upper zone fed past the valve, hot water beside two zones or a valve, the test suites and the gate. The learners' control is designed, not in the spike.
- A what-if with its own limit under the level answers a difference that holds the level's cost too.
