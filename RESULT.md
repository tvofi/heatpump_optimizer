Fix done: ab2cf944614283c019851b0c43e588b33e08953a

- **The rule:** a value is kept only where the heating start hysteresis is read. Not read, all 153 rows equal main.
- **#5540 is in this branch** (`6e0756b6259f`) and lands with it.
- **Corrected:** the record for `622f26324e` said the limit of 2 starts more in an hour holds. It held in those 780 cells only; the reviewer found cells with a late or slow meter over it. With this rule no cell of the 216 and 370 is over it; the late meter over a day stays as a known row in `BODY.md`.
- **Green:** `tests/features_actuation.py` in full at `b89565c372`; the 19 checks of the change and `tests/structure.py` at `f87753b572`; `tests/layout.py` and `tests/closure.py no-copies` at this head.
- **Running:** `tests/features.py`, `tests/entities.py`, the pins over 33 mutants.
- **Closures:** the test machine has no `strace`, so GitHub's job decides whether a recording is missing.
