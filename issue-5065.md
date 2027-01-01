## Root cause

**Cause.** A plan starts at the beginning of the running quarter, and the time its solve takes was not counted. Hot water booked in that quarter never ran when the plan came after it. Original: the code is in every release read from v7.1.11 on. #5079 shares the cause: nobody counted how much of the running quarter is left.

**Process state (a).** No check existed. D16 builds the solve result by hand, so a late plan never occurs, and no test let a solve take time.

**Reproduced.** Solves of 8 minutes: 60 minutes under 45 °C and 1.25 kWh of hot water lost on v12.0.0, 13 minutes and 0 kWh at the fix. Control, solves of 0.3 minutes: 3 minutes on both.

**Reach.** Heating lost the same way: 1.11 kWh on v12.0.0, 0 at the fix.

**Cost test** (wall-clock; the chance is an estimate from one escape). Open 19.6 h, one escape in 82 releases: 14 min a release. One closed-loop cell would cost about 9 min. The shipped checks were not timed apart.

**Countermeasure.** None new. #5540's checks hold it.

Full analysis: `dev/audit/rca/r13-rca-started-quarter.md`.
