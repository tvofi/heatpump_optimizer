Branch: handoff/r12-owner-combi-layered
Head: 12331b7992d4ed6a182f8f968810c605e2ff4c9a
Status: FAIL
Checks: stress.py, backtest.py, features_dhw.py, features_model.py, structure.py

## Summary

| Check | Exit | Pass / Total | Time (s) | Notes |
|---|---:|---:|---:|---|
| `tests/stress.py` | 1 | 138 / 139 | 2909.24 | 1 failed (`winter/tariff+cycle`, `winter/tariff+pv+cycle` per-scenario ratio) |
| `tests/backtest.py` | 0 | 25 / 25 | 412.57 | ALL 25 BACKTEST CHECKS PASSED |
| `tests/features_dhw.py` | 0 | 81 / 81 | 32.38 | ALL 81 FEATURE CHECKS (DHW SEAM) PASSED |
| `tests/features_model.py` | 0 | 726 / 726 | 421.46 | ALL 726 FEATURE CHECKS (MODEL SEAM) PASSED |
| `tests/structure.py` | 2 | 28 / 28 | 487.34 | 2 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED |

## Failure / Action Lines

### `tests/stress.py` (rc=1)
```
  FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 253.1x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 251.3x over 3 re-solves (min 233.6x, max 255.1x); winter/tariff+pv+cycle at 216.3x its reference vs its own budget 212.0x (recorded 70.7x x 3); confirmed at median 247.9x over 3 re-solves (min 246.2x, max 289.6x)]
1 of 139 STRESS CHECKS FAILED
```
(Note: solver-work baseline comparison against `origin/main` at `5611498b4ebc` passed 54/54 at 1.80x with 0 re-planned; whole-solve CPU median was 0.932x; production calls passed 20/20.)

### `tests/structure.py` (rc=2)
```
########## 2 metric(s) IMPROVED and not yet recorded ##########
  metric                                 budget     measured      delta
  class_excess_loc                        15340        15337         -3  BETTER (lower is better)
  module_excess_loc                       19550        19544         -6  BETTER (lower is better)
2 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED
```
