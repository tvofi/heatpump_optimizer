VERDICT: INCOMPLETE (stopped)
head=b473372f319d310d1358f196327cb72532da1766
topic=ciproxy-d2-late-b473372f-tables

Planned commands:
- git fetch --unshallow --tags origin; probe refs fetch; detached checkout of b473372f: DONE (rc 0)
- bash d2_late/run.sh tables: STARTED, rc NOT RECORDED. The run stopped before its exit status was written: an orchestrator STOP arrived ("Replaced by a newer commit") while the run was in progress. The run's own log is empty.

What exists in d2_late/out (published as produced, not verified against a completed run):
- tables-before.jsonl (51 lines)
- tables-head.jsonl (45 lines)
- tables-main.jsonl (51 lines)

Not established: any PASS/FAIL outcome for the tables run. The head file has fewer rows than the before and main files, so it is partial.
No path of the box is in the published files (checked).
Read of the box's branch CI state: not done here.
