Fix review: merge f51da01d7341e4b34f786e310b3f320f4aa41e08

pending-ci: gate

A delta from b412deb6308e, which I gave merge (`probe/pre-4809-b412deb6-local`); that verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4858 at 2395affaddb8, which this head holds.**

## The delta

One merge, with nothing resolved by hand. It changes one comment in `tests/features_plan.py`, the same edit as #4909's 30cde02f13c3, so the sentence of 66 words that fails `tests/doc_claims.py` at b412deb6308e is gone. The head merges with main b3809bfe1ab7 without a conflict.

## Not run by me at this head

`tests/structure.py`, `tests/class_ratchet.py`, `check_scopes.py`, `tests/entities.py`, the feature suites, the closures, the mutants and the gate.

## Note

- Note: this change adds `OptimizationConfig.peak_today`, and #4909's check for #4479 walks every field of that class. By reading, it should pass; nobody has run the two together, so `tests/features_plan.py` must be green at this head before the merge. The author's side reports `tests/structure.py` green at b412deb6308e.
  Carry: dismissed: answered by the checks at this head
