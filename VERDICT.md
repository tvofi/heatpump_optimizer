Fix review: merge 94706ca3e049469bae66b53463d5687c6690d4ae
bus-nonce: 5e8155fe3d3f8ff1c410e744e6f5d98e

Round: P0-A r2 (branch `origin/handoff/r12-hotfix-closure-selftest-r2`, head `94706ca3e049469bae66b53463d5687c6690d4ae`, `origin/main` `ae18a63e4df35cc7dcfc8ab00ca944a005c95529`).
Diff: `tests/closure.py` ONLY (`+18/-11`, 0 prod, 0 `.github/`, 0 version/claim files).

## Prior blocking finding resolved

- `_selftest_coverage_reuse` now collects `yml_lines[i + 1].strip()` for every line containing `"tests/closure.py select"` rather than filtering on `"restore_base" in ln`, and asserts `pinned_expr` finds non-empty hits all matching `steps.covkey.outputs.restore_base`.
- **Null Control A** (`restore_base` -> `base`, 1 of 2 lines): **`rc=1`** (caught).
- **Null Control B** (`restore_base` -> `origin/main`, 1 of 2 lines): **`rc=1`** (caught).

## Independent checks

- RESULT `tests/closure.py selftest` (unmodified): rc=0 `ALL 137 closure shrink pins PASSED`
- RESULT null-control A (`restore_base` -> `base`): rc=1 (caught)
- RESULT null-control B (`restore_base` -> `origin/main`): rc=1 (caught)
- RESULT `tests/closure.py no-copies`: rc=0 `closure: no test file defines a symbol production also defines`
- RESULT `tests/structure.py`: rc=0 `STRUCTURE RATCHET PASSED` (`module_excess_loc 19640 <= 19640`, `in_function_copies 0 <= 0`, 0 raises)
- RESULT `tests/mutation_table.py --scope changed --base origin/main --max 0`: rc=0 `MUTATION TABLE PASSED (empty scope)`
- RESULT `tests/env_drift.py --claims-only origin/main`: rc=0 `claims hygiene: origin/main ok`
