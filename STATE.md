# State, R13-SEAM-LEARN-EVIDENCE

Branch: handoff-wip/r13-learn-evidence-wip, on handoff-wip/r13-learner-laws-wip 7a0f8ae49b (merged in). Design: 9cab63b45e (round three).

Done: all production parts of the design. Marks: `learning_freeze.Stood`, fed by the cycle and by `pump_signals.watch_plant`, which replaces the coordinator's defrost listener. Zone ratio bound, humidity limit, count records, factory list as a view of the rows, round three.

Measured: finder's matrix, folds of a state that ended mid-interval: defrost 13 to 1 (the metered COP baseline, on purpose), offline and fault 6 to 0, cooling and stove 15 to 0. The reviewer's house with defrosts equals the base at 30 and 120 minutes.

Choice: the house's level counts as settled at the gains gate (114 samples), as designed; a zone's ratio at 99 % of its way (228). With the house's gate a radiator group is 0.055 off after four days, over the suite's 0.05.
Ruled out: one gate for both at 95 % (two stated floors 0.073 off after five days, over 0.06); twice or 2.5 times the rate for ratios.

Next: adapt the old checks, new checks with nulls, census rows in tests/entities.py, harness, docs, pins, archscore, split the coordinator's edits into one last commit, body.
