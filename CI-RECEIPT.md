# CI Receipt: `b170718fa5aad1f289709b6bb3cf0154c3984b61`

- Ref: `origin/handoff/r12-pr4964-r6` (`b170718fa5aad1f289709b6bb3cf0154c3984b61`)
- Base: `origin/main` (`ae18a63e4df35cc7dcfc8ab00ca944a005c95529`)
- Prior certified head: `9ccce04a6ab22299bb327945402bd2c98099e2f0`
- Environment: detached worktree on CI host (Linux, Python CI venv)

## Results

| check | rc | summary |
|---|---:|---|
| `git merge-tree --write-tree origin/main HEAD` | 0 | `f6b4f2d55bd70929149009d4cbd6cbc64a2e518d` |
| `closure.orphan_files()` | 0 | `[]` (`r12_solve_frame_ab.py` classified) |
| `tests/closure.py no-copies` | 0 | passed |
| `tests/env_drift.py --claims-only origin/main` | 0 | `claims hygiene: origin/main ok` |
| `tests/guard_pins.py` | 0 | `ALL 662 GUARD PIN CHECKS PASSED` |
| `tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` |
