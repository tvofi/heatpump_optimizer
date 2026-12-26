# ciproxy-job-d2-rooms3-91f68a37

VERDICT: PASS

Head: 91f68a37227cf7dc7e883cef67c467bd95754395 (D2 new head). Main: ab7f45c2ad693af71ac60614e56cfc76a5e91581.
Probe overlay: d12_no_worse from probe/job-d2-rooms3-91f68a37 at 61e81e0399162c64e7e46809baf181f3cb475997.
Command: `ROWS=rooms3.json bash d12_no_worse/run.sh 91f68a37227cf7dc7e883cef67c467bd95754395 0/1 python3 ab7f45c2ad693af71ac60614e56cfc76a5e91581; mv d12_no_worse/out-0 d12_no_worse/out-cure`
Command rc: 0 (exit 0: every row has a word and none is worse).
Processor: Intel Xeon @ 2.10GHz, 4 cores, Python 3.14.7, numpy 2.5.5.
Time taken: 49 s for run.sh (181 s including unshallow and fetches).
Rows: 3 of 3 given: 2 better, 1 equal. Worse: 0. Incomplete: 0. Not played: 0.
Note: the console reports "STORE KEPT HOT FOR NOTHING: 2" (table cells 15 and 17). Recorded as printed; not judged here.
Nothing repaired or re-recorded. Console text is in console.txt; the full output is in d12_no_worse/out-cure.
