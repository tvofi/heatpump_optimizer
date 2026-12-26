# RESULT: job-stress-pair-outside-5fb7274c

head=5fb7274c056762f4f5d487efa63cbc50039c9732
target=5fb7274c056762f4f5d487efa63cbc50039c9732
main=5b44b10d9568a950a21596fb828b72a1576135c3
tree=9c826c5e714955b545ebe16eca0b8e6299db8777

prep rc=0 (2 s, logs/000.log)
old-1 rc=0 (28 s, logs/001.log)
new-1 rc=0 (26 s, logs/002.log)
old-2 rc=0 (27 s, logs/003.log)
new-2 rc=0 (25 s, logs/004.log)
old-3 rc=0 (24 s, logs/005.log)
new-3 rc=0 (28 s, logs/006.log)
agg rc=0 (0 s, logs/007.log)

NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: PART-PASS job-stress-pair-outside-5fb7274c, the plan lacks run.sh, structure, class_ratchet, policy_lint, no-copies, fold_ledger, @wave, @selftests

## Pair measurement: three stress.py scenarios, OLD = main 5b44b10d, NEW = 5fb7274c, six alternating processes

Each process is one tree and runs the three scenarios: stress.build_case(**combo) gives the solve (solve_cpu_ms) and the work counts (evals, simulate steps); stress.reference_solve() runs once before and once after each solve, and the reference is their mean. Ratio = solve CPU / reference CPU. NEW is the exact commit, so the run used --no-merge.

```
per tree, scenario, round: solve CPU ms, reference CPU ms, ratio, evals, simulate
OLD  shoulder/tariff+pv+cycle     r1  solve=    9708.1  ref=    30.0  ratio=  323.571  evals=3194  simulate=14401704
OLD  shoulder/tariff+pv+cycle     r2  solve=   10304.0  ref=    33.6  ratio=  306.261  evals=3194  simulate=14401704
OLD  shoulder/tariff+pv+cycle     r3  solve=    9015.4  ref=    27.5  ratio=  327.624  evals=3194  simulate=14401704
OLD  winter/tariff+cycle          r1  solve=    7394.2  ref=    27.7  ratio=  266.743  evals=2618  simulate=11870834
OLD  winter/tariff+cycle          r2  solve=    7797.3  ref=    30.8  ratio=  253.461  evals=2618  simulate=11870834
OLD  winter/tariff+cycle          r3  solve=    7168.5  ref=    27.7  ratio=  258.849  evals=2618  simulate=11870834
OLD  winter/tariff+pv+cycle       r1  solve=    7492.2  ref=    27.5  ratio=  272.411  evals=2618  simulate=11870834
OLD  winter/tariff+pv+cycle       r2  solve=    7817.9  ref=    33.9  ratio=  230.776  evals=2618  simulate=11870834
OLD  winter/tariff+pv+cycle       r3  solve=    7506.8  ref=    42.6  ratio=  176.398  evals=2618  simulate=11870834
NEW  shoulder/tariff+pv+cycle     r1  solve=    9496.3  ref=    27.9  ratio=  340.644  evals=3194  simulate=14401896
NEW  shoulder/tariff+pv+cycle     r2  solve=    9712.8  ref=    29.1  ratio=  334.037  evals=3194  simulate=14401896
NEW  shoulder/tariff+pv+cycle     r3  solve=   11950.9  ref=    36.1  ratio=  331.087  evals=3194  simulate=14401896
NEW  winter/tariff+cycle          r1  solve=    7280.9  ref=    27.8  ratio=  261.881  evals=2618  simulate=11871218
NEW  winter/tariff+cycle          r2  solve=    7438.5  ref=    30.5  ratio=  243.970  evals=2618  simulate=11871218
NEW  winter/tariff+cycle          r3  solve=    7950.9  ref=    28.6  ratio=  278.332  evals=2618  simulate=11871218
NEW  winter/tariff+pv+cycle       r1  solve=    7881.5  ref=    27.7  ratio=  284.457  evals=2618  simulate=11871218
NEW  winter/tariff+pv+cycle       r2  solve=    7334.6  ref=    27.6  ratio=  265.764  evals=2618  simulate=11871218
NEW  winter/tariff+pv+cycle       r3  solve=    7529.8  ref=    27.6  ratio=  272.865  evals=2618  simulate=11871218

median ratio per tree and scenario, and NEW/OLD:
shoulder/tariff+pv+cycle     OLD median=  323.571  NEW median=  334.037  NEW/OLD=1.0323  counts equal=False [(3194, 14401704)] [(3194, 14401896)]
winter/tariff+cycle          OLD median=  258.849  NEW median=  261.881  NEW/OLD=1.0117  counts equal=False [(2618, 11870834)] [(2618, 11871218)]
winter/tariff+pv+cycle       OLD median=  230.776  NEW median=  272.865  NEW/OLD=1.1824  counts equal=False [(2618, 11870834)] [(2618, 11871218)]

pair verdict: BATCH -- rows that differ: shoulder/tariff+pv+cycle (counts differ old=[(3194, 14401704)] new=[(3194, 14401896)]) | winter/tariff+cycle (counts differ old=[(2618, 11870834)] new=[(2618, 11871218)]) | winter/tariff+pv+cycle (NEW/OLD 1.1824 outside 5 %; counts differ old=[(2618, 11870834)] new=[(2618, 11871218)])
```
