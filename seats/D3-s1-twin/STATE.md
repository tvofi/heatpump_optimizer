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

## Red null run on hpo-burst2 (06:15Z collect, 2027-01-02)

- The run: doc_claims, the unmutated line of fd_gradient, check "the null-control row: a plan is published on every install
  --installs prints", 4,375 s, ended 04:35:51Z at load 70. The same null run on the same machine had been green earlier
  (1,017 s at load 44). Only the check's name was kept.
- Likely cause, not yet shown: the check sets up each install and solves a plan, and the product's solve has wall-clock
  limits (worker_pipe.REPLY_FRAME_TIMEOUT_S 60 s, work.DEADLINE_S 1800 s) that a starved or killed worker misses; the run
  spanned the kernel kills of 04:33-04:37Z. Confirming run: work/logs/null-doc_claims.out on hpo-burst2 (tree p0).
- Done: the check is in d3_runner.NOISY on the three rented servers (a run where it fails gives no verdict; CT121 not
  changed); collect.py's hand-over runs again any kill by it that an old worker booked; the red row is in
  work/null.void.jsonl.
- Voided on hpo-burst2: 78 verdicts (71 plain kills, 4 forked kills, 3 survived), every own row after row 5173 (03:30Z);
  the last green null run before the red one was written after 03:31Z. They run again.

## 06:45Z, 2 January: OOM on hpo-burst2, estimate after an hour in the normal class

- Confirming unmutated tests/doc_claims.py on hpo-burst2: green, rc 0, 1,487 s (the red null took 4,375 s).
- hpo-burst2 ran out of memory 06:35:42-06:36:42Z (18 kernel kills; last victim another process of 11 GB, oom_score_adj 0).
  It took the search's supervisor and restart loop: no search there until restarted at 06:41Z with 5 workers.
- Voided on hpo-burst2 (bin2/voidoom.py): 132 rows = 126 nofork, 4 error, 2 killed written in that window.
- pass2.py now gives each worker oom_score_adj 900 itself; supervisors set to 0, so a spike takes workers and the
  supervisor refills under the 6 GB floor. Deployed on hpo-burst2, hpo-burst3, hpo-burst (sha ac082eaf148f0763).
- Rates 05:40-06:39Z, killed/survived only: hpo-burst3 22/h, hpo-burst2 about 16/h (before it stopped), hpo-burst 19/h.
- hpo-burst 30-site check: 4 of 30 forked, all agree; its jobs are in the idle class and get almost no CPU until
  normal.sh runs at 10:00Z. freq_control CONST a7f8a383 rerun alone as jobs/chk-re2 (tree p10).

## 06:53Z, 2 January: workers shifted for the release, lists ranked, burst proof in the normal class

- Workers: hpo-burst2 1, hpo-burst3 2, hpo-burst 6 (16 from 10:00Z, bin2/promote6.sh). scratchpad tagwait.sh
  (copy here) restores 5 and 4 when a tag newer than v12.0.0 appears.
- hpo-burst proof jobs: up to 6 in the normal class at nice 10 (promote6.sh); search workers stay idle until 10:00Z.
- work/order.json on the three rented servers and box/order.json ranked by rank.py (control/limits/prices, then the
  rest, then texts/views/diagnostics): 3,782 / 2,966 / 781 sites in 74 / 48 / 33 modules. Earlier order holds inside
  a rank. Backups order.before-rank.json.
- hpo-burst3 has 5 GB available at 06:53Z, under the 6 GB floor: its workers take no new site until it is over.

## 08:18Z, 2 January: CT121 alert and the negative rates

- CT121 proof never agreed (ended 07:53:10Z): one DIFF, FrequencyMap._evidenced b109dcc7, plain "noisy" (the
  load-dependent check fired, no verdict), forked "killed". 10 of 11 compared equal, 4 plain runs open. No worker was
  started; its rows.jsonl is the seed copy of 00:06: nothing of CT121's counts, nothing to void.
- bin/ctre.sh (copy here) waits for the open runs, reruns the noisy plain site alone, starts ctauto.sh only if all 15
  agree. The 887 stay on CT121; the 17:36Z handover takes them if it has not agreed.
- Negative "sites an hour" on burst2 and burst: work/cpu.jsonl's CPU counter restarts with a new supervisor (06:41Z,
  06:44Z); row counts never shrank. Clears once the 2 h window has passed the restart.

## 09:42Z, 2 January: paused on hpo-burst and hpo-burst2 for the release

- Asked by agent a8baeed7dcb837783 (release critical path, at the lead's order), estimate 20-60 minutes.
- bin2/pause.py stop (SIGSTOP, this search's processes only; PIDs in work/paused.json): hpo-burst2 09:42:08Z (10),
  hpo-burst 09:42:34Z (18). Resume: on each, `python3  cont`.
- After resume: a kill written by a run that was under way at the pause is void if a wall-clock limit or the
  load-dependent checks could have fired; check those rows before they count.

## 10:02Z, 2 January: resumed, both servers

- hpo-burst resumed 09:58:13Z, hpo-burst2 09:59:14Z. bin2/redo.py voided 1 kill on hpo-burst2 (coordinator.py
  _run_in_process ce66dbb0, under way at the pause); hpo-burst's search workers had nothing under way.
- hpo-burst: 16 workers, normal class nice 19 (normal.sh 10:00Z); bin2/promote6.sh keeps proof jobs at nice 19 and
  drops to 6 workers at 8 GB available or less. Its search has nothing to fork until the proof agrees.
- The proof could not reach its 4 green null runs (2 so far, at most 3): jobs/chk-re3 (two nulls in features_plan)
  added. Still running: jobs/chk-features (8 of 14). Its first row after the resume was under way at the pause.
- Report to the coordinator due 12:00Z (count and measured rate per server).

## Trial job G1 sent to Antigravity, 2 January (bridge id r13-trial-g1-0102)

- claude-agy-bridge/shared/g1-rows.tsv + g1-rows.md: 200 rows at 9b111749; 160 open, 40 settled (20 killed, 20
  survived). Results expected in shared/g1-out/ (results.tsv, logs/, DONE).
- Key of the 40: g1-key.json here, nowhere else. The 160 are in g1-taken.json: removed from the four machines' lists
  and excluded from the handover in collect.py. Rows not judged or not run go back on a list once G1 is over.
- Compare the 40 against the key and report agreement to the coordinator.

## G11 lots prepared, not sent (2 January)

- d3-twins/g11.py build: shared/g11-d3-lot1..9.tsv (4,058 open + 88 settled), brief shared/g11-d3-brief.md, key
  g11-key.json (here only). 479 free sites stay with the servers (excluded from lots). Nothing left any list.
- When G1 is DONE: compare the 40 with g1-key.json and check every row has its log. All agree: `python3 g11.py send
  1 2 3 4` (takes their free sites off the lists, drops the rest from the lot), report, then keep two lots ahead.
  One disagreement: run that row plain on a server first, report who was right, send nothing before that.
- Survived settled rows exist only for the quick scripts: lot1 5, lot2 2, lots 3-9 none (10 killed each).
- d3-twins/g11eq.py added 5 behaviour-preserving rows to each of lots 3-9 (35, key marks "equal"); in no count.
  Never run: a "killed" on one is run once by us before it is held against a receipt. 4,183 rows, renumbered.

- 10:44Z: hpo-burst cut to 6 workers (all 16 were idle: nothing ran on them). bin2/promote6.sh goes back to 16 after load under 20 for ten minutes.

## 2 January: G11 lots 1-6 sent to Antigravity (one cloud seat a lot, results on probe/r13-D3-twin-lot<N> every 100 rows)

- 2,976 rows; their open sites are off the four lists and in g1-taken.json (the handover skips them); g11-lotN.sent
  keeps what each lot took, to give it back whole if it fails. A lot counts only if its hidden rows all agree
  (g11-key.json) and every row has command, exit code and log. Lots 7-9 follow as places free up.

## 11:46Z, 2 January: Antigravity lots not yet claimed

- d3-twins/withdraw.py (background, runs 12:30Z): a lot without status/r13-g11-d3-lot<N>.json on
  dispatch/agy-cloud-queue goes back (CT121 filled to 300 waiting, the rest to hpo-burst) and Antigravity is told.
- Waiting at 11:45Z, lots 7-9 still on our lists: hpo-burst 700, hpo-burst2 347, hpo-burst3 350, CT121 163 (its proof
  agreed at 09:46Z, 15 of 15, 4 workers). No server is out of rows.
- hpo-burst proof 26 of 30, all agree, 4 green nulls; slab_seed above_room_limit (noisy twice) rerun as jobs/chk-re4.

- 2 January: lots 1-6 all claimed, 12:30Z withdrawal task stopped. Lots 7 (505 rows) and 8 (470) sent; 35 of lot 8 already begun here stayed. Lot 9 stays with our servers (its open rows never left the lists).

## Numbers at Sat 12:44 UTC
```
--- first machine
tier 0 {'sites': 305, 'done': 229, 'let live': 2, 'left': 76}
tier 1 {'sites': 326, 'done': 283, 'let live': 9, 'left': 43}
tier 2 {'sites': 459, 'done': 444, 'let live': 24, 'left': 15}
tier 3 {'sites': 361, 'done': 319, 'let live': 2, 'left': 42}
tier 4 {'sites': 157, 'done': 156, 'let live': 1, 'left': 1}
tier 5 {'sites': 34, 'left': 31, 'let live': 0, 'done': 3}
this machine's part: 1434 of 1642 done | let live 38 | killed by another script 10 | candidates 0
night run: sites 1155 CPU s 427557 per site 370 | cores in use, last 2 h: 10.4 | sites an hour at that: 101
night rows {'survived': 514, 'killed': 1236, 'error': 1, 'timeout': 1, 'void': 9}
workers 2 tracebacks 0 rows 5639 nulls 87 red 0
 12:44:30 up 13:31,  2 users,  load average: 18.62, 21.48, 22.74
Mem:           23464        6460        4813          14       12934       17003
02 06:49:40 worker 3 retired
02 06:52:36 worker 0 started 3895216
02 06:52:36 worker 1 started 3895255
{"t": 1798893810, "cpu": 427557, "rows": 5639, "load": 19.70361328125, "workers": 2}
ALL AGREE: forked runs since 04:21:58
--- second machine
tier 0 {'sites': 116, 'left': 82, 'let live': 0, 'done': 33, 'owed plain': 1}
tier 1 {'sites': 69, 'left': 50, 'let live': 0, 'done': 19}
tier 2 {'sites': 20, 'left': 17, 'let live': 0, 'done': 2, 'owed plain': 1}
tier 3 {'sites': 35, 'left': 29, 'let live': 0, 'done': 6}
tier 4 {'sites': 2, 'left': 2, 'let live': 0}
this machine's part: 60 of 242 done | let live 0 | killed by another script 0 | candidates 0
night run: sites 60 CPU s 23108 per site 385 | cores in use, last 2 h: 2.1 | sites an hour at that: 19
night rows {'killed': 60}
workers 4 tracebacks 0 rows 3886 nulls 50 red 0
 12:44:33 up 4 days,  9:49, 10 users,  load average: 25.63, 25.46, 22.35
Mem:           36864       12890       22928        9077       10123       23973
tmpfs            32G  6.9G   25G  22%shm
02 09:47:47 worker 1 started 1927799
02 09:47:48 worker 2 started 1927825
02 09:47:49 worker 3 started 1927851
{"t": 1798893771, "cpu": 23108, "rows": 3886, "load": 26.94140625, "workers": 4}
ALL AGREE: started 09:47:24
finite_boundary.json own moved 0
features_surface.json own moved 9
features_plan.json own moved 27
features_model.json own moved 4
features.json own moved 4
features_dhw.json own moved 0
features_actuation.json own moved 2
entities.json first machine only moved 0
--- burst2 machine
tier 0 {'sites': 69, 'done': 44, 'let live': 0, 'left': 25}
tier 1 {'sites': 152, 'done': 69, 'let live': 0, 'left': 83}
tier 2 {'sites': 16, 'left': 12, 'let live': 0, 'done': 4}
tier 3 {'sites': 62, 'left': 62, 'let live': 0}
tier 4 {'sites': 13, 'done': 5, 'let live': 0, 'left': 8}
tier 5 {'sites': 38, 'left': 28, 'let live': 0, 'owed plain': 2, 'done': 8}
this machine's part: 130 of 350 done | let live 0 | killed by another script 0 | candidates 0
night run: sites 297 CPU s 20022 per site 67 | cores in use, last 2 h: 0.9 | sites an hour at that: 49
night rows {'survived': 237, 'killed': 1215, 'void': 168, 'error': 1, 'timeout': 1, 'unreached': 2}
workers 1 tracebacks 0 rows 5749 nulls 24 red 0
 12:44:34 up 13:33,  5 users,  load average: 42.85, 39.04, 30.93
Mem:           31339       19003        1134           0       11655       12336
02 06:49:37 worker 2 retired
02 06:49:38 worker 4 retired
02 06:50:03 worker 0 started 763321
{"t": 1798893855, "cpu": 20022, "rows": 5749, "load": 41.345703125, "workers": 1}
--- burst machine
tier 0 {'sites': 63, 'left': 63, 'let live': 0}
tier 1 {'sites': 61, 'left': 60, 'let live': 0, 'owed plain': 1}
tier 2 {'sites': 24, 'owed plain': 1, 'let live': 0, 'left': 23}
tier 3 {'sites': 169, 'done': 96, 'let live': 0, 'left': 73}
tier 4 {'sites': 230, 'done': 226, 'let live': 4, 'left': 4}
tier 5 {'sites': 53, 'left': 53, 'let live': 0}
this machine's part: 322 of 600 done | let live 4 | killed by another script 2 | candidates 0
night run: sites 305 CPU s 10170 per site 33 | cores in use, last 2 h: 0.0 | sites an hour at that: 0
night rows {'survived': 269, 'killed': 1222, 'error': 1, 'timeout': 1}
workers 6 tracebacks 0 rows 5424 nulls 28 red 0
 12:44:37 up 1 day, 29 min, 17 users,  load average: 43.59, 46.57, 46.40
Mem:           62792       27001        3871        5170       37791       35790
02 10:44:10 worker 13 retired
02 10:44:10 worker 14 retired
02 10:44:11 worker 15 retired
{"t": 1798893802, "cpu": 10170, "rows": 5424, "load": 44.8818359375, "workers": 6}
```
