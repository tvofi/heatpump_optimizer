COMPLETE. brc-surv-a: none of the 24 sites is left; 12 killed, 11 change no result, 1 recorded gap; one unsafe bound found in the frozen program

Code: 32083ae9d31cd41759f7aed4d4f57105719a2c9f on refs/heads/handoff-wip/r12-brc-surv-a, two commits on 4fed66ae6f, files under tests/ only. No claim file touched.

12 sites have a check that is red under the fault, 11 change no result, 1 is a recorded gap (:292, below). New function: `_brc_zone_physics_first` in tests/guard_pins.py, 10 checks.

## Sites

| zone_physics.py | fault | outcome |
|---|---|---|
| 148 | GUARD_OFF | killed: a small wood tank, and joined tanks, cool in an hour's step as they do by the minute (off by 4.4 K and 6.7 K, clean 0.06 K and 0.007 K, bar 0.5 K) |
| 150 | CLAMP_DROP | killed: the small wood tank |
| 151 | GUARD_OFF | killed: the joined tanks |
| 158 | CMP_BOUND | killed: a light room without an emitter does not move the tank (1.05 K, clean 0, bar 0.001 K) |
| 159 | GUARD_OFF | killed: a house's one-zone figures do not move the tank once it has zone groups (0.45 K, clean 0) |
| 162 | CMP_BOUND | killed: a light room over its heated floor does not move the tank (2.08 K, clean 0.00001 K) |
| 292 | CMP_BOUND | gap, see Finding |
| 440 | GUARD_OFF | killed: a house without an emitter refuses all of the pump's heat |
| 443 | CMP_BOUND | equivalent: the loop below asks each step's heat again |
| 443 | GUARD_OFF | equivalent: the same |
| 447 | CMP_BOUND, twice | equivalent: no heat has nothing to refuse; at the bound the inner bound of :292 is never lower and skips the law |
| 466 | GUARD_OFF | equivalent: the loop cools the standing tank by the law the prefill uses |
| 485 | GUARD_OFF | killed: a plan books the heat a full tank refuses |
| 611 | BOOLOP | equivalent: the prefill is written over |
| 613 | GUARD_OFF | equivalent: a loss of 0 leaves the float |
| 766 | GUARD_OFF | equivalent: a kept answer, costs time only |
| 774 | CMP_BOUND | killed: forty forecasts leave no more than sixteen kept |
| 774 | GUARD_OFF | killed: the same |
| 780 | GUARD_OFF | equivalent, and the line is dead: its one caller runs only with a valve |
| 785 | GUARD_OFF | killed: a step after the wood tank's probe is lost is a one-tank house's |
| 789 | CLAMP_DROP | killed: a step cools and fills a small tank as the plan does |
| 794 | GUARD_OFF | equivalent: a kept answer, costs time only |
| 796 | GUARD_OFF | equivalent: a shortcut to the same modes |

- **Killed** means red with the fault and green without, on Haswell and SkylakeX. The ledger rows are the ones `mutation_table.py --pin-killed` wrote from its own runs of guard_pins.
- **Equivalent** was measured: 300 random plants (150 per kernel), as batches and step by step, every output the same to the bit. The same harness saw 6 of the 12 killable faults within its first 40 plants.

## Finding: the bound that skips the emitter law is not safe in one kind of house

`valve_store.direct_limits` works out `sure` by zone, with the slab's mass for a zone that has one. A radiator beside floor heating heats that zone's light air, so the bound lets through heat the law would refuse.

- Reached without a valve, in a zone with floor heating and another emitter over very light air: 0.5 kWh/K (12 kW nameplate, 1 h step), and not at 1 kWh/K. The defaults are 3 to 10 kWh/K, where I found none. Among 3000 random plants, 289 of 780 such light mixed houses, no other kind.
- Size in the constructed case: 14.4 of 89.6 kW at 0.1 kWh/K, 0.4 kW at 0.5 kWh/K.
- Site 292 follows from it: exactly on the bound, with an unheated node hottest, the fault refuses that heat and the shipped line does not. A check that is red there would hold the wrong answer, so the row is a gap owned by debt:D3-s3, due 2027-01-31. With `sure` taken by circuit the row becomes equivalent.
- Production code is frozen, so it is not changed.
- Carry: R12-ONE-ENGINE

## Runs, on the head above (Python 3.14.7, one BLAS thread)

    guard_pins       rc=0  ALL 1105 GUARD PIN CHECKS PASSED, Haswell and SkylakeX (on 9f17ad57a4; after it only ledger rows)
    entities         rc=0  ALL 3495 ENTITY CHECKS PASSED
    comment_ratchet  rc=0  (on 9f17ad57a4)
    class_ratchet    rc=0  classes=27 controls_run=25 void=1 failed=0 (on 9f17ad57a4; I did not compare the void one with the base)
    mutation_table   rc=1  --scope changed: 55 unpinned against 13 at the merge base, 42 of them added by the batch, none of them mine

mutation_table keeps refusing until the other jobs' sites are done: 23 in zone_physics.py from line 801 on, the rest in valve_store, thermal_model and sysid. The refusal comes before its sampled run, so no sampled run was made.

## The scripts tried first

logs/reach.log has which of 17 more scripts reach which line. Each site was driven by the ones that reach it, and none killed any of the 24 (logs/other-scripts.log). Not run:

- features and entities per site: over 20 minutes a run each.
- For the 12 sites that got no check, the scripts over 100 s (finite_boundary, cycle_lane, features_actuation).
- Scripts of the closure outside those 17 (among them doc_claims, harness_headers, structure, typing_ruler, env_drift, boost_drift_replay, arch_score_head).

## Not covered

The gate (`run.sh`), the merge with main, and the other 23 sites of zone_physics.py.
