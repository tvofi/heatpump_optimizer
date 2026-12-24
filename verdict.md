Fix review: merge c0d43e053a743f378a5a7bd462e6b10e8fffa54a

bus-nonce: a721d0bbec90002c68f158c0b3693f35

pending-ci: gate

A delta from 3fd246fc1462, which I gave merge (`probe/pre-4843-3fd246fc-local`). That verdict stands for the change itself. Nothing blocks on code, tests or harness.

## From the reviewed commit to this head

- b4f56f84bca8 puts 3fd246fc1462 on the earlier live head 3a00e18d32d8; c0d43e053a74 merges main d46b45d39808.
- This head's tree, 463798b416, is exactly what `git merge-tree` gives for main d46b45d39808 and the reviewed 3fd246fc1462, without a conflict. Nothing else is in it: no hand resolution and no new commit.

## What main brought in

Main's step from 9e8d9ab5f87b to d46b45d39808 is #4870 and one record. It changes no production file. It adds or lowers six classes in `class_ratchet.json`. Measured on this tree and equal to their recorded 0: `N-instrument-locator`, `N-objective-as-money`, `N-orphan-doc`, `N-vocabulary-drift`. `I2` and `N-finally-return` did not finish in the time I gave them, so I have no result for those two.

`governance / wave-script` is red on main itself since #4870 (`UNRECORDED-BARRIER: N-instrument-locator`) and will be red here until #4904 lands; this pull request does not cause it.

At 3fd246fc1462 I ran `tests/finite_boundary.py` (153 checks) and `tests/structure.py`, both passing. Not run at this head: those two, `tests/features_actuation.py`, `tests/features_model.py`, `tests/features.py`, `tests/entities.py`, `tests/stress.py`, `tests/class_ratchet.py` as a whole, the mutants and the gate.

## Notes

- Note: the notes of the earlier verdicts stand unchanged. Carry: dismissed: already carried by the verdict on 3fd246fc1462
