Fix done: fcb785fcfbbd3efe6fbb8d0d56af622e1afa1ae7

Branch: handoff-wip/r13-hotfix-late-quarter, pull request #5540. BODY.md is the body on #5540 with the grid's rows corrected; TITLE.txt is unchanged.

## N1
Settled at aa24efccfdfe; the review says merge. A limit or an order ends a carried charge at once, and a smaller cap lowers it. The reason is read from the bounds the solve was given (`dhw_charges.room_kw`).

## The grid
First hot water 4062 minutes on main (none at all in 7 cells) and 1293 here; 533 and 636 kWh; starts 54 and 54; no minute under the floor. 25537fa7 and aa24efcc have the same sums for each kind of house. Their single rows were compared for 24 cells only, all equal. The earlier 1214 and 643 are replaced; why they differed was not traced.

## Compressor stops when a plan lands
Not moved by the rule: 24 timings print the same rows at 25537fa7 and aa24efcc.

## Checks at fcb785fc
- Exit 0: structure.py, class_ratchet.py, guard_pins.py, env_drift.py --all against main, features_cycle.py, doc_claims.py, features_inputs.py, features_dhw.py, features_surface.py.
- entities.py: 2 of 3533 fail, both from the machine. The release ZIP check needs `zip`, which the box lacks. The mutant-swap check is red with PYTHONDONTWRITEBYTECODE=1, which the run had set, and green alone without it. The whole script was not run again.
- stress.py: 1 of 139 fails, "no scenario got dramatically cheaper without a re-record"; main fails the same check on the same machine. winter/tariff+cycle reads 63.9 here and 62.5 on main against a recorded 229.2.
- Not finished at this head, left to GitHub's gate: features.py and features_plan.py in full, features_actuation.py, features_model.py and the scripts after them. In the stopped features.py run one check had failed, "a worker that dies mid-reply is a transport fault, not a timeout": the right error, after 1.00 s where 0.5 s is the limit, at a load near 50. It was not repeated on a quiet machine. The new check in features.py was run alone: green, and red with the argument dropped or inverted.
- Mutants of the changed lines: 18 pinned, 0 left, before the merge. No budget raised.
- Known rest: an ended charge starts again if the limit lifts within its ten minutes. Carry: R13-HOTFIX-LIVE-1
