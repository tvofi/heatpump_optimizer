# CI Receipt: `10ad63edeb65690c551e9fcf73223a6b6f2d08d6`

- Ref: `origin/handoff/r12-pr4966-r7` (`10ad63edeb65690c551e9fcf73223a6b6f2d08d6`)
- Base: `origin/main` (`ae18a63e4df35cc7dcfc8ab00ca944a005c95529`)
- Prior certified head: `7051b43ecab93fcd6ffe15c7e007198eaad0f837`
- Environment: detached worktree on CI host (Linux, Python CI venv)

## Results

| check | rc | summary |
|---|---:|---|
| `git merge-tree --write-tree origin/main HEAD` | 0 | `b0323124e5e7d467d5d56659167a1245fdd81f0d` |
| `closure.orphan_files()` | 0 | `[]` (`learner_state_bits.py` classified) |
| `tests/features_inputs.py` | 0 | `ALL 393 FEATURE CHECKS (inputs) PASSED` |
| `tests/guard_pins.py` | 0 | `ALL 661 GUARD PIN CHECKS PASSED` |
| `tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` |
| `tests/closure.py no-copies` | 0 | passed |
| `tests/env_drift.py --claims-only origin/main` | 0 | `claims hygiene: origin/main ok` |
| `tests/mutation_table.py --scope changed --base origin/main --max 0` | 0 | `MUTATION TABLE PASSED (empty pool)` |
