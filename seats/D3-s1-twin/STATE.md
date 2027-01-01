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

## Order in force (coordinator, Fri 18:40 UTC)
Server kept 48 h longer: last new jobs Mon 2027-01-04 09:14 UTC, processes stop 12:09, deleted 12:14.
OUR cut: Mon 08:00 UTC (plain.py CUT); everything pushed by 09:00.
1. Every site with a recorded killer, that script only, one plain run, in ONE random order over all of them:
   random.Random(13).shuffle over the sorted site ids, written once to work/order.json (7,529 sites). Any
   finished prefix is a fair sample. A stale one (recorded script passes) then gets the other scripts of its
   closure (workers 13-15); if all pass, it is a finding candidate. The whole universe is now in scope.
2. Sites without a recorded killer are NOT run: all 589 carry a triage verdict (517 equivalent, 72 gap) and
   are in EQUIVALENT.tsv on the s1-twin ref; a cloud seat reads them. Run what that seat returns.
3. Rows of the earlier passes stay (they are not repeated: an open site is one without a verdict from its
   recorded script).
Message the coordinator once after the first 500 sites of the order (done, stale, survivors, rate per hour),
then at most one a day, or when something breaks. Rows and STATE.md pushed every hour (hourly.sh).
reprove.py (second pass over the stopped finder's findings) and the reports are still owed.

## History that matters for the report
- The forked runner is gone (three faults). Voided: 2,882 rows (skipped statements), 1,100 (parent crashed),
  77 (forked child without a current asyncio task), 16 (full /tmp). Of 62 forked kills re-checked, 61
  reproduced. Plain pass: one process per mutant, early stop at the first new failing check.
- Earlier rows adopted for s1, s2, s3 (sample 72/72); s4 had none.
- On the stripped tree harness_headers (16 fails) and entities (5) are red clean: only a new failing check counts.
- reprove.py was stopped at 18:31 UTC; run it when cores are free or before the reports (findings s1-71..74, s2-71..78, s4-71..73 partly
  driven, all survived behaviourally so far). s1-75, s3-71..75, s4-74 are census or reading checks.
- An earlier restart script of this seat may have killed other seats' test runs (12:56-13:28 UTC); reported.

## Still owed per part (s2, s4, s1, s3)
Triage survivors (equivalent vs gap vs wrong ledger script), D3.M1/M3/M4/M5, answer C1..C28, REPORT.md +
REPORT.json (dev/audit/config/finding.schema.json), ids D3-sN-71.., check_report.mjs clean, no machine paths,
under seats/D3-sN-twin/. Known open, do not re-report: D3-s1-01, D3-s3-02..05.

## Numbers at Fri 18:55 UTC
```
order 7529 done 46 stale 5 (another script kills 2, follow-up open 3, candidates 0) rate/h 142 hours 0.32 other {'not run': 7389, 'unreached': 12, 'void': 73, 'error': 5, 'timeout': 4}
nulls 40 red 0 []
workers 19
tracebacks 0
rows 3511
/dev/sda1       338G   48G  277G  15% /
```
