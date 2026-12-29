# CI-PROXY RECEIPT — r12-ciproxy-4958-c5f63ab8

- Target: `c5f63ab8f2a117d5f5009edd2bd9e9111ffb4a0d` (`origin/handoff/r12-pr4958-r5-over-r9g`)
- Base: `b1df7c66a22824815f745e90a590281507df4f18`
- Return ref: `refs/heads/probe/ci-4958-c5f63ab8`
- Environment: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub`
- MODE: `MODE: SCOPED -- 41 script(s) run, 3 scoped out.`

## Exit Codes

| Check | Exit Code | Notes |
| --- | --- | --- |
| `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=b1df7c66a22824815f745e90a590281507df4f18 ./tests/run.sh` | `TIMEOUT` (still running after 600s shell limit) | Passed so far: `env_drift.py --claims-only`, `closure.py selftest`, `validate.py`, `edge.py`, `backtest.py`, `env_drift.py --all`, `boost_drift_replay.py`, `optimality.py`, `plan_view.py` |
| `python3 tests/entities.py` | `TIMEOUT` (600s shell limit) | Incomplete during `gate_lock` tests |
| `python3 tests/structure.py` | `0` | Passed |
| `python3 tests/closure.py no-copies` | `0` | Passed |
| `node tools/policy/policy_lint.mjs` | `0` | Passed |
| `node tools/policy/brief_lint.mjs` | `0` | Passed |
| `python3 tests/mutation_table.py --scope changed --base b1df7c66a22824815f745e90a590281507df4f18 --max 0` | `0` | Passed (empty production scope; 68 unpinned of 12451 candidate sites) |

Status: FAIL
