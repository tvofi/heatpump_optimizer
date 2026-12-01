Fix review: blocked eba5eddf946d129826d6920d6763b069d0a0b26d merge-conflict: dev/audit/config/scopes.json conflicts with origin/main 43d7276b5b, which already moved tests/g* and tools/policy/** from D5 s8 to s10

bus-nonce: c2942203718f85824ef0299fa6f28e29

## Block

`git merge-tree --write-tree origin/main eba5eddf94` exits 1 with a content conflict in `dev/audit/config/scopes.json` (stages 1/2/3: `d0ffc4d717`, `02f12b8db2`, `fa76912b98`). This is not a claim file, so no `MERGE-CLAIM:` marker applies; the conflict is a measurement, not GitHub's `dirty` field (fix-review.md step 13). `tests/closures.json` resolved (`LEDGER-MERGE: resolved`); every other path auto-merged.

The cause: since the merge base `aa8f3a2fe3`, main landed `d9a364219b` (tests/g* s8 -> s10) and `a20ca56b80` (tools/policy/** s8 -> s10). The head's own re-cut (`eba5eddf94`, tests/g* s8 -> s10) edits the same lines of the `s8` and `s10` file lists. Main's side is a superset of the head's re-cut, and `max_units` is 4500 on both sides, so the resolution is to take main's `scopes.json`. That takes a merge of main into the branch and a new round.

## Scope

Round over the reviewed head `d2f8c28c37` (packet: `## Review scope: delta`). The delta is one commit, `eba5eddf94`, and it changes only `dev/audit/config/scopes.json`. That is an instrument config delta, so the review is not widened (fix-review.md step 12). The previous verdict's one finding (`metric-gamed`: D5 `ledger.max_units` 4500 -> 4513 not earned) is resolved at this head: the cap is back to 4500, and the seat that was over it (s8) is re-cut as that verdict said it should be.

## Evidence

- RESULT merge-tree: rc=1, CONFLICT (content) in `dev/audit/config/scopes.json` against origin/main `43d7276b5b` (`ev/merge_tree.txt`). Main's commits on that file since the merge base and their diff are in `ev/main_scopes_diff.txt`.
- RESULT prior-finding: at the head, `ledger.max_units` is 4500 (`ev/delta.diff`). `python3 tools/audit/check_scopes.py --repo .` in a worktree at the head gives rc=0 with D5 `s7:4484u`, `s8:4016u`, `s10:2605u`, and every D5 seat is at or under 4500 (`ev/check_scopes_head.txt`). Those match the commit message's figures.
- RESULT review-packet: `review_packet.py render` reports two refusals (`ev/review-packet.md`). `structure`: the head does not merge cleanly with origin/main, which is the same conflict. `introduced-red`: unreadable, because `governance / instrument-self-tests` was still in_progress when the packet was rendered.
- RESULT classify: `merge_train.py classify eba5eddf94 --pr 3872` exits 3, printing `WAIT ... pending: gate red: none` (`ev/classify.txt`). I did not wait for CI: the conflict blocks whatever CI reports, and a new head is owed.
- RESULT roles: the role contract was rendered from origin/main (`role_pack.py render fix-review`), so it is current.
- This is the thirteenth review round on this PR. fix-review.md says a re-cut is owed from the fourth round. That is the orchestrator's call.
