# CI-RECEIPT — r12-ciproxy-combi-bd31cd4b

- Target: `origin/handoff/r12-batch-r-plus-combi-layered` @ `bd31cd4bf8b9b4539c2efb6e6efcc71108b3c182`
- Stacked parent base: `b1df7c66a22824815f745e90a590281507df4f18`
- Return ref: `refs/heads/probe/ci-combi-full-bd31cd4b`
- Env: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub`

## Exit Codes

| Command | Exit Code | Notes |
|---|---:|---|
| `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=b1df7c66a22824815f745e90a590281507df4f18 ./tests/run.sh` | `-1` | 600s command timeout; `env_drift.py --claims-only` ok (1s), `closure.py selftest` ok (12s), `validate.py` ok (224s), `edge.py` ok (359s), `backtest.py` in progress |
| `python3 tests/entities.py` | `-1` | 600s command timeout |
| `python3 tests/structure.py` | `0` | PASS |
| `python3 tests/closure.py no-copies` | `0` | PASS |
| `node tools/policy/policy_lint.mjs` | `0` | PASS |
| `node tools/policy/brief_lint.mjs` | `124` | 30s timeout after passing carry-1308/1320/1330 with 0 errors |

## MODE Line

Not reached before 600s timeout.

## FAIL Lines

None observed before timeout.

Status: FAIL
