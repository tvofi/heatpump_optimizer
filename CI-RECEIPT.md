Status: FAIL
bus-nonce: 8d1c4b1f
head: 00464d2915d0be7d5b398530c93e30582bb06d1c
base: 2386678fec1195e252a556ede50afa058df8235b

| Check | Exit | Summary |
|---|---:|---|
| `PYTHONPATH=tests/hastub python3 tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` |
| `python3 tests/closure.py no-copies` | 0 | `closure: no test file defines a symbol production also defines` |
| `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` | 1 | `NameError: name 'PLAN_STEP_MINUTES' is not defined` at `duty_switch.py:734` |
| `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --max 0` | 1 | `805 unpinned site(s) against 247 at the ratchet base 2386678fec1195e252a556ede50afa058df8235b, 564 of them added by this diff` |
