# D3 twin finder, round 13: state for a successor

Seat: second finder of D3, parts s1-twin, s2-twin, s3-twin, s4-twin. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
Independent: never read the other finder's refs or folders (no -twin), nothing about planted faults, no issues.

## RUNNING since Sat 2027-01-02 on a third machine (12 cores, until Sat 17:35 UTC)
- bin2/run.sh starts super.py, which keeps the workers of pass2.py alive by itself, gives a dead worker's sites back, and
  writes work/cpu.jsonl (CPU seconds and rows every 5 minutes). No new site after 17:00, all stopped 17:35 UTC.
- collect.sh (owner-side folder) is one round of collecting and pushing; every two hours, the last one at 17:45 UTC.
- Order now: reorder.py sorts the one random order into tiers (see its docstring): files that command the pump, a valve
  or the hot water first, and among them those the round's groups change; text last. Within a tier it stays random, so a
  rate may be quoted per tier, never over all sites done. order.orig.json is the order as drawn.
- Rows of this machine carry "machine": "third".

### A fault of the old plain runner, repaired (found 2027-01-01 23:31 UTC)
features.py had no clean row; its base came from a traced run with one failure, so a mutant that CRASHED the script (one
failure too) was booked as survived. 20 rows "survived" (19 features.py, 1 entities.py) are withdrawn by `void` rows and
run again. "killed" rows are not touched by it. The rule now: a script red when clean must print its closing line.

### To resume, on any Linux machine (resume/ on the s1-twin ref)
1. `git clone` the repository, full history; `git fetch` the four refs. Python 3.14.11 with the packages of the suite's
   venv (requirements as in CI; the two machines used so far had identical versions).
2. Code: resume/code/*. Machine paths are replaced by words; put yours back with one sed: @ROOT@ (bin/, work/, repo/,
   venv-ci), @TREES@ (worker trees w0.., tmp0..), @BOX@ (parent of both), @SECOND@ and @SECONDVENV@ (second machine),
   @FIRSTHOST@/@SECONDHOST@ (ssh names), @SCRATCH@/@OWNER@/@CLONE@ (local folders, a clone to push from), @MAIL@.
3. Data into work/: order.json, sites.json.gz, data.tar.gz (base.jsonl, seatmap, early, ctrace/, trace/, jobs/ with the
   comparison rows), and rows.jsonl = the four parts' seats/D3-sN-twin/rows.jsonl together (the order of lines within a
   part matters, the last row of a (site, script) wins; the parts do not overlap).
4. `bash bin/trees.sh w 0 16` makes the trees; `python bin/pass2.py report`; `python bin/left.py work/left.tsv`.
5. `python bin/pass2.py start 16` (forked runs, needs step "proof" below finished) or `bash bin/start.sh` (plain.py only).
   Move plain.CUT to the new cut first. Push with push_rows.py; hourly2.sh does it every hour.

### Proof of the forked runner
First machine: 49 of 49 sites equal (no features.py, no features_plan.py among them). The 15 sites of those two scripts are
compared on each machine in use, plain with the repaired rule against forked, on that machine only (b3show.py prints them).
A machine starts forked runs by itself when its 15 agree (b3auto2.sh, ctauto.sh) and never when one differs.
The memory-disk machine runs its own slice (work/only.json, the other's work/others.json), and everything left after
17:36 UTC on 2 January (collect.py hands it over).

### d3memo.py: does not pay yet
It records almost nothing: it takes lazily filled module state for a patch. `__slotnames__` in valve_store is fixed;
`thermal_learning` is the next one it names. Delete memo/ before recording again. Without memo/ready it is not used.

### Speed, measured
Old runner, 16 processes: 68 sites an hour. features.py killed 865 s, let live 2,200 to 2,650 s; features_plan 726 s and
2,000 s. The fork is estimated at 690 core-hours for the whole first pass, the plain runs at more than 1,000.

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

## Numbers at Sat 02:14 UTC
```
--- first machine
tier 0 {'sites': 1438, 'done': 160, 'let live': 2, 'left': 1277, 'owed plain': 1}
tier 1 {'sites': 1374, 'done': 253, 'let live': 9, 'left': 1120, 'owed plain': 1}
tier 2 {'sites': 1614, 'left': 1176, 'let live': 24, 'done': 436, 'owed plain': 2}
tier 3 {'sites': 1271, 'done': 103, 'let live': 1, 'left': 1164, 'owed plain': 4}
tier 4 {'sites': 820, 'done': 21, 'let live': 0, 'left': 798, 'owed plain': 1}
tier 5 {'sites': 125, 'done': 3, 'let live': 0, 'left': 122}
this machine's part: 976 of 6642 done | let live 36 | killed by another script 5 | candidates 0
night run: sites 800 CPU s 19224 per site 24 | cores in use, last 2 h: 3.5 | sites an hour at that: 531
night rows {'survived': 203, 'killed': 771, 'error': 1, 'timeout': 1}
workers 12 tracebacks 0 rows 4802 nulls 70 red 1
 02:14:55 up  3:01,  4 users,  load average: 20.10, 21.45, 29.41
Mem:           23464        9399         328         279       14482       14064
02 01:25:50 worker 9 started 1207437
02 01:25:51 worker 10 started 1207681
02 01:25:55 worker 11 started 1208489
{"t": 1798855796, "cpu": 19224, "rows": 4717, "load": 20.7001953125, "workers": 12}
A DIFFERENCE: no forked runs, 01:25:21
--- second machine
tier 0 {'sites': 196, 'left': 195, 'let live': 0, 'owed plain': 1}
tier 1 {'sites': 187, 'left': 187, 'let live': 0}
tier 2 {'sites': 219, 'left': 218, 'let live': 0, 'owed plain': 1}
tier 3 {'sites': 174, 'left': 174, 'let live': 0}
tier 4 {'sites': 111, 'left': 111, 'let live': 0}
this machine's part: 0 of 887 done | let live 0 | killed by another script 0 | candidates 0
night rows {}
workers 0 tracebacks 0 rows 3826 nulls 49 red 0
 02:14:57 up 3 days, 23:20,  7 users,  load average: 17.93, 19.76, 20.74
Mem:           36864        9576       26717        5792        6362       27287
tmpfs            32G  3.7G   28G  12%shm
```
