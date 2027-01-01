# R13-NZONE-PUBLISH state

Branch: handoff-wip/r13-nzone-publish-wip (main merged at 4989674191b5).

Done: feature and tests; sensor attributes written once; zone readings kept by the learner;
structure budgets recorded (gains only); tests/structure.py, closure.py no-copies and doc_claims.py
green before the last two commits; finder probe zone_group_box_position_is_refused 1 on main, 0 at
head; null control over 12 house kinds with a frozen clock (only the two zone-group houses differ, by
zones and zone_forecast); archscore dS +0.0000.

Next: scoped gate and `mutation_table.py --scope changed --pin-killed` then `--max 0` on the head;
BODY.md, TITLE.txt; push the branch.

Ruled out: the `(config,) * len(groups)` fallback in zones_published (two false hub_solve_writes);
separate rooms helpers for the zone readings (coord_footprint +4).
