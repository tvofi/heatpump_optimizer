# CI Receipt: #4966 at 41b4c9edb274a05c2c2b4847b6ee6aaf60f8a3c9

PR: 4966
Head: 41b4c9edb274a05c2c2b4847b6ee6aaf60f8a3c9
Main: 0acbac62c2934f71fe4659e17982054f3913811e
Status: PASS
Gate-Status: PASS
Gate-Checks: gate, tests/features_inputs.py, tests/guard_pins.py, tests/structure.py, tests/closure.py selftest, tests/closure.py no-copies, tests/env_drift.py, tests/mutation_table.py
Selftest-Status: PASS
Mutation-Check: mutation_table.py --base 0acbac62c2934f71fe4659e17982054f3913811e PASS
Carried-From: a58bbb9d5770d252de342afeeaaa2aafe8f28100
Base: origin/main (0acbac62c2934f71fe4659e17982054f3913811e)

## Results

| check | rc | summary |
|---|---:|---|
| `git diff --stat 10ad63edeb...HEAD` | 0 | `tests/closure.py` only (+18/-11 from #4988) |
| `python3 -I tests/closure.py selftest` | 0 | `ALL 137 closure shrink pins PASSED` |
| `closure.orphan_files()` | 0 | `[]` (`learner_state_bits.py` classified) |
| `tests/features_inputs.py` | 0 | `ALL 393 FEATURE CHECKS (inputs) PASSED` |
| `tests/guard_pins.py` | 0 | `ALL 661 GUARD PIN CHECKS PASSED` |
| `tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` |
| `tests/closure.py no-copies` | 0 | passed |
| `tests/env_drift.py --claims-only origin/main` | 0 | `claims hygiene: origin/main ok` |
| `tests/mutation_table.py --scope changed --base origin/main --max 0` | 0 | `MUTATION TABLE PASSED (empty pool)` |
