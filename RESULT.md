# ciproxy-job-d12-times-58c359c2: the time table of batch D's combi houses

head=58c359c2c7e6d084a8fdeeeca18c93850b226031
harness=5a441bfea364022e5bbad31bd3516ac458c92341
main=0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c
before=6664c6cbdda3778e01beb44e56353c5b0ec9466f
rounds=ff48499e211bcdceb74b88ad853ea7b642af016c

Command: `bash d12_times/times.sh 58c359c2c7e6d084a8fdeeeca18c93850b226031 python3`
rc=0
seconds=660 (cumulative: main 107, before 220, rounds 467, head 660; run detached)
CPU: Intel(R) Xeon(R) Processor @ 2.10GHz, 4 cores (nproc)
Python: 3.14.7, numpy importable; PYTHONPATH not set (times.py is not a test script)
Nothing else was run on the box during the timing.

Published: d12_times/out/{main,before,rounds,head}.jsonl, d12_times/out/table.txt, d12_times/out/command.log

Summary (24 houses per tree, sums over the houses):
- main: rows 1442196, walks 1398, builds 394, cpu 100.58 s
- before: rows 2074057, walks 3135, builds 664, cpu 107.65 s
- rounds: rows 3367359, walks 8036, builds 1513, cpu 239.14 s
- head: rows 2753442, walks 5934, builds 1195, cpu 187.23 s

Plan comparison: head's plan equals rounds' plan on every house except two (limit 50 zones 1 air +0; limit 60 zones 1 air +0), where the table reads PLAN NOT AS ROUNDS.

VERDICT: PASS
