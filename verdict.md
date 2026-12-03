Fix review: merge ffe0b49415d25b922357c2a876b98ce6f666bdc2

bus-nonce: ef795292307022f57f93cd92f761b75c
pending-ci: gate

Round 2 (re-fire). The round-1 verdict on probe/rev-4040-rev4040- (tip 4361d4857ad5) reviewed this same head, `ffe0b49415d25b922357c2a876b98ce6f666bdc2`, and was not relayed because its nonce was malformed. It is kept verbatim at ev/round1-verdict.md, and its evidence is carried over under ev/.

## Evidence

- RESULT: the delta is empty. The head round 1 reviewed equals this head, so `git diff <reviewed head> <this head>` is empty (ev/delta-diff.txt). The PR head is still `ffe0b49415d25b922357c2a876b98ce6f666bdc2` and the PR is open.
- RESULT: the round-1 RESULT lines still stand on this unchanged head: a verbatim move, checks conserved (surface 117 + actuation 101 = 218 at head, the same as base 192 + 26), the freeze holds and its mutant refuses, the span homes, the ledger re-pins (sampled), closures, structure ratchet passed, no VERSION/manifest/notes touched (ev/round1-verdict.md).
- RESULT: `git merge-tree --write-tree origin/main ffe0b49415d25b922357c2a876b98ce6f666bdc2` exits 0 against the current main `1951a954a9f0` (ev/merge-tree-round2.txt).
- CI: `merge_train.py classify ffe0b49415d25b922357c2a876b98ce6f666bdc2 --pr 4040` printed only `WAIT ffe0b49415d25b922357c2a876b98ce6f666bdc2 pending: gate red: none`, from 00:34Z to 01:07Z in round 1 and from 01:57Z to 02:00Z in round 2 (ev/classify-log*.txt). The two completed `gate` jobs at this head (runs 47003715219, 47005890532) exit 1 with "FAIL run(s) [47003712229] at this head are still being judged". That is a deferral, not a verdict: CI-code run 47003712229 is still in progress, with `tests / coverage` running. `tests / nightly-status` failed in that run, but it is not among the `owed-reds` (ev/owed.txt), so no `## Red checks` answer is owed. The relay posts this verdict once `gate` is green at this head.

## Findings

- Note: the body overstates one figure. It says the moved import is "20 names, all that the surface script imported from plants". At base the surface script imported 37 names from plants. The diff removes 28 of them: 20 move to actuation and 8 unused names are dropped, and 9 stay. The behaviour is sound; only the wording is off (round 1, unchanged). Carry: dismissed: paperwork on a body merged as is, no stage changes
