# CI Receipt: r12-ciproxy-xeon-combi-327e9b6c

- Commit: `327e9b6c09e1fb70714ef4ca7d484afe69212957` (`handoff/r12-cloud-combi-r2`)
- Base: `b9ff3afe386d9757ec42672c0ca2a583fd4bfdfb`
- Status: FAIL

## Exit Codes
- (1) `env_drift.py --all`: 0 (completed; output written cleanly before parent shell 10m timeout)
- (2) `entities.py`: TIMEOUT (-1 after 10m due to VM contention)
- (3) `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=b9ff3afe386d9757ec42672c0ca2a583fd4bfdfb ./tests/run.sh`: TIMEOUT (-1 after 10m; `env_drift.py --claims-only` ok, `closure.py selftest` ok, `validate.py` ok, `edge.py` ok, interrupted at `backtest.py`)
- (4) `typing_ruler.py --mypy`: 1

## MODE Line
```
  MODE: SCOPED -- 42 script(s) run, 2 scoped out.
```

## Verbatim Drift Lines (`env_drift.py --all`)
```
  MAY-DRIFT direct_flow_carnot: 387 leaves moved (#1207 keep-gate (2e-2 -> 2e-5), widened)
1 MAY-DRIFT SCENARIO(S) MOVED, plan only
NO UNCLAIMED DRIFT: 57 scenario(s) checked against b9ff3afe386d9757ec42672c0ca2a583fd4bfdfb
NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes
```

## FAIL Lines (`typing_ruler.py --mypy`)
```
  FAIL mypy is pinned at 2.4.1  [found nothing]
  FAIL homeassistant-stubs is pinned at 2026.9.3  [found nothing]
  FAIL every third-party requirement is installed  [scipy-stubs absent; import-not-found would be non-zero]
REFUSING to measure. A count from an unpinned tool is not the
3 of 5 typing-ruler checks FAILED
```
