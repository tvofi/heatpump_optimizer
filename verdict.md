Fix review: blocked 3e7dd8f4b75ec05e0268e110c4086301e9201ec2 false-text: with main merged, the two reset texts say a learned room heat source is kept, and the reset clears it

The cloud review (`probe/pre-act-wrong-first-3e7dd8f4`, 0a86f0802f1a) gave this same head merge. It tested the merge with main for conflicts only, and measured the texts against the base 7e94959af0a1. I measured them against main at d38f3c78617c. Its other findings stand.

## The block

- **Text:** `strings.json`, `en.json` and the five translations, in two places each: the options page for the reset, and the reset action. The English options page says: "The savings ledger, the billed peaks, the operating mode and what was learned about a room heat source are kept whichever you choose."
- **Code:** that was true at the base. bcd63389ac25, on main through #4843, adds `boost.room_source_store` to `_restored_stores` and `("room_source", None)` to `_FACTORY_VOID` in `coordinator.py`. None means the whole store is removed, so a reset of the learned values now forgets what was learned about a room heat source. Restoring the snapshot brings it back. #4843 names this as its purpose (#4444).
- **Effect:** merging adds a wrong fact about what a reset deletes, in seven catalogues. Git shows no conflict.
- **To clear:** merge main, then in both texts take the room heat source out of what is kept, and name it among the learned values that are forgotten. A check that compares the kept and forgotten lists with `_FACTORY_VOID` would catch the next such change.
- Carry: dismissed: cleared inside #4912

## Read against main d38f3c78617c

- `git merge-tree` exits 0, and all six translated catalogues parse. The added and removed lines of all seven catalogues are the same before and after the merge, and so is the patch of the two docs and the two test files. `scopes.json` drops out, since main holds the same move.
- Read in the code: the reset texts only. The other corrected texts were not measured again against main.

## Not run by me

The suites, `tests/entities.py`, the closures, the mutants and the gate.
