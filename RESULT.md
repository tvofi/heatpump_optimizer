Fix done: 94c26a12f483601548fd569f0e57822ca9e401bb
R13-SETTINGS-TABLE, job d. Head on refs/heads/handoff-wip/r13-settings-table, fast-forward from 8864de170f, origin/main 463533c559 merged (one import conflict in comfort_learning.py).

1. const_modules_over_50 is 4 of 4, no raise. 145 field defaults are read from the table; the keep-list is `setting_ranges.WIRING` beside `READ_BY`. All 244 defaults and 114 kept keys equal the base, name by name. Four rows recorded as improved.
2. Two action cases (data 60 / options 48 refused; data 50 / options 60 taken); both red with the order swapped.
3. One check records step, range, unit and "required" per number field; one plant of each is red alone.
4. BODY.md: the savings back-fill line, the head, the budget section gone.
5. Exit 0 on the head: features_surface 1466, config_flow_steps 1448, setup_check 399, structure passed, typing_ruler 15, doc_claims 494, entities 3527, features 6456, mutation table `--scope changed --max 0` passed, golden drift 57 scenarios with no unclaimed drift.

Notes
- The check of point 3 pins recorded figures: a box field draws step "any", so a table-to-form comparison cannot see a coarser step. A deliberate change to a field now edits that record too. dismissed: intended cost of the check
- prepr.sh, the whole scoped gate and check scopes (3f10) were not run; no scopes.json edit was made. dismissed: not ordered by this job
- The clone was shallow, which failed one policy-lint arm of entities.py; it passes on the full history. dismissed: box environment only
- The comms heartbeat loop reached its time limit late in the run; the wait script kept beating. dismissed: liveness only, no result affected
