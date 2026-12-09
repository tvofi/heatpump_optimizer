Fix review: merge e16d1d6c0badb0c2a4bf727a40efb5cc4ba6f146

bus-nonce: fc7cbaa73649d4c9dc14dc123109d5a5

## Findings

none

## Evidence

- RESULT head-reviewed: e16d1d6c0badb0c2a4bf727a40efb5cc4ba6f146 (ev/HEAD.txt). It merges f1d37e4639, and the two trees are identical. This round reviews the delta over 68ba01adff, as the packet's `## Review scope: delta` line sets.
- RESULT delta: `git diff 68ba01adff e16d1d6c0b` changes one line of dev/audit/harnesses/r11_seam_docs/mutants.py. That line is the M5 anchor pair, now `if len(_WORDS.findall(para)) >= 12:` to `>= 1200:`. This is exactly the repair the previous block named. No production file changes, so the review does not widen (fix-review.md step 12).
- RESULT previous finding resolved: the committed driver, run from a clean detached worktree at this head, exits 0 and runs M0 to M9 (ev/mutants.txt). M0, the comment-edit null, SURVIVED. M1 to M9 are all KILLED. M5 is killed by the dup_paragraph null control: with the word floor raised to 1200, no paragraph qualifies, so the planted duplicate goes unreported. That is the reason the body states. The worktree is clean afterwards.
- RESULT body figures: the body's `## Head` names f1d37e4639 and e16d1d6c0b. Its mutation list (M0 null survives, M1 to M9 killed, with the M5 entry) matches the driver output at this head.
- RESULT ci: `merge_train.py classify e16d1d6c0badb0c2a4bf727a40efb5cc4ba6f146 --pr 4164` printed `GREEN e16d1d6c0badb0c2a4bf727a40efb5cc4ba6f146 pending: none red: none` (rc 0, ev/classify.txt). The packet's digest shows `tests / nightly-status` failing. That check is not in the `owed-reds` set and classify does not count it, so it is owed no answer and does not block.
- RESULT merge: `git merge-tree --write-tree origin/main e16d1d6c0b` exits 0 (ev/merge_tree.txt).
- RESULT vacuous-probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT scope: the delta touches nothing under custom_components/ or www/. No `--kernels` run is owed and no D12 matrix row applies.
- Note: review_packet refused `head-ready` only because its classify read goes through GraphQL, which returns HTTP 403 in this cloud seat. I ran classify directly over REST, as above, and it read GREEN.
