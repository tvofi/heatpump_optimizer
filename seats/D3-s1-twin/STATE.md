# D3 twin finder, round 13: state for a successor

Seat: second finder of D3, parts s1-twin, s2-twin, s3-twin, s4-twin. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
Independent: never read the other finder's refs or folders (no -twin), nothing about planted faults, no issues.

## RUNNING on four machines since Sat 2027-01-02 02:30 UTC
- first = hpo-burst3 (12 cores), burst2 = hpo-burst2 (16), both until 17:35 UTC (no new site after 17:00); burst = hpo-burst (16),
  until Mon 09:14 (none after 08:39); second = CT121. Search folder  on the three, nice 19; other seats run suites
  under  there, which go first. Each has its own list: hpo-burst3 skips work/others.json, the others run
  work/only.json (bin2/slice3.py cut hpo-burst3's 5,510 left into 1,379 / 1,723 / 2,408; CT121 keeps its 887).
- machine.env beside bin2 names a machine and its times. bin2/run.sh N starts super.py; `echo N > work/workers` resizes.
- collect.sh is one round for all four; after 17:36 UTC it hands hpo-burst3's and hpo-burst2's rest to hpo-burst.
- hpo-burst's folder from before is kept as work.first and bin.first.
- Order: reorder.py's tiers (files that command the pump, a valve or the hot water first; text last). A rate may be quoted per
  tier, never over all sites done.
- Rows carry "machine": "third" (hpo-burst3), "burst2", "burst", "second".

### Server priority and limits (coordinator, 2027-01-02 02:50 UTC)
- Seats' own jobs first, suites second, this search in what is left: every process of it runs in the idle class
  (`chrt -i 0 nice -n 19`; bin2/idle.py PATTERN sets running ones). On hpo-burst2 no new worker or proof job below 6 GB
  available (D3_MIN_MB in machine.env).
- No limit counts wall time: a limit fires on the process tree's own CPU seconds (d3_runner.CpuLimit); one guard, a tree with
  nothing runnable and no CPU gained for an hour, ends as `timeout`/`late`, never a kill. A kill ending in a time limit of the
  script or product (TIMED), or printing the 12 s check (NOISY), is `noisy`: no verdict.
- Rows written from 02:42 UTC to the change were checked: none timed out, none names a time limit; nothing voided.
- A `noisy`, `late` or `timeout` row stays owed; its claim is held while its worker lives.

### Where it stands 2027-01-02 03:32Z
- No proof has concluded. In the idle class a proof process gets 8-13 % of a core on hpo-burst3, about 4 % on hpo-burst2, 2 % on
  hpo-burst, 0 of 15 pairs compared. hpo-burst3 has only sites that need the proof left, so its workers wait.
- The "cores in use / sites an hour at that" line is not reliable on hpo-burst2 and hpo-burst (the control group it reads holds
  more than this search: it reports more CPU than the machine has). Use the done counts.
- The rerun of the 20 voided kills on hpo-burst is running (work/logs/rerun.out).

### Inodes on /tmp (2027-01-02, raised to 4 million at 03:35Z)
- hpo-burst's /tmp ran nearly out of inodes. The search's runs use  /tmp/d3 was the first run's unused folder, moved
  to  No log or row of the three servers holds ENOSPC.
- The 20 kills written on hpo-burst from row 5007 (02:42Z) on were voided and run again (bin2/rerun.py, work/rerun.jsonl).
  Two rows of a first rerun started under the system python (no numpy) are voided too.
- A worker now empties its temp folder after each site or chunk (pass2.tidy), a proof job after it ends.

### The proof of the forked runner, and two faults found 2027-01-02 02:20 UTC
- The proof in use is bin2/proof.sh (writes work/logs/b3auto.out, removes work/unproven when all 15 sites agree and every
  forked null run survived; jobs of the failed one are in work/proof1). The failed one ran the OLD runner in bin/ (limit 3x+900
  instead of 8x+1800: two `late` rows, one of them a null run).
- Its other difference: features_plan's plain run "killed" a mutant whose line no trace shows it executing, by the check
  "a computer that never finishes a full solve gets a plan ..." (a 12 s reply limit in worker_deadlines.py). A run printing it
  now gives no verdict (`noisy`, d3_runner.NOISY), in both lanes. No counted row had it.
- hpo-burst3 had no venv-typing: typing_ruler "killed" by FileNotFoundError and its null run was red. 11 typing_ruler rows
  voided (bin2/void3.py), the null row moved to work/null.void.jsonl, venv-typing installed on hpo-burst3 and hpo-burst2 with the
  same packages as hpo-burst's.
- No forked row had counted on hpo-burst3 (work/unproven kept them off).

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

## Proof priority and which machines get a proof (2027-01-02 03:35Z, coordinator's order)

- hpo-burst3: the proof left the idle class, normal class at nice 10, up to 6 of its jobs (bin2/promote.sh, a loop that
  ends with proof.sh; it touches only proof.sh's descendants). 7 jobs run: the five fork jobs and plain 9 in the normal
  class, plain 11 idle until one ends. Nothing restarted. The search stays in the idle class everywhere.
- hpo-burst2: its proof is stopped. One proof on hpo-burst3 covers it: same processor model name (AMD EPYC-Genoa),
  same bin2 checksums (ckpt.py, d3_runner.py, pass2.py, b3show.py), same work/ctrace and jobs/b3.json checksums, same
  worker-tree git tree (0efb8c601f), same Python 3.14.11 and installed package list.
- hpo-burst (Milan): no proof of its own. Fork against plain compares two runs of one machine's arithmetic; the fork
  mechanism itself (state inherited at fork, one BLAS thread) does not depend on the processor model. The suite's float
  results can, so a check of 30 sites with known answers runs there: the 15 b3 sites (the five fork jobs of the stopped
  proof, left running; answers = hpo-burst3's plain verdicts) and 15 more (jobs/chk-features.json, chk-plan.json; answers
  = plain verdicts of the first run on this same machine, all "killed"; work/jobs/chk.known.json). It is idle class.
- On "ALL AGREE" at hpo-burst3: its workers fork at once; bin2/enable.py on hpo-burst2 lifts work/unproven and puts the
  forked sites first (work/only.json narrowed to them until claimed; full list in work/only.full.json). hpo-burst's
  work/unproven is lifted only after its 30-site check agrees.
- proofjob.sh's "end rc" is the status of its last cleanup command, not of the job; the verdict rests on b3show.py.

## Proof concluded on hpo-burst3: ALL AGREE, 04:21:58Z on 2 January

- 15 of 15 pairs equal (13 killed with the same check text, 2 survived, one of them "unreached" forked); the two forked
  null runs survived. Wall seconds summed: plain 46,652, forked 16,174.
- 04:22Z: hpo-burst3 workers 12, forking. 04:22:53Z: hpo-burst2 work/unproven lifted by bin2/enable.py, 1,482 forked sites
  first of 1,723 listed; workers 14.
- hpo-burst: 30-site check running; scratchpad burstwatch.sh (copy here) runs bin2/chk30.py every 5 minutes and, on AGREE
  with 4 green null runs, starts bin2/enable.py there. By hand: ssh hpo-burst 'python3 '.

## Proof concluded on hpo-burst3: ALL AGREE, 04:21:58Z on 2 January

- 15 of 15 pairs equal (13 killed, 2 survived, one of those "unreached" when forked); the two forked null runs survived.
  Wall seconds summed: plain 46,652, forked 16,174.
- 04:22Z: hpo-burst3 workers 12, forking. 04:22:53Z: hpo-burst2 work/unproven lifted by bin2/enable.py, 1,482 forked sites
  first of 1,723 listed; workers 14.
- hpo-burst: 30-site check running; burstwatch.sh (here) runs bin2/chk30.py every 5 minutes and, on AGREE with 4 green null
  runs, starts bin2/enable.py there. By hand: ssh hpo-burst 'python3 '.
- 04:32Z: rows since unlock: hpo-burst3 5495 -> 5506 (about 9 min), hpo-burst2 5247 -> 5255; too short for a rate. While
  enable.py has work/only.json narrowed on hpo-burst2, collect.py's "done of" count there is of the forked sites only (1482),
  not the 1723 of the machine's list. ratereport.py run alone from  fails (tests/closures.json); use collect.sh.
- CT121: its own proof is still open (idle class, i7-6770HQ, other runner copy, not covered by the hpo-burst3 proof); 0 of
  887 done. collect.py's handover to hpo-burst leaves CT121's list out.

## CT121's list and topping up (2027-01-02 04:36Z, coordinator's order)

- collect.py's handover (first collect at or after 17:36Z) includes CT121's 887 sites unless its own proof had agreed by
  17:30Z (work/logs/ctauto.out on CT121); when they are included it stops CT121's search by PID (d3x/bin/stopct.sh).
- topup.py: before 16:00Z, when hpo-burst3 has fewer than 72 sites waiting, move.py takes 360 waiting sites off the end of
  hpo-burst2's or hpo-burst's list (the one with more) and adds them to hpo-burst3's; moves.jsonl keeps the ids. It runs
  every 10 minutes from toploop.sh (a loop on the Mac) and at every collect. toploop.sh also runs one collect at 17:37Z.
- Waiting (unclaimed) at 04:35Z: hpo-burst3 758, hpo-burst2 1,029 forked, hpo-burst 2,371.

## Out of memory on hpo-burst2 and hpo-burst3, and the cut (2027-01-02 04:40-04:49Z, coordinator's order)

- Kernel kills of python processes: hpo-burst2 04:33:48, 04:34:20, 04:36:56; hpo-burst3 04:39:43 (1.4 to 2.5 GB each, in
  the session the search runs in; no command line is logged, so which process each was is not known).
- Cut to 5 workers on hpo-burst2 and 4 on hpo-burst3 (work/workers, work/after-proof). New super.py retires a worker when
  its running site ends or after 5 minutes (work/stop.K while it waits); all old workers gone by 04:48Z.
- machine.env D3_MIN_MB=6144 on both: super.py starts no worker, pass2.py takes no new site and ckpt.py forks no new site
  while MemAvailable is under it. Search processes have oom_score_adj 900: the kernel takes them first.
- Voided (bin2/voidk.py): every "killed" row written after the 04:22Z unlock, 11 on hpo-burst2 and 19 on hpo-burst3; they
  run again. No row in the window named a kill, MemoryError or signal; this takes the whole window instead.
- 04:49Z available: hpo-burst2 13.3 GB, hpo-burst3 5.9 GB.
- 05:30Z, hpo-burst check: 5 of 30 forked, 4 agree, 1 "noisy" forked (slab_seed above_room_limit: the check that fails when
  a full solve never finishes fired, at load 110), so no verdict for it. chk30.py now counts a noisy row as not yet forked
  (it still asks a verdict equal to the known one for all 30); that site is forked again alone (jobs/chk-re1).
- First estimate, 05:36Z: verdicts since about 04:52Z: hpo-burst3 0, hpo-burst2 0, hpo-burst 10 (15 an hour). Forked
  processes have had 140-310 CPU seconds in 48 minutes (6-11 % of a core); the traced clean run of features.py took 2,437 s
  and of features_plan.py 2,112 s, which a chunk must get through before its sites. Left, by the 04:32Z lists: hpo-burst3
  1,172, hpo-burst2 1,715, hpo-burst 2,390, CT121 887, about 6,160. All on hpo-burst by Monday 09:14Z needs about 120 an hour.

## Normal class and priority order (2027-01-02 05:38-05:50Z, coordinator's decision)

- hpo-burst2 and hpo-burst3: search processes in the normal class at nice 19 since 05:38Z (bin2/normal.sh; nothing
  restarted, worker counts and the 6 GB floor as before; run.sh starts in that class too). hpo-burst: idle until 10:00Z,
  when bin2/normal.sh (running there, waiting) does the same. mcut.sh still starts in the idle class: do not reuse it as is.
- work/order.json on the three rented servers and box/order.json: by worth (bin2 order in reorder_sites.py): 870 sites in
  pump_arbiter, duty_switch, coordinator and other named modules that changed since v12.0.0; 3,049 in the other changed
  modules (changed-since-v12.txt, 52 modules, against origin/main 4a56951fdb7); 114 in named unchanged modules; 3,496 the
  rest. Old order: work/order.before-priority.json.
- A worker reads the order when it starts. Warm runs on hpo-burst2 and hpo-burst3 keep their chunks, so their running
  workers take sites in the OLD order. hpo-burst's workers are replaced at its unlock (bin2/newsuper.sh, run by
  burstwatch.sh), and hand-over leftovers are then taken in the new order.

## Numbers at Sat 06:15 UTC
```
--- first machine
tier 0 {'sites': 481, 'done': 167, 'let live': 2, 'left': 314}
tier 1 {'sites': 534, 'left': 273, 'let live': 9, 'done': 261}
tier 2 {'sites': 734, 'done': 437, 'let live': 24, 'left': 297}
tier 3 {'sites': 507, 'done': 319, 'let live': 2, 'left': 188}
tier 4 {'sites': 221, 'done': 156, 'let live': 1, 'left': 65}
tier 5 {'sites': 34, 'left': 31, 'let live': 0, 'done': 3}
this machine's part: 1343 of 2511 done | let live 38 | killed by another script 10 | candidates 0
night run: sites 1155 CPU s 161095 per site 139 | cores in use, last 2 h: 11.9 | sites an hour at that: 306
night rows {'survived': 514, 'killed': 1145, 'error': 1, 'timeout': 1, 'void': 19}
workers 4 tracebacks 0 rows 5548 nulls 87 red 0
 06:15:10 up  7:02,  2 users,  load average: 42.09, 38.81, 35.50
Mem:           23464       16117         432         978        8283        7347
02 04:47:59 worker 2 started 2243041
02 04:48:00 worker 3 started 2243099
02 04:48:10 worker 10 retired
{"t": 1798870390, "cpu": 161095, "rows": 5548, "load": 41.90966796875, "workers": 4}
ALL AGREE: forked runs since 04:21:58
--- second machine
tier 0 {'sites': 196, 'left': 195, 'let live': 0, 'owed plain': 1}
tier 1 {'sites': 187, 'left': 187, 'let live': 0}
tier 2 {'sites': 219, 'left': 218, 'let live': 0, 'owed plain': 1}
tier 3 {'sites': 174, 'left': 174, 'let live': 0}
tier 4 {'sites': 111, 'left': 111, 'let live': 0}
this machine's part: 0 of 887 done | let live 0 | killed by another script 0 | candidates 0
night rows {}
workers 0 tracebacks 0 rows 3826 nulls 49 red 0
 06:15:12 up 4 days,  3:20,  9 users,  load average: 18.42, 19.37, 21.50
Mem:           36864        8999       27123        5965        6706       27864
tmpfs            32G  3.8G   28G  13%shm
--- burst2 machine
tier 0 {'sites': 69, 'left': 67, 'let live': 0, 'done': 2}
tier 1 {'sites': 248, 'left': 246, 'let live': 0, 'done': 2}
tier 2 {'sites': 350, 'left': 350, 'let live': 0}
tier 3 {'sites': 228, 'left': 228, 'let live': 0}
tier 4 {'sites': 96, 'left': 96, 'let live': 0}
tier 5 {'sites': 38, 'left': 38, 'let live': 0}
this machine's part: 4 of 1029 done | let live 0 | killed by another script 0 | candidates 0
night run: sites 242 CPU s 239520 per site 990 | cores in use, last 2 h: 15.9 | sites an hour at that: 58
night rows {'survived': 240, 'killed': 1160, 'error': 1, 'timeout': 1, 'void': 11}
workers 5 tracebacks 0 rows 5273 nulls 25 red 1
 06:15:13 up  7:04,  2 users,  load average: 56.25, 55.13, 53.40
Mem:           31339       25837         473          19        5861        5501
02 04:47:18 worker 2 started 2582056
02 04:47:18 worker 3 started 2582121
02 04:47:18 worker 4 started 2582166
{"t": 1798870317, "cpu": 239520, "rows": 5273, "load": 52.63232421875, "workers": 5}
--- burst machine
tier 0 {'sites': 558, 'left': 558, 'let live': 0}
tier 1 {'sites': 490, 'left': 489, 'let live': 0, 'owed plain': 1}
tier 2 {'sites': 513, 'left': 512, 'let live': 0, 'owed plain': 1}
tier 3 {'sites': 445, 'left': 406, 'let live': 0, 'done': 39}
tier 4 {'sites': 349, 'left': 348, 'let live': 0, 'owed plain': 1}
tier 5 {'sites': 53, 'left': 53, 'let live': 0}
this machine's part: 39 of 2408 done | let live 0 | killed by another script 0 | candidates 0
night run: sites 37 CPU s 203655 per site 5504 | cores in use, last 2 h: 13.8 | sites an hour at that: 9
night rows {'survived': 229, 'killed': 956, 'error': 1, 'timeout': 1}
workers 8 tracebacks 0 rows 5087 nulls 8 red 0
 06:15:21 up 18:00,  5 users,  load average: 94.55, 93.55, 95.18
Mem:           62792       42014        2286        5924       25673       20777
02 03:23:49 worker 6 started 1607648
02 03:23:49 worker 7 ended rc -15
02 03:23:51 worker 7 started 1608198
{"t": 1798870314, "cpu": 203655, "rows": 5087, "load": 93.27099609375, "workers": 8}
```
