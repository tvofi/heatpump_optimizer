# State: fix-r13-hot-water-step
- Base: handoff-wip/r13-solve-record-wip merged at 9ae3728030 (it changed tests only since the last merge: no house measured again), main 33fe6194ce. Code: handoff-wip/r13-hot-water-step-wip.
- Done, each with a test red on the base: one charge with the outlet bound, walked per row (#5115); the lazy least-run stage (#5437); settle (#5327, #5330, #5333); the no-rise verdict that waits; the combi set-point rounded up (carry 21); hold_steps gone (carries 3, 23); docs; golden claims (17, hot water cheaper in each).
- Live review: F1 (a charge that loses its start) fixed, 602 random houses clean; F2, F3, F4 answered in the tree.
- Finders' figures, main then head: 2.7951 to 0.0000 K; 1.2489 to 0.1082 SEK; 1.0200 to 0.0000; 5.0823 to 1.6609, redundant steps 91 to 0; stage steps 9784 to 5880 and 30444 to 17556.
- Controls: own 204 plans, stores 162, coil 36, starts 48, due 32: nobody misses more. Dry 12: same bits. Derate 24: one misses 0.57 K h more (rooms warmer, objective far better). Hysteresis 192: one misses 0.04 K h more.
- Archscore against the solve record: dS 0.0000 NULL. Against main coord_footprint rises by 6, from the predecessor.
- Running: the feature scripts on the whole tree. Next: pins of 109 new sites, closures for the harness, the commits in order (optimizer.py last), body, handoff.
- Ruled out: a tank walk per distinct draw (35 s in one house); a strict rule without the planners' 0.05 K tolerance (surplus 3.05 in place of 1.66).
- The help page is not on main: nothing to remove yet.
