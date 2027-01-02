# State
Base: handoff-wip/r13-step-kernel-wip 30d6c30e13. The design's patch applies to it cleanly; `asked` is renamed `bounded`.
Done: step 1 (starts side by side, one BLAS thread for the continuation, order under a budget, a speed of its own for shortened solves), with pins; steps 2 and 3 (laws folded, pump heat as an object, stamp gone, one valved walk, standing tank read once), with pins; mypy --strict clean; structure budgets pass. 180 random houses equal to the bit on this base (reviewer's fuzz.py, seeds 0 to 179).
Done: step 4: tests/work_budgets.json (50 kinds of house on a full day of 96 quarters: exact sub-steps, rows and calls of a gradient, Pi 4 seconds; the 29 over 60 s say what takes the time and what is next), its check in tests/features_surface.py, the harness dev/audit/harnesses/r13_slow_houses.py, the replayed day's package calls as a limit (4,370,420; 4,552,747 before; 4,428,304 at the audit's baseline, by the new counter), rows that drifted from their record are printed by tests/stress.py. archscore dS 0, reflective_writes 15 -> 12, structure budgets down by 8 and 2.

Both raises were allowed on 2 January under mandate 8291310856. Memory: taken for 36 rows after a payment that took 42 to 51 % off a batch's peak. #5508's row: to be recorded at its measured value once the box is quiet.
Merged: handoff-wip/r13-step-kernel-wip at 696222f63b. Live review findings 1 (clamped pump) and 2 (calls per gradient) repaired.
Running: mutation pins with guard_pins.py and features_surface.py; the affected scripts a second time at the head.
Next: triage what the pins leave, the CPU row, prepr, BODY.md's figures, handoff.
Full-day rows wanted of R13-STRESS-GUARD (96 quarters): one tank 35 l with one and with two zones; two tanks 100 l; second source 60 l.
Ruled out: see design.md; a new test script of its own (tests/run.sh and tests/README.md would have to name it).
