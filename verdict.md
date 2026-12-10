Fix review: blocked 841dafdcaa84d758a677987664dc6901c9c6d99a absorb-verify: SELFTEST-ABSORB VERIFY-REFUSED 841dafdcaa84 changes 64 paths of a main merge, not tools/ci/selftest_closures.json alone

bus-nonce: 36b750fede62c0bc17f4bcee526fa119

## Block

This is the standing absorb PR (fix-review.md, P-R11-SELFTEST-ABSORB). Its head is handoff/selftest-absorb, and its three-dot diff changes only tools/ci/selftest_closures.json (+13 lines), so steps 1 to 16 reduce to one check: `selftest_absorb.py verify --repo-dir . --head <head40>`. At this head it prints:

`SELFTEST-ABSORB VERIFY-REFUSED 841dafdcaa84 changes [... 64 paths ...], not tools/ci/selftest_closures.json alone` (rc 1; the full line is in ev/verify.txt).

The head 841dafdcaa84 is a merge commit, "Merge remote-tracking branch 'origin/main' into handoff/selftest-absorb", committed 2026-12-10T08:46:50+01:00 by a person rather than the absorb job. Its first parent is the job's absorb commit 1ff5dc915061. `verify` diffs `<head>^..<head>`, which reads main's own newer changes as part of the PR. Below this head, `verify --head 1ff5dc915061` cannot regenerate from this seat: `SELFTEST-ABSORB UNREADABLE no selftest-closures artifact in run(s) 48432464983`, because the agent proxy refused productionresultssa0.blob.core.windows.net (HTTP 403). The VERIFIED line is therefore unavailable at both commits. Under the role's rule a line other than VERIFIED is a block, and this one does not say the table is wrong.

How to clear it: the next `selftest_absorb.py beat` re-cuts the standing head onto origin/main's tip (`push`: `checkout -B handoff/selftest-absorb <tip>`, then commit the table). The current head's parent is not the tip, so the job's `unchanged` short-circuit does not apply. That re-cut gives a single-parent head that `verify` can read, and it should be re-dispatched.

## Findings

- Instrument gap: `selftest_absorb.py verify` refuses every git-resolved main merge on the standing head, because it reads `head^..head`. Step 12 (C4) says a main merge carries a verdict, and both commits here are clean: the head tree 27be31067d9d equals `merge-tree --write-tree 1ff5dc915061 12c3eaaad88b`. Merging main into this standing ref by hand therefore makes the PR unreviewable until the next beat re-cuts it. Carry: dismissed: next beat re-cuts the head
- The absorb PR cannot be verified from a cloud seat, because the selftest-closures artifact download is blocked by the proxy (productionresultssa0.blob.core.windows.net 403). Even a single-parent head re-dispatched to a cloud reviewer will print UNREADABLE, not VERIFIED, so it needs a seat with artifact access. Carry: dismissed: dispatch routing, not a code defect

## Evidence

- RESULT: verify at 841dafdcaa84 -> VERIFY-REFUSED (not the table alone; head is a main merge). ev/verify.txt
- RESULT: verify at 1ff5dc915061 -> VERIFY-REFUSED, regeneration UNREADABLE (artifact host refused by the proxy). ev/verify.txt
- RESULT: `git merge-tree --write-tree origin/main 841dafdcaa84` exits 0, so there is no conflict. The head tree equals the merge-tree of the absorb commit with 12c3eaaad88b. ev/head_shape.txt
- RESULT: three-dot diff: tools/ci/selftest_closures.json only, 13 insertions. That is 13 reads added to 10 steps, as the absorb commit message says (counted from the hunks: tools/plan/group_costs.py in 4 steps, tools/audit/seat/gh_calls.py in 4, gh_read/ledger/merge_train/roster_sync in 1, survivor_triage/topology.py in 1). ev/head_shape.txt
- RESULT: role files unchanged between the merge base and origin/main (diff of dev/governance/roles/ is empty).
- CI: `merge_train.py classify 841dafdcaa84 --pr 4214` printed `WAIT ... pending: gate red: none` (rc 3) at review. The block does not depend on CI. ev/classify.log
- review_packet head-ready signal: classify was unreadable through GraphQL, and the direct classify read WAIT.
- This is round 1 for this head.
