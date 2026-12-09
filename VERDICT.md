Fix review: blocked e2dbc43c718ef65877613c01f97d4ad7d60c7ca9 head-moved: dispatched e2dbc43c718ef65877613c01f97d4ad7d60c7ca9, head is db756d99bb68c55724f557cbf85311c7f995b816

bus-nonce: 353ae1510dcbadc8a47dc000647d54a3

## Block

- The pull request's live head (REST `pulls/4154 .head.sha`, ev/live-head.txt) is db756d99bb68c55724f557cbf85311c7f995b816, a `ci: merge main` commit on top of the dispatched e2dbc43c718ef65877613c01f97d4ad7d60c7ca9, pushed before this seat measured anything. `review_carry.py e2dbc43c718ef65877613c01f97d4ad7d60c7ca9 db756d99bb68c55724f557cbf85311c7f995b816` prints FRESH-REVIEW (ev/review_carry.txt): the branch's own diff 53a7d0b2..e2dbc43c718ef65877613c01f97d4ad7d60c7ca9 against 1d75d73a..db756d99bb68c55724f557cbf85311c7f995b816 differs, so no verdict at e2dbc43c718ef65877613c01f97d4ad7d60c7ca9 carries and the relay would refuse one at e2dbc43c718ef65877613c01f97d4ad7d60c7ca9. No step of fix-review.md was run at e2dbc43c718ef65877613c01f97d4ad7d60c7ca9; a re-dispatch at db756d99bb68c55724f557cbf85311c7f995b816 is owed.

## Evidence

- Own-diff comparison (ev/own-diff-delta.txt): the added and removed lines of the two own diffs are identical (`diff` over lines matching `^[+-]` exits 0); they differ only in blob indices, hunk offsets and unchanged context lines in the card string tables, from main's own new keys. This is what a re-dispatched reviewer starts from; it is not a carry, which review_carry refuses.
- `git merge-tree --write-tree origin/main db756d99bb68c55724f557cbf85311c7f995b816` exits 0: no conflict.
- review_packet.py at e2dbc43c718ef65877613c01f97d4ad7d60c7ca9 refused moved-head, required-red (`gate` concluded failure at e2dbc43c718ef65877613c01f97d4ad7d60c7ca9) and two introduced-red instrument-self-tests steps at e2dbc43c718ef65877613c01f97d4ad7d60c7ca9 (ev/packet-refusals.txt, ev/review-packet.md); none was examined, because the head they belong to is no longer the pull request's.
- Round: second (later round over the reviewed head 663a1805, delta scope), unreviewed at this head.
