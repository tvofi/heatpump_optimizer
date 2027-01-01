## Root cause

**Cause.** `emitter_circuits` gives one value per emitter, and `_zone_balance` combined them with one value per floor. #5033 (v12.0.0), by bisection: it moved two-floor houses onto the zone-group engine, where a group has one circuit.

**Process state (c).** Several emitters on a floor and the new engine each had tests, and no test had both. D12 covers every pair of its levels, but how many emitters a floor lists is not one of them.

**Reproduced.** Two floors behind a valve, the lower with two kinds: no plan on v12.0.0, a plan on v11.3.5 and at the fix. Control, one kind a floor or no valve: a plan on all three.

**Reach.** 68 of 68 houses in the null matrix plan at the fix, 44 before. The other readers of the circuit list were read, not run, and go by each circuit's own floor.

**Cost test** (wall-clock; the chance is an estimate from one escape). Open 6.4 h, one escape in 3 releases: 128 min a release. The solve costs 0.7 min.

**Countermeasure.** None new. #5792 added the solve; R13-SEAM-STEP-KERNEL leaves one steady house.

Full analysis: `dev/audit/rca/r13-rca-circuits-by-floor.md`.
