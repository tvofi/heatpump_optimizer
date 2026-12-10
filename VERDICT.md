Fix review: merge 7cb8a2d45498f9074c0487fbd4b403a8455fba85

bus-nonce: 93b82d6c05c6f82e54ae3ed30268c531
pending-ci: gate

## Findings

None. The delta writes no code, test or harness line of its own.

## Evidence

- RESULT round: round 6 at this PR. Prior rounds: merge at e16d1d6c0b, blocked twice at 730c8dffc, blocked merge-conflict at 8c5d6e95, and blocked ci-red at eb3ab821 (verdict bc3ad674, which found no code finding). This round reviews the delta only.
- RESULT scope: delta `git diff eb3ab821b71cf4dd194a82c9d7a3e45ef57800ec 7cb8a2d45498f9074c0487fbd4b403a8455fba85`. It consists of two merge commits. 6619a706 merges origin/main 3fe682eb into eb3ab821. 7cb8a2d4 merges 6619a706 back into eb3ab821. The two have the same tree, b561716eac (ev/delta.txt). `review_carry.py eb3ab821 7cb8a2d4` prints `CARRY`: 0 of 2 branch-only commits are non-merge (ev/delta.txt).
- RESULT merge resolution: `git show --remerge-diff` of 6619a706 and of 7cb8a2d4 shows no hand edit. The only output is the LEDGER-MERGE driver resolving tests/closures.json and the D6 register (claims.md and claims.json) (ev/delta.txt). This matches the body's account: no conflict and no hand resolution.
- RESULT previous finding (ci-red on `gate`, a deferral that was never re-swept at eb3ab821): this head is a new push, so CI runs afresh. The verdict is handed over with `pending-ci: gate`. The relay posts it only once CI at this head is GREEN, and refuses it over a red.
- RESULT production scope: the three-dot diff from merge base 3fe682eb has 0 paths under custom_components/ or www/ (ev/claims_scope.txt). There is no production delta, so the review is not widened. The D12 matrix does not apply.
- RESULT claims: tests/golden/claimed_drift.txt and card_claimed_drift.txt are byte-identical to origin/main at the head (0 diff lines). VERSION, the manifest and RELEASE_NOTES.md are untouched three-dot (ev/claims_scope.txt).
- RESULT merge with main: `git merge-tree --write-tree origin/main 7cb8a2d4` exits 0 at origin/main 8200b9e2c7. The only resolutions are the LEDGER-MERGE driver's: tests/closures.json and the D6 register (ev/merge_tree.txt).
- RESULT red-check claims, re-taken at this head in a detached worktree (finder-independent cheap runs):
  - `tests/env_drift.py --all 3fe682eb` printed `NO UNCLAIMED DRIFT: 56 scenario(s)` and exited 0 (ev/env_drift.txt).
  - `node tests/card_drift.mjs 3fe682eb` printed `identical in all 50 states` (ev/checks.txt).
  - These confirm the body's conclusion that both drift reds at eb3ab821 came from a stale merge base and were cured by merging main.
  - tests/stress.py was not re-run, because CI's heavy runs are cited, not re-run (fix-review.md step 11). It is judged by the CI gate this verdict waits on.
- RESULT checks at the head: `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` printed `ALL 470 checks PASSED`. The vacuous probe printed `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/checks.txt).
- RESULT mutation: the delta writes no production line, so it draws no mutant. CI's `tests / mutation` succeeded at this head.
- RESULT CI: `merge_train.py classify 7cb8a2d4 --pr 4164` was run 29 times, at least 60 s apart, from 22:11 to 22:39 UTC. Every run printed `WAIT ... pending: gate red: none` (ev/classify.txt).
  - At 22:39 UTC, the check-runs API showed `gate` completed with failure. That is the deferring gate's early verdict, while the tests suite was still queued or running: fast 1/4 to 4/4, closures, coverage, typing, browser and arch-instrument, plus governance / instrument-self-tests.
  - classify reads this state as WAIT, not RED.
  - `tests / nightly-status` is red. It is main's known red (#4183) and is not in `merge_train.py owed-reds` (ev/owed_reds.txt), so it is neither answered nor a block.
- RESULT head re-read: PR #4164's live head is 7cb8a2d45498f9074c0487fbd4b403a8455fba85, which is the head reviewed.
- Note: stale-body: the body's opening paragraph names 6619a706 as the head. The live head is 7cb8a2d4, a merge of 6619a706 into eb3ab821 with the same tree (b561716eac). This is paperwork only and does not block.
- Note: review_packet refused `head-ready` only because its classify read uses GraphQL, which returns 403 in this cloud seat. classify was run directly via merge_train.py.
