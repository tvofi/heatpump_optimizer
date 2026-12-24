Fix review: merge f988e0f2ecd8672e66f97a929e92cedbc01649ec

Delta review from c8e5df6546969722098220d72cf06db9475867ad (probe/pre-nzone-learner-p2-c8e5df65-local, 6f60635a). Read alone, on batch C 4cc3d7f1dc7a3134c2f9f8e14373175e2c46cda4.

The one finding is resolved: the span "R12-NZONE-LEARNER: zone groups learn..." stands in tests/features_surface.py, whole. The moved lines differ only in the names of the file's own helpers and one import.
The delta changes three test files and no production file. The earlier evidence on the code therefore carries: the law bit-equal over 120000 draws, eight runs without groups bit-equal to the base, the plant's ratios learned within 0.026 (30 min) and 0.085 (10 min), and the controls that must fail do.
The changed census line for _space_interval says what the code does: the planned read is used by the slab carry alone.

Run at this head:
- tests/features_surface.py: 1138 checks, all pass.
- features_freeze.py --check: 2 refusals, both the base's (modes-F in features_actuation.py, scenario_savings in features_plan.py).

Not run at this head: tests/entities.py whole, the join with batch D, the architecture score.
Note: tests/entities.py is red on the learner census's _load_scalar_learners until batch D, which lists it, is joined.
Note: the line count pinned in tests/entities.py has to be measured at the join.
