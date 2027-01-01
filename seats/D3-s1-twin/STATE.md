# D3 twin finder, round 13: state for a successor

Seat: second finder of D3, parts s1-twin, s2-twin, s3-twin, s4-twin. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
Independent: never read the other finder's refs or folders (no -twin), nothing about planted faults, no issues.

## Where things are
- First test machine (rented): bin/ (code), work/ (rows, traces, logs) under the seat's directory; worker trees wK, trees
  for trials cK, temp directories tmpK. Never /tmp. Deleted Mon 2027-01-04 12:14 UTC; processes end 12:09, last new jobs 09:14.
  Never signal a process whose working directory is outside this seat's own trees (stopw.sh TREE... does that).
- Second test machine (shared with builders): d3x in its memory disk; nice 15, at most 8 processes, stop2.sh stops ours.
  Its rows carry `"machine": "second"`. It is 5 to 15 times slower per run while builders use it.
- Owner-side copies of every script: orchestration folder r13/d3-twins/. hourly2.sh there is the loop: rows exchanged
  between the machines every 20 min (sync.py), all four refs and this file pushed every hour (push_rows.py).
- Rows: rows.jsonl is append-only; the LAST row of a (site, script) wins, status `void` withdraws it.

## The runners
- plain.py / `pass2.py` method `plain`: one process per mutant, early stop at the first new failing check.
- ckpt.py, method `ckpt`: the script runs clean in one process, a top-level statement at a time, and forks before the
  first statement that executes the mutant's line (work/ctrace/<script>.json, subprocesses included). The child sees the
  mutated file over the real one (private overlay), gets the mutated code in the functions already built, and runs
  EVERY remaining statement. nofork / late / error / unreached rows are no verdicts: the site then runs plain.
- d3memo.py: two deterministic calls (the slab path of sysid, the optimizer's optimize) answer from a clean run's record
  when the mutated line is not among the lines that answer's run executed, arguments are byte-equal and nothing is
  patched. Only ckpt.py uses it. Its conditions are in its docstring.
- Proof of equal verdicts on sites already judged plain: ckcmp.sh + ckshow.py (work/jobs/cmp-*.jsonl).
- pass2.py schedules: every site against its recorded script in the one random order (first machine from the front,
  second from the back), then the sites that script let live against the rest of their closure.

## Order in force (coordinator)
1. Every site with a recorded killer (7,529, work/order.json), that script, one run; then the stale ones against the other
   scripts of their closure; if all let it live it is a finding candidate, run again plain before it is called one.
2. Sites without a recorded killer are NOT run: all 589 carry a triage verdict and are in EQUIVALENT.tsv here; a cloud
   seat reads them (refs/heads/probe/pre-t-read-r13-equivalents, RESULT.md; usable when its first line no longer says
   INCOMPLETE). Run what it returns.
3. reprove.py over the stopped finder's findings; the four reports. Our cut for runs: Mon 08:00 UTC; all pushed by 09:00.
Message the coordinator at most once a day, or when something breaks that the seat cannot repair.

## History that matters for the report
- The first forked runner is gone (three faults). Voided: 2,882 rows (skipped statements), 1,100 (parent crashed),
  77 (forked child without a current asyncio task), 16 (full /tmp). Of 62 forked kills re-checked, 61 reproduced.
  ckpt.py is another design: it forks only between top-level statements and skips none.
- Earlier rows adopted for s1, s2, s3 (sample 72/72); s4 had none.
- On the stripped tree harness_headers (16 fails) and entities (5) are red clean: only a new failing check counts.
- reprove.py was stopped at 18:31 UTC Fri (findings s1-71..74, s2-71..78, s4-71..73 partly driven, all survived
  behaviourally so far). s1-75, s3-71..75, s4-74 are census or reading checks.

## Still owed per part (s2, s4, s1, s3)
Triage survivors (equivalent vs gap vs wrong ledger script), D3.M1/M3/M4/M5, answer C1..C28, REPORT.md +
REPORT.json (dev/audit/config/finding.schema.json), ids D3-sN-71.., check_report.mjs clean, no machine paths,
under seats/D3-sN-twin/. Known open, do not re-report: D3-s1-01, D3-s3-02..05.

## Numbers at Fri 21:10 UTC
```
order 7529 done 189 stale 20 (another script kills 9, follow-up open 11, candidates 0) rate/h 73 hours 2.57 other {'not run': 7246, 'unreached': 12, 'void': 73, 'error': 5, 'timeout': 4}
nulls 49 red 0 []
workers 1
tracebacks 0
rows 3784
/dev/sda1       338G   51G  274G  16% /
second machine: workers 1 tracebacks 0 rows 19
```
