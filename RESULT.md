Fix done: 393ba9020ca8dbd96f0a3b5515ebd01c09629ee3

Branch refs/heads/handoff-wip/r13-solve-record-d, one commit on 4e684befd1. Findings of refs/heads/probe/pre-t-review-r13-solve-record-final.

## Not met
- Of the gain in the objective over v12.0.0, 11 to 30 % is given up: 72 houses on 2 to 10 hours -3.90 to -3.10 a day, 96 houses of 21 kinds -4.09 to -3.63, 64 under a fuse -0.72 to -0.50. Part was bought with starts, part is the smooth first descent: run beside the other, its ends under the same bound and nine re-solved, the means are -3.70, -4.53 and -0.91 with no start more, for 1.9 to 2.2 times v12.0.0's work. Left out for the slow machines. Carry: R13-SEAM-OBJECTIVE
- One two-zone house on 3 hours, flat load, cold day, is 0.42 K h further under its floor over the day than in v12.0.0; 4e684befd1 has 0.39 there. No kind is colder in the mean. Carry: R13-SEAM-OBJECTIVE
- Solver rows are 1.08 to 1.12 times v12.0.0's in these houses (4e684befd1: 0.84 to 0.95): the smooth first descent is gone, two re-solves came. Carry: R13-SEAM-OBJECTIVE
- The branch conflicts with origin/main c28f5f7ed9 in tests/seam_map.json alone, as 4e684befd1 does: lines of R13-COMFORT-MONEY beside main's, keep both. prepr.sh refuses that one step (merged tree); not merged here, the chain's join does it. Carry: dismissed: the join resolves it

## B1, answered
Cause: without a start price the score has no term for a start, and the smooth mean of several peaks pays for standing still by turns in each billed hour. So the starts are now a bound and not a cost. The first descent takes the blend at a tie (v12.0.0's own rule) and its winner sets the number; the two best ends within it have their levels re-solved on the smooth mean with their runs held; the exact bill picks. No list of kinds.
- More starts than v12.0.0: 41 of 72 houses to 0, 20 of 96 to 0, 19 of 64 to 0; and 0 of 96 more with and without a learned approach, at 15 and at 30 min. Five hours, one zone, cold, 15 min: v12.0.0 1, 4e684befd1 15, now 1; objective 438.6 (v12.0.0's plan), 421.9, 425.6. With hot water 2, 10, 2.
- Worst house by the objective against v12.0.0: +1.51, +4.61, +2.85 before; 0.00, +0.08, 0.00 now. The +0.08 is N1's.
- The harness counts starts (RESULT starts) and takes --step 15. The check on the five hours fails with the first descent on the smooth peaks (15 and 10 starts) and with the runs not held (14).
- Null: 4e684befd1 against this head, 134 houses and 50 goldens, 0 move in any published field. Carry: dismissed: done in this head

## Notes
- N1 BODY.md says that the plan moves with a stronger learned profile, with the review's figures. Carry: dismissed: done
- N4 dev/audit/harnesses/r12_simplify_p10_exact_bill.py runs again: arms tree and null agree, --day-peak 0 differences in 4000, planted 2155. Carry: dismissed: done
- N5 a check for each of the four, in tests/guard_pins.py: the served draw's descent, a resting zone's floor, the coast without hot water, the sample's standing loss. Carry: dismissed: done

## What the join must keep
- Trial join with refs/heads/handoff-wip/r13-batch-chain 49ac3b2297: the same three files conflict as in the review's JOIN.md (emitter_learning.py, features_model.py, guard_pins.py); optimizer.py merges by itself. With JOIN.md's points 4 and 7 applied, 72 houses at 15 min: 0 with more starts than v12.0.0, objective -2.67 in the mean. Only the production side of the join was run.
- From this head: _descent_pair returns the blend without a start price (never the smooth peaks), _within_starts and its call in _commit_runs, both arguments of peak_cost_batch in _grid_terms, runs.starting_no_more and runs.held_runs. JOIN.md's other points stand unchanged. Carry: dismissed: for the chain's join

## Ran at this head
Whole: entities.py, doc_claims.py 493, guard_pins.py, class_ratchet.py, harness_headers.py, structure.py (module_excess_loc 16385 to 16384, class_excess_loc 13705 to 13699, nothing raised). mutation_table.py --scope changed --max 0 passes, 15 new pins, none left. The scoped gate (GATE_SCOPE=auto, drift against 4989674191): 45 scripts pass, rc 0, stress.py alone on the box among them; it ran on the commit before the last pins and one needless clip in runs.held_runs went, after which the scripts named here ran again and the 72 houses gave the same figures. prepr.sh scoped, code and closure steps skipped: all but the merged tree pass.
Changes what a home does: yes, plans under a bill on several hours without a start price. Docs: one paragraph in docs/how-it-works.md.
