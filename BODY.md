typing: repair the seven results numpy 2.6 types more loosely

The numpy and scipy-stubs bump in #5056 makes mypy --strict report six `no-any-return` and one `arg-type`. This makes the package read 0 errors under main's pins and under the bumped ones. Production changes are types only. The eight ledger pins that named the old spellings are replaced by nine pins on the new lines, each from a `--pin-killed` run that killed its mutant.

## Head

6752fa39441151e440d574f1f1e9e590e5bd1187 (base 1af297f6c854e45624b49a455e2abf0f089fa3ee)

## Mutation proof

Without the change, `typing_ruler.py --mypy` with the bumped pins fails `errors did not grow` (7 against 0), `by_code[arg-type]` and `by_code[no-any-return]`.

`mutation_table.py --scope changed --pin-killed` drove the nine added sites: 9 pinned, 0 left unpinned, no survivor. The killers are `guard_pins.py`, `typing_ruler.py`, `features_plan.py` and `setup_check.py`.

## Null control

The unmodified tree with main's pins reads 0 errors. In the pin run the comment-only mutant survived the drivers.

## Figures

none

## Red checks

`mutation`: the typing commit alone leaves eight stale pins and `mutation_table.py --scope changed` exits 1. The later two commits delete them and commit the nine replacements; the same command with `--max 0` then accepts the head.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
