Fix review: request-changes 4e684befd1fe389da9aeb944b882b115f7b3a273

Delta over 6b675afc88. One blocking finding, in the cure of #5259; the record, the one objective row and the other six issues hold. Mine: 96 houses of 21 kinds (30 min steps), 72 houses billed on 2 to 10 hours (15 min, the product's step), 64 with a fuse limit, each planned in v12.0.0 and the head and priced by one yardstick, the head's model with the billed peaks. v12.0.0 and the base plan the 96 houses alike, to the bit.

## Blocking
- **B1, more compressor starts than v12.0.0.** Bill on several hours whatever the day, no price set for a start (the default), one zone, cold day, hourly window. Starts a day by `runs.edge_count`, v12.0.0 -> head, 15 min steps: 4 hours 1 -> 17; 5 hours 1 -> 15, with hot water 2 -> 10; 7 hours 1 -> 21; 10 hours 1 -> 22. At 30 min steps the usual 3 hours do it too: 1 -> 11, with hot water 1 -> 6, flat price 1 -> 6, zero price 1 -> 11. Of the 72 houses 12 rise by three or more, none falls by as much, mean 2.7 -> 5.0, most 8 -> 22. The builder's own set holds it (`peaks ... no start price/+k=3, flat, winter_cold` 1 -> 11); its harness counts no starts and the body names none.
  - The plan runs at 5 kW and stands still by turns within each hour. The bill does fall (5 hours 404.7 -> 389.3, 7 hours 524.1 -> 503.7) and no room is colder by more than 0.03 K h in these. It is a trade nobody was told of, and the brief counts more starts as worse.
  - Lines: `_descent_pair` with `_peaks_can_tie` (optimizer.py). Without that arm the three houses tried plan 2 starts; with the first end alone, or the base's ranking sum, they stay at 15 to 21. The ends at hand differ widely: 4 hours 17 starts at 358.0, 6 at 363.1, 1 at 373.2 (v12.0.0: 372.4); `_commit_runs` sees the score alone. With a start price of 0.5 nothing rises in 64 houses.
  - Asked: starts no higher than v12.0.0's in these kinds, a count of starts in the harness, and a check that fails on the house "5 hours, one zone, cold, 15 min". Carry: dismissed: answered in this branch's next head

## Notes
- N1 The body says that with learned heat from people "the saving alone moves" and no objective is higher. With a stronger profile (0.2 to 1.2 kW), one zone, no peak bill, the plan moves: objective 60.784 -> 60.869, with hot water 70.474 -> 70.485; the reference's power is one of the starts. Carry: dismissed: a sentence of the body, put right with B1
- N2 Single houses are dearer by the real hours: 3 hours, cold, 15 min, one zone 273.9 -> 280.6, with hot water 329.7 -> 335.8; two zones with hot water, flat price 584.4 -> 589.6, pinned hot water 610.2 -> 615.9. The heat left at the end pays part: objective -0.1, +0.9, +4.3, +4.6. Every kind but the fuse at 2.5 kW with 3 hours on a cold day (+0.7) is better in the mean or within 0.03. Carry: R13-SEAM-OBJECTIVE
- N3 Most under the floor beyond v12.0.0: 0.16 K h (0.22 with no comfort weight). No tank is colder. Carry: dismissed: under a tenth of a degree for two hours
- N4 dev/audit/harnesses/r12_simplify_p10_exact_bill.py reads `_exact_topk_sum` and `peak_cost_smooth`, both gone: AttributeError. Carry: dismissed: a line in this branch's next head
- N5 Mutants that passed guard_pins.py whole and the sections I ran for them; the other scripts were not run whole, so this says where to look, not that no test holds them: `_served_space` descending on the true pair; `zone_scores` with its resting floor one step late; `_solve_space` returning no stop share (features_plan.py whole was still running, no failure so far); the hot-water coast priced in a house without hot water (sensor.py); the sample's standing loss at 0 (emitter_learning.py). Carry: R13-SEAM-OBJECTIVE

## The live reading, F1 to F8
All answered in the code: F1, F8 the reference reads the hour at all three callers, each now pinned (my mutants die); F2, F3 by the bill and with the approach (the builder's 128 houses again: mean -1.693, 71 better, 10 worse, to the digit), B1 is what they left; F4, F5 as read before; F6 both harness reads follow the result; F7 n_order_coupling.py names 0 seams here.

## Not met, by measurement
- Lifted first descent: right for hot water in summer (tests/stress.py's houses: 1.53 to 2.12 times the evaluations without it), not for "a mild house" in general: 18 without hot water 1.00 to 1.07, and at a 35 C outlet 0.70 to 0.94, so less work. Same objective to 0.01. Destination live. Carry: R13-SEAM-OBJECTIVE
- Store of COP columns: 1.07 and 1.11 times the calls without it, same plan (the body: 1.18, on another house). Destination live. Second continuation: the plan gives it to R13-SEAM-OBJECTIVE, which is live and says so. Carry: R13-SEAM-OBJECTIVE

## Failure
A model that raises at every call, at one in three or after 40 ends the solve as an error, in base and head alike; the coordinator counts it, keeps the last good plan and raises its repair notice at the threshold. One that fails in the descent alone comes back `failed (...)` with an infinite score and solve_pipeline.py refuses it the same way. No failed plan runs.

## Join
JOIN.md and join.diff here: two conflicts are engine against speed, one is comfort money's, two are this branch's; four more places break without a conflict. In the join: structure.py, optimality.py, features_plan.py (728), features_model.py, guard_pins.py (1311) pass whole. With and without this branch, 96 houses: 72 move, all with several billed hours but two with learned heat (N1); the 22 others without such a bill are the same to the bit. B1 is there too (5 hours 1 -> 17). Solver rows 0.83 of those without it; at the head 0.84, at 15 min 0.88, worst kind 1.36 (10 hours).

## Ran whole at this head
tests/entities.py 3535 of 3535, tests/doc_claims.py 493 of 493. Finders' figures at both ends as in the body. 17 mutants of my own: 12 die (the zone groups' walk of the shipped levels only by the check the join brings), five are N5. Version, notes and goldens untouched; merges with main and the joined batch without a conflict.
Changes what a home does: yes, plans under a bill on several hours, and the saving shown. Docs: starts, plans, saving | capacity, peak, start, cycling | none made false.
Decided in the owner's place: more starts count as worse off under the rule of 24 December even where the bill falls.
