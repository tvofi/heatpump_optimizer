Fix review: merge b412deb6308edc172671324c68ea7ce0201dc0e9

pending-ci: gate

A delta from a310eb6b9237. The verdict on a310eb6b9237 stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4858 at 10dcf31df82e, which this head holds, and with it #4910 and #4909.**

## The delta

- Two merges, no other commit. `git show --remerge-diff` is empty, so nothing was resolved by hand.
- The pull request's own patch, per file against the layer below it, 697e51a798ed before and 10dcf31df82e now: the same patch id in all 109 files.
- It merges with main b3809bfe1ab7, which holds #4845, without a conflict.

## Not run by me at this head

`tests/structure.py`, `tests/class_ratchet.py`, `check_scopes.py`, `tests/entities.py`, the feature suites, the closure derivation, the mutants and the gate.

## Note

- Note: This change adds `OptimizationConfig.peak_today`, and #4909's check of the what-if pair (#4479) walks every field of that class. By reading, it should pass: the field is part of the solved job, so moving it solves again. Nobody has run the two together; `tests/features_plan.py` must be green at this head before the merge.
  Carry: dismissed: answered by the checks at this head
