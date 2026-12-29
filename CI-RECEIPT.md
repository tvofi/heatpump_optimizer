# CI Receipt: Batch Q-AG r7 0-site

- Target SHA: `d55fe19c9a8ca73c15feb725e75e0a80a0a9d364`
- Ref: `origin/handoff/r12-cloud-qag7-zero`
- Golden ref: `b9ff3afe386d9757ec42672c0ca2a583fd4bfdfb`
- Mutation base: `7230e29346aadd6ba5f0a0d82ca12afeed836438`
- Environment: Python 3.14.7 (linux), `INTEL(R) XEON(R) PLATINUM 8581C CPU @ 2.10GHz`, BLAS `Haswell`, numpy 2.5.5, scipy 1.18.1
- Env vars: `TMPDIR=/var/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`
- Status: FAIL

## Results

| # | Command | Exit | Notes |
| --- | --- | --- | --- |
| 1 | `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=b9ff3afe386d9757ec42672c0ca2a583fd4bfdfb ./tests/run.sh` | -1 (timeout) | Terminated at 600s command timeout; 2 sub-scripts FAILED before timeout |
| 2 | `PYTHONPATH=tests/hastub python3 tests/entities.py` | -1 (timeout) | Terminated at 600s command timeout |
| 3 | `PYTHONPATH=tests/hastub python3 tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` |
| 4 | `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py --mypy` | 1 | 3 of 5 checks FAILED (missing pinned `mypy==2.4.1`, `homeassistant-stubs==2026.9.3`, `scipy-stubs`) |
| 5 | `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base 7230e29346aadd6ba5f0a0d82ca12afeed836438 --max 0` | 0 | `294 unpinned site(s) of 12791 candidate sites, 298 at the ratchet base 7230e29346aadd6ba5f0a0d82ca12afeed836438; the ledger agrees with the deterministic inventory` / `MUTATION TABLE PASSED (empty pool)` |

## MODE line

`MODE: FULL -- every test script runs, nothing is scoped out.`
`reason: tests/closure.py changes the gate itself, so every closure is suspect`

## FAIL lines

- Check 1 (`tests/run.sh`):
  - `[17:22:13] FAILED python3 tests/features.py (154s)`
  - `[17:29:23] FAILED python3 tests/env_drift.py --all b9ff3afe386d9757ec42672c0ca2a583fd4bfdfb (591s)`
- Check 4 (`tests/typing_ruler.py --mypy`):
  - `FAIL mypy is pinned at 2.4.1  [found nothing]`
  - `FAIL homeassistant-stubs is pinned at 2026.9.3  [found nothing]`
  - `FAIL every third-party requirement is installed  [scipy-stubs absent; import-not-found would be non-zero]`
  - `3 of 5 typing-ruler checks FAILED`

