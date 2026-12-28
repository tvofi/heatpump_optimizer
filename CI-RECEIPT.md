Status: FAIL
bus-nonce: 93662e41
sha: 26e105a868c72ce1ec3388c52f7f5dce442eea43
ref: origin/handoff/r12-pr4962-r5-on-4951r5

| Check | Exit | Summary |
| --- | --- | --- |
| `PYTHONPATH=tests/hastub python3 tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` |
| `python3 tests/closure.py no-copies` | 0 | `closure: no test file defines a symbol production also defines` |
| `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` | 1 | `NameError: name 'PLAN_STEP_MINUTES' is not defined` at `duty_switch.py:734` |
| `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --max 0` | 1 | `MUTATION TABLE REFUSED -- 805 unpinned site(s) against 247 at the ratchet base 2386678fec1195e252a556ede50afa058df8235b, 564 of them added by this diff.` |
