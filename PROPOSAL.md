# P-R11-TICK-SPEED — a full orchestrator board tick under 10 minutes

Status: proposal. The instruments are frozen mid-round; nothing here is installed, pushed to main or
opened as a pull request. Patches apply to origin/main f119b826 (`git apply bus-tick-speed.patch
orchestrator_tick-tick-speed.patch`).

## Problem
One live tick pass took ~65 min (provenance 16:43:56Z -> board ~17:49Z, 2026-12-06), so the board a
seat reads is an hour old. Unpatched, `--only PRS` alone measured 3512 s and `bus.sh orphans` alone
2912 s on the seat Mac.

## What the patches do
1. `bus.sh orphans` (bus-tick-speed.patch), same output:
   a. asks `ledger.py landed` only for the tips the loop reads (body present, not excluded, not
      discharged by name); the 176 no-body tips were classified and never read (~7.5 s each on the Mac);
   b. answers ledger's `ancestor` arm for every tip at once with one
      `for-each-ref --merged=<main> --merged=<each fix head>` (a ref merged into any of them is one
      whose `rev-list <tip> --not <main> <heads>` is empty -- ledger's own test); skipped under
      `--no-ancestry`;
   c. replaces the per-ref bash string searches (`${x#*pat}`, `case $list`) with awk joins.
   A ledger failure still refuses the run (`REFUSE: orphans: ledger.py landed could not classify`).
2. `orchestrator_tick.py` (orchestrator_tick-tick-speed.patch):
   a. `Tick.git` skips a `fetch -q origin ...` when every name is already held: a 40-hex commit present
      locally, `main` after this pass's own main fetch, or `refs/heads/<x>` whose sha this pass's
      ls-remote read and which is present (then sets the remote-tracking ref the fetch would have set,
      honouring `^` negative refspecs). Anything else fetches as before, so a missing object still reads
      as a failed fetch. Behaviour difference: arms that re-fetched `main` mid-pass read the pass's own
      main (the one the provenance line names) instead of a newer one.
   b. the orphans read starts at the pass's start in a thread and REPLAN, its one reader, joins it; a
      stubbed `bus` runner is untouched (self-test path).

## Measured (MEASURE.md)
- orphans, frozen state, cloud: 181 s -> 4 s, output identical modulo the age column in all five flag
  combinations; planted null control `r11-tick-speed-nullctl` reported by both copies.
- Mac (local seat, before the move): orphans 2912 s -> 113 s; PRS 3512 s -> 496 s; full tick 855 s.
- self-tests: bus 261/0 both copies (Linux); tick 424/0 -> 436/0; each new arm has a mutant that fails.

## Not yet under 10 minutes
855 s measured, ~745 s projected with 2b (unmeasured). The remaining cost is PRS (496 s). Next cut,
not built here because a cloud session cannot run PRS (GraphQL refused):
- run PRS beside the sections that read nothing it writes. Measured from the code (AST of each
  section's call closure, attributes written vs read): TRAIN, WORKERS, PLAN and STATE share no state
  with PRS beyond the git runner's caches; ETA reads PRS's `_pending`; MAIN and REPLAN share `_mt`,
  `_main_at`, `_req_pr` and REPLAN reads `_files`. Schedule: {PRS -> ETA} beside {TRAIN, WORKERS, PLAN,
  STATE}, then MAIN and REPLAN. Each line records (section run index, sequence) and the report sorts
  on it, so section and findings order stay byte-identical to the serial pass. Needs a lock around
  `api_calls` and the runner caches. Projection from the Mac split: max(509, 166) + 11 + ~50 + 10 =
  ~580 s.
- batch PRS's 33 per-ref `ls-remote` calls (31 s on the Mac) into the family ls-remote `_heads`
  already makes.

## Owed before install (Mac seat)
1. bash 3.2 null control: `bus.sh --self-test` on an unpatched origin/main checkout, FAIL set compared
   with the patched run's 28 (adopt/dispatch/push-verdict).
2. `scratch/prof.sh` with these patches: full tick seconds and the per-section split; confirm < 10 min
   or build the PRS overlap above.
3. Install as the local overlay (RESUME.md step 4), rollback = restore the `.bak-tick-speed` copies.
