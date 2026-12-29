# CI Receipt: `4b49eb5782f0f08b2e65fdc3bb7160003a236cd7`

- Ref: `origin/handoff/r12-hotfix-closure-selftest` (`4b49eb5782f0f08b2e65fdc3bb7160003a236cd7`)
- Base: `origin/main` (`ae18a63e4df35cc7dcfc8ab00ca944a005c95529`)
- Diff: `tests/closure.py` (`+11/-9`, 1 file)
- Environment: detached worktree on CI host (Linux, Python CI venv)

## Results

| check | rc | summary |
|---|---:|---|
| `python3 -I tests/closure.py selftest` | 0 | `ALL 137 closure shrink pins PASSED` |
| null-control A (mutate 1 `--diff` line: `restore_base` -> `base`) | 0 | ESCAPED (`ALL 137 closure shrink pins PASSED`) — blocks merge |
| null-control B (mutate 1 `--diff` line: `restore_base` -> `restore_base_BAD`) | 1 | `1 of 137 closure shrink pins FAILED` |
| `python3 -I tests/closure.py no-copies` | 0 | `closure: no test file defines a symbol production also defines` |
| `python3 tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` |
| `python3 tests/mutation_table.py --scope changed --base origin/main --max 0` | 0 | `MUTATION TABLE PASSED (empty scope)` |
| `python3 tests/env_drift.py --claims-only origin/main` | 0 | `claims hygiene: origin/main ok` |
