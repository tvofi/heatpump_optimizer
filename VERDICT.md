Fix review: merge fc11b95d8a4e010807256094a7d34e50d3fb2ed2

bus-nonce: 45675778b2b84ae57ac42497e200d3e7
pending-ci: gate

## Round

Re-fire. The earlier reviewer's verdict (probe/rev-4025-rev4025-, tip 95d1aee24e04) judged head 7ec536dbe84306243fe8f75f10960f41099cbf89 `merge` and was not relayed because its nonce was malformed. This review covers only `git diff 7ec536dbe8 fc11b95d8a` and whether that verdict's findings are resolved. It runs from a detached worktree at fc11b95d8a.

## Evidence

- RESULT: the delta is two commits. 4c38c88eb1 merges origin/main (7c9ffb609d) into the branch. `git show --remerge-diff 4c38c88eb1` is empty, so the merge resolved no conflict by hand (ev/remerge-diff.txt). fc11b95d8a adds one line to tools/ci/shards.py READERS: `"tools/policy/inherited_reds.json": "generic"` (ev/delta-tools.txt). Comparing the PR's own three-dot diff at the old head and at this head, the only difference is that line. Every other file in the 61-file two-dot delta comes from main.
- RESULT: the shards.py line is needed and correct. At the head, `python3 tools/ci/shards.py --self-test` prints `28 checks, 0 failed`. With the line deleted it prints `1 failed` and rc 1, so the #3902 READERS census holds it (ev/shards-head.txt, ev/shards-mutant.txt).
- RESULT: the commit message's claim checks out. The registry's one entry has check `tests / fast (3.14)` and fixed_by c987209cc7, and `git merge-base --is-ancestor c987209c fc14b732` is true, so the fix predates sharding. policy_lint matches `check` verbatim, so a shard-named red never matches the entry and stays owed. That fails closed, as the message says. `generic` matches policy_lint.mjs's own class.
- RESULT: unchanged at this head: `node tools/policy/brief_lint.mjs` rc 0; `ci_predict.py --self-test` prints `0 failed`; `policy_lint.mjs` rc 0 with `FIXTURE ok: 93 error(s) hold 280 pins across 12 check classes`. These match the body and the earlier verdict (ev/head-checks.txt). Nothing in the delta touches the code the earlier mutants M1-M11 targeted, so those results still hold.
- RESULT: merge with main: `git merge-tree --write-tree origin/main fc11b95d8a` rc 0, no conflict, with origin/main at 1951a954a9 (ev/merge-tree.txt).
- RESULT: VERSION, the manifest and RELEASE_NOTES.md are in the two-dot delta only through main's v10.1.16 stamp, which the merge brought in. The branch's own three-dot diff does not touch them, and it touches no claim file or golden fixture.
- RESULT: review_packet rc 0 (ev/review_packet.txt, ev/review-packet.md). CARRY-AUDIT: 2 routed, 0 unrouted. FIGURES: 9 resolved, 1 not verified (the machinery_ratchet figure the earlier verdict also left un-derived). Its one refusal is `required-wait` on `gate`, and it defers to classify.
- RESULT: earlier findings. The only one was the M6 redundant-clause note, already dismissed as an equivalent mutant. The delta does not touch `inheritedReds`, so the note still stands, still with nothing owed.
- CI: `merge_train.py classify fc11b95d8a --pr 4025` printed `WAIT fc11b95d8a4e010807256094a7d34e50d3fb2ed2 pending: gate red: none` on every poll from 02:00Z to 02:30Z. No red at this head; `gate` is still pending, hence the `pending-ci:` line (ev/classify.log).

## Findings

- Note: redundant-clause (carried over from the earlier verdict, unchanged): in `inheritedReds`, the head-red clause is implied by the head-carries-fix and every-commit clauses, so mutant M6 is an equivalent survivor. Carry: dismissed: equivalent mutant; the every-commit arm pins the behaviour and no defect follows
