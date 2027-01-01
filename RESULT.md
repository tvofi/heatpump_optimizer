INCOMPLETE

Certain so far: request_changes 76e327108faa18d0a8063f07b1a59e74af4ae56b (the rest is still being measured).

B1. A person's heating boost during a quarter planned as hot water alone is written at the LOWEST heating set-point, where the set-point entity's own maximum reads above 70 °C or does not read. `flow_anchor.asked_kw` replaces the 0 kW level whenever the plan says hot water, boost or not. Repository's own boost fixture, one pass, maximum 75 °C: merge base 55 °C, here 35 °C; no maximum: 55, here 35; return unit: 55, here 30. Same for the boost switch and the global boost mode. Maximum 60 °C: 60 on both.
Carry: #5079

B2. A plan that lands inside a quarter can stop a running compressor. `solve_lead.landed` lowers heating for the rest of the quarter to (booked mean - what ran) / what is left, with no regard to the pump's floor, and the pump control reads a level under the floor as off. House whose levels are held to the floor, five timings of slow solves, 6 h each: minutes with heating booked under the floor 45 here, 0 on the merge base, 0 here with only that lowering taken out; compressor stops 14 here, 2 on the merge base, 8 with it taken out.
Carry: #5065

Measured so far beside the blocks: round 1's B1 is repaired; eight null houses at 20-second solves are equal to the merge base in every schedule, tank temperature and cost; the head merges cleanly with main and the four other hotfix heads. Mutants and the scoped gate are running.
