Fix review: blocked 730c8dffcf9d581cef73700e76c9973d33cac376 introduced-red: governance / instrument-self-tests is red at the head with two INTRODUCED steps; both reproduce identically at origin/main 2c2d7a2, so the cause comes in through the main merge, not this PR's diff

bus-nonce: 77c469d6c9076d108ea76f0c356634ac

## Block

- `merge_train.py classify 730c8dffcf9d581cef73700e76c9973d33cac376 --pr 4164` exits 1: `RED 730c8dffcf9d581cef73700e76c9973d33cac376 pending: gate red: none introduced: 2`. The two INTRODUCED steps are "Show a planted owner-only canary reaching no public path of the audit pipeline" and "Show the self-tests outside tools/audit/seat/ refusing their own fixtures" (ev/classify.txt). Under fix-review.md step 11, classify's INTRODUCED is the block of the instrument-self-tests rule. Card C8 also refuses a merge verdict on a red head.
- Cause, re-derived from job 148742854189 and local runs. `dev/audit/harnesses/owner_only_channel.py` prints `OWNER-ONLY CHANNEL BROKEN: SCOPES null: the planned shape ... passes check_scopes` (arms=48 failed=1). `tools/audit/check_scopes.py --self-test --repo .` prints `FAIL D1`, `FAIL D2` (unowned custom_components cells) and `SELF-TEST FAILED`. Both commands, run in a detached worktree at current origin/main 2c2d7a2dc317927abbe5e605516b101bfb0b6943, print the same lines and the same FAIL set (ev/selftests_head_vs_main.txt, ev/check_scopes_selftest_head.txt, ev/check_scopes_selftest_main.txt). The PR's own diff, `git diff $(git merge-base origin/main HEAD)...HEAD`, touches no scopes, harness or tools/audit file (ev/pr_files.txt). classify reads INTRODUCED because main's own runs of this job were cancelled, at 2c2d7a2 and at the merged 84b68dc9 alike, so it has no main red to subtract (ev/main_selftests.txt).
- What clears it: main's instrument-self-tests lane repaired (D1/D2 cell ownership in scopes / check_scopes), then this branch re-merges main. No change to this PR's own code is owed. Everything else in the delta review below passed.

## Findings

none

## Evidence

- RESULT round: a later round (round 2) over the reviewed head e16d1d6c0badb0c2a4bf727a40efb5cc4ba6f146, whose verdict was `merge` with no findings. Scope is the delta (packet `## Review scope: delta`).
- RESULT delta: `review_carry.py e16d1d6c0 730c8dffc` prints FRESH-REVIEW. b150c1cfb7 is a hand merge of origin/main 84b68dc994 into e16d1d6c0b, and 730c8dffc's tree equals b150c1cfb7's (`git diff --stat` is empty). The only difference between `git merge-tree --write-tree e16d1d6c0b 84b68dc994` (one conflict, docs/configuration.md; the ledgermerge driver resolved tests/closures.json and the D6 claims.md/json) and b150c1cfb7 is one line of docs/configuration.md. That line keeps main's label *Floor or radiator loop return temperature sensor* and this PR's "**Sensors and entities** page". Both strings are the head's en.json label and step title, and the body's resolution account matches. No custom_components/ or www/ path is in the PR's diff, so the review does not widen, no `--kernels` run is owed and no D12 row applies.
- RESULT checks at the head (detached worktree): `tests/doc_claims.py` printed `ALL 470 checks PASSED`. Disclosure: the process then hit my 220 s timeout before it exited (rc 124), so the pass line is read from the output, not from an exit code. `tests/structure.py` printed `STRUCTURE RATCHET PASSED` (rc 0).
- RESULT vacuous-probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT version: VERSION, manifest.json and RELEASE_NOTES.md are untouched three-dot.
- RESULT merge: `git merge-tree --write-tree origin/main 730c8dffcf9d581cef73700e76c9973d33cac376` rc=0 (ev/merge_tree.txt).
- RESULT owed-reds: `tests / nightly-status` is red. It is not in the owed-reds set, so it is owed no answer.
- Note: review_packet refused `head-ready` only because its classify read uses GraphQL, which returns 403 in this seat. classify run directly worked.
