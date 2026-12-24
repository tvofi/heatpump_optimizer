Fix review: merge db35ec771a91eba957d96a72eb10b825dad3bb07

bus-nonce: 9c8e9d2c01c32091f0e7cbf3a33b9780

pending-ci: gate

A delta from 3ba4f05cc006, which I gave merge (`probe/rev-4878-58adecf7`). Nothing blocks on code, tests or harness.

## The delta

- 9d247617e071 merges main c9c5b96f4fc1, which now holds #4876 and #4872. `git merge-tree` finds no conflict, and the committed tree is its result in every file but `dev/audit/config/scopes.json`.
- `dev/audit/config/scopes.json` is byte for byte the file of 69b4891c5a56 (#4843), reviewed there: D5 seat s10 takes `tools/release/**` from s2. `tools/audit/check_scopes.py`'s own check on D5 passes at this head, with s2 under the cap of 4500.
- db35ec771a91 puts that merge on the branch and changes nothing more.
- Main holds #4876 now, so that condition of my last verdict is met. Taken against #4876 as its base, the pull request's own patch is unchanged in all 11 files.

## Measured at this head

#4872 moved production code since my last verdict, so I ran the five enumerators again. Each reads its recorded count: P1 75, P7 31, `N-registry-leak` 1, `N-unreleased-hold` 1, `N-untracked-task` 9. No structure budget differs from main's.

Not run: `tests/class_ratchet.py` as a whole, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, the other dimensions of `check_scopes.py`, the closure derivation, the full gate.

## Notes

- Note: the earlier notes stand unchanged. Carry: dismissed: already carried by the verdict on 3ba4f05cc006
