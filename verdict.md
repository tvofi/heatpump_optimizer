Fix review: merge eb3ab821b71cf4dd194a82c9d7a3e45ef57800ec

bus-nonce: f6e44e66d0bab2a1490a96f95c9d4622
pending-ci: gate

## Findings

none

## Evidence

- RESULT round: round 4 at this PR, reviewing the delta over the reviewed head 730c8dffcf9d581cef73700e76c9973d33cac376 (fix-review.md step 12). The previous verdict (blocked ci-unread at 730c8dff) had no findings. It owed only a main merge and a CI run at the new head, and this head has both.
- RESULT delta: `review_carry.py 730c8dffc eb3ab821b` prints FRESH-REVIEW because 6c9cae290f is a hand merge (ev/review_carry.txt). The delta is three merge commits. 8c5d6e9542 (main 12c3eaa) and eb3ab821b7 equal `git merge-tree --write-tree` of their parents. 6c9cae290f (main 6ece58f66e) differs from its automatic merge only in docs/automations.md, at the one conflicted hunk (ev/resolutions_vs_mergetree.txt).
- RESULT resolution: docs/automations.md takes main's (#4067) Notifications line, which names `saving_wood_cost`, and this PR's wood-window line, which names the **Heating system and heat storage** page. Both lines checked at the head. blueprints/automation/notifications.yaml:124-127 branches on `data.saving_wood_cost == 'estimated'` and then on `saving_includes_wood`, with the "price or the sensors that estimate it are missing" text. en.json puts `wood_lighting_lead_minutes` at options/step/building/sections/wood, and that step's title is "Heating system and heat storage". This matches the body's `## Head` account.
- RESULT scope: the PR's three-dot diff has no custom_components/, www/, VERSION, manifest or RELEASE_NOTES path (ev/pr_files.txt). The review does not widen, no `--kernels` run is owed, and no D12 row applies.
- RESULT checks at the head (detached worktree at eb3ab821): `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` prints `ALL 470 checks PASSED` rc 0 (ev/doc_claims.txt). `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED` rc 0 (ev/structure.txt). `PYTHONPATH=tests/hastub python3 tests/entities.py` prints `ALL 2940 ENTITY CHECKS PASSED` rc 0 (ev/entities.txt). The body quotes all three figures.
- RESULT vacuous-probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT merge: `git merge-tree --write-tree origin/main eb3ab821` exits 0 with origin/main at 6ece58f66e (ev/merge_tree.txt). The head already contains main's tip.
- RESULT ci: `merge_train.py classify eb3ab821b71cf4dd194a82c9d7a3e45ef57800ec --pr 4164` printed `WAIT eb3ab821b71cf4dd194a82c9d7a3e45ef57800ec pending: gate red: none` on every poll from 09:56 to 10:28 UTC (ev/classify.txt). The head's runs `CI code` 48518386911 and `CI edit` 48518384099 were still queued at 10:29 UTC. The review is otherwise complete, so this verdict carries `pending-ci: gate` for the relay. No red has been read at this head, so no owed-red answer is due yet.
- Note: review_packet refused `head-ready` only because its classify read goes through GraphQL, which returns HTTP 403 in this cloud seat. I ran classify directly. The dispatch NOTE (CMD 1) named head 8c5d6e95, but the live PR head over REST was eb3ab821, the head this brief names, and I reviewed that head.
