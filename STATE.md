# State: fix-r13-hot-water-step
- Base: handoff-wip/r13-solve-record-wip at 62e91d5d7766, main 33fe6194ce merged in. Code: handoff-wip/r13-hot-water-step-wip.
- Done, each with a test red on the base: one charge with the outlet bound, walked per row by the objective (#5115); the lazy least-run stage (#5437); settle (#5327, #5330, #5333); the no-rise verdict that waits; the combi set-point rounded up (carry 21); hold_steps gone (carries 3, 23).
- Measured: control 1, 204 own-tank plans at three seeds: nobody misses more, 0.07 SEK a day cheaper. Scalar tank walks bit-equal to the base in 192 of 192. Mixed tank with a derate: CPU 8.1 to 12.9 s and 4.6 to 6.4 s in two houses.
- Next: control 2, coil, due, starts, derate; the finders' harnesses at both ends; whole test scripts; goldens; mutants; structure, closures; order of commits (optimizer.py last); body.
- Ruled out: one tank walk per distinct draw (35 s in one derated mixed-tank house); the elementwise walk replaces it. A walk at the first row's level (the review's note on lockstep).
- The help page is not on main: nothing to remove yet.
