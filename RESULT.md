VERDICT: PASS

head=c158aae3f4da39f8004b8ca97910cedf7f108eb4
target=ciproxy/d2-abl-late (job ciproxy-d2-abl-late)
checkout: detached at c158aae3f4da39f8004b8ca97910cedf7f108eb4
python: Python 3.14.7 ; numpy: 2.5.5

Commands (each run once):
- bash d2_late/run.sh abl python3 TI 2 a15 a15rank : rc=0, wall ~26 min (started 13:19:51 UTC, finished about 13:46 UTC; the 25-minute partial point passed while it ran, so the output was pushed with the finished run)
NOT RUN: none

FAIL lines: none. No Traceback or Error lines in the log.
Host paths in d2_late/out or the log: none.

Log: d2_late/out/abl.log (56 lines). The log was copied from the run's own log file and is the record of the run.

Output listing of d2_late/out:
-rw-r--r-- 1 root root  6574 Dec 25 13:45 abl-a15.txt
-rw-r--r-- 1 root root 17691 Dec 25 13:37 rows-a15.jsonl
-rw-r--r-- 1 root root 17572 Dec 25 13:45 rows-a15rank.jsonl
-rw-r--r-- 1 root root 17580 Dec 25 13:28 rows-base.jsonl
