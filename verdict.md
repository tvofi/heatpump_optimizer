Fix review: merge 6edaf15357f7c863468b2196e5d9d7990fa9e32b

pending-ci: gate

Delta review of 84c8c3bf4aebdaa667cdf263f461eb7d21d5e0a2..6edaf15357f7c863468b2196e5d9d7990fa9e32b: one merge of main 957fc661c1da. The previous verdict is the merge verdict on `probe/rev-4858-2659ecee`. It held no block, so there is no class to close. The pull request itself still stands at 84c8c3bf; the head reviewed here is `handoff/r12-merge-4858`.

## The merge

- The merge commit is exactly the tree git makes with the repository's own merge driver (83c62bc46c86). Nothing was settled differently by hand, so nothing of either side is lost.
- The pull request's own patch is unchanged: outside the budget file, the added and removed lines against main are the same 2688 before and after (`ev/merge.txt`).
- Six files changed on both sides. The production code of both sides was read together in `config_flow.py`, `coordinator.py` and `price_model.py`: the edits are in different functions, or in different lines of `device_info`, and do not affect each other.
- The budget rows take both sides' deltas. No row stands above both parents. `max_class_loc` is 7403 and `module_excess_loc` 21457, both below main's; the three rows main does not have are this pull request's new counters, unchanged.

## Runs by this reviewer (`ev/runs.txt`)

- `tests/structure.py` at the head: rc 0, and each changed row measures exactly its budget. Null control: with the two merged rows lowered by one, it fails on those two rows and no other.
- `field_coverage.mjs --only census` at the head: rc 0, refused=0. The two new rows each move by one with a planted member.
- `tests/entities.py` at the head: rc 0, 3291 checks. `tests/env_drift.py --all` at the head: rc 0, no unclaimed drift.
- Trial merge with main f9d635d9: clean; structure, entities, `policy_lint` and two arms of `field_coverage` pass.
- Trial merge with main 9e8d9ab5 (v11.0.6): clean; structure and the same two arms pass.

## The earlier items

- budgets-on-newer-main: resolved for this head. The budgets were measured at the head and on merges with two newer mains.
- policy-docs-red: still true and still named. main's copy of the census registry refuses exactly the two new rows on this tree; the head's copy refuses none. At 84c8c3bf, `governance / policy-docs` failed on these two refusals alone, and `gate` failed naming it.
- The three test gaps and the missed spellings: not touched by this merge.

## Not run

- The full gate, the mutation table and the mutants of the earlier rounds: not run at this head. `tests/structure.py` is unchanged by the merge. pending-ci: gate

## Findings

- Note: policy-docs-red: `governance / policy-docs` runs main's copy of the instrument, so it stays red until this pull request lands, and `gate` with it. Carry: #4677
- Note: carry-unrecorded: three test gaps in `r12_counter_self_check` (a lambda's keyword-only defaults, a dict comprehension's key and value, 64 untriaged sweep edits), and the store, `const` and module-binding spellings missed, were carried to #4677. That issue is open and this pull request does not close it, but neither its text nor the body of this pull request names them; only the verdicts do. They should be written on the issue. Carry: #4677
