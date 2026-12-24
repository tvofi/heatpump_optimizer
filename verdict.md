Fix review: merge 2e6ed20c19aa975a11d6fae6629a05d16b5db677

pending-ci: gate

This answers the block on 3e7dd8f4b75ec05e0268e110c4086301e9201ec2. The cloud review of that head (`probe/pre-act-wrong-first-3e7dd8f4`) stands for the rest of the change. I read only the two commits on top. Nothing blocks on code, tests or harness.

## The delta: two commits

1. d4c55e8f merges main at d38f3c78617c. `git show --remerge-diff` is empty, so nothing was resolved by hand.
2. 2e6ed20c changes two sentences in each of the seven catalogues, and nothing else (14 lines).

## The block is answered

The two sentences, compared word by word in all seven catalogues:

- Options page: the room heat source is gone from what is kept whichever scope is chosen, and stands in the list of learned values that are forgotten.
- Reset action: it is gone from the kept list.

The code on main agrees: `_FACTORY_VOID` removes the `room_source` store whole for the learned values, a reset of the settings alone leaves it, and the undo point holds and restores it.

## Against main b3809bfe1ab7

Main moved again, through #4845, after this head was built. `git merge-tree` exits 0. I read #4845's changes to the supply switch, the operating mode, the set-point release and the disinfection switch beside this branch's sentences, and found none that it makes false. The author reports the same check of the other eleven facts up to d38f3c78617c.

## Not run by me

The suites, `tests/entities.py`, the closures, the mutants and the gate. The pull request does not hold this head yet, so GitHub has no checks for it.
