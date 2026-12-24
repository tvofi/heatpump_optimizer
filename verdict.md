Fix review: merge 875864e07b5c0677edc5093e63c0974261220ee1

pending-ci: gate

A delta from 08b653e8266a, which I gave merge (`probe/pre-4910-08b653e8-local`); that verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4909 at 30cde02f13c3, which this head holds.**

## The delta

One merge, with nothing resolved by hand. It changes one comment in `tests/features_plan.py`, the same edit as #4909's 30cde02f13c3, so the sentence of 66 words that fails `tests/doc_claims.py` at 08b653e8266a is gone. The head merges with main b3809bfe1ab7 without a conflict.

## Not run by me at this head

`tests/structure.py`, `tests/class_ratchet.py`, `check_scopes.py`, `tests/entities.py`, the feature suites, the closures, the mutants and the gate.

## Note

- Note: `arch-score` was red at dba91e161cc4: `coord_footprint` 2509 to 2515 with no line in the body. Those statements are #4907's, now on main, so I expect it to clear; I did not run the score. If it stays red, the body owes a `## Architecture score` line.
  Carry: dismissed: answered by the checks at this head
