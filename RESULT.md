Fix done: e5a548d3ad7f70d02bdcab77b66fb834d44e9a31

Head on handoff-wip/r13-derived-done-3 (on 833d27396e; origin/main does not conflict, so not merged again). No pull request.

## Change
- `tools/audit/seat/roster_lib.py` `_unsettled`: a copy is a carry whose text, marks aside, equals the moved text or ends in ": " and it. An implemented copy settles; otherwise every copy must be settled.
- Six self-test rows: wrapped form, an id that begins another, a carry that only cites, an ending with no colon, pending beside dismissed, pending beside implemented.
- `instruments/roster_lib.py.md` names the accepted form. BODY.md updated; TITLE.txt unchanged.

## Other readers of carries (same question: is this carry a copy of that text)
- `plan_audit.py` `reduced_roster`: calls `_unsettled`, repaired with it.
- `roster_edit.py` `_carry_index`: containment picks the entry a user names, refuses an ambiguous one. Different question.
- `roster_edit.py` `added_texts`, `op_append_carry`; `roster_lib.py` `pending_carries`; `tools/audit/carry_audit.py` `roster_drift`: whole-entry equality (added, kept, grandfathered). Different question.
- `carry_audit.py` `landed`: finding id as a whole token. `carry_fold.py`, `review_carry.py`: compare no carry texts.

## Measured
- Review's ev/attack.py: 0 wrong readings.
- Rows red without their condition (5 mutants, each fails roster_lib --self-test): containment 3 rows, no ": " boundary 1, equality only 2, implemented copy not settling 1, any copy settling 1.
- Live rosters r12 (4600f0adf5, 234 groups) and r13 (49df82287f, 60 groups): no group reads differently from 833d27396e, as read or with the rule forced. ev/live_case.py: the source now reads carries-open.
- Self-tests of the 13 touched tools (roster_lib 194 checks, 0 failed), structure.py, policy_lint, policy_lint --budgets, brief_lint: pass.
- Scoped gate: MODE: SCOPED, 6 scripts run, 39 scoped out, rc 0.
- prepr.sh scoped with the body: rc 0; code and closures steps skipped, red history not read in this box. One advisory WARN: mutation rule C, 15 of 15 LINE_REVERT sites have no result named in the body.

## Notes of the review
Only the accepted-form limit was repaired (a line of the instrument page). The note on `implemented` at a destination needing no sha check is left: only a hand-written mark reaches it. D5 s2 scope was not refused, so scopes.json is untouched.
