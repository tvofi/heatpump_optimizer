Fix review: merge f88adbe0d2625d19536142aa1365a9d226194f51

bus-nonce: cee3f41590aeb9e9aee8d168e39f075d
pending-ci: gate

## Scope

This is a later round over the reviewed head `eba5eddf94`, the fourteenth review round on this PR. The packet's `## Review scope` reads `delta`. The delta is one commit, `f88adbe0d2`, which merges origin/main `45adde4a60` into `eba5eddf94`. `review_carry.py eba5eddf94 f88adbe0d2` prints `FRESH-REVIEW` because the merge is not the automatic one. The only way it differs from the automatic merge of its two parents is `dev/audit/config/scopes.json`, which was resolved to main's version. Every other path is identical to `git merge-tree --write-tree`'s automatic result (`ev/resolution.txt`).

The production (`custom_components/`) side of the delta is main's own code (`debugger.py`, `diagnostics.py`, `draw_range.py`, `store.py`, strings). It auto-merged with no conflict. I checked the one place it reads code this PR changed. Main's new minute trace samples `pump_arbiter.state_for(coord).last_pass` (`debugger.py:1023`). Under the fault hold, `_arbitrate` returns before `_note_pass`, so `last_pass` stays the last pass before the fault. On main, `_pump_off` already returns the same way. Each `draw_range.PassRecord` also carries its own `at` timestamp, so a held minute reads as an old pass, not a fresh one. That is not a non-obvious risk to the reviewed fault-hold behaviour, so the review is not widened. `diagnostics.py` at the head still carries this PR's `("fault_hold", ... fault_hold.diagnostics_view(c.entry))` row (line 384) inside main's restructured redaction.

## Evidence

- RESULT prior-finding: the previous verdict at `eba5eddf94` (`merge-conflict: dev/audit/config/scopes.json`) is resolved. `git diff origin/main f88adbe0d2 -- dev/audit/config/scopes.json` is empty (`ev/resolution.txt`).
- RESULT merge-tree: `git merge-tree --write-tree origin/main f88adbe0d2` rc=0 against origin/main `45adde4a60`, which is the head's second parent (`ev/merge_tree.txt`).
- RESULT check_scopes: `python3 tools/audit/check_scopes.py --repo .` in a worktree at the head gives rc=0. Every D5 seat is at or under 4500 (`s7:4484u`, `s8:2911u`, `s10:3875u`; `ev/check_scopes_head.txt`).
- RESULT body figures: the body's head paragraph quotes `s8 2893, s10 3728` at this head. I could not re-derive those numbers. At the head I measure `s8 2911`, `s10 3875`. At origin/main, with a byte-identical `scopes.json`, I measure `s8 2905`, `s10 3865`. `s7 4484` matches. Either way every seat fits the 4500 cap, so the claim that matters stands. Only the two quoted figures are stale.
- RESULT mutation: `python3 dev/audit/harnesses/r11_owner_fault_hold_mutants.py HEAD` at the head prints `BASELINE 0 failing`, `RESULT mutants=44`, `RESULT survived=0`, rc 0 (`ev/mutants_head.txt`). Every mutant text still matches the tree after main's merge, which is the failure class that blocked `39e7f7d13e` earlier.
- RESULT versions: the PR's three-dot diff does not touch `VERSION`, `manifest.json`'s version or the `RELEASE_NOTES.md` heading. Those files appear in the two-dot delta only through main's v10.1.14 stamp.
- RESULT classify: I ran `merge_train.py classify f88adbe0d2 --pr 3872` every ~60 s from 16:19 to 16:48 UTC. Every run exited 3 with `WAIT f88adbe0d2625d19536142aa1365a9d226194f51 pending: gate red: none` (`ev/classify.txt`). At the last read, `tests / closures` and `tests / mutation` were in_progress, and `budget-raise-gate` was completed with a failure. The review is complete, so I am returning `pending-ci: gate`.
- RESULT packet: `review_packet.py render` reports one refusal, `introduced-red: unreadable` (`governance / instrument-self-tests` was in_progress at render). classify decides over that signal. `carry_audit` at the head reports 5 items, all routed (`ev/review-packet.md`).
- RESULT roles: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- fix-review.md says a re-cut is owed from the fourth round, and this is the fourteenth. That decision belongs to the orchestrator.

## Red checks

- `budget-raise-gate / budget-raise-gate` (in the owed-reds set): the red is the approval gate for this PR's raise of `tests/features_frozen_budgets.json` `lines` 106526 -> 107127. Earlier rounds reviewed that raise, and its figure is main's count plus this PR's span. The red waits on the owner's approving review at the head, which follows this verdict. It is not a code defect, and no cheaper detector applies. If classify prints exit code 4 (APPROVAL-OWED) once `gate` settles, this verdict treats the head as GREEN.
