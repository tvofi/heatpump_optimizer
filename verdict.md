Fix review: blocked 905ed93361c1a299dc153e1d5ccf18f99447e008 harness: fold_ledger.py check exits 1 at this head and 0 at its merge base, a red the diff adds to the governance job

Round 1, full review. Merge base `ed93672c04138000de371b57df5c5c09f228bab3`, which was also main's tip; `git merge-tree` is clean.

## Blocking

1. **The diff turns a governance step red.** `python3 -I tools/audit/fold_ledger.py check`, which `.github/workflows/governance.yml` runs right after the self-test:
   - merge base: `0 violation(s)`, exit 0
   - this head: `UNRECORDED-BARRIER: N-unbounded-retention has an rca in dev/audit/rca and no barrier or barrier_refusal, while tests/harness_headers.py name it`, `1 violation(s)`, exit 1
   - this head with only line 751 of `tests/harness_headers.py` removed: `0 violation(s)`, exit 0

   Line 751 is the `LEGACY_CONTRACT_EXEMPT` key `dev/audit/rounds/round11/sweep/N-unbounded-retention/D14/retention/probe_price_days.py`. The ledger check reads a class id anywhere in a `tests/` script as a barrier for that class. The exemption table is a path list, not a barrier, so the repair is either to keep the table out of that scan (with a control that a real arm in the same file is still seen) or to move the table to a data file. A `barrier_refusal` written only to silence it would record something untrue. (ev/fold-ledger-check.txt)
   Carry: R12-GOV-record-contracts

2. **Two of the new `RCA-SHAPE` guards survive removal.** In `_rca_shape_violations`, turning off the `CAUSE_WORD` guard alone, or the `CM_WORD` guard alone, leaves `fold_ledger.py --self-test` at exit 0. The one control for them plants a document lacking both a cause and a countermeasure and asserts only the shared prefix `RCA-SHAPE: _rca[R1]`, so each guard masks the other. Two documents, each lacking one part, with the assertion on `names no cause` and `names no countermeasure or refusal`, kill both. The other guards tried are killed. (ev/mutants-doc-arm.txt, ev/mutants.txt)
   Carry: R12-GOV-record-contracts

## Notes

- Note: body-figure: the body reports `0 violation(s)` for `fold_ledger.py check` at `91948937b799`. Re-run at that commit it prints the same one violation and exits 1. Correct the figure with the repair. Carry: R12-GOV-record-contracts
- Note: contract-scan-gap: `contract_defects` refuses pins placed after a plain numeric import, but passes the same late pins when the import sits in a module-level `try:` or goes through `importlib`. The fallback walk compares against the pins collected from the whole file, not those set before the import. Handling the `try:` form in the same function is a small repair. (ev/contract-probe.txt) Carry: R12-GOV-record-contracts
- Note: scan-window: `unrecorded()` now reads every merge since the last stamp tag, which mends the ten-merge cap. A merge left unrecorded when a stamp lands leaves the window at that stamp and is not reported again. Carry: dismissed: stated in the docstring, and wider than the window it replaces

## What was checked and holds

- Brief and issues: the three record shapes are each checked by a script, and the friction keys `seat-identity`, `fixer-identity`, `frugal-routing` and `prepr-closures` have records. The `user.name` question stays open for tvofi and no behaviour changes on it.
- Workflow permissions: `nightly.yml` gains no permission. The new post uses the App token the job already mints with `issues: write`, masks the derived header, and a failure is a warning that never undoes the merge. In `selftest_absorb.py` the token goes only through the child environment.
- `contract_scan()` over the tree returns an empty list at this head: no unexempted defect, no stale exemption.
- `selftest_absorb.py --self-test`: 117 checks, 0 failed. `record_beat.py --self-test`: 30 checks, 0 failed. `fold_ledger.py --self-test`: exit 0.
- `VERSION`, the manifest version, the notes heading, both claim files and every `*_budgets.json` are untouched.

## Not run

- `orchestrator_tick.py --self-test` was stopped by a time limit on a loaded machine before it printed a result: not run to completion.
- `tests/entities.py`, `tests/harness_headers.py` as a whole, `tests/structure.py` and the full gate: not run. CI at this head was cancelled before any unit ran. pending-ci: gate
- The body's mutants for `orchestrator_tick.py` and `tests/harness_headers.py`: not re-run.

RESULT fold_ledger_violations_base=0
RESULT fold_ledger_violations_head=1
RESULT surviving_guard_mutants=2
RESULT contract_scan_defects_head=0
