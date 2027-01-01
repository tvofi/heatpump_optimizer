## Root cause

**Cause.** With one sample, `_raw_uas_and_bends` leaves the nameplate for another base figure in one step, whatever the sample said. #5016 (v11.3.4). #5070 shares the cause: a learned figure used without weighing its sample count.

**Process state (c).** The learner had tests, and they asked that the learned figure reach the model. None asked that a sample which agrees leave the plan alone. D2's step 5 asks for bias, not for this.

**Reproduced.** One agreeing sample, radiators above and floor heating below: output 10.93 to 4.59 kW on v12.0.0, 10.93 to 10.84 at the fix. Control, a house without a valve: unchanged on both.

**Reach.** All nine houses with a valve fell on v12.0.0, one zone of floor heating the least, from 9.33 to 8.48 kW.

**Cost test** (wall-clock; the chance is an estimate from one escape). Open 10.3 h, one escape in 3 releases: 205 min a release. The check costs 11 min.

**Countermeasure.** None new. R13-EMITTER-KNOWN and R13-SEAM-LEARN-EVIDENCE plan the rule.

Full analysis: `dev/audit/rca/r13-rca-unsampled-figure.md`.
