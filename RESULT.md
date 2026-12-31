Fix done: 833d27396eb713b803448108866c86cc6896e8f7

Branch: refs/heads/handoff-wip/r13-derived-done-2 (fast-forward from bbe40a7bbf). BODY.md and TITLE.txt beside this file. No pull request.

## Done
1. `roster_lib.py`: `_held` is now `_unsettled`, which returns why a moved carry is not settled, by the owner's rule, through every step of a chain; a circle is refused; the refusal names the carry index and the group. Rows for every case in the brief, plus refused, carries-open, blank dismissal and missing text. Each condition removed alone reds a row.
2. `mark-carry` could not replace a `[moved: ...]` mark; it now lets one be followed by a move to another group that can receive, old mark kept. Rows added, one of them for a move after an implemented mark (without it the same-kind condition was unpinned). The "To repair" list names the pending-at-a-finished-group case and its commands.
3. The `plan_audit.py` row pins its condition again under the new rule (`{g["group"]}` replaced by `set()` fails exactly that row), so nothing was changed there beyond the call to `_unsettled`.
4. Live rosters, read only, previous head 28f429e4ae against this head: **no group changes its reading, by name: none.** Round 13 (handoff/audit-r13-roster 49df82287f): 60 groups, 52 not started, 7 in progress, 1 in review, so no merged group to judge. Round 12 (handoff/audit-r12-roster 4600f0adf5): 234 groups, before round 13, read as written. Hypothetically forcing the rule onto round 12 also gives 0 done/open differences between the two heads (26 groups differ only in the first reason printed).
5. Merged origin/main 718a1296a7, no conflict. Self-tests of the branch's 13 touched tools, structure, policy_lint, policy_lint --budgets, brief_lint: pass. Gate: MODE SCOPED, rc 0. prepr.sh with BODY.md: rc 0, code and closures steps skipped; red history not read here. Path scan of the branch diff: 0.

## Worth knowing
- An `implemented` mark at the destination settles the source as the rule says; whether its sha proves anything is judged at the destination, which reads open itself if it does not (rosters from round 13).
- The destination's carry is found by substring of the carry text, as before; a longer carry containing the text, now marked implemented or dismissed, also settles it.
- Not run: beat_jobs' own mutants, the plants of `r10_roster_ops_mutants.py`.
