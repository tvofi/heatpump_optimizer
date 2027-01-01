## Root cause

**Cause.** `raised_floor` joins the setting, the margins and the mold guard into one value, and #4937 (v11.3.1) published that value alone as the minimum.

**Process state (a).** No rule asked that a limit named in a sentence be the one the user set, or say what moved it. The card's test data held no setting beside the limit.

**Reproduced.** The reported house: limit 21.0 with no setting or source on v12.0.0; 21.0, 19.5 and `mold_guard` at the fix. Control, guard off: 19.5, 19.5 and `none`.

**Reach.** #5077 lists the other places. The repair notice had the same fault and was repaired with it.

**Cost test** (wall-clock; the chance is an estimate from one escape). Open 7.0 h, one escape in 6 releases: 70 min a release. The check costs 0.8 min.

**Countermeasure.** None new. R13-CAPS-AND-FLOORS plans one list of limits with their reasons.

Full analysis: `dev/audit/rca/r13-rca-raised-limit.md`.
