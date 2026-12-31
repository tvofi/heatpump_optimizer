typing: repair the seven results numpy 2.6 types more loosely

The numpy and scipy-stubs bump in #5056 makes mypy --strict report six `no-any-return` and one `arg-type`. This makes the package read 0 errors under main's pins and under the bumped ones. Types only.

## Head

4ee90bafc7b884d12eed9d67ecac354da34f4f5d (base 1af297f6c854e45624b49a455e2abf0f089fa3ee)

## Mutation proof

Without the change, `typing_ruler.py --mypy` with the bumped pins fails `errors did not grow` (7 against 0), `by_code[arg-type]` and `by_code[no-any-return]`.

## Null control

The unmodified tree with main's pins reads 0 errors.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
