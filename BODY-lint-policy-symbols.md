`policy_lint.mjs` started one `git grep` over the whole tree for each cited symbol, 196 in one run. It now reads the tracked files once and answers every symbol from that, with none. The tool prints the same output. A file or a file list that changes inside the run is read again. Part of proposal P884.

## Head

`3ba221766e33d31cab481e1f27982298a08938eb`

## Mutation proof

With the change taken out (the base commit), the acceptance command, which allows at most 20 searches, ends red:

```
rc=0 git-greps=196 of at most 20 OUT=10916d56671b7bb1
```

At this head the same command ends green, with the same output sum:

```
rc=0 git-greps=0 of at most 20 OUT=10916d56671b7bb1
```

No standing check in the tree goes red. The review dropped the right-hand word boundary, the left-out policy files, the renewed file list and the renewed file bytes, one at a time, and the lint stayed green each time.

## Null control

The base and head versions of `symbolElsewhere` were run side by side in one process by the review, over 484 pairs of symbol and file. They differed on two, both for the text `->`, where the search at the base fails with an unknown switch. The lint asks for identifiers only, so it never asks that.

## Figures

`node tools/policy/policy_lint.mjs`

## Red checks

none known. `tests/entities.py` is in the scoped gate for this change and had not been run at this head when this was written.

## Forward-carry

`tools/policy/policy_lint.mjs`: no fixture pins the word boundary, the left-out files or the second read after a change inside the run; `symbolAtRef` still starts one search per symbol and tag. Carry: P884

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
