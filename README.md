Measurement: the 68 combi rows D2's latest-charge plan was made for, v11.2.0 against the head without that plan (A) and with one rule for how
hard a hot-water charge runs (B). Changes no branch. From a full checkout (`git fetch --unshallow --tags origin` first, then fetch
probe/d2-late-off and probe/d2-late-level so that the commits are there), with this ref's d12_no_worse directory laid over it. Four boxes; run
ONLY your part:

part 1: `ROWS=late68.json bash d12_no_worse/run.sh b1b5665b39f96cc8fcdfcf3981c3bea065384117 0/2 python3 ab7f45c2ad693af71ac60614e56cfc76a5e91581`
part 2: `ROWS=late68.json bash d12_no_worse/run.sh b1b5665b39f96cc8fcdfcf3981c3bea065384117 1/2 python3 ab7f45c2ad693af71ac60614e56cfc76a5e91581`
part 3: `ROWS=late68.json bash d12_no_worse/run.sh 92f1b57b1671f4860a41ec7e230a80a2967c2f50 0/2 python3 ab7f45c2ad693af71ac60614e56cfc76a5e91581`
part 4: `ROWS=late68.json bash d12_no_worse/run.sh 92f1b57b1671f4860a41ec7e230a80a2967c2f50 1/2 python3 ab7f45c2ad693af71ac60614e56cfc76a5e91581`

Exit 2 is an answer, not a fault. Publish the d12_no_worse/out-* directory whole and the console text. Name the processor and the time taken.
Judge nothing, repair nothing.
