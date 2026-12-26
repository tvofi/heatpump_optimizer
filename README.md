Measurement: eight combi houses at four price draws, v11.2.0 against batch D2 (ca2af75a) and against D2 with one rule for how hard a hot-water
charge runs (92f1b57b). Changes no branch. From a full checkout (`git fetch --unshallow --tags origin` first, then fetch probe/d2-gate and
probe/d2-late-level so that the commits are there), with this ref's d12_no_worse directory laid over it. ONE box runs both, one after the other:

`ROWS=eight.json bash d12_no_worse/run.sh 92f1b57b1671f4860a41ec7e230a80a2967c2f50 0/1 python3 ab7f45c2ad693af71ac60614e56cfc76a5e91581; mv d12_no_worse/out-0 d12_no_worse/out-b`
`ROWS=eight.json bash d12_no_worse/run.sh ca2af75a9dacc7068d1746f81383be35eba31db9 0/1 python3 ab7f45c2ad693af71ac60614e56cfc76a5e91581; mv d12_no_worse/out-0 d12_no_worse/out-d2`

Exit 2 is an answer, not a fault. Publish d12_no_worse/out-b and d12_no_worse/out-d2 whole and the console text. Name the processor and the
time taken. Judge nothing, repair nothing.
