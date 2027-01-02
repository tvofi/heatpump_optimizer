Fix done: 8efefaa3be32f3729c4862ba60804e2f641d3f4d

R13-SEAM-LEARN-EVIDENCE on `handoff-wip/r13-learn-evidence`, two commits on `handoff-wip/r13-learner-laws-wip` 184677f31d, coordinator.py alone in the last. BODY.md and TITLE.txt lie beside this file. No budget is raised; five structure rows fall. Archscore against the base: dS +0.0551, improves.

## Runs

- At 8efefaa3be: features.py (6453 checks), features_model.py, entities.py, cycle_lane.py, class_ratchet.py, doc_claims.py, harness_headers.py, typing_ruler.py with mypy, structure.py, prepr.sh scoped, the body check: all pass.
- The whole scoped gate ran at 18003fa5f2. Seven scripts failed there: features_model, entities, doc_claims, cycle_lane, typing_ruler, class_ratchet, harness_headers. Each is repaired, here or by the base's two later commits, and green at the head, above. The other scripts of the gate passed at 18003fa5f2 and were not run again. Product code changed since then by four lines of this group (an argument by name, two in the humidity lookup, one clock comparison) and by the base's own two commits (docstrings, one type annotation).
- env_drift over every golden passed in that gate; no claim is filed.
- Mutation proof: heat_energy.py:269 reverted is killed by tests/features_model.py.
- Not done: the pins. `mutation_table.py --pin-killed` with a budget of 55 minutes started none of the sites, as it expects each to overrun. `ci_predict.py` counts 111 unpinned sites and no other red; `mutation-autofix` pins them once the pull request stands. The group's own section of tests/features_model.py, run alone against 118 mutants, kills all but 14; those are marked in the body.

## Figures, base and head

| instrument | base | head |
|---|---|---|
| m3_learner_freeze.py matrix, folds of a state that ended inside the interval: defrost, offline, fault, cooling, stove (at 9b480a07) | 13, 6, 6, 15, 15 | 1, 0, 0, 0, 0 |
| h71, failing checks | 9 | 0 |
| h72, late counter admitted | 1 | 0 |
| idle_charge.py, kWh misbooked in 5 days | 12.6 | 0 |
| r13_learn_evidence.py window x1.75, the loss moved | +0.1723 | +0.0490 |
| the same, x1.0 (null) | +0.0003 | +0.0003 |
| marks, folds of 60: fault, cooling, stove | 60 | 40 |
| marks, offline, defrost, none | 60 | 57, 60, 60 |
| flaps, folds of 60: offline, fault, cooling, stove | 60 | 53 |
| houses (null), 15 kinds | | folds equal in all, scales in 13; 0.3733 and 0.3735 in the two without a power meter |

The one defrost fold left is the metered COP baseline, by name. Where a defrost falls in every single interval, a COP read without metered heat is no longer taught (60 folds on the base, 0 here): the design asks it as an instant reading.

## Choices to judge

- 0.3 of the value an hour for a settled loss, not the design's 0.2: at 0.2 the boost replay's settled level left its bound (1.0615 against 1.048 +- 0.01).
- A state that came and went between two reads refuses a sample it stood in for over a twentieth. Offline flaps at gaps of up to three hours, other states at up to one.
- Meters void by replacement only, by what the install reads the heat and the COP from.
- A zone's ratio settles at 99 % of its way.
- #4749 and #4750 are class issues whose members span several groups: the body says "Part of".

## Live review

L1 to L12 and the second reader's charge between two reads are answered, each with a check. Their probes pairlost, twowords, drops and copcounter were run again at the heads that fixed them. needless.py ran out of its time limit here; the table `_LE_INSTALLS` holds its cases.
