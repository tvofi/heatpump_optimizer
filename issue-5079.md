## Root cause

**Cause.** `_kept_leg` compares what is left of the running quarter with the shortest run and refuses the switch. The planner does not know the rule and books the running quarter again. #3869 (v10.1.9). #5065 shares the cause: nobody counted how much of the quarter is left.

**Process state (c).** The rule was designed and tested, and check T1b required the refusal. It looked at one pass of the control, not at what the next plan does.

**Reproduced.** Shortest run 10 minutes, tank cold at minute 5: hot water after 11 minutes on v12.0.0, 6 at the fix. Control, no shortest run: equal on both.

**Reach.** A refused quarter also had 0 kW of heating, read as the ceiling. #5792 repaired that.

**Cost test** (wall-clock; the chance is an estimate from one escape). Open 14.1 h, one escape in 62 releases: 14 min a release. One closed-loop cell would cost about 9 min. The shipped checks were not timed apart.

**Countermeasure.** None new. #5540's checks hold it.

Full analysis: `dev/audit/rca/r13-rca-started-quarter.md`.
