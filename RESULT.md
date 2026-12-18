A median=67.37x spread=1.19x (66.45-67.64) fails=0/3
B median=65.40x spread=6.44x (61.21-67.65) fails=0/3
B/A=0.971
VERDICT: NOISE

fails = failures of the whole-sweep check ("the sweep as a whole costs what it has always cost, relative to this machine"), budget 68.54x. The budget was not exceeded in any of the six runs.
A (origin/main 88962284d8) exits rc=1 in all 3 runs, B rc=0 in all 3. A's rc=1 comes from seven baseline checks that cannot run when the tree IS origin/main ("origin/main IS this commit ... no baseline was captured"). It is not a cost failure and not the sweep check. B was 05c53c4a merged with origin/main (533d028ee7).

Sweep lines, run order A1 B1 A2 B2 A3 B3 (serial, under gate_lock label stress-ab, nothing else on the box, 4 cores):
A1 rc=1 whole sweep: 87.9 s of solver CPU against 1.3 s of reference CPU = 67.37x; budget is 68.54x
B1 rc=0 whole sweep: 88.9 s of solver CPU against 1.5 s of reference CPU = 61.21x; budget is 68.54x
A2 rc=1 whole sweep: 90.7 s of solver CPU against 1.4 s of reference CPU = 66.45x; budget is 68.54x
B2 rc=0 whole sweep: 91.0 s of solver CPU against 1.3 s of reference CPU = 67.65x; budget is 68.54x
A3 rc=1 whole sweep: 98.7 s of solver CPU against 1.5 s of reference CPU = 67.64x; budget is 68.54x
B3 rc=0 whole sweep: 91.6 s of solver CPU against 1.4 s of reference CPU = 65.40x; budget is 68.54x

Solver CPU median: A 90.7 s, B 91.0 s (B/A = 1.003). The B/A ratio of the x-medians is 0.971 only because the reference-CPU denominator varies by run.

Reading: B costs the same solver CPU as main. The B/A difference (0.3 %) is far below A's own run-to-run spread (87.9 to 98.7 s, 12 %). The x value moves with the 1.3 to 1.5 s reference sample, which is the noisy part (A alone ranges 66.45 to 67.64x, B 61.21 to 67.65x). The CI failure (155.4 s vs 2.2 s = 71.98x) does not reproduce here on either tree. The PR's cost is not the cause.
Caveat: A's median is 98 % of the 68.54x budget and A3 is 67.64x, so the margin is about 1.3 % and a slower or noisier box can cross it with no code change. The null control on this box does not exceed the budget, so this is not demonstrated as BOX-BUDGET, but the headroom is thin.

Top-5 per-scenario growth A to B: not produced. B is not above A by more than the spread. stress.py prints per-scenario cost lines only for the worst scenario; that scenario was 7737 ms (A median) vs 7375 ms (B median), 0.95x.
