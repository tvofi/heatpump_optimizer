Fix done: a54fecf47e15

# R13 away time: the card's Away return field

Branch handoff-wip/r13-away-time, head a54fecf47e15, base c30f79a4c502. BODY.md and NOTES.md beside this file.
- Reproduced first: both new checks of tests/card.mjs red on the base's card, green at the head.
- The integration's `set_away` action is right; it does not have the fault.
- card.mjs green, card_drift identical (no claim), structure ratchet passed.
- card_browser: one red at base and head alike on this server (a Norwegian process-view label against the viewBox, fonts downloaded from the distribution); all else passes.
Closes #5803. Title in TITLE.txt. prepr.sh (scoped, body) rc=0 at this head; plan_view, card.mjs, card_drift, structure, arch_score_head, class_ratchet, deployment_shape, doc_claims and features_surface green.
The three scripts that ended red here, none on a check the diff reaches:
- entities, 1 of 3533: the release ZIP build check; this server has no `zip` binary.
- features, 1 of 6456: "a worker that dies mid-reply" read a truncated pickle as unavailable, at server load near 80.
- harness_headers, 12 of 123: all one harness, round4/D7/sysid_estimator_frontier.py, over its 900 s wall limit at that load.
Not rerun on an idle server or on the base; CI decides.
