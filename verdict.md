Fix review: merge 6a84ab4c086b27b247b1b349f9a4fa874d9abb3e

Round 2, delta review from `905ed93361c1a299dc153e1d5ccf18f99447e008`. The delta is two files, `tests/harness_headers.py` and `tools/audit/fold_ledger.py`, 10 lines added and 1 removed. The head is level with main. pending-ci: gate

## Earlier findings

1. **Resolved: the ledger check is green.** `fold_ledger.py check` prints `0 violation(s)` and exits 0 at this head; it exited 1 at the reviewed head. The exemption key is now written as two adjacent string literals, with a comment saying why, so the ledger's scan no longer takes a path for a barrier. The key keeps its value: `contract_scan()` returns an empty list, so the file is still exempted and no exemption reads as stale. (ev/checks.txt)
2. **Resolved: both guards are now held.** With the no-cause guard off, the self-test fails on its own row, and with the no-countermeasure guard off, on its own row. No other row fails in either run. (ev/mutants.txt)
3. **Resolved: the body's violation figure** is re-measured at the repair commit and matches mine.

## Notes

- Note: split-literal: the split repairs one entry, not the scan. A later exemption whose path holds the id of a class with no barrier turns the check red again, and the comment shows the repair. Carry: dismissed: it fails loudly, with the remedy beside the table
- Note: contract-scan-gap: still open from round 1. Thread pins set after a numeric import pass when that import sits in a module-level `try:` or goes through `importlib`. (ev/contract-probe.txt) Carry: R12-GOV-scan-coverage

## Not run

- `tests/entities.py`, `tests/harness_headers.py` as a whole, `orchestrator_tick.py --self-test` and the full gate: not run. pending-ci: gate

RESULT fold_ledger_violations_head=0
RESULT surviving_guard_mutants=0
RESULT contract_scan_defects_head=0
