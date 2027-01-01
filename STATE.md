# State, R13-SEAM-LEARN-EVIDENCE

Branch: handoff-wip/r13-learn-evidence-wip, on handoff-wip/r13-learner-laws-wip 7a0f8ae49b (merged in). Design: 9cab63b45e (round three).

Done: all production parts of the design. Marks: `learning_freeze.Stood`, fed by the cycle and by `pump_signals.watch_plant`, which replaces the coordinator's defrost listener. Zone ratio bound, humidity limit, count records, factory list as a view of the rows, round three.

Measured: finder's matrix, folds of a state that ended mid-interval: defrost 13 to 1 (the metered COP baseline, on purpose), offline and fault 6 to 0, cooling and stove 15 to 0. The reviewer's house with defrosts equals the base at 30 and 120 minutes.

Choice: a correction counts as settled at `house_loss_converged` (149 samples), not at the gains gate (114): with the gate, a radiator group's ratio is 0.055 off after four days, over the suite's 0.05.
Ruled out: twice the rate for ratios (an open window moves them 0.036, not 0.021).

Next: adapt the old checks, new checks with nulls, census rows in tests/entities.py, harness, docs, pins, archscore, split the coordinator's edits into one last commit, body.
