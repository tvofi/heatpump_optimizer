Fix review: merge 2395affaddb8cf5e0e42aa5e6b2df4327cdc23f1

pending-ci: gate

A delta from 10dcf31df82e, which I gave merge (`probe/pre-4858-10dcf31d-local`); that verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4910 and #4909. This head holds #4909's 30cde02f13c3 and #4910's `dba91e161cc4`, to which #4910's head 875864e07b5c adds only #4909's own commits.**

## The delta

One merge, with nothing resolved by hand. It changes one comment in `tests/features_plan.py`, the same edit as #4909's 30cde02f13c3, so the sentence of 66 words that fails `tests/doc_claims.py` at 10dcf31df82e is gone. The head merges with main b3809bfe1ab7 without a conflict.

## Not run by me at this head

`tests/structure.py`, `tests/class_ratchet.py`, `check_scopes.py`, `tests/entities.py`, the feature suites, the closures, the mutants and the gate.

## Note

- Note: correction: my verdict on 10dcf31df82e said that head holds #4910's 08b653e8266a. It does not; it holds dba91e161cc4, with the same content from #4910. The comparison of this pull request's own patch stands.
  Carry: dismissed: answered by the checks at this head
