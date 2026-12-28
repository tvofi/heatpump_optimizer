Fix review: merge d0bfcefe5bb367177bcb0fa3041fd185642d7efd
bus-nonce: fd714950
base: 6d14bfaa644ad94a9e9452ac3df5d39dc57500d7
head: d0bfcefe5bb367177bcb0fa3041fd185642d7efd
branch: handoff/r12-hotfix-runner-calibrated-limits-and-redos

## Delta summary
- Verified `git diff 6d14bfaa644ad94a9e9452ac3df5d39dc57500d7..d0bfcefe5bb367177bcb0fa3041fd185642d7efd` changes exactly 2 lines in `dev/audit/harnesses/mutant_guard.py` (`time.perf_counter()` -> `time.monotonic()` in `_git_restore_checks`).
- Satisfies `tests/harness_headers.py` `contract_scan()` (returns `[]`).

## Verification results
- `python3 dev/audit/harnesses/mutant_guard.py --self-test` -> exit 0 (`MUTANT GUARD SELF-TEST PASSED`)
- `python3 dev/audit/harnesses/mutant_guard.py --check` -> exit 0 (`530 files, 0 defect(s), 0 unreadable, 0 stale exemption(s), 7 exempt`)
- `harness_headers.contract_scan()` -> exit 0 (`[]`)
- `PYTHONPATH=tests/hastub python3 tests/structure.py` -> exit 0 (`STRUCTURE RATCHET PASSED`)
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` -> exit 0 (`ALL 661 GUARD PIN CHECKS PASSED`)
- `PYTHONPATH=tests/hastub python3 tests/layout.py --guard --base origin/main` -> exit 0 (`layout: GUARD: 0 refusal(s) against 5316ce35843d`)
