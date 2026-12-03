Fix review: blocked 09960176bf04715abf4fe704ee48f42ffdaabf5b tests-unpinned: the card C8 arm's new rc conjunct and its refused-recorded-nowhere-posts-nothing conjuncts sit in a compound whose status no expect reads

bus-nonce: 33d50452ac381ee93793b33a7ce323f7

## Block

- At this head, tools/audit/seat/bus.sh:1810-1815, the card C8 arm runs two compounds in a row before one `expect ... $?`. That `expect` reads only the second compound, the signed-not-posted line plus the stage-verdict classify argv. The first compound's status is thrown away. That compound is `[ $rc != 0 ] && outhas -qF "... not ready ..." && ! grep -q "^9 " state/posted && [ calls unchanged ] && ! grep -q "^BUS posted"`. So this delta's `[ $rc != 0 ]` pins nothing, and neither do the "is refused, recorded nowhere, posts nothing" claims in the expect's own name.
- Proof: I changed line 1811's `[ $rc != 0 ]` to `[ $rc = 0 ] && false`, which makes that compound always false. `bash tools/audit/seat/bus.sh --self-test` still prints `252 checks, 0 failed` (ev/mut-c8-dead.diff, ev/mut-c8-dead.txt). The snp-rc0 mutant also shows it. It fails only the poster-refusal arm (1 failed) even though the C8 path ends at the same `return`.
- At base 60bf20fb40 the arm had that compound directly before its `expect`, so it was live (ev/c8-at-base.txt). The PR's earlier commit inserted the signed-not-posted compound between them (ev/c8-at-head.txt). That disabled the base's C8 assertions that a merge verdict at a red is recorded nowhere and posts nothing.
- Repair: give the first compound its own `expect`, or join the two compounds with `&&`. Then re-run the inversion mutant above, which must fail.

## Evidence

- Round: second. This round reviews the delta ef15214356..09960176bf04715abf4fe704ee48f42ffdaabf5b: one file, tools/audit/seat/bus.sh, self-test lines only. The delta touches no production code, so the review does not widen.
- Previous finding resolved: snp-rc0 (bus.sh:1045 `return 1` -> `return 0`) now fails `part B: a poster refusal ... and confirm exits nonzero (cloud_relay reads rc 0 as POSTED)`, `252 checks, 1 failed` (ev/mut-snp-rc0.diff, ev/mut-snp-rc0.txt).
- Baseline at 09960176bf04715abf4fe704ee48f42ffdaabf5b in a detached worktree: `bus self-test: 252 checks, 0 failed`, wall 1m56s (ev/baseline.txt).
- Merge: `git merge-tree --write-tree origin/main 09960176bf04715abf4fe704ee48f42ffdaabf5b` exits 0, tree 7b9beb49ce (ev/merge-tree.txt). Role contracts show no drift against main.
- CI: `merge_train.py classify 09960176bf04715abf4fe704ee48f42ffdaabf5b --pr 4068` read `WAIT ... pending: gate red: none` at every poll from 23:51 to 23:57 UTC (ev/classify-poll.txt). No red has concluded, so no Red checks answer is owed. The verdict is blocked, so it carries no pending-ci line.
- The body's head line names 09960176bf04715abf4fe704ee48f42ffdaabf5b, which matches the head measured here.
