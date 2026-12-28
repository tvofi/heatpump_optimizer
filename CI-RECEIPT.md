Status: FAIL
bus-nonce: ac628d3e
Commit: 20a4e5807b26aacdbe84e02dd8e2031420b1996e
Base: origin/handoff/r12-pr4970-r9

## Per-Check Results
| Check | Exit Code | Summary |
| --- | --- | --- |
| `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/guard_pins.py` | 0 | ALL 670 GUARD PIN CHECKS PASSED |
| `PYTHONPATH=tests/hastub python3 tests/structure.py` | 0 | STRUCTURE RATCHET PASSED |
| `python3 tests/closure.py no-copies` | 0 | closure: no test file defines a symbol production also defines |
| `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base origin/handoff/r12-pr4970-r9 --max 0` | 1 | MUTATION TABLE REFUSED -- 805 unpinned site(s) against 247 at ratchet base e760bbdd5d85b1bff5ece4b29484d59689ee1926, 564 added by diff |
