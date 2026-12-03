Fix review: merge 08ea2f7480c9572564324ce0c0241df91cd7c6c5

bus-nonce: b611f942633c521c3161f848ffd97b06

## Evidence

Re-fire of the round-1 review, whose verdict (probe/rev-4038-rev4038-, tip b6313e06d230) could not be relayed because its nonce was malformed. That verdict reviewed this same head, 08ea2f7480c9572564324ce0c0241df91cd7c6c5.

- RESULT delta: `git diff 08ea2f74 08ea2f74` is empty, because the reviewed head is unchanged (ev/rereview.txt). The prior verdict's mutation proof, null control (`ALL 396 GUARD PIN CHECKS PASSED` at the head, 387 at 7c9ffb60), figures (1098 of 8742 unpinned, 1115 at base) and triage-row checks therefore still apply as recorded. They are copied as ev/prior_mutants_by_hand.txt and ev/prior_nightly_survivors.txt.
- RESULT prior findings: the prior verdict carried no findings and no blocks, so none is left to resolve. Its only open item was `pending-ci: gate`, which is now settled (see the CI line).
- RESULT merge: `git merge-tree --write-tree origin/main 08ea2f74` exits 0 at origin/main 1951a954 (ev/rereview.txt).
- RESULT packet: `review_packet.py render --pr 4038 --head 08ea2f74` wrote ev/review-packet.md: `FIGURES: 4 resolved, 0 not verified, 0 refused`. Its gate digest showed the two earlier red gate suites (00:00 and 00:31 UTC). The latest gate suite (01:50 UTC) is green, and classify decides.
- RESULT CI: `merge_train.py classify 08ea2f74 --pr 4038` printed WAIT (pending: gate) from 01:58 UTC and then `GREEN 08ea2f7480c9572564324ce0c0241df91cd7c6c5 pending: none red: none` (exit 0) (ev/classify.log).
