Fix review: merge 10dcf31df82ed17a4ead86e6dedf99a008b24141

pending-ci: gate

A delta from a105b98f710a. The verdict on a105b98f710a stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4910 at 08b653e8266a, which this head holds, and with it #4909 at ab8f1d389fc6.**

## The delta

- Two merges, no other commit. `git show --remerge-diff` is empty, so nothing was resolved by hand.
- The pull request's own patch, per file against the layer below it, dba91e161cc4 before and 08b653e8266a now: the same patch id in all 64 files.
- It merges with main b3809bfe1ab7, which holds #4845, without a conflict.

## Not run by me at this head

`tests/structure.py`, `tests/class_ratchet.py`, `check_scopes.py`, `tests/entities.py`, the feature suites, the closure derivation, the mutants and the gate.
