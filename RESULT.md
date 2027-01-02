Fix done: b53e86ae5ad57612961dc87b9ffd633e2525202d

R13-SEAM-READINGS. Code: refs/heads/handoff-wip/r13-seam-readings. Pull request text: BODY.md, TITLE.txt. What was done, measured and ruled out: STATE.md.

Decision served: the group may open as a pull request once its base, r13-replay-home-wip, has merged. All 14 findings are in, each with a check; none is left out.

Two reds stand at this head, and both are the base's own (73c7ba641ebf shows them without this group):
- tests/doc_claims.py, comment ratchet: two sentences over 40 words in replay_doc.py.
- mutation: three sites without a pin in replay_doc.py, lines 859, 865 and 886. The pre-PR check refuses the body for them (`pr-body`, `unpinned sites`); it ended clean on this group's same diff one base earlier (2dd59e3efc32).
They have to be repaired on that branch. Nothing of this group's diff is concerned.

tests/replay.py is red at its CPU budgets on the machine used, as main is there (main 3.09 to 3.17 and 0.244 to 0.250, here 3.15 and 0.247, budgets 2.708 and 0.184). The long recorded home was last replayed before the final merges.

Main moved to 054dccdb97fd while the last round ran. It touches policy, docs/CONTRIBUTING.md and the seat tools alone, merges without a conflict, and is not merged in here.

Carried on, not built: ten points, and one dismissed, each in BODY.md under Forward-carry. One of them was asked for late: one owner of a zone's thermometer for the learners. It switches learning on in every zoned home and wants a measurement of its own.

Docs: unused sensors not named, a house meter's day, the valve target's six hours, the first zone's sensor, the panels' 150 kW | humidity, house meter, zone thermometer, export price, rated, stale, input problem, price entity, valve target, unavailable | none false; docs/configuration.md, docs/how-it-works.md and docs/architecture.md are changed with the code
