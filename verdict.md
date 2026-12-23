Fix review: merge 84c8c3bf4aebdaa667cdf263f461eb7d21d5e0a2

pending-ci: gate

Delta review of 98ddf60ec422eb7100d02fcce94e377e9789df4d..84c8c3bf4aebdaa667cdf263f461eb7d21d5e0a2: one merge of main ed93672c0413. The merge verdict at 98ddf60e (`probe/pre-4858-98ddf60e`) was given by another review seat. This reviewer read it and carries it; only the merge was measured here. This is a handoff head: the pull request's live head is still 98ddf60e.

## The merge

- The merge commit is exactly the tree git makes with the repository's own merge driver (4774c8ec2dc4). Nothing was settled differently by hand.
- The pull request's own patch is unchanged: outside the budget file, the added and removed lines against main are the same 2688 before and after the merge.
- The budget rows take both sides' deltas (`ev/budgets.txt`). No row stands above main's; the three rows main does not have are this pull request's new counters.
- `tests/structure.py` run by this reviewer at 84c8c3bf: rc 0. Each changed row's measured value equals its budget, so none is loose (`ev/structure.txt`).
- A trial merge with main d92805c8 is clean.

## Not run

- `tests/entities.py`, the mutants of the earlier rounds and the full gate: not run at this head. The mutants' target, `tests/structure.py`, has the same patch as at 98ddf60e. pending-ci: gate

## Findings

- Note: budgets-on-newer-main: main has moved on to d92805c8. If its budget rows moved again, the driver adds the deltas once more, and `tests/structure.py` must be run on that merge. Carry: #4858
- Note: from the earlier verdict: `governance / policy-docs` stays red until part 1 (befefe616a) is on main, which it is not at d92805c8. Carry: #4677
- Note: from the earlier verdict: three test gaps in `r12_counter_self_check` (a lambda's keyword-only defaults, a dict comprehension's key and value, 64 untriaged sweep edits), and the store, `const` and module-binding spellings missed. Carry: #4677
