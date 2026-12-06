# TICK-SPEED resume (local instrument seat, round 11) — written 2026-12-06 ~18:20Z before reboot

Scratch: /Users/timmalmstrom/hpo-orch/r10s6/r11/proto/tick-speed/ (timings.txt is the measurement log).
Nothing installed yet: the live loop (tick_loop.sh in s14/tickloop-wt-004f30d3) is untouched; no overlay row, no proposal yet.

## Measured (before)
- Live tick pass: provenance 16:43:56Z -> board written ~17:49Z = ~65 min per pass (board was ~75-80 min old when read).
- `bus.sh orphans --min-age-h 0` alone, unpatched, live tree: 2912 s (48.5 min) under load, ended in
  `REFUSE: orphans: ledger.py landed could not classify the handoff tips` (silent ledger exit, cause not yet found).
  On the frozen state: 1374 s, same REFUSE. (The live tick's own orphans run did succeed once: board line 417.)
- Cause 1: ledger.py landed is asked for all 576 handoff tips; 174 no-body tips are never read by the loop but each
  runs the content checks (~7.5 s/tip measured on 12 tips: 90 s) = ~22 min.
- Cause 2: bash 3.2 `${landed_nl#*"$LF$tip "}` / `${merged_nl#...}` / `case $bodies_nl` lookups per ref = ~3-4 min CPU.
- Cause 3: PRS arm: per-PR `git fetch -q origin main <sha>` and per-ref `git fetch -q origin refs/heads/dispatch/...`
  each ~15-20 s (connectivity walk `rev-list --objects --all --alternate-refs` over thousands of refs). `--only PRS`
  alone ran > 55 min and had not finished at 18:15Z. TRAIN arm: 20 s. Other arms not yet measured.

## Built (scratch only, not installed)
- bus.sh: scratch/bus.sh.new (patch vs bus.sh.orig; diff = bus-tick-speed.patch is stale, regenerate):
  (a) ask ledger only for tips the loop reads (body present, not excluded, not named-discharged);
  (b) one `for-each-ref --merged=<main> --merged=<each fix head>` pre-pass marks reachable tips `ancestor`
      (skipped under --no-ancestry); verified: ledger itself says `ancestor` for all 428 pre-pass tips (pre-ledger.txt);
  (c) awk joins replace the bash string lookups.
  Timings on live tree: v1 (a) 515 s, v2 (a+b) 299 s, v3 (a+b+c) 105 s; frozen state 78 s. Same counters
  (no-body 174, named 46, ancestor 350) and ORPHAN set across v1-v3.
- NULL CONTROL PASSED: planted handoff+body `r11-tick-speed-nullctl` (02613390, 3 h old, not on main) in
  scratch/frozen.git (isolated clone scratch/iso, never the shared refs/hpo-orphans); v3 prints
  `ORPHAN r11-tick-speed-nullctl ... repair=opener` (eq-new.txt).
- orchestrator_tick.py (scratch/wt copy; orig = orchestrator_tick.py.orig, v2 = .v2): Tick.git skips a
  `fetch -q origin ...` when every named sha is a local commit, `main` only after the pass's own main fetch,
  and a refs/heads/<x> only when this pass's ls-remote read its sha (then updates refs/remotes/origin/<x>,
  honouring refspec negatives). Self-test v2: 414 checks, 0 failed. v3 self-test: 414 checks, 0 failed (selftest-tick3.txt).
- bus.sh self-test, patched: 261 checks, 28 failed, all in adopt/dispatch/push-verdict (not orphans; all 26
  orphans/handoff checks ok). Baseline on the unpatched copy (selftest-bus-baseline.txt) was running.

## Remaining steps
1. Re-run: `bash scratch/prof.sh v3` (profiled full tick from scratch/wt; prof-v3.json has per-section and top calls)
   -> must be < 10 min. Re-run tick self-test v3 and bus self-test baseline (compare FAIL sets).
2. Optional: re-run `scratch/equiv.sh orig` vs eq-new.txt (frozen state, ~23 min) for byte equivalence modulo age.
3. If PRS still dominates, next candidate: cache other per-PR fetches/ls-remote in one bulk read.
4. Install: commit bus.sh + orchestrator_tick.py patch as a local overlay commit in s14/tickloop-wt-004f30d3
   (never pushed), keep .bak-tick-speed copies, write scratch/rollback.sh; add r("tick-speed", ...) row to
   overlays/mkreg.py, `python3 mkreg.py`, `bash overlays.sh check` rc 0; P-R11-TICK-SPEED paragraph in r11/R11-PROPOSALS.md.
5. Restart tick loop only via the overlay start or hook/launch/tick_loop.launch's command line; confirm a fresh board
   and record its age.
6. Cleanup: `git worktree remove scratch/wt` after install; scratch/iso and frozen.git are disposable.

## Update ~18:30Z (after SYNCED)
- Profiled full tick with both patches (scratch/prof-v3.json, board prof-v3.json.board): 855 s = 14.2 min, rc 0,
  board complete (9 OWED handoff lines, orphans 113 s). Sections: prs 496 s, replan 162 s (incl. orphans 113),
  state 85 s, plan 41 s, main 11 s, mandate 10 s. Top PRS calls: 84x gh api -i 126 s, 33x ls-remote 31 s,
  42x merge-base 27 s, 42x rev-list 25 s. Still above the 10-min target: next cut is PRS (gh api -i reads, ls-remote batching).
- Serial before-arm timings (--only, unpatched): see timings.txt.
- Before (unpatched, --only per arm): TRAIN 20 s, PRS 3512 s (58.5 min), ETA 13 s, WORKERS 20 s, PLAN 127 s,
  MAIN 46 s, STATE 91 s; REPLAN (holds orphans, ~2900 s alone) was still running. Top 3 before: PRS ~3512 s,
  orphans ~2912 s, PLAN 127 s. PRS after the fetch-skip: 496 s (7x).
- To reach <10 min: either cut PRS further (84 `gh api -i` reads 126 s; batch the 33 ls-remotes into one) or run
  PRS beside the other sections (sum of non-PRS ~ 360 s), which needs the report order kept (sections dict is
  pre-seeded in order, so parallel fill is safe if each section writes only its own list -- verify).
