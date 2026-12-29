# CI-RECEIPT — r12-ciproxy-batch-p-7230e293

- Job: `r12-ciproxy-batch-p-7230e293`
- Target: `origin/handoff/r12-batch-p-r5-over-r9g` @ `7230e29346aadd6ba5f0a0d82ca12afeed836438`
- Base: `b1df7c66a22824815f745e90a590281507df4f18`
- Env: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub`
- Python: `3.14.7 (linux)`, `numpy 2.5.5`, `scipy 1.18.1`
- MODE: `FULL -- every test script runs, nothing is scoped out.`
- MODE reason: `tests/closure.py changes the gate itself, so every closure is suspect`

## Exit Codes

| Check | Command | Exit Code | Notes |
| --- | --- | --- | --- |
| run.sh | `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=b1df7c66a22824815f745e90a590281507df4f18 ./tests/run.sh` | `-1` (timeout 10m) | `MODE: FULL`; passed `env_drift.py --claims-only` (1s), `closure.py selftest` (13s), `validate.py` (156s), `edge.py` (243s) before 10m timeout |
| entities | `python3 tests/entities.py` | `-1` (timeout 10m) | Still printing `ok` lines at 10m; no failure observed |
| structure | `python3 tests/structure.py` | `0` | `STRUCTURE RATCHET PASSED` |
| closure | `python3 tests/closure.py no-copies` | `0` | Passed |
| policy+brief | `node tools/policy/policy_lint.mjs && node tools/policy/brief_lint.mjs` | `0` | Passed |
| mutation_table | `python3 tests/mutation_table.py --scope changed --base b1df7c66a22824815f745e90a590281507df4f18 --max 0` | `0` | `MUTATION TABLE PASSED (empty pool)` |

Status: FAIL
