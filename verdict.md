Fix review: merge a9e1556fd8cd432f30b15adb318161e84975aa6d

pending-ci: gate

A delta from b04ff8248239, which I gave merge (`probe/pre-harn-d15-replay-r2-b04ff824-local`); that verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4909 at 30cde02f13c3, which this head holds. Code-owned: `dev/governance/dimensions/D15.md` changes, so it needs tvofi's approving review.**

## The delta

One merge, with nothing resolved by hand. It changes one comment in `tests/features_plan.py`, the same edit as #4909's 30cde02f13c3, so the sentence of 66 words that fails `tests/doc_claims.py` at b04ff8248239 is gone. The head merges with main b3809bfe1ab7 without a conflict.

## Not run by me at this head

`tests/structure.py`, `tests/class_ratchet.py`, `check_scopes.py`, `tests/entities.py`, the feature suites, the closures, the mutants and the gate.
