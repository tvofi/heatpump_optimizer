Fix review: merge e7a6db8fb1d3af0fa703e43d9db83e4804a20e53

bus-nonce: a8dff83626bd5c5d1e901078bf3b7b81

## Round

Round 8. This is a delta review under fix-review.md step 12. The reviewed head is `a9e85e81f0` (round 7, `blocked merge-conflict`). `review_carry.py a9e85e81f0 e7a6db8fb1` prints `FRESH-REVIEW` because `d71cbab274` is not the automatic merge of its parents (ev/review_carry.txt). Since round 4, every round has been opened by a main merge or a main-borne red. None was opened by a defect in this PR's code.

## Prior findings

- Round 7 blocked because `a9e85e81f0` did not merge with origin/main: the `from .inputs import (...)` list in `coordinator.py` conflicted, with `delivers_to` on one side and `entry_reader` on the other. Resolved. `d71cbab274` keeps both sides' names: `delivers_to`, `entry_reader` and `on_entity_grid` (ev/resolution_d71cbab274.diff). `git merge-tree --write-tree origin/main e7a6db8fb1` against origin/main `a747381363` now exits 0 (ev/merge_tree.txt).

## Findings

- Note: stale-body: `## Head` says "any resolution inside the code head is described below", but no entry describes the hand-resolved `d71cbab274`. That merge resolved three files: the coordinator import union, the `docs/architecture.md` module list, and the `tests/features_plan.py` span placement. The PR's own diff is unchanged by it (see Evidence), so this is paperwork only. Carry: dismissed: paperwork on this PR's own body; no later stage reads it

## Evidence

- Head reviewed: `e7a6db8fb1d3af0fa703e43d9db83e4804a20e53` (ev/HEAD.txt). It is the PR's live head and the head the body's `## Head` names.
- Role contracts: `git diff $(merge-base)...origin/main -- dev/governance/roles/` prints 0 lines (ev/roles_diff_lines.txt).
- Delta scope: the PR's three-dot diff was compared at `a9e85e81f0` and at this head. In `custom_components/`, its added and removed lines are byte-identical at both heads (ev/own_diff_compare.txt). Only `tests/closures.json` and `tests/structure_budgets.json` differ. The production delta is the import-line union, and it reaches no reviewed behaviour, so the review does not widen. `pump_arbiter._reader`, the one reader built with no clock, is the same at both heads.
- `tests/structure_budgets.json`: the PR's moves are the same as at `a9e85e81f0`, re-based onto main's newer values: `class_excess_loc` -10, `max_class_loc` -11, `module_excess_loc` +20 (21444 -> 21464) and `seam_cut_total` +2 (412 -> 414) (ev/own_diff_compare.txt). The owner approved the earlier raise of the same size. It is re-based here without change.
- Suites at the head, run in a detached worktree (ev/suites_at_head.txt): `tests/features_plan.py` reads `ALL 94 FEATURE CHECKS (PLAN SEAM) PASSED`, `tests/structure.py` reads `STRUCTURE RATCHET PASSED`, and `tests/doc_claims.py` reads `ALL 447 checks PASSED`.
- Mutation on the resolution: with `entry_reader,` deleted from the coordinator import, `tests/features_plan.py` fails with a NameError, so the mutant is killed. The tree was restored afterwards. The fix's own mutation proof was re-run in earlier rounds on production code that is byte-identical here, and it stands.
- Steps 4 and 5: the three-dot diff touches none of `VERSION`, `manifest.json`, `RELEASE_NOTES.md` or either claim file (ev/version_claims_touched.txt).
- CI: `merge_train.py classify e7a6db8fb1d3af0fa703e43d9db83e4804a20e53 --pr 3930` exits 4 and prints `APPROVAL-OWED e7a6db8fb1d3af0fa703e43d9db83e4804a20e53 2 budget raise(s), first tests/structure_budgets.json: module_excess_loc: 21444 -> 21464 (a cap went up): a raise is the owner's (0013): tvofi's approval is on f5f894fba640, not this head e7a6db8fb1d3: an approval covers only the commit it was given on` (ev/classify.txt). Per the brief, the head is judged GREEN.
- Red checks: only `gate` and `budget-raise-gate` are red, and only on that owed approval. Every other context in the packet's gate digest is success or skipped (ev/review-packet.md). That includes all four `tests / fast (3.14, n/4)` shards, `tests / mutation` and `tests / typing`.
- carry_audit at the head (from the packet): `CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)`.
