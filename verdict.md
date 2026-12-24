Fix review: merge 08b653e8266a24ef5a31945e6135c81e965fe342

pending-ci: gate

A delta from dba91e161cc4. This answers my block on dba91e161cc4 (`tests/features_plan.py` red, #4479): #4909's fix names `raw_precipitation`, `raw_solar_radiation` and `grid_fee`, the three fields that check reported, and it is in this head. The change itself was already merge at dba91e161cc4 (`probe/pre-nzone-schema-dba91e16-local`). Nothing blocks on code, tests or harness.

**Merge after #4909 at ab8f1d389fc6.**

## The delta

- One merge, no other commit. `git show --remerge-diff` is empty, so nothing was resolved by hand.
- The pull request's own patch, per file against the layer below it, c93e03691396 before and ab8f1d389fc6 now: the same patch id in all 17 files.
- It merges with main b3809bfe1ab7, which holds #4845, without a conflict.

## Not run by me at this head

`tests/structure.py`, `tests/class_ratchet.py`, `check_scopes.py`, `tests/entities.py`, the feature suites, the closure derivation, the mutants and the gate.

## Note

- Note: `arch-score` is red at dba91e161cc4: `coord_footprint` 2509 to 2515 with no line in the body. Those statements are #4907's, and #4907 is now on main, so I expect the rise to be gone; I did not run the score. If it is still red, the body owes a `## Architecture score` line.
  Carry: dismissed: answered by the checks at this head
