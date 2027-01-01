Looked at: f50c3a26555 (whole diff against 4989674191b).
Checked at both ends: #5249, the finder's harness (root taken from the working directory): 36 missed combi rows at the base, 0 at 50a33d7c0bf; the setup matrix 73 of 73 and its four solve shapes pass.
Ruled out: the line monitor's own cost (1.00 to 1.08x of a solve, median of 7); the quick solve starting elsewhere than today's plan (first descent 0.00 kW away on all 8 kinds of 50a33d7c0bf).
Not run yet: head against itself under load (two runs stopped, the server was too busy); the finders' shape_2x and family_cpu_2x at both ends; nsub.py at f50c3a26555.
At the freeze: closure of tests/stress.py must hold tools/audit/enumerate.py, which it now runs; added gate seconds; the scoped gate, pins.
