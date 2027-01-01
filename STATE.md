# R13-NUMBER-DOOR, state

Code: refs/heads/handoff-wip/r13-number-door-wip.

Done
- const.py: `typed_number` also refuses what is not finite; new `typed_int`, `finite_floats` (moved from drift.py), `stored_count` (the rule of `_storable_sample_count`).
- 156 hand-written number reads in the package became 32, each of those listed with a reason.
- tests/finite_boundary.py: the census of every spelling (`_is_hand_read`) and `_number_door_arm`, 36 places with their own answer to an unreadable number; red at main, green here.
- D10-s3-01: four entry fields typed; tests/doc_claims.py reads class fields too.
- tests/tariff behaviour kept: an unreadable window sum reads 0 and its count stands.

Next
- the scoped scripts on the head, structure, archscore, goldens against main (null control), closures, mutation pins, body.

Ruled out
- accuracy.py's lead tables are written as R13-LEARNER-LAWS splits them (`_stored_leads`, `_stored_pending`): on the merge keep these bodies inside its lines.
- replay_doc.py keeps its own reads: the export loads that file alone.
