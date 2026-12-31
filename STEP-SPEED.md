Fix review: merge 0ba91f5919ee8e25ac7f3d07137405df09372511

Delta review of one commit over d0384df20de57754221456e1129b080e0fdb89c4 (#5045). No other part of #5045 was read again.

- The diff is tests/debug_collect.py alone, 5 lines for 5: the module's local `_stamp` becomes `_odd_leaf` at its definition and all its uses. No assertion, value or check text changes; no `_stamp` is left in the file.
- `python3 tests/closure.py no-copies`: rc 1 at d0384df20d, rc 0 at 0ba91f5919 ("no test file defines a symbol production also defines").
- `python3 tests/debug_collect.py`: 238 checks passed at both heads, with the same output.
- Production code, VERSION, claim files and budgets are untouched by it.

No findings. The pull request's other checks at the new head were not read here.
