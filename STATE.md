# State
Base: handoff-wip/r13-step-kernel-wip 30d6c30e13. The design's patch applies to it cleanly; `asked` is renamed `bounded`.
Done: step 1 (starts side by side, one BLAS thread for the continuation, order under a budget, a speed of its own for shortened solves), with pins. 100 random houses equal to the bit with the whole patch on this base (reviewer's fuzz.py, seeds 0 to 99).
Next: step 2 (laws folded, pump heat as an object, stamp gone), step 3 (the walk), step 4 (the list and its exact counts, replay's call count, reflective writes), budgets, gate, pins.
Ruled out: see design.md.
