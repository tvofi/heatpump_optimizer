Fix review: merge 84c8c3bf4aebdaa667cdf263f461eb7d21d5e0a2

bus-nonce: 2659ecee530d7ece4a48d67af69eb1e9
pending-ci: gate

Delta review of 98ddf60ec422eb7100d02fcce94e377e9789df4d..84c8c3bf4aebdaa667cdf263f461eb7d21d5e0a2: one merge of main ed93672c0413. The merge verdict at 98ddf60e (`probe/pre-4858-98ddf60e`) was given by another review seat. This reviewer read it and carries it; only the merge was measured here. It is the pull request's live head.

This verdict replaces the one on `probe/pre-4858-84c8c3bf-local`. It adds this reviewer's own review of part 1 (befefe616a), which is in this branch and which no earlier verdict here had measured.

## The merge

- The merge commit is exactly the tree git makes with the repository's own merge driver (4774c8ec2dc4). Nothing was settled differently by hand.
- The pull request's own patch is unchanged: outside the budget file, the added and removed lines against main are the same 2688 before and after the merge.
- The budget rows take both sides' deltas (`ev/budgets.txt`). No row stands above main's; the three rows main does not have are this pull request's new counters.
- `tests/structure.py` run by this reviewer at 84c8c3bf: rc 0. Each changed row's measured value equals its budget, so none is loose (`ev/structure.txt`).
- A trial merge with main d92805c8 is clean.

## Part 1, befefe616a: the registry pass and its planted runs

- The planted runs work on the real tree: 11 planted members, each refused on its own row, the two new rows among them (`ev/registry.txt`).
- main's copy of the instrument refuses this tree, because its two new rows have no census there. befefe616a's copy and the head's copy accept it. The head differs from befefe616a only by dropping the two `pending` lines, which is right now that the rows exist.
- Six mutants of the new lines are each killed by a named self-test check.
- On a trial merge with main 6f519017, six arms of `field_coverage`, `policy_lint` with and without `--hooks`, and `tests/structure.py` all pass (`ev/trial-merge.txt`). The planted census was not run again on that merge.

## Not run

- `tests/entities.py`, the mutants of the earlier rounds and the full gate: not run at this head. The mutants' target, `tests/structure.py`, has the same patch as at 98ddf60e. pending-ci: gate

## Findings

- Note: budgets-on-newer-main: the budgets hold on a merge with main 6f519017. If main's budget rows move again before landing, `tests/structure.py` must be run on that merge. Carry: #4858
- Note: policy-docs-red: `governance / policy-docs` runs main's copy of the instrument, which refuses the two new rows, so it stays red until this pull request lands. The head's own copy passes. Carry: #4677
- Note: from the earlier verdict: three test gaps in `r12_counter_self_check` (a lambda's keyword-only defaults, a dict comprehension's key and value, 64 untriaged sweep edits), and the store, `const` and module-binding spellings missed. Carry: #4677
