Fix review: merge b04ff8248239a9518499bdd3a2d4de023b897b40

pending-ci: gate

A delta from 4967fe1930ff. The verdict on 4967fe1930ff stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4909 at ab8f1d389fc6. Code-owned: `dev/governance/dimensions/D15.md` changes, so it needs tvofi's approving review.**

## The delta

- One merge, no other commit. `git show --remerge-diff` is empty, so nothing was resolved by hand.
- The pull request's own patch, per file against the layer below it, c93e03691396 before and ab8f1d389fc6 now: the same patch id in all 6 files.
- It merges with main b3809bfe1ab7, which holds #4845, without a conflict.

## Not run by me at this head

`tests/structure.py`, `tests/class_ratchet.py`, `check_scopes.py`, `tests/entities.py`, the feature suites, the closure derivation, the mutants and the gate.
