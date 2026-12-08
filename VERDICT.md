Fix review: blocked 34959205ec0532bb399efc0394eca316b9dd1efa carry-missing: own-group: Carry 0 routes fix (2), the churn_guard back-off, to R11-CI-RATE-BUDGET, this PR's own group, naming neither fixer.md exception; unchanged since 69535197

bus-nonce: 3b0ef66f9d8635b5cb4768054c4f8a0a

Round: 2 (delta from 69535197f945a5fb28bf78d3250e526da68c86f8; scope: git diff 69535197..34959205, self-test lines only in tools/audit/seat/cloud_dispatch.py and tools/audit/seat/gh_read.py; no custom_components/ change, so the scope does not widen).

## Block

- carry-missing: own-group (round 1's second block, unresolved). The delta adds only self-test checks. The body's `## Forward-carry` Carry 0 still routes (2) as `Carry: R11-CI-RATE-BUDGET`. The roster group on origin/handoff/audit-r11-roster still holds it in `carry`, with `resume.stage: in-progress`, pr 4177. PR 4127 is still OPEN, and `tools/audit/seat/churn_guard.py` is not on origin/main. The PR's comments hold no orchestrator or owner split ruling: the only comment is round 1's verdict. To resolve: build (2) in this PR once 4127 merges, or get a split ruling and name it in the carry. Carry: R11-CI-RATE-BUDGET

## Resolved from round 1

- mutation-vacuous, all six: I ran each named mutant with mutant_run.py at 34959205 (ev/reviewer-mutants.txt, ev/mutants.json). NULL reported `SURVIVED NULL`, and `KILLED` came back for mint_flag, record_ignored, go_oldest, fnf_none, label_default and rw_last_status. The command runs both self-tests, `cloud_dispatch.py --self-test` and `gh_read.self_test()`. Each spec is round 1's description re-spelled: rw_last_status is `if m:` -> `if m and status is None:`.

## Findings

- Follow-up (round 1, still open): `gh_read.refusal_wait` has no production caller in this head. It stays that way until (2) lands, which the block above settles. Carry: R11-CI-RATE-BUDGET
- Host note: on this macOS host, `cloud_dispatch.py --self-test` raises CalledProcessError at the head, and at round 1's head too. The cause is that its design-ref case pair (`design/R10-BIG`, `design/r10-big`) cannot coexist as loose refs on a case-insensitive filesystem. `init.defaultRefFormat=reftable` does not cure it. A case-sensitive APFS TMPDIR does: `252 checks, 0 failed`. The cause predates this delta, and CI on Linux is green. Carry: dismissed: host filesystem, not this PR's code; a later seat on macOS sets TMPDIR to a case-sensitive volume

## Evidence

- Head: 34959205ec0532bb399efc0394eca316b9dd1efa (ev/HEAD.txt), which equals the PR's live headRefOid (ev/body.txt). Merge base 578ebe43c3. `dev/governance/roles/` has no drift between the merge base and origin/main (ev/roles-drift.txt, empty).
- RESULT self-tests at the head, with TMPDIR on a case-sensitive volume: `cloud_dispatch self-test: 252 checks, 0 failed` (round 1: 247, so 5 new) and `gh_read self-test: 181 checks, 0 failed` (round 1: 180, so 1 new).
- RESULT mutants: NULL survived, and 6 of 6 named mutants were killed (ev/reviewer-mutants.txt).
- RESULT diff arm: not run in full here. `mutant_run.py --diff 578ebe43c3...HEAD --list` draws 231 mutants (ev/diff-arm-list.txt), and the delta 69535197...HEAD draws 37, every one on a self-test line. One self-test pass costs about 370 s on this host, which puts the full arm at about 24 h. Per fix-review.md step 11 I cite CI's heavy run instead: `tests / mutation` is success at this head. The body's own diff arm lists two production survivors, answered under `## Unpinned sites`: TRAIN_RESERVE_CALLS CONST_SWAP, whose equivalence round 1 re-derived, and `pace_hold`'s trailing `return None` RETURN_DEL.
- CI (ev/check-runs.txt, 54 runs): no failure. `gate`, `tests / fast` (3 shards), `tests / closures` and `tests / mutation` are success; the rest are success or skipped.
- Merge: `git merge-tree --write-tree origin/main HEAD` exits 0 (ev/merge-tree.txt).
- The delta does not touch VERSION, the manifest or RELEASE_NOTES.md (ev/delta.diff).
- Review packet: `review_packet.py render --pr 4177 --head 34959205... --reviewed-head 69535197...` prints `UNAVAILABLE: cannot run node` on this host. I read the delta, two files of test-only lines, directly (ev/delta.diff), and re-read live checks above.
