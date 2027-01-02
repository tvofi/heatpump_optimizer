INCOMPLETE
# b-class-close-gov: R12-CLASS-CLOSE-GOV made ready for a cheaper builder
Read at main 33fe6194ce6, roster 9a6fa3a5d82, plan c789cdac7bd. PREP.md beside this file has, for each open carry, its state, the fix and its one owner, the test, the traps and what waits for what.

## Findings, by weight
1. **The orchestrator's tick reports no stopped, failed or dead merge train.** Every sweep after such a train meets it. orchestrator_tick.py:590 looks for TRAIN STOPPED in the log's last line, where train.sh:688 always writes TRAIN_RC; :592 reads a status file train.sh never writes. Run at main: a log as train.sh writes it, stopped, status 1, raises no flag; the self-test's own shape, which never occurs, raises both. Carry 92 knew half of it. Fix and five test arms in PREP.md.
2. **17 of the 65 open carries (48 to 63, 75) have no text on origin**, only a title. Nobody can build them until the lead puts the text there.
3. **19 carries (94 to 112) name owners that do not exist**: R13-GOV-INSTRUMENTS and R13-ARCHSCORE-COUNTERS are in no roster.
4. **The `after` list misses R13-MEASURES-HONEST** and the product groups that rewrite the enumerators. It makes a class count below its record a refusal and re-records seven classes this group must read.
5. **The issue lists are wrong for the closings**: 26 of the 40 listed issues are closed, the ten roll-ups the brief tells the group to close are not listed, and `fixes` is empty.
6. **The dispatch gate counts groups in progress against 6**, where the recorded ruling is 20 open pull requests (carry 93; pr_cap.py:184, RULINGS.md:203).
7. **Wrong states in the roster**: 79 and 72 item 1 are built; 64 and 65 are called accepted where the triage says DEFER and LOG; P885, accepted to this group, is not among its open carries.
8. **A body written for an earlier pull request can pass the head check** (carry 88): open_pr.sh adds the right commit itself. One refusal before that line closes it.
9. Carries 83, 84, 85 and 88 to 93 touch files no branch in flight touches: they can be a first pull request today if the lead releases them from the `after` list.

## Followed and found right
- 104, 106 and 107 are being built on handoff-wip/r13-checks-say-red-wip with planted cases; the vars() half of 96 on handoff-wip/r13-measures-honest-wip.
- Counts run at main: N-uncleared-issue 10 of 10, N-solve-recompute 28 of 29, N-unreleased-hold 1 of 1, N-silent-zero 52 of 52, N-instrument-locator, I2, N-vocabulary-drift and N-orphan-doc 0.
- The seven deferred or logged proposals were read in the triage file, the records of 100, 102 and 103 at their ends. The three rule copies of carry 108 stand at main.

## Not read or not run
- Only the test for carry 92 was run at main; the others are written and not yet run.
- The ten sites of 76 and the 28 of 77 are listed, not read one by one; carries 74, 94 and three items of 99 rest on the roster's own figures.
- Carry 101 is due now and needs a GitHub token.
Left: run the written tests, read N-staleness (recorded 14), and the counts on the product branches once they are merged.
