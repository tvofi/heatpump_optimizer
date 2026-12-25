VERDICT: PASS

# ciproxy-job-d12-other-ff48499e-p1 (batch D, no-worse other rows, part 1 of 5)

head=ff48499e211bcdceb74b88ad853ea7b642af016c
harness=3a9e9e6f90121af54407e1108fa643d4573e1f82
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
rc=0
seconds=about 4400 (wall clock, 06:21 to 07:35 UTC)

Command (run once, detached, no rerun):
    ROWS=other.json bash d12_no_worse/run.sh ff48499e211bcdceb74b88ad853ea7b642af016c 1/5 python3

Result: `BOTH FAIL: 0`, `ONLY MAIN FAILS: 0`, `ONLY THE HEAD FAILS: 0`. The listed-rows step ran for both trees. The run log's final line is `RC=0`.

Published files:
- out-1/compare.txt
- out-1/figures.jsonl
- out-1/listed.jsonl
- out-1/listed.json
- out-1/run.log (the command's output)

Notes:
- Host paths were checked in the log and the output and none were found.
- Seat was blocked by a frugal inline-budget hook for part of the wait. It did not affect the run.
