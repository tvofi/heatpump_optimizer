# CI Receipt: #4988 at 94706ca3e049469bae66b53463d5687c6690d4ae

PR: 4988
Head: 94706ca3e049469bae66b53463d5687c6690d4ae
Main: ae18a63e4df35cc7dcfc8ab00ca944a005c95529
Status: PASS
Gate-Status: PASS
Gate-Checks: gate, tests/closure.py selftest, tests/closure.py no-copies, tests/structure.py, tests/mutation_table.py, tests/env_drift.py
Selftest-Status: PASS
Carried-From: 93aca2e720148f54dec0b8ba86f4eec3dd747a6f
Base: origin/main (ae18a63e4df35cc7dcfc8ab00ca944a005c95529)
Diff: tests/closure.py (+18/-11, 1 file)

## Results

| check | rc | summary |
|---|---:|---|
| `python3 -I tests/closure.py selftest` | 0 | `ALL 137 closure shrink pins PASSED` |
| null-control A (`restore_base` -> `base`, 1 of 2 lines) | 1 | caught |
| null-control B (`restore_base` -> `origin/main`, 1 of 2 lines) | 1 | caught |
| `python3 -I tests/closure.py no-copies` | 0 | `closure: no test file defines a symbol production also defines` |
| `python3 tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` |
| `python3 tests/mutation_table.py --scope changed --base origin/main --max 0` | 0 | `MUTATION TABLE PASSED (empty scope)` |
| `python3 tests/env_drift.py --claims-only origin/main` | 0 | `claims hygiene: origin/main ok` |
