Fix review: merge c93e03691396e0f000bc952dcc8e27bdf169931a

pending-ci: gate

A delta from eabe16b47c7d, which another reviewer gave merge (`probe/pre-regret-installs-eabe16b4-local`). That verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4845 at 0437a8e4b41f. This head lands three pull requests:** its own, #4880 at 0869de2783ba and #4879 at b333f8f2d1e4, the last two each on its own verdict. It also holds #4845, and with it #4907 and #4855, and main 29be5a7849. It has one merge base with main.

## The delta: three merges and two commits

- bdd0df732e merges #4879's earlier head. One place is resolved by hand, the import list of `coordinator.py`: it keeps this branch's line of price and solar names and #4879's `SOLVING_MODES`, and drops the solar name's second copy.
- d35ad7ce orders the stamps in `horizon_summary` by `.timestamp()` instead of comparing aware datetimes, which put two sites above P7's record. Nothing else in the file changes, and the summary still names the stored text of the first and last stamp.
- f9695cb6 moves the harnesses whose names begin with a to f from D5 seat s2 to s3 in `scopes.json`. #4855 now carries the same move, so this branch no longer changes that file.
- 9b4ee1c904 merges #4879's new head. One hunk is resolved by hand in `coordinator.py`: `DHW_INLET_MAX_AGE_MINUTES`, which #4855 removed, stays removed, and this branch's `_EMPTY_FLOAT`, `_unpack_priced` and `_pad_horizon` stay. That is right: nothing in the integration or the tests reads the constant.
- c93e036913 merges #4845's head 0437a8e4b4, and with it main. No line is resolved by hand. Over 9b4ee1c904 the tree gains 11 delivery rows and main's own 10 files under `tools/audit/seat/`, and nothing else: no production, test, budget or configuration file differs.

This branch's own patch, measured against the layer below it before and after 9b4ee1c904, is the same in 26 files. In `coordinator.py` the added and removed lines are identical and only their surroundings moved. The budget file is measured instead.

## Measured at 9b4ee1c904, whose production code, tests and budgets are this head's

- All 21 structure budgets, by `tests/structure.py`'s own `measure()`: each equals its recorded value.
- `tools/audit/check_scopes.py`'s check on dimension D5 passes: seat s2 holds 4160 units, s3 4160, the fullest seat (s7) 4467; the cap is 4500. At this head the author reads s2 at 4160 as well.
- Every class enumerator: none above its recorded count. P1 reads 75 of 75, `P2` 33 of 33 and P7 31 of 31. `N-silent-zero` reads 51 of 52 and `N-restore-race` 16 of 17, which passes and asks only for a re-record.
- Every module of the integration imports, and none refers to an undefined name.
- #4855 changes the parameters of ten functions. No line this branch adds names any of them, and no line #4855 adds names a function whose parameters this branch changes.

`tests/debug_collect.py` passed 232 of 232 for the author at this head; I did not rerun it.

Not run by me: `tests/structure.py`'s self-checks, `tests/entities.py`, the feature suites, `tests/validate.py`, `tests/stress.py`, `tests/class_ratchet.py`'s own controls, the closure derivation, the mutants and the gate. The cloud test owes them.

## Notes

- Note: the notes of the earlier verdict stand unchanged, the owner's approval of the `D15.md` change among them. Carry: dismissed: already carried by the verdict on eabe16b47c7d
