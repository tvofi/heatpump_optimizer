Fix review: blocked 8c5d6e954213f4910b467aa8dfd9b31c2031905a merge-conflict: docs/automations.md conflicts with origin/main 6ece58f66e, not a claim file; merge main and resolve it by hand

bus-nonce: 8964f18854440b8897ea9724dda7d769

## Block

- `git merge-tree --write-tree origin/main 8c5d6e954213f4910b467aa8dfd9b31c2031905a` exits 1 with `CONFLICT (content): Merge conflict in docs/automations.md` at origin/main 6ece58f66ebfe19fca2fc3d76ff3616821c59c79 (ev/merge_tree.txt). No MERGE-CLAIM marker is printed, because this is not one of the two claim files. Under fix-review.md step 13 a conflict outside the claim files belongs to this review, so it blocks.
- The conflict is one hunk, in the blueprint list: the Notifications and wood-cheaper-window bullets. Main's c5652137bb and 2e85a0ab74 rewrote the Notifications bullet's receipt sentence to say firewood's estimated cost is subtracted (`saving_wood_cost`) or not counted (`saving_includes_wood`). This PR replaced "the wood page's lead time" with "the lead time set on the **Heating system and heat storage** page". A correct resolution keeps both: main's `saving_wood_cost`/`saving_includes_wood` sentence and this PR's page name. Then run `tests/doc_claims.py` on the merged tree, because it pins docs strings.
- The resolved merge commit is a new head, and its review is that merge's delta (step 12).

## Findings

none

## Evidence

- RESULT round: round 4 at this PR (merge at e16d1d6c0b, blocked introduced-red and blocked ci-unread at 730c8dffc, and this round). This head 8c5d6e95 is a clean merge of origin/main 12c3eaaad8 into 730c8dffc. `review_carry.py 730c8dffc 8c5d6e954213f4910b467aa8dfd9b31c2031905a` prints CARRY (ev/review_carry.txt). The verdict at 730c8dffc was a block, and a block does not carry, so this round reviews the delta. The delta contains no conflict resolution and only main's own commits. The previous block (ci-unread / instrument-self-tests) was cleared by re-merging main, as that verdict asked. From the fourth round a re-cut is owed (fix-review.md). This round's block is caused by main moving, not by the PR's code.
- RESULT scope: the three-dot diff has no custom_components/, www/, VERSION or RELEASE_NOTES.md path (ev/pr_files.txt). So the review does not widen, no `--kernels` run is owed, no D12 row applies, and the version is untouched.
- RESULT checks at the head (detached worktree): `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` prints `ALL 470 checks PASSED` (ev/doc_claims.txt).
- RESULT vacuous-probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT CI: `merge_train.py classify 8c5d6e954213f4910b467aa8dfd9b31c2031905a --pr 4164` exits 3 (WAIT, `pending: gate red: none`) on both runs (ev/classify.txt). I did not wait longer because the conflict decides this verdict and any resolution moves the head.
- Note: review_packet refused `head-ready` only because its classify read uses GraphQL, which returns 403 in this cloud seat. I ran classify directly. Its `structure` refusal is this same merge conflict.
