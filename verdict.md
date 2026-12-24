Fix review: blocked ab8f1d389fc66671e114f8e900fef658d35c85c5 tests-red: one comment sentence of 66 words fails tests/doc_claims.py

This replaces my merge verdict on the same head. The change itself stands as I judged it there; this one check was missed.

`tests/doc_claims.py` runs the comment ratchet, which lets no comment gain a sentence over 40 words. The comment above `_R12SC_UNREAD` in `tests/features_plan.py` is one sentence. It has 40 words on main and at c93e03691396, and 66 words here. I counted the words by the ratchet's rule; my own runs of the check were cut by the time limit, and the config-validation seat reports it red in its run.

The fix exists: c7e4273578ee on `handoff/r12-fix-config-validation-p3` splits the comment into three sentences of 40, 18 and 14 words. It changes only that comment. Take that commit onto this branch.

- Carry: dismissed: cleared inside this pull request's next head

pending-ci: gate
