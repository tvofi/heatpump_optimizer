R11-TRAIN-THROUGHPUT part 1, as the approved design note `design/r11-train-throughput` at 5c5df3bc4f sections 1, 3a and 3b split it (p2 = section 2, the merge-main bot's train claim, after this). Owner order tvofi 2026-12-06 ("Build 1-3 asap"); no issue is closed.

- **1, post-merge bookkeeping off the merge path.** `merge_train.Train.post_merge` runs `postmerge.py <pr> --defer --queue-state Q`, logs `#<pr> postmerge SPOOLED` and starts `postmerge.py drain --queue-state Q` through `merge_train.detach` (own session, stdin DEVNULL, output appended to `Q/postmerge.drain.log`, never a PIPE `Train._run` would wait on). Q is `$HPO_STATE_DIR`, the beat's S, never the train's `--state-dir`. A spool refusal (exit 2) runs the synchronous form as before. `merge_pr.sh` is unchanged (synchronous). The drain: one non-blocking lock; each record's steps but the sync once; ONE `roster_sync.py --apply` per pass under one `roster_lib.writer_lease` (no lease or a refused sync: no fallback op, every record pending, the pass counted); the carry detector after a clean sync; `done/` or `owed/`; re-list. The beat row `postmerge-drain` (120 s, timeout 1800 s, `class: null` so no class job's `class_wait_s` rises) is the backstop and relays the drain's `BACKLOG`, `OWED` and `UNREADABLE` board lines.
- **3a.** `settle` runs the batch's serial pre-approval (P628) once, right after the first proof's push, so the approvals' `CI review` runs start beside the proof's jobs; with no proof (one entry kept, or nothing to prove) it runs before the return, ahead of any merge.
- **3b.** `one_job_pulse` takes its p50/max from the check runs of the last six completed proof runs (`Train.proof_history`, read once per proof wait), so a proof's one slow job no longer prints `no baseline`. `TRAIN HOLD` is logged when the hold is created or taken over (a `POST`), never on each refresh.

O1 overlay format: an overlay spool record's keys (`v`, `pr`, `repo`, `spooled_at`, design section O1 (a)) are a subset of this head's v1 record, so a spool the overlay wrote drains under this head; the drain's version check (`mut:version`) is what decides it, pinned by the self-test's `1 version` check (a `v: 2` record is left in place and reported, the `v: 1` beside it drains).

The design's stranded-queue replay (section 1, "Stranded-queue replay (R4)") is not in this head: it reads the orchestrator box's `$S/train/roster-drain.queue`, which this cloud seat cannot reach. See Forward-carry.

## Head

`32e1463b06cca8ca97d7cac54f26aaf9eb321696` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

prepr: rc=1 at 5cc664645e25da055ac48ac4a2b3ec595a284b3f, scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`, owner ruling restated 2026-12-05); its one refusal is `carry`: both Forward-carry items name R11-TRAIN-THROUGHPUT, which `origin/handoff/audit-r11-roster` (cff64dd098) does not hold. Every other step ok, `ci predict`'s only predicted reds being those two carry items. The orchestrator landed both items on the roster as carries 0 and 1 of R11-TRAIN-THROUGHPUT on 2026-12-07, so that refusal no longer applies; `## Forward-carry` names them by number.

`5cc664645e25da055ac48ac4a2b3ec595a284b3f`, merge base `66f542ec14fd31f3c96a57652d766bf8e838ee66`. origin/main was at `f119b8260f172ada43f46066512adedd7e5537af` at 2026-12-06T19:01Z, and `git merge-tree --write-tree origin/main HEAD` exits 0 (no conflict), so the branch is not merged with main (`fixer.md` step 6).

## Mutation proof

The diff touches no `custom_components/` line; every changed `.py` is under `tools/audit/seat/`, mutated by each script's in-tree mutant harness or by hand.

- Fix revert, drawn by `python3 tools/audit/seat/mutant_run.py --list --diff 66f542ec14...HEAD` as `LINE_REVERT`: `python3 tools/audit/seat/mutant_run.py --probe --diff 66f542ec14...HEAD --mutant 'tools/audit/seat/postmerge.py:219 LINE_REVERT' --cmd 'python3 tools/audit/seat/postmerge.py --self-test --no-mutants'` printed `PROOF tools/audit/seat/postmerge.py:219 LINE_REVERT: killed by tools/audit/seat/postmerge.py, which the diff changed; green on the head and on an inert edit`.
- `python3 tools/audit/seat/postmerge.py --self-test` runs its tracked mutants; the eight this diff adds are each killed by the check named: `defer_syncs_per_record` and `sync_per_record` by `1 one sync`, `defer_fallback_queued` by `1 lease`, `no_relist` by `1 re-list`, `no_detector` by `1 detector`, `no_version_check` by `1 version`, `backlog_inverted` by `1 board null control`, `q_ignored` by the Q check.
- `python3 tools/audit/seat/beat_jobs.py --self-test`: `mutant postmerge_relay_all killed by: postmerge-drain: the drain's BACKLOG and OWED lines reach the digest, nothing else`.
- `merge_train.py` has no in-tree mutant table for these lines; five hand mutants, each applied to a `git archive` copy of the head and run with `python3 tools/audit/seat/merge_train.py --self-test` (driver: one exact-string replacement, asserted to match once):
  - `drop_defer` (`"--defer"` removed at `# mut:postmerge`): 929 checks, 2 failed: `1 defer: the merge spools its bookkeeping under Q ...` and `1 defer null control: a spool refusal runs postmerge synchronously ...`.
  - `q_is_train_state` (`self.queue_state = Path(state)`): 929 checks, 2 failed: the same two checks.
  - `preapprove_before_push` (the `pushed()` call moved above `self.launch`): 929 checks, 1 failed: `3a: the batch's serial pre-approval runs after the proof push (beside the proof's jobs), once, and the batch still lands`.
  - `history_ignored` (`[*history, *runs]` -> `runs` at `# mut:history`): 929 checks, 1 failed: `3b: a proof's own listing holds no completed run of its one slow job; the earlier proofs' check runs (history) give the p50/max baseline`.
  - `hold_logged_every_refresh` (`if method == "POST":` -> `if True:` at `# mut:holdlog`): 929 checks, 1 failed: `3b: TRAIN HOLD is logged at the hold's creation only: every later refresh is silent`.
- The drawn `LINE_REVERT`s `merge_train.py:2171` (signature) and `:5520` (the `settle` call without `pushed=`) and `beat_jobs.py:202` (`ROWS` without `postmerge-drain`): each `--probe` with the self-test of its file printed `PROOF ... killed by <file>, which the diff changed; green on the head and on an inert edit`, as does `merge_train.py:2197 LINE_REVERT` (the history baseline reverted).

`python3 vacuous_probe.py --repo . --head 5cc664645e --base 66f542ec14 --body <this body> --revert-path tools/ --rules A,B` (round note, `proto/vacuous-probe`): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (4 line revert(s), 0 hand-owed)`.

## Null control

- `1 defer null control` (merge_train self-test): a spool refusal (`--defer` answering rc 2) runs postmerge synchronously with `--queue-state Q` and no `--defer`, the OWED lines are logged, the merge is made and no drain is started; the null reads the wrapper's own recorded postmerge calls (`pm_seen`), since the fake's call list never holds a call the wrapper answers.
- postmerge: an empty spool exits 0 and writes nothing; one record gives one sync; a free lease syncs at once; a carry present in its destination owes nothing; a `v: 1` record drains; a fresh spool prints no BACKLOG line.
- beat_jobs: no spool directory runs nothing and writes nothing; a drain with no board line writes no digest line.
- 3a: the self-test's earlier `pre-approved at batch start` checks (P628) still pass; a batch with no serial entries calls no pre-approval.
- 3b: no history keeps `no baseline`; two unfinished jobs, or none, print no pulse line; a failed runs listing gives `[]`.
- `merge_train.py --self-test` at the head is the null for the hand mutants above: `merge_train self-test: 929 checks, 0 failed`.

## Figures

- `python3 tools/audit/seat/postmerge.py --self-test` at 5cc664645e: `postmerge self-test: 70 checks, 0 failed`.
- `python3 tools/audit/seat/beat_jobs.py --self-test` at 5cc664645e: `beat_jobs self-test: 290 checks, 0 failed`.
- `python3 tools/audit/seat/merge_train.py --self-test` at 5cc664645e: `merge_train self-test: 929 checks, 0 failed`.
- Scoped gate, `HPO_GATE_LOCK_LABEL=fixer-r11-train-throughput-p1 GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=66f542ec14fd31f3c96a57652d766bf8e838ee66 PYTHONPATH=tests/hastub ./tests/run.sh` printed `MODE: SCOPED -- 2 script(s) run, 38 scoped out.` (`tests/doc_claims.py`, `tests/entities.py`), the run_always lines `env_drift.py --claims-only`, `closure.py selftest`, `layout.py` and `harness_headers.py` ok, and `6 TEST SCRIPT(S) PASSED; 36 SCOPED OUT AND NOT RUN`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/archscore/score.py --diff 66f542ec14`: `Architecture score: dS +0.0000 NULL`.

## Red checks

none

## Forward-carry

- Carry 0 (body item 547df84e, landed by the orchestrator 2026-12-07 at 47e522f054): the stranded-queue replay of design section 1 (R4): each line of the orchestrator box's `$S/train/roster-drain.queue` (13 lines at the design's measurement, 11 from postmerge, 2 `by=board-a2d10ec8`) re-enqueued through `roster_queue.enqueue(Q, ...)` with its own key, per-line outcome recorded, then the file renamed `.retired-<utc>`. Not run: the file is on the orchestrator's box, not reachable from this cloud seat. Re-measure the line count there before replaying. Lands in R11-TRAIN-THROUGHPUT's brief in `dev/programme/rosters/wave-r11-groups.json` on `handoff/audit-r11-roster`, a later part of this group (the box that holds the file). Carry: R11-TRAIN-THROUGHPUT
- Carry 1 (body item 44735550, landed by the orchestrator 2026-12-07 at 47e522f054): a second producer, `by=board-a2d10ec8`, writes ops into the train's state-dir queue `$S/train/roster-drain.queue`, which no drain reads (design section 1, "Stranded queue", 2 lines). This head moves postmerge's own ops to Q; the board seat's writer is untouched and is that seat's to move. Control: after this merges, any new line in `$S/train/roster-drain.queue` is that producer's. Lands in R11-TRAIN-THROUGHPUT's brief in `dev/programme/rosters/wave-r11-groups.json` on `handoff/audit-r11-roster`, for routing to the board seat's own brief. Carry: R11-TRAIN-THROUGHPUT

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

