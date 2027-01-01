## Root cause

**Cause.** `_feedback_running` rounds its target up onto the entity's step. The target lies at most 0.3 K under the supply, so on a coarser step it lands on the supply or over it, and a pump over its plan is never asked for less. The rounding came with #4972 (v11.3.3).

**Process state (c).** D16's step 4 asked for measured power equal to the plan's, and #4972 had closed-loop checks. They used steps of 0.1 and 0.5 K, never 1 K, which is also what an entity without a stated step is taken as.

**Reproduced.** One house, 1 K step, 0.5 kW planned, first hour: 3.68 kWh on v12.0.0 and 2.11 at the fix. Control, 0.1 K step: 1.76 on both.

**Reach.** Not confirmed: that v11.3.2 was better. On 240 simulated houses v11.3.3 uses less in total at every step size. Where no start hysteresis is read, the climb is still there at the fix, as #5792 says.

**Cost test** (wall-clock; the chance is an estimate from one escape). Open 19.6 h, one escape in 82 releases: 14 min a release. Eight such houses in the gate cost about 9.7 min.

**Countermeasure.** None new. What is left is R13-SEAM-POWER-LOOP's.

Full analysis: `dev/audit/rca/r13-rca-coarse-step.md`.
