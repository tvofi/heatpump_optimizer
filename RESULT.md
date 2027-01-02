INCOMPLETE: live review of R13-SEAM-SPEED (job fix-r13-seam-speed); the branch is not frozen, no `Fix done:` stands on its result ref.
Followed up to 85c1564b1269498a56b04118aa192f466d285362. Its package code is that of 10b2321257, on which the solves below ran; base 696222f63b.
Eight findings, FOUND.tsv: two blocking, both cured and checked by a run of mine; five notes sent and open; one note (8) not sent.

## Plans equal to the bit
- Gradient batches of random houses (zone groups, joined tanks, combi stores, second source, COP map, learned strengths, with and without a valve), aadd7dd1a5 against 30d6c30e13: 700 of 700 equal on AVX-512, 500 of 500 on AVX2. The null control of this comparison was not run.
- Whole solves, each field of the result, 10b2321257 against 696222f63b, on AVX-512: 50 of 50 golden scenarios equal.
- 120 solves of 6, 12 and 24 h, four work budgets, pump clamped or not, AVX-512: 104 equal in every field, 16 differ in run_why alone (finding 3).
- 24 houses with bent outputs, learned strengths, a clamped pump or no valve, 10 to 750 l, AVX-512: 18 equal in every field, 6 differ in run_why alone.
- The 22 listed kinds of 100 l and more, AVX-512: 20 equal in every field, 2 differ in work_spent alone (finding 8).
- On AVX2: 50 of 50 golden scenarios and 76 of 76 solves of 6 and 12 h equal in every field.
- CPU of the golden solves, base against head: 109 s against 49 s on AVX-512, 266 s against 124 s on AVX2.

## One BLAS thread for each start
- In a real Home Assistant 2026.12.4 with its own numpy 2.3.2 and no thread variable set, the integration's own worker used 0.0 s in the pool's threads, on 4 and on 16 cores, for one tank of 750 l and two tanks of 100 l (aadd7dd1a5).
- Control, the limit taken off the continuation: 1.84 and 5.77 s on 4 cores, 4.81 and 5.84 s on 16.
- A worker started after a kill holds it too: its pool threads stay at 0.56 s, spent at its start, through the next solve.

## tests/work_budgets.json
- The counts are exact: 50 of 50 kinds give the recorded ones on both processor kinds at 5622f51bc1. The replayed day makes 4,370,420 calls on both (d74d1ed585), which is now its limit.
- Until 5622f51bc1 a slower walk met them (finding 2). Now the same mutant is red: 51,669 calls against 42,669 and 15,765 against 12,849, with the sub-steps unchanged.
- No check holds the number of gradients in a solve; it differs by up to 29 % between processor kinds, and `pi4_s` with it (finding 5).
- Kinds over 60 s on full days: 24 of 48 before, 29 of 50 since the clamped pump is set for real (finding 1).

## A solve that is killed, and the ones after it
- Real worker, one tank of 100 l, deadline set to 2 s, at 10b2321257: the worker is gone after the kill; the next solve gets 32,880 units, spends 30,240, drops one start and lands at cost 52.66; the full one after it lands at 50.1364, as the one before the kill.
- Killed twice in a row: the least budget of 18,750 units, then the full solve again.
- work.refusal, not changed here, gives 39 of the 48 first listed kinds no shortened plan, so _BESIDE_GAIN acts in 9 of them and in houses without a valve.
- Read, not run: a pace stored by v12.0.0 has no short_speed, and its speed stands in for it.

Left: the builder's answers to findings 3 to 8; the record of summer/1z/space/valve, still 1.54; unread: BODY.md, the pins of ffa89a3a26, the eight sites 85c1564b12 calls equivalent; not run: whole solves of the 26 listed kinds under 100 l, 24 h, bent and clamped ones on AVX2, guard_pins.py and features_surface.py whole, stress.py with the 36 raised memory rows, the scoped gate, the mutation table; then the delta from 85c1564b12 and the verdict.
