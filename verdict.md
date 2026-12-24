Fix review: merge ab86d4493bc50d3a1df6d2aaaa809ab3aca2e299

pending-ci: gate

A delta from 23c22b5d99e9, which I gave merge (`probe/pre-learners-admission-f-23c22b5d-local`); that verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4908 at da253ec1f38a and #4914 at 3fc2b8a5ddc7**, which this head holds. #4914's pull request showed 7174152c9133, the head before that, when I looked.

## The delta: one merge of #4914's 3fc2b8a5ddc7

- `git show --remerge-diff` is empty: nothing was resolved by hand.
- This branch's own patch is unchanged against the new layer. The files that differ in that comparison are ones main moved, and the budgets the merge driver joined.
- Clashes git cannot see: I looked up every name this branch removes or gives a new signature in the merged code and tests, among them `_fold_flow_lift`, `_freq_fold_blocked`, `_observe_frequency`, the sensor map and the day fields of the curve learner. Every caller uses the new form. In `coordinator.py` the two sides do not edit the same place.
- The joined budgets go down against #4914: `class_excess_loc` 16162, `max_class_loc` 7298, `module_excess_loc` 21277, `coordinator_attrs` 130, `coordinator_multiassigned_attrs` 98, `seam_cut_total` 408. None goes up.
- It merges with main b3809bfe1ab7 without a conflict.

The author reports that `tests/structure.py` measures the three size rows as joined, and that this branch's own section passes, 32 of 32, at this head. Those readings are the author's.

## Not run by me at this head

`tests/structure.py`, any test script, `tests/class_ratchet.py`, `tests/entities.py`, the closures, the mutants and the gate.
