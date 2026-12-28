Status: FAIL
bus-nonce: 10b689e4
commit: 875e088d7f80ede96e2a232b0a9d65d12000f576
base: 0914beb31d44c5b578baa79683c8477b7b651518

| Check | Exit | Summary | Log |
| --- | --- | --- | --- |
| `PYTHONPATH=tests/hastub python3 tests/features_cycle.py` | 0 | ALL 96 FEATURE CHECKS (CYCLE SEAM) PASSED | `logs/features_cycle.log` |
| `PYTHONPATH=tests/hastub python3 tests/structure.py` | 1 | FAIL `module_excess_loc 18970 > 18965 (+5)` | `logs/structure.log` |
| `python3 tests/closure.py no-copies` | 0 | closure: no test file defines a symbol production also defines | `logs/closure_no_copies.log` |
