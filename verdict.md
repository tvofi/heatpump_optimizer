Fix review: merge 1959104b715e2f48bf4b3587b20231a98febe333

bus-nonce: 1682ae5d23a494ed28eed0ad86e8718e

pending-ci: gate

A delta from e540d13d5d9f, which another reviewer gave merge in the fourth round (`probe/pre-4859-r3-e540d13d`). That verdict stands for the change itself; I read it and add only what came after. Nothing blocks on code, tests or harness.

## From the reviewed commit to this head

- 3209bc88bdab joins the earlier live head 654748c7c7f4 and the reviewed e540d13d5d9f. Its tree is exactly e540d13d5d9f's.
- 91aa3a5f229d puts that join on the branch. 1959104b715e merges main d46b45d39808. For both, `git merge-tree` gives the committed tree without a conflict, so there is no hand resolution.
- The pull request's own added and removed lines are the reviewed ones, all of them.

## What main brought in, checked for a clash git cannot see

Between the two bases main changed only two files this pull request also changes:

- `tests/entities.py`: compared by name, every check and section of both sides is present, 2320 in all.
- `tests/closures.json`: every list holds what both sides agree on and nothing that neither has.

#4870 also added or lowered six classes in `class_ratchet.json`, and one of their enumerators reads `optimizer.py`, which this pull request changes. Measured at this head, each equals its recorded 0: `I2`, `N-finally-return`, `N-instrument-locator`, `N-objective-as-money`, `N-orphan-doc`, `N-vocabulary-drift`.

`governance / wave-script` will be red here until main's own red (`UNRECORDED-BARRIER: N-instrument-locator`) is repaired by #4904; this pull request does not cause it.

Not run by me at this head: `tests/features_model.py`, `tests/structure.py`, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, `tests/class_ratchet.py` as a whole, the mutants and the gate. The earlier verdict ran the first two and its mutants at e540d13d5d9f.

## Notes

- Note: the earlier verdict's notes and their carries stand unchanged. Carry: dismissed: already carried by the verdict on e540d13d5d9f
