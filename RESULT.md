Fix review: merge 393ba9020ca8dbd96f0a3b5515ebd01c09629ee3

Delta from 4e684befd1. B1 is cured and nothing blocks. Mine: 480 random houses billed on 2 to 10 hours without a start price (probes/mine.py: one and two zones, tank, hot water, load, prices, thresholds, windows, pump running or not), priced by the head's objective with the exact bill.

| against v12.0.0 | more starts | starts, mean | objective, mean | worst | 4e684befd1: more starts / worst |
|---|---|---|---|---|---|
| 240 at 15 min | 0 | 2.90 -> 2.83 | -2.43 | 0.00 | 77 / +50.8 |
| 240 at 60 min | 0 | 1.78 -> 1.77 | -0.92 | 0.00 | 35 / +37.0 |

- Null control: 480 other houses (no peak, one peak, one a day, a start price; 15 and 60 min) equal 4e684befd1 to the last bit, its evaluations too. Carry: dismissed: nothing left to do
- Not met 1, gain given up: no block. On my houses the head's objective beats 4e684befd1's in the mean, by 1.6 and 2.6. Carry: R13-SEAM-OBJECTIVE
- Not met 2, the two-zone house (no hot water, 30 min steps): no block. Upper floor at the coldest 18.55 C (v12.0.0 18.86, 4e684befd1 18.58); under its 19 C floor 6.0 h (5.0, 6.5), under 18.9 C 3.0 h (2.0, 3.0). At the product's 15 min the plan is v12.0.0's: 18.93 C. Most beyond v12.0.0 in mine: 0.18 K h at 15 min, 0.43 at 60; the mean is less cold. Carry: R13-SEAM-OBJECTIVE
- Not met 3, work: no block. Rows 1.09 and 1.08 times v12.0.0's. Time on a quiet machine, 16 such houses, lowest of three: 47.3 s v12.0.0, 51.7 s 4e684befd1, 51.3 s head; one house 2.2 times 4e684befd1's. Eight without such a bill: 27.0, 26.8, 26.9 s. Carry: R13-SEAM-OBJECTIVE
- Mutants: 4 of my 5 die in guard_pins.py (smooth first descent, runs not held, blend off, no re-solve). The fifth, `_commit_runs` passing False for the running compressor, passes guard_pins.py and features_plan.py whole and moved 0 of 80 plans. Carry: R13-SEAM-OBJECTIVE
- Ran whole here, each exit 0: entities.py 3535, features.py 6453, features_plan.py 726, doc_claims.py 493, guard_pins.py 1281, structure.py passed. Version, notes, goldens untouched. Docs: starts under a several-hour bill | starts, capacity | none made false. Carry: dismissed: nothing left to do

Join, my trial on b252677af20 (production, profiles.py, features_plan.py; features_model.py and guard_pins.py not joined). Chain to join, 240 houses at 15 min: 0 more starts, none worse, mean -2.43. Against v12.0.0 4 start more often and 5 are dearer by over 0.08, worst +7.4: the chain alone does that (6 and 12, +10.9).
- Kept by git: the blend in `_descent_pair`; `_within_starts` and its call; both arguments of `peak_cost_batch`; `starting_no_more`, `held_runs`; JOIN.md 1, 2 and 6. Carry: dismissed: for the chain's join
- To be added, JOIN.md's: 3, 5 both sides; 4, 7 the conductance line; 8 `make_sample` from profiles.py; 9 `budget=None`; 10 the `_zone_walk` spy (4, 7, 10 tried here). Carry: dismissed: for the chain's join
- **New since his trial:** optimizer.py conflicts in `_solve_objectives` with #5254. Take this branch's side and give `batch_walk` `skies[self._source_eased]` for `weather`, or the eased search is lost without an error; #5254's own checks then pass. Keep the chain's one-line signature: with this branch's, structure.py fails by 3 and 4 lines (class and module excess). Carry: dismissed: for the chain's join
- **New:** the five-hours check fails in the join on its margin of 5.0 alone: starts 1 and 1, but with hot water 519.54 against the winner's 519.75. Restate the margin there, keep the starts. The chain has moved to 0f4d31d26e (tests only), and main 8cc5845e0b conflicts in tests/profiles.py: keep both. Carry: dismissed: for the chain's join
