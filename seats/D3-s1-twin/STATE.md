# D3 twin finder, round 13: state for a successor

Seat: second finder of D3, parts s1-twin, s2-twin, s3-twin, s4-twin. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
Independent: never read the other finder's refs or folders (no -twin), nothing about planted faults, no issues.

## Where things are
- Rented box `hpo-burst`, everything under  (HOME= temp files and worker trees under
   (never /tmp: small memory disk). Deleted Sat 2027-01-02 12:14 UTC; processes stop 12:09.
  Never signal a process whose working directory is outside this seat's own trees.
- Code:  plain.py (the pass; `plain.py start 16`, `plain.py report`), d3_runner.py (sites(),
  disk_run(), swapped()), restart.sh (stops this seat's workers), reprove.py.
- Rows:  rows.jsonl is append-only: the LAST row of
  a (site, script) wins, status `void` withdraws it. *.void.jsonl are set aside, never counted.
- Owner-side: orchestration folder hpo-orch/r10s6/r13/d3-twins/ (push_rows.py [DIR sN], box/ = last pulled
  rows). Results refs refs/heads/handoff-wip/finder-r13-D3-sN-twin, pushed at least hourly.

## Order in force (coordinator, Fri 18:30 UTC)
1. First-group sites without a recorded killer (589, all triaged: 517 equivalent, 72 gap), riskiest files first.
2. (none: every site without a recorded killer is in group 1.)
3. Sites with a recorded killer: that script only, once, seeded spread over the files. If cut short: report the
   stale-kill rate with the sample size, list the rest by file as "ledger entry not rechecked", apart from
   "never examined".
Null control per script and per start (null.jsonl). One message to the coordinator when group 1 is done, or at
02:00 UTC with what is left; nothing between unless something breaks. Cut 11:30 UTC; rows, STATE.md and the
list of unexamined sites pushed by 11:45 UTC. This file is refreshed after each hour.

## History that matters for the report
- The forked runner is gone (three faults). Voided: 2,882 rows (skipped statements), 1,100 (parent crashed),
  77 (forked child without a current asyncio task), 16 (full /tmp). Of 62 forked kills re-checked, 61
  reproduced. Plain pass: one process per mutant, early stop at the first new failing check.
- Earlier rows adopted for s1, s2, s3 (sample 72/72); s4 had none.
- On the stripped tree harness_headers (16 fails) and entities (5) are red clean: only a new failing check counts.
- reprove.py was stopped at 18:31 UTC; run it after group 1 (findings s1-71..74, s2-71..78, s4-71..73 partly
  driven, all survived behaviourally so far). s1-75, s3-71..75, s4-74 are census or reading checks.
- An earlier restart script of this seat may have killed other seats' test runs (12:56-13:28 UTC); reported.

## Still owed per part (s2, s4, s1, s3)
Triage survivors (equivalent vs gap vs wrong ledger script), D3.M1/M3/M4/M5, answer C1..C28, REPORT.md +
REPORT.json (dev/audit/config/finding.schema.json), ids D3-sN-71.., check_report.mjs clean, no machine paths,
under seats/D3-sN-twin/. Known open, do not re-report: D3-s1-01, D3-s3-02..05.
