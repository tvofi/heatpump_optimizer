# CI Receipt: `59a3a3fa1d7fd9ec1565bdae2236200105b37252`

- Ref: `origin/handoff/r12-pr4970-r10` (`59a3a3fa1d7fd9ec1565bdae2236200105b37252`)
- Base: `origin/main` (`ae18a63e4df35cc7dcfc8ab00ca944a005c95529`)
- Prior certified head: `e760bbdd5d85b1bff5ece4b29484d59689ee1926`
- Environment: detached worktree on CI host (Linux, Python CI venv)

## Results

| check | rc | summary |
|---|---:|---|
| `git merge-tree --write-tree origin/main HEAD` | 0 | `df83a9efd64e5c368d34e607ca3f77d500771bc1` |
| `closure.orphan_files()` | 0 | `[]` (`disinfection_{cycle,guarded,reopen,solve}.py` classified) |
| `tests/closure.py no-copies` | 0 | passed |
| `tests/env_drift.py --claims-only origin/main` | 0 | `claims hygiene: origin/main ok` |
| `tests/guard_pins.py` | 0 | `ALL 663 GUARD PIN CHECKS PASSED` |
| `tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` |
