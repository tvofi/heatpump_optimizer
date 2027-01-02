# State
Base: handoff-wip/r13-step-kernel-wip 30d6c30e13. The design's patch applies to it cleanly; `asked` is renamed `bounded`.
Done: step 1 (starts side by side, one BLAS thread for the continuation, order under a budget, a speed of its own for shortened solves), with pins; steps 2 and 3 (laws folded, pump heat as an object, stamp gone, one valved walk, standing tank read once), with pins; mypy --strict clean; structure budgets pass. 180 random houses equal to the bit on this base (reviewer's fuzz.py, seeds 0 to 179).
Done: step 4: tests/work_budgets.json (48 kinds of house on a full day of 96 quarters: exact sub-steps and rows of a gradient, Pi 4 seconds; the 24 over 60 s say what takes the time and what is next), its check in tests/features_surface.py, the harness dev/audit/harnesses/r13_slow_houses.py, the replayed day's package calls as a limit (4,392,181; 4,552,747 before; 4,428,304 at the audit's baseline, by the new counter), rows that drifted from their record are printed by tests/stress.py. archscore dS 0, reflective_writes 15 -> 12, structure budgets down by 8 and 2.

QUESTION for the lead and the owner (two raises, neither taken; tests/stress.py is red on them):
1. Memory. Four gradients in one batch, as the approved design has it, lift the traced peak of a solve in 51 swept scenarios, the houses without a valve too, from 0.8 to 3.5 MiB to 2.8 to 5.6 MiB, over the recorded figure x 1.5. (B5's 32 MB holds: 6 to 17 MB a solve.) The design did not run tests/stress.py. What it buys without a valve: solves 1.4 to 1.5 times faster (shoulder, two zones 921 -> 624 ms). The smaller ask: leave houses without a valve in order as today, no gain and no raise there, and 4 rows with a valve still to raise.
2. #5508: summer/1z/space/valve is recorded at 1.54 and takes 4.2 now (4.4 before this work). Its record can only go up.
Next: the affected scripts, mutation pins, closures, BODY.md.
Full-day rows wanted of R13-STRESS-GUARD (96 quarters): one tank 35 l with one and with two zones; two tanks 100 l; second source 60 l.
Ruled out: see design.md; a new test script of its own (tests/run.sh and tests/README.md would have to name it).
