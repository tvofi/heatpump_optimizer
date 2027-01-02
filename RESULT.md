Fix done: eae08981da66b897a69132b48eed30cd6302ea13

Group R13-SEAM-FEEDS, on refs/heads/handoff-wip/r13-seam-feeds. Two commits on handoff-wip/r13-repairs-joined at c30f79a4c5; the last one is coordinator.py alone.

All 14 findings are repaired. Prices, the weather and the event detectors have one owner each, and no reader invents 5 degrees.

It may open as a pull request after v12.0.1, with two things to settle first:

1. `check scopes` in prepr refuses. D6 s8 (Swedish strings and the card's guide) stands at exactly 4500 units of 4500 on the base and reads 4517 here; D6 s6 reads 4508. Every group that adds a text a user reads meets this. The two seats want a re-cut in scopes.json, which this brief does not allow here.
2. One live Tibber price query. Both price queries now also ask for `userId`; that was not tried against the live service.

What was run at this head:
- The scoped gate: 42 of 43 scripts green. The red one is a clock: one scenario of tests/stress.py at 4.6 times its reference against a limit of 4.6. The same scenario timed by turns in both trees takes the same CPU time and gives the same plan. Read it again on a quiet machine.
- tests/structure.py: no budget raised, seven recorded lower. Mutation ledger: no site unpinned, `--max 0` passes. Closures recorded on Linux; the gate is scoped. no-copies and doc_claims pass. archscore: dS +0.4560 IMPROVES.
- prepr, scoped, code steps skipped: refuses check scopes, as above, and nothing else; the merge with main keeps the structure ratchet, and CI PREDICT names no red.

Run before the last two small product edits (the lookup of a repeated day), and only in part again after them: the null control over sixteen houses. Four houses with zones were run again at this head, with the same result.

Not met here, with the reason:
- When an outage started does not survive a restart or a reload, so the weather notice's six hours start again. That record is ADR-R13-011's and R13-SEAM-NOTICES'. After the join use `issues.keep`.
- The red history was not read.

For the join: the table of old and new names is in STATE.md. tests: the group's section is in tests/features_inputs.py.
Evidence: ev/HARNESSES.md (every finder's harness at both ends), ev/null_*.txt, ev/mutants_full_script.py.
