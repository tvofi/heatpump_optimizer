Fix review: blocked 604a0cbefcc15928767ba5f3551fb7c403de5615 conflict: tests/guard_pins.py conflicts with origin/main ada6dbb0832765dddcf932f1d98a5ea4b2cc3b43

bus-nonce: 537f08beeda7eb3c62b82ad57e437f75

## Block

- `git merge-tree --write-tree origin/main 604a0cbefcc15928767ba5f3551fb7c403de5615` exits 1 with `CONFLICT (content): Merge conflict in tests/guard_pins.py` (stages 1/2/3 listed in ev/merge-tree.txt). This is not a claim file, so no `MERGE-CLAIM` driver applies; fix-review.md step 13: a conflict off the two claim files is the reviewer's to block. Main's side is a45046e7e9 and c5beae7e4a (legionella.py pin block and its comment split), which landed after merge base 4ef23b9b357b33eca3eb6579e20842faab287f6d; the PR's side is f21855160a (topology.py pins). The fixer must merge main, resolve `tests/guard_pins.py` keeping both pin blocks, and re-run fixer.md steps 2-8 on the new head. Steps 1-16 of fix-review.md were not run at this head because it cannot merge.

## Evidence

- RESULT merge-tree: rc=1, conflict tests/guard_pins.py; tests/mutation_survivors.json auto-merges cleanly (ev/merge-tree.txt).
- RESULT classify: `GREEN 604a0cbefcc15928767ba5f3551fb7c403de5615 pending: none red: none` (ev/classify.txt). The packet's digest shows `tests / nightly-status` failure; it is outside the required set classify reads, so it is owed no answer.
- RESULT review_packet: REFUSE head-ready (classify unreadable through GraphQL at render; the REST re-run above read GREEN) and REFUSE structure (the same conflict) (ev/review-packet.md).
- Round: first review of this PR by this seat.
