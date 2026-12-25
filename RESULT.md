VERDICT: PASS
head=b473372f319d310d1358f196327cb72532da1766
target=ciproxy-d2-late-b473372f-installs (no pull request, no other push)

Setup: git fetch --unshallow --tags origin; probe refs fetched; detached checkout of b473372f319d310d1358f196327cb72532da1766 (HEAD confirmed). Python 3.14.7 with numpy. boxlint: in place.

Commands:
- `bash d2_late/run.sh installs` : rc=0, ran detached, see d2_late/out/run.log (copy of the run log).

Output folder: d2_late/out (installs.txt, installs-main.jsonl, installs-before.jsonl, installs-head.jsonl, q.jsonl, q231.txt, run.log).

FAIL lines: none in the run log. No Traceback. The planted controls (`FAIL a<N>:`, `FAIL hb:`) do not appear in this log, so this record does not show them firing; it reports rc=0 only.

Summary from the run's last lines: largest ratio head/main 5.14 (row 271, head cpu 5.14x main); head longest row 23.45 s vs main longest 11.04 s; head sum 94.4 vs main sum 73.9. These are measurements, not pass/fail criteria of this job.
