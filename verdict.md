Fix review: blocked 4b49eb5782f0f08b2e65fdc3bb7160003a236cd7 null-control-escape: mutating one --diff line from steps.covkey.outputs.restore_base to steps.covkey.outputs.base passes selftest (rc=0) because the filter drops any line lacking the restore_base substring

Round: P0-A (branch `origin/handoff/r12-hotfix-closure-selftest`, head `4b49eb5782f0f08b2e65fdc3bb7160003a236cd7`, `origin/main` `ae18a63e4df35cc7dcfc8ab00ca944a005c95529`).
Diff: `tests/closure.py` ONLY (`+11/-9`, 0 prod, 0 `.github/`, 0 version/claim files).

## Blocking finding

1. **Null-control escape in `_selftest_coverage_reuse` (`tests/closure.py:4226-4230`)**:
   - The pin filters `yml.splitlines()` with `if "--diff" in ln and "restore_base" in ln`, and `pinned_expr` only requires `len(hits) >= 1` and all *remaining* hits identical.
   - **Null control A (FAIL — escapes pin)**: Replacing one of the two `--diff "${{ steps.covkey.outputs.restore_base }}"` lines in `.github/workflows/tests.yml` (line 1033 or 1080) with `--diff "${{ steps.covkey.outputs.base }}"` drops the mutated line from `hits`. `pinned_expr` sees only the untouched line (`len(hits) == 1`) and returns `"steps.covkey.outputs.restore_base"` -> `tests/closure.py selftest` exits **`rc=0`** (`ALL 137 closure shrink pins PASSED`).
   - **Null control B (control — caught)**: Replacing one line with `--diff "${{ steps.covkey.outputs.restore_base_BAD }}"` keeps `"restore_base"` in the line, so `hits` has 2 diverging lines -> `tests/closure.py selftest` exits **`rc=1`** (`FAIL the push arm's plan comes from select at the restored base`, `1 of 137 closure shrink pins FAILED`).
   - **Fix**: Filter the `hits` by the `closure.py select` invocation (e.g. every `--diff` line immediately following `tests/closure.py select` in `tests.yml`) rather than filtering on `"restore_base" in ln`, so changing a line to `base`, `origin/main`, or `HEAD~1` stays in `hits` and fails the pin.

## Independent checks

- RESULT `tests/closure.py selftest` (unmodified): rc=0 `ALL 137 closure shrink pins PASSED`
- RESULT null-control A (`restore_base` -> `base`, 1 of 2 lines): rc=0 (ESCAPED — blocking)
- RESULT null-control B (`restore_base` -> `restore_base_BAD`, 1 of 2 lines): rc=1 (caught)
- RESULT `tests/closure.py no-copies`: rc=0 `closure: no test file defines a symbol production also defines`
- RESULT `tests/structure.py`: rc=0 `STRUCTURE RATCHET PASSED` (`module_excess_loc 19640 <= 19640`, `in_function_copies 0 <= 0`, 0 raises)
- RESULT `tests/mutation_table.py --scope changed --base origin/main --max 0`: rc=0 `MUTATION TABLE PASSED (empty scope)`
- RESULT `tests/env_drift.py --claims-only origin/main`: rc=0 `claims hygiene: origin/main ok`
