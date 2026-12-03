Fix review: blocked 0ae7e4cd326a043a635a9b3941d7af187659a732 head-moved: measured 0ae7e4cd326a043a635a9b3941d7af187659a732, head is b884186fa2da1626bedabcf02122a3b4f8675ad8

bus-nonce: 9ef20a04c87f02d9303b1581bd8a30c7

## Block

The pull request's head was force-pushed from the dispatched head 0ae7e4cd326a043a635a9b3941d7af187659a732 to b884186fa2da1626bedabcf02122a3b4f8675ad8 while this seat was being set up. b884186fa is not a descendant of 0ae7e4cd3. The PR's own three-dot diff changed: 14 files became 15, because `dev/programme/delivery/4055.md` was added and the delivery rows were rewritten (ev/own-diff-delta.txt). `review_carry.py 0ae7e4cd326a043a635a9b3941d7af187659a732 b884186fa2da1626bedabcf02122a3b4f8675ad8` prints `FRESH-REVIEW` (its reason: a force-push; 2 of 2 branch-only commits carry code). Under fix-review.md step 12, a head whose own diff moved is `head-moved`. A review of the live head needs a fresh dispatch at b884186fa2da1626bedabcf02122a3b4f8675ad8.

## Evidence

- review_packet at the dispatched head refused: moved-head, head-note, red-unanswered (`gate` cancelled), and required-red. The classify behind required-red was unreadable (rc 2), because `governance / instrument-self-tests` was cancelled (ev/review-packet.refusals).
- At the dispatched head, `gate`, `sweep-self` and `governance / instrument-self-tests` concluded cancelled. That is consistent with a superseding push.
- This seat measured no figure at 0ae7e4cd326a043a635a9b3941d7af187659a732: no mutants, no figure re-derived, no CI wait. Nothing carries to b884186fa2da1626bedabcf02122a3b4f8675ad8.
