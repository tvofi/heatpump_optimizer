Design done: 828b056ad513b853532326a81130788119406327
R13-SEAM-POWER-LOOP, round 2, on refs/heads/design/r13-power-loop, a fast-forward from 39bbaaeb0a. It answers the review beb7cb094c and the live review (FOUND.md of 01:47Z).
Note: dev/audit/rounds/round13/DESIGN/r13-power-loop/design.md. The plan's safe default alone (ADR-R13-002): no new write under the water.
Tree of the spike: refs/heads/design/r13-power-loop-wip, 9c2ac66ff3, on the write door at cac7ac6edc; read against its head ef20ecc172 and main 4989674191.

1. A limit under the held level. A solve takes the level up only where no step of its horizon is limited under it, asked of the solver's own predicate. Otherwise it is today's solve.
   One winter day, 3.2 kW held, limit 3.0 kW all day, kWh of heating today / round 1 / now: floor 15.8 / 0.0 / 15.8; two zones 24.7 / 0.0 / 24.7; radiators with hot water 10.7 / 0.0 / 10.7 (the tank 5.7 / 0.0 / 5.7).
   In all eleven kinds of house the limited plan is today's, step for step. The review's floor house with 2.5 kW at night, closed loop: 17.5 kWh, equal to main in every quarter of an hour; round 1 gave 16.1.
   Under a limit over the level the fix still works: radiators at 4.0 kW, 5.1 to 2.5 kWh over the plan, 0 h under the minimum.
2. Long-lived answers. The solves of the fuse advisor and of the 75 % tile never carry a level, and the advisor asks nothing while the plan in force is on one. On the real coordinator 0 of 10 checks fail; round 1's shape fails 3.
3. The missing houses. Second heat source, wood stove with a four-way valve, one tank for both: limited to 3.0 kW they plan 35.9, 11.4 and 12.4 kWh, as today; round 1 planned 0.0. Their closed loops equal main, with a level in 1 of 132 solves.

Live review, points 0 and A to J, each answered in the note. Taken: 0 (see Open), A and D as text, C, E, F, H (measured), I for the name. Refused or left open with the reason: B, G, I for the two minimums, J for a time limit.
Run on the last code commit: the coordinator check, tests/structure.py (no row over its budget), architecture score 0.0000. Most table rows, the null houses and the finder's harness (mean 0.960 kW at 1 K, as today) ran before it; it only moves where the plan's stamp is read.

Open
- Point 0, which the reviewer calls blocking: with solves of 60 s or more the first plan on a level asks the running pump for more than the level (its run: 3.49 to 5.80 for 3.2). The note makes it a failing test of commit 2; it is not in the spike and not measured here.
- New rule, not in the spike: where a plan on a level goes more than 0.05 K under the minimum, the house's own is solved too and the closer one is the plan. It concerns two rows (two zones at 4.0 kW 16.84, wood stove 16.91, minimum 17.0).
- Nothing gained: a house limited under the level anywhere in the horizon; a draw that climbs in each run (second heat source, 10.6 kWh over the plan); a run under 1.27 times the configured minimum.
- Not measured: a hold that starts again only at a fall; the learned ceiling lifted to the level; how often forecast cost and saving move in a day; a cold day in one long run; a second solve minute for the new rows.
- Not run: solar collectors, an upper zone fed past the valve, hot water beside two zones or a valve, the test suites and the gate. The learners' control is designed, not in the spike.
