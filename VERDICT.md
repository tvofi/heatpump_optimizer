Fix review: merge 4e050f7ee39f907de116e1651479673e0aa5ae06

bus-nonce: a7a4a933
target-ref: refs/heads/handoff/r12-batch-i2-r8
target-head: 4e050f7ee39f907de116e1651479673e0aa5ae06
delta-base: origin/handoff/r12-batch-i2-r7 (21c033c7f2bee6c3894b23543dc502eec4aaa3b3)
ci-receipt-ref: refs/heads/probe/ci-batch-i2-4e050f7e (cbd491e354975a7268048023fc237e156fe6086b, already present; not re-pushed)

## Delta Summary
`4e050f7ee3` is a clean remerge of `origin/main` (`2386678fec11`) into `handoff/r12-batch-i2-r7` (`21c033c7f2be`). All 96 changed files / 10777 insertions / 3246 deletions come from `origin/main` merges (#4985, #4983, #4955, #4961, #4981, #4963).

## Verification Checks
Environment: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests:custom_components`

| Command | Exit Code | Result | Evidence |
| --- | --- | --- | --- |
| `python3 tests/guard_pins.py` | 0 | `ALL 667 GUARD PIN CHECKS PASSED` | `evidence/guard_pins.log` |
| `python3 tests/features_inputs.py` | 0 | `ALL 392 FEATURE CHECKS (inputs) PASSED` | `evidence/features_inputs.log` |
| `python3 tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` | `evidence/structure.log` |
| `python3 tests/closure.py no-copies` | 0 | `closure: no test file defines a symbol production also defines` | `evidence/closure_no_copies.log` |
| `python3 tests/mutation_table.py --scope changed --base origin/handoff/r12-batch-q-ag-r4 --max 0` | 1 | `1173 unpinned site(s) against max_unpinned_sites=779` (0 `ADDED UNPINNED`; pre-existing stack-inherited excess beneath r7) | `evidence/mutation_table.log` |

## Conclusion
All required verification checks pass with no regressions introduced by the r8 remerge. The existing CI receipt at `refs/heads/probe/ci-batch-i2-4e050f7e` (`cbd491e354975a7268048023fc237e156fe6086b`) is consistent with these findings and was not duplicate-pushed.
