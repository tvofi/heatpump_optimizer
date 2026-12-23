batch=988c80f81bb79dd1df5284aba8596b125f4f68d1
tree=bc37cda2c8ece20efe69c5b8412f3401aac15042
base=a19c1343a92f5416c3eb996dfde7bcd195866e54
part=a
run.sh-shard1 rc=1 seconds=879 (MODE: FULL -- every test script runs, nothing is scoped out.; SHARD: 1/6)
structure rc=0 seconds=37
policy_lint rc=0 seconds=77
brief_lint rc=0 seconds=159
closure-no-copies rc=0 seconds=12
VERDICT: RUNNING red=tests/stress.py

FAIL lines (tests/stress.py, from run.sh shard 1/6):
  FAIL every scenario's solve costs what it should, in CPU, for this machine  [shoulder/tariff+pv+cycle used 12672 ms of CPU = 410x the 30.9 ms reference measured beside it (budget 387x)]
  1 of 136 STRESS CHECKS FAILED
  >>> FAILED: python3 tests/stress.py

stress same-host sweep CPU line:
  whole sweep: 130.3 s of solver CPU against 1.8 s of reference CPU = 72.91x; same-host sweep CPU: 130.3 s vs baseline 127.8 s = 1.0190x over 54 scenario(s); factor is 1.414x (reference ratio 72.91x vs fallback 68.54x)

Pending: stress.py re-run alone under tests/gate_lock.py (label ciproxy) and once on a plain checkout of BASE; their rcs follow in the final RESULT.md.
