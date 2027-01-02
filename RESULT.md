Fix done: 7da4cef51c13f304f8e9eaf92367c2b31fd4b687

Code: refs/heads/handoff-wip/r13-blueprints. Body and title: BODY.md, TITLE.txt here. Merge base 4989674191b5; merges cleanly with main 054dccdb97 (no merge made).

All nine findings fixed (D4-s2-74, D17-s3-06, D17-s3-75, D17-s3-05, D12-s2-77, D4-s2-03, D4-s2-04, D4-s2-06, D6-s2-04).
Live review findings 1-15: 1-5, 7-15 answered in code or text; 6 (unset charger power counts as 11 kW) is the release line at the top of BODY.md. The night carry on the roster is the same point.

Last runs: at this head, entities.py 3534 passed, doc_claims.py 493 passed, features_surface.py 1479 passed, the R13 sections of features_actuation.py (18) and features_plan.py (8) run alone passed, mutation table 0 unpinned, structure.py clean, closure.py no-copies and selftest passed. At 19f5c554da2f, production Python unchanged since: env_drift.py --all (only the six claimed fixtures), cycle_lane.py 30 passed, archscore dS +0.0000 NULL. features_actuation.py whole (777 passed) ran at the test-move commit; ledger rows, closures.json and one blueprint description sentence moved after.
Not run at this head: features_plan.py whole and features.py whole (last whole run of features.py passed at the first head, before the sensor and price-code edits), stress.py and the card scripts (same), the real Home Assistant lanes (the reviewer ran them at earlier heads), the red history of the body lint.
prepr.sh scoped: every step it ran passed except the unticked licence box, ticked since and rechecked with policy_lint.mjs --pr-body alone.

Decisions a reviewer may want to change: charger power default 11 kW; economy return level 65 %; the receipt held by a wait, lost on a restart or reload during the wait.
Finders' harnesses: ev_cycle.py and peak_defaults.py read fields the new files do not have and were run at the base only; manual_note.py likewise fails at head on its template stub; h_findings.py F5/F6 was not read at either end; h77 and the D4-s2-74 and D6-s2-04 harnesses were not run. companion/companion.py applies their cells to either tree, except the D6 sensor probe (the sensor is unchanged).
Box note: two of this seat's rerun loops overlapped once and shared one log; the affected scripts were run again alone.
