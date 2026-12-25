VERDICT: INCOMPLETE
head=8846b9404fddc30afd8907abf46436edc0d83bc1
box=ciproxy-d-red-list-8846b940-1 (box 1 of 2)
tree=e6448691b4409e23c8ef2ccfae713411a451f650
GOLDEN_REF=origin/main  GOLDEN_MODE=strict (run.sh default)  PYTHONPATH=tests/hastub
pool: run.sh default order, 47 invocations less tests/entities.py and tests/stress.py = 45; box 1 takes the first 23 (odd split).

== backtest.py at three bare trees: check 'storage pays where the spread is wide, beyond any arm asymmetry'
  8846b9404fddc30afd8907abf46436edc0d83bc1: ok   storage pays where the spread is wide, beyond any arm asymmetry
  8846b9404fddc30afd8907abf46436edc0d83bc1: ALL 25 BACKTEST CHECKS PASSED rc=0
  5f298b3f2dbd50efe0baae95f06e044ea5a18a7f: FAIL storage pays where the spread is wide, beyond any arm asymmetry  [typical +1.98 vs flat null +1.02 SEK/day at 750 L]
  5f298b3f2dbd50efe0baae95f06e044ea5a18a7f: 1 of 25 BACKTEST CHECKS FAILED rc=1
  2d960d090165f03f968d9f9980b2b1939ec28733: ok   storage pays where the spread is wide, beyond any arm asymmetry
  2d960d090165f03f968d9f9980b2b1939ec28733: ALL 25 BACKTEST CHECKS PASSED rc=0

== planned scripts (rc / seconds)
  env_drift_claims rc=0 seconds=1
  closure_selftest rc=0 seconds=4
  features rc=0 seconds=1142

== FAIL lines (each with the 3 lines after it)

== last 40 lines of every script with rc != 0
VERDICT: INCOMPLETE
