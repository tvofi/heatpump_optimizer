# State, R13-SEAM-LEARN-EVIDENCE

Branch: handoff-wip/r13-learn-evidence-wip, on handoff-wip/r13-learner-laws-wip 44c950a210 (merged in, measurements run again on it). Design approved at 9cab63b45e; its review's three carries are built (look-back, curve supply, bound pinned at 29 and 31 minutes).

Done: all production parts, 42 checks with nulls in tests/features_model.py, old checks adapted, harness dev/audit/harnesses/r13_learn_evidence.py, docs, structure re-recorded lower, count rule registered in tests/entities.py, stale pins dropped. Live review L1 to L10 fixed, each with a check that fails without it. Archscore dS +0.0558 IMPROVES before the live review's fixes.

Measured: finder's matrix, folds of a state that ended mid-interval: defrost 13 to 1 (the metered COP baseline, by name), offline and fault 6 to 0, cooling and stove 15 to 0. 15 kinds of house without an event: folds and scales equal to the base. No golden fixture drifts.

Choice: the house's level counts as settled at the gains gate (114 samples), as designed; a zone's ratio at 99 % of its way (228). With the house's gate a radiator group is 0.055 off after four days, over the suite's 0.05.
Ruled out: one gate for both at 95 % (two stated floors 0.073 off after five days, over 0.06); twice or 2.5 times the rate for ratios; splitting a late counter's step over the time since its last one (a pump at rest looks the same, L1).

Next: the gate on the final tree, pins (mutation_table --pin-killed, then --max 0), figures again on the final tree, the coordinator's edits in one last commit, body.

Since: a settled loss moves at most 0.3 of its value an hour, not the design's 0.2: at 0.2 the boost replay's settled level stood at 1.0615, at 0.3 at the base's 1.048. What came and went between two reads counts from a twentieth of the sample on. Offline flaps at gaps of up to three hours, other states at up to one. A sensor the replay takes its heat from voids the heat loss and the COP together.
