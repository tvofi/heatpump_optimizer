# ciproxy-job-d12-d2combi-12432522

Decision: whether batch D2 makes the layered and mixed houses worse.

Head: 12432522c41a5ec14a6d9f09d9547fc68b52841b (batch D2)
Checkout: c60b694056ab13481c3d6ee75f4aba9860d337ed (detached, the pinned commit)
Python: 3.14.7 | numpy: 2.5.5

## Planned commands

1. `git fetch -q --unshallow --tags origin` and fetch of handoff-wip/r12-d12-layered2-e404079a and probe/d2-head: present, `git cat-file -t 12432522c41a5ec14a6d9f09d9547fc68b52841b` = commit (rc 0)
2. `HOURS=36 ARMS="split top mean" HOUSES="0 1 2" bash d12_layered/layered.sh "v112 e404079adf98ea003934175514dabc22ca56fb77;d2 12432522c41a5ec14a6d9f09d9547fc68b52841b"` (detached): rc 0

## Result

Last line of table.txt: `90 lives of 90, 0 failed: COMPLETE`

Published files (ref ciproxy/job-d12-d2combi-12432522, under d12_layered/out-layered/):
- table.txt
- all.jsonl (90 records)
- err.txt (empty)

Partial output was not published every 30 minutes: the run wrote its log only at the end, so the first publish is this final one.

VERDICT: PASS
