A prepared plant deep-copied every field of the house parameters and asked each for a hash. It now copies and watches what can be edited in place and shares the rest, found by value, so a field added later is covered without a list of names. A race check in `tests/guard_pins.py` placed its edit through the deep copy that is gone; it is now placed in the scan and asserts that it landed. Two checks are new.

This stands on the step-speed change of pull request #5045 (branch `fix/r13-step-speed`) and merges after it. #5045's history up to d80588f0e958218565f31c69e6af301c52c4386d is an ancestor of the head; its two later commits (a merge of main and a rename in `tests/debug_collect.py`) are not. The part of this change is `d80588f0..fcd04fa7`: `zone_physics.py`, `tests/guard_pins.py` and three mutation ledger files.

It does not make the slowest runner safely faster than the 240 s limit. One slab fit runs 0.917 times the base's instructions; scaled from the runner's time that is at the limit with no margin. That is an estimate: nothing was run on a GitHub runner.

One limit: an object that has a hash and can still be edited inside counts as fixed. The base's deep copy saw such an edit once any field was assigned; this change does not. No parameter field holds such an object today, and whoever adds one must make it unhashable or frozen. Carry: dismissed: no parameter field holds such an object

## Head

fcd04fa7899e037e1bb7dd342ad683d4f01091ff

## Mutation proof

The review planted each fault and ran `python3 tests/guard_pins.py`: the stamp taken after the copy fails the race check (the base's checks pass it, its race check being empty); nothing copied, one level deep, or judged by list and dict fails the new-field check; caches watched fails the cache check; parameters shared, or everything but scalars copied, fail; nothing watched ends in a TypeError. A whole deep copy passes, being slower and no worse in result.

The builder killed 5 of 5 hand mutants of the copy and the 2 sites of the mutation table's pin run; skipping the scalar test is equal in result and only slower.

## Null control

Numbers are the same: the review compared 760 houses, byte-identical at d80588f0 and at the head. With the stamp never renewed all 380 of 380 houses tried differ. Over 170 random houses with 14 edits each, both trees read 0 stale of 2,380 comparisons.

## Figures

Harnesses named by the builder and the review are not part of this diff, so their runs are given as readings without a command.

- guard_pins, 1,206 checks pass, the review's run on main with #5045 at d0384df20d and this: `python3 tests/guard_pins.py`
- features_model, 1,199 checks pass, same tree: `python3 tests/features_model.py`
- entities, 3,498 checks pass, same tree: `python3 tests/entities.py`
- no structure budget raised, `class_excess_loc` and `module_excess_loc` of #5045 stand: `python3 tests/structure.py`
- scoped gate, the builder's run: 42 scripts passed, 4 scoped out: `GATE_SCOPE=auto ./tests/run.sh`

Callgrind, one new parameter set and 24 steps of 0.25 h, start-up taken off, the review's reading: four zone groups with a gains list and defrost table 9.379 m to 8.208 m instructions; two floors with radiators, valve, buffer and hot water 21.001 m to 20.341 m. The builder reads one build at 189 us and 129 us, and one slab fit at 8.464 bn and 7.765 bn instructions; the review did not take these again.

Not run by the review: the scoped gate, the mutation table and the goldens. `golden` was run by the builder in drift mode against 6d1eb7ec38, 57 fixtures, no unclaimed drift; a plain run against today's main refuses on the card claim file. No CI has run on this head.

The builder's `tools/pr/prepr.sh` run, scoped, has one refusal: the scopes D5 s10, D5 s4 and D6 s10 are over 4500 units. The base is refused in the same three; this change adds one unit to D5 s10. Carry: dismissed: the base is refused the same

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
