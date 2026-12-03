Fix review: merge a2186126a665703ac3e366d25c5ae7d73bdd6b8e

bus-nonce: 65413d1ee9bc55033cb4d4c8cca1b5d8

Re-fire, delta review. The prior reviewer covered head 069fd90e9e697441d0570b3da204f27502bf28aa (probe/rev-4018-rev4018- at fef43977c54f). Its verdict was not relayed because of a malformed nonce. This review covers `git diff 069fd90e9e a2186126a6` and checks whether the prior findings are resolved. This is a policy-text PR. It merges only on the owner's approving review or under a mandate in force. This verdict covers the measurements only.

## Findings

- Note: figure (carried from the prior verdict, unresolved): the body still says the cut sentence "Name a destination that exists" restates `carry_audit.py`'s refusal of a destination gone. `carry_audit.py` checks only GROUP, `#N`, `O<n>` and `dismissed:` tokens, never a file path named in prose. So the cut removes the only statement of that obligation; it does not remove a restatement. Body line 10 is unchanged at this head. Carry: dismissed: owner rules at this pull request's approval
- Note: figure (carried, unresolved): the body says three sentences were cut from `finding-propagation.md`. The diff cuts four. The undisclosed one is "It will not read the comments of a PR that merged before it started; a finding left only there is re-derived or, usually, not at all." Carry: dismissed: owner rules at this pull request's approval
- Note: figure (carried, unresolved): `design-review.md`. The old list named five of steps 1-6 and left out step 5. "a defect steps 1-6 name" now also makes a step-5 defect a `revise` point. This is an undisclosed widening. Carry: dismissed: owner rules at this pull request's approval

## Evidence

- RESULT: the new head a2186126a6 is a merge of the previously reviewed head 069fd90e9e (parent 1) with origin/main 7c9ffb609d (parent 2). The PR's three-dot diff against its merge-base is byte-identical, ignoring index lines, at both heads. Both diffs cover the same 6 files, +102/-38 (`ev/pr-diff-identical.txt`). The 60-file delta between the heads is main's own content (`ev/delta-stat.txt`). So the prior measurements carry: mutation n/a, ratchet caps and `rules_sync --check` OK, carry-6 figures and null control, carry-5 register state.
- RESULT: `git merge-tree --write-tree origin/main a2186126a6` is clean, rc 0 (`ev/merge-tree.txt`).
- RESULT: prior findings 4 and 5 are resolved. The policy-docs ratchet red was inherited from main and was answered in the body. #4012, which re-anchors it, is now in this head through main 7c9ffb609d. The pr-contract red was repaired by the body's `## Red checks` section, which now names both. Both checks are green at this head, so the `## Red checks` bullets are stale but harmless.
- RESULT: review_packet rendered with `FIGURES: 3 resolved, 0 not verified, 0 refused` (`ev/review-packet.md`).
- CI: `merge_train.py classify a2186126a665703ac3e366d25c5ae7d73bdd6b8e --pr 4018` printed `GREEN a2186126a665703ac3e366d25c5ae7d73bdd6b8e pending: none red: none`, rc 0 (`ev/classify-poll.log`). No owed red is red.
