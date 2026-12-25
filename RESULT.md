VERDICT: INCOMPLETE (stopped)

head=ff48499e211bcdceb74b88ad853ea7b642af016c
harness=3a9e9e6f90121af54407e1108fa643d4573e1f82
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
job=ciproxy-job-d12-combi-ff48499e-p1 (batch D, no-worse combi rows, part 1 of 5)

Command: ROWS=combi.json bash d12_no_worse/run.sh ff48499e211bcdceb74b88ad853ea7b642af016c 1/5 python3

Planned commands:
- ROWS=combi.json bash d12_no_worse/run.sh ... 1/5 python3 : NOT COMPLETED (stopped; no rc recorded)

What ran: the box set up (unshallow, refs fetched, both commits verified, harness checked out detached). The run started at 03:36 UTC and reached "main solved: 464 lines, 1072 s" in its log. It was then ended by an orchestrator STOP (inbox command received at about 03:57 UTC) before it wrote its exit code. d12_no_worse/out-1 is empty: no compare.txt, figures.jsonl or listed.jsonl were produced.

Result: no measurement. The comparison is not available from this box.

Inbox: CMD 1 STOP "The solver changes once more for combi houses: this measurement is superseded. After publishing what you have, claim the next job from the queue." Per the claim rules, this seat does not claim after a STOP, so no further job was claimed.

Command output (paths replaced with <home>): see command-output.txt in this ref.
