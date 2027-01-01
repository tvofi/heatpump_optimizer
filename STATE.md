# State
Base: handoff-wip/r13-step-kernel-wip 30d6c30e13. The design's patch applies to it cleanly; `asked` is renamed `bounded`.
Done: step 1 (starts side by side, one BLAS thread for the continuation, order under a budget, a speed of its own for shortened solves), with pins; steps 2 and 3 (laws folded, pump heat as an object, stamp gone, one valved walk, standing tank read once), with pins; mypy --strict clean; structure budgets pass. 180 random houses equal to the bit on this base (reviewer's fuzz.py, seeds 0 to 179).
In hand, not yet pushed: tests/work_budgets.json (every kind of house on a full day of 96 quarters: exact sub-steps and rows of a gradient, Pi 4 seconds, and for those over 60 s what takes the time and what is next), its check in tests/features_surface.py, the harness dev/audit/harnesses/r13_slow_houses.py, the replayed day's call count as a limit in tests/replay.py (4,392,181; 4,552,747 before; 4,428,304 at the audit's baseline, by the new counter).
Next: #5508's row in stress_budgets.json, archscore, gate, mutation pins, call counts, BODY.md.
Full-day rows wanted of R13-STRESS-GUARD (96 quarters): one tank 35 l with one and with two zones; two tanks 100 l; second source 60 l.
Ruled out: see design.md; a new test script of its own (tests/run.sh and tests/README.md would have to name it).
