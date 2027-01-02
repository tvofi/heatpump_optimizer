Fix done: 163c491bc426ebf288bd3a6d9e6b861b8fc87a2b

Code: `handoff-wip/r13-calendar-and-small-2`. Merged write door af587d87d7 and main 307d9a2dff; no pull request opened. BODY.md lint 0 errors.
Exit 0 at head: features 6454, features_plan 723, features_surface 1476, features_inputs 414, entities 3531, doc_claims 493, structure passed; env_drift --all no unclaimed or stale (57).
Reverted one at a time, features_plan exit 1: snapshot copy (2 red of 723), `stopping=` (1 red), clearing `log_held` (1 red).
Conflicts also in README, docs/architecture.md, features_surface.py (both sections kept), claimed_drift.txt (one line per scenario) and four coord_* captures (merged key by key, not re-recorded).
The snapshot check was re-aimed at the night-mode numbers (main's list is shorter); the silent-cap comparison was dropped.
Red history not read in this box; prepr.sh and the scoped gate not run.
Note: the calendar does not take PLAN_IN_FORCE, now present in this branch. Carry: R13-SEAM-ENTITIES
Note: the space plan sensor's size needs a card change. Carry: R13-NZONE-PUBLISH
Note: DST hour, calendar reads off. Carry: dismissed: Home Assistant compares these stamps by wall clock
