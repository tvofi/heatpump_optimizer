VERDICT: INCOMPLETE (stopped)

Planned commands:
- `bash d2_late/run.sh tables` (detached, one run): NOT RUN to completion. Stopped by an orchestrator STOP ("Superseded by a newer commit: end now.").

head=1a99926ea056439ce170b2eb9387240d8ff73da3
target=ciproxy-d2-late3-1a99926e-tables
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee (fetched, probe refs fetched)
python=3.14.7
numpy=2.5.5

What ran:
- Repository unshallowed, probe refs fetched, detached checkout of the head: done.
- `bash d2_late/run.sh tables` was started twice. The first start ended without writing an exit code (empty log, no rc file); the second was killed when the STOP arrived. Neither produced a completed measurement.
- The run's partial jsonl output is not published: a stopped run is not a measurement.
- The run's log is empty; no exit code was recorded for a completed run.

Not done: the `tables` measurement itself (no completed rc, no VERDICT: PASS or FAIL).
Nothing was pushed other than this RESULT.md.
