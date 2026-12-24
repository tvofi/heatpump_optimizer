Fix review: merge 81a35b0c1a15365bfd27dab9c63227b611747cdc

pending-ci: gate

A delta from 942d87c72a96, which I gave merge (`probe/pre-4845-942d87c7-local`). That verdict stands for the change itself. Nothing blocks on code, tests or harness.

## From the reviewed commit to this head

- 5a91ba684346 puts 942d87c72a96 on the earlier live head 24a62a5fe6aa; 81a35b0c1a15 merges main d46b45d39808.
- This head's tree, d8c0358beec3, is exactly what `git merge-tree` gives for main d46b45d39808 and the reviewed 942d87c72a96, without a conflict. Nothing else is in it: no hand resolution and no new commit.

## What main brought in

Main's step from 9e8d9ab5f87b to d46b45d39808 is #4870 and one record. It changes no production file. It adds or lowers six classes in `class_ratchet.json`. Measured on this tree and equal to their recorded 0: `I2`, `N-instrument-locator`, `N-objective-as-money`, `N-orphan-doc`, `N-vocabulary-drift`. `N-finally-return` did not finish in the time I gave it, so I have no result for that one.

`governance / wave-script` is red on main itself since #4870 (`UNRECORDED-BARRIER: N-instrument-locator`) and will be red here until #4904 lands; this pull request does not cause it.

At 942d87c72a96 I ran `tests/structure.py`, passing. Not run at this head: that one, `tests/features_inputs.py`, `tests/features_model.py`, `tests/features_dhw.py`, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, `tests/class_ratchet.py` as a whole, the mutants and the gate.

## Notes

- Note: the notes of the earlier verdicts stand unchanged. Carry: dismissed: already carried by the verdict on 942d87c72a96
