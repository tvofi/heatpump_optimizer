Status: PASS
bus-nonce: fd714950
head: d0bfcefe5bb367177bcb0fa3041fd185642d7efd
base: 6d14bfaa644ad94a9e9452ac3df5d39dc57500d7

| Check | Exit | Summary |
|---|---|---|
| `python3 dev/audit/harnesses/mutant_guard.py --self-test` | 0 | `MUTANT GUARD SELF-TEST PASSED` |
| `python3 dev/audit/harnesses/mutant_guard.py --check` | 0 | `mutant_guard --check: 530 files, 0 defect(s), 0 unreadable, 0 stale exemption(s), 7 exempt` |
| `harness_headers.contract_scan()` | 0 | `contract_scan: []` |
| `PYTHONPATH=tests/hastub python3 tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` |
| `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` | 0 | `ALL 661 GUARD PIN CHECKS PASSED` |
| `PYTHONPATH=tests/hastub python3 tests/layout.py --guard --base origin/main` | 0 | `layout: GUARD: 0 refusal(s) against 5316ce35843d` |
