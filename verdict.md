Fix review: merge f446439774c80be2bcf35738cde573cd834a6ec7

pending-ci: gate

R12-SEAM-modes-F, third round, a delta. My verdict on 2fdc8da7615b (`probe/pre-modes-f-r2-2fdc8da7-local`) stands for the code. This head merges batch A's 324ee832aae8 into it, which was the reading I had left open. Nothing blocks on code, tests or harness.

**It merges with main 4230235afbe0. It does not merge with batch B 4623d0edbece**, which lands before it: conflicts in `services.py`, `docs/configuration.md` and `tests/features_actuation.py`. It needs one more merge after batch B, and then a short reading of those three files.

## What I checked

- **No production line of this branch changed in the merge.** The branch's own patch is identical, before and after, in every production file, the card, the six translations, `README.md` and both docs pages.
- **Two places were resolved by hand**, the ends of `tests/features_actuation.py` and `tests/features_plan.py`. Both sides' sections are kept whole. `tests/features_model.py` differs only in context.
- **`tests/structure_budgets.json`** takes both sides' lower figures. `tests/structure.py` passes at this head, with 16118 and 21236 at their records.
- **The new breach notices of batch A read the floor this branch moves.** `plan_breach` takes its gaps from the solve's own floor per step, so an away setback is not reported as a breach of the configured floor.
- **My own away probe, at this head.** The space-only house gives the same nine rows as before the merge, home as the null among them: 16.0 written and published while away, 23.0 in recovery, the configured floor again half an hour before the return. Of the two-zone house I ran the first two rows, home and away with no return, and both are as before; I stopped there on time.

## Not run by me

Every test script, `tests/entities.py`, the closures, the mutants, the architecture score and the gate.
