R11-TRAIN-THROUGHPUT part 1, as the approved design note `design/r11-train-throughput` at 5c5df3bc4f sections 1, 3a and 3b split it (p2 = section 2, the merge-main bot's train claim, after this). Owner order tvofi 2026-12-06 ("Build 1-3 asap"); no issue is closed.

- **1, post-merge bookkeeping off the merge path.** `merge_train.Train.post_merge` runs `postmerge.py <pr> --defer --queue-state Q`, logs `#<pr> postmerge SPOOLED` and starts `postmerge.py drain --queue-state Q` through `merge_train.detach` (own session, stdin DEVNULL, output appended to `Q/postmerge.drain.log`, never a PIPE `Train._run` would wait on). Q is `$HPO_STATE_DIR`, the beat's S, never the train's `--state-dir`. A spool refusal (exit 2) runs the synchronous form as before. `merge_pr.sh` is unchanged (synchronous). The drain: one non-blocking lock; each record's steps but the sync once; ONE `roster_sync.py --apply` per pass under one `roster_lib.writer_lease` (no lease or a refused sync: no fallback op, every record pending, the pass counted); the carry detector after a clean sync; `done/` or `owed/`; re-list. The beat row `postmerge-drain` (120 s, timeout 1800 s, `class: null` so no class job's `class_wait_s` rises) is the backstop and relays the drain's `BACKLOG`, `OWED` and `UNREADABLE` board lines.
- **3a.** `settle` runs the batch's serial pre-approval (P628) once, right after the first proof's push, so the approvals' `CI review` runs start beside the proof's jobs; with no proof (one entry kept, or nothing to prove) it runs before the return, ahead of any merge.
- **3b.** `one_job_pulse` takes its p50/max from the check runs of the last six completed proof runs (`Train.proof_history`, read once per proof wait), so a proof's one slow job no longer prints `no baseline`. `TRAIN HOLD` is logged when the hold is created or taken over (a `POST`), never on each refresh.

O1 overlay format: an overlay spool record's keys (`v`, `pr`, `repo`, `spooled_at`, design section O1 (a)) are a subset of this head's v1 record, so a spool the overlay wrote drains under this head; the drain's version check (`mut:version`) is what decides it, pinned by the self-test's `1 version` check (a `v: 2` record is left in place and reported, the `v: 1` beside it drains).

The design's stranded-queue replay (section 1, "Stranded-queue replay (R4)") is not in this head: it reads the orchestrator box's `$S/train/roster-drain.queue`, which this cloud seat cannot reach. See Forward-carry.

## Head

`51962278756082697319614095ae166ebf7bc5b6`, merge base `578ebe43c3ae3fdf1151e2404b1c6bec9457598f`: `0fd1f47104da909bd2333d81128f7b322c4a4291` plus one commit re-cutting D5's seats in `dev/audit/config/scopes.json` (the instrument-self-tests repair, `## Red checks`). origin/main was at `3deb75ef5484b98c6538d51ecb619c0946935181` at 2026-12-07T06:18Z, and `git merge-tree --write-tree origin/main HEAD` exits 0 (no conflict), so the branch is not merged with main (`fixer.md` step 6).

prepr: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <this body>` (scoped, owner ruling restated 2026-12-05) printed `PRE-PR: 51962278756082697319614095ae166ebf7bc5b6 ... rc=0`.

## Mutation proof

- The D5 re-cut (`dev/audit/config/scopes.json`, data, no `.py` line): hand mutant, the head's own `scopes.json` put back, `python3 -I tools/audit/check_scopes.py --repo . --scopes <0fd1f47104's scopes.json>` at 5196227875 printed `FAIL D5 ... s6:270f/0loc/4520u ...` and `over ledger.max_units 4500: s6 holds 4520 units`; with the committed file it exits 0 (`ok D5 ... s6:117f/0loc/4076u ... s8:184f/0loc/3719u ...`).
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

`python3 vacuous_probe.py --repo . --head 5196227875 --base 578ebe43c3 --body <this body>` (round note, `proto/vacuous-probe`): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)`.

## Null control

- `1 defer null control` (merge_train self-test): a spool refusal (`--defer` answering rc 2) runs postmerge synchronously with `--queue-state Q` and no `--defer`, the OWED lines are logged, the merge is made and no drain is started; the null reads the wrapper's own recorded postmerge calls (`pm_seen`), since the fake's call list never holds a call the wrapper answers.
- postmerge: an empty spool exits 0 and writes nothing; one record gives one sync; a free lease syncs at once; a carry present in its destination owes nothing; a `v: 1` record drains; a fresh spool prints no BACKLOG line.
- beat_jobs: no spool directory runs nothing and writes nothing; a drain with no board line writes no digest line.
- 3a: the self-test's earlier `pre-approved at batch start` checks (P628) still pass; a batch with no serial entries calls no pre-approval.
- 3b: no history keeps `no baseline`; two unfinished jobs, or none, print no pulse line; a failed runs listing gives `[]`.
- `merge_train.py --self-test` at the head is the null for the hand mutants above: `merge_train self-test: 929 checks, 0 failed`.

## Figures

- D5 seat units, `python3 -I tools/audit/check_scopes.py --repo .` (text_ledger.py's D5 units for step M4, cap `ledger.max_units` 4500): s6 4494 at the merge base 578ebe43, 4520 at 0fd1f47104 (this diff's comment lines in `tools/audit/seat/postmerge.py`, s6's glob `tools/audit/seat/{p,...,z}*`), 4076 at 5196227875; s8 3275 -> 3719. The moved glob `tools/audit/{archscore,round4}/**` measured 444 units over 153 files (per-glob sums by `check_scopes.blob_units` over `match(universe, [glob])` at 0fd1f47104: 2314 + 615 + 444 + 1147 = 4520, s6's printed total). `ok coverage tracked=19750 in_universe=1911 excluded=17839 unclassified=0` at both ends.
- `python3 -I tools/audit/check_scopes.py --self-test --repo .`: rc 1 at 0fd1f47104 (`ledger arms: live False`, `default invocation: live rc=1`, ending `SELF-TEST FAILED`), rc 0 at the merge base 578ebe43 and at origin/main 3deb75ef54, rc 0 at 5196227875 (`SELF-TEST passed (every perturbed scope refused)`).
- `python3 -I dev/audit/harnesses/owner_only_channel.py`: `RESULT arms=48 failed=1` (`FAIL SCOPES null: ...`) at 0fd1f47104, `RESULT arms=48 failed=0` at origin/main 3deb75ef54 and at 5196227875.
- Scoped gate at 5196227875, `python3 tests/closure.py select --diff 578ebe43c3`: `MODE: SCOPED -- 2 script(s) run, 38 scoped out.` (`tests/doc_claims.py`, `tests/entities.py`); `tests/doc_claims.py` `ALL 449 checks PASSED`; `PYTHONPATH=tests/hastub python3 tests/entities.py` `ALL 2898 ENTITY CHECKS PASSED`.
- `python3 tests/structure.py` at 5196227875: `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/seat/postmerge.py --self-test` at 5196227875: `postmerge self-test: 70 checks, 0 failed`.
- `python3 tools/audit/seat/beat_jobs.py --self-test` at 5196227875: `beat_jobs self-test: 290 checks, 0 failed`.
- `python3 tools/audit/seat/merge_train.py --self-test` at 5196227875: `merge_train self-test: 930 checks, 0 failed` (929 at 5cc664645e; 0fd1f47104 merged main into it, which changed `merge_train.py`).
- `python3 tools/audit/archscore/score.py --diff 578ebe43c3` at 5196227875: `Architecture score: dS +0.0000 NULL`.

## Red checks

- `governance / instrument-self-tests` (job 146408725886, at 0fd1f47104): two steps red, `dev/audit/harnesses/owner_only_channel.py`'s `SCOPES null` arm and `tools/audit/check_scopes.py --self-test`'s live-scopes arms, one cause: this diff's comment lines in `tools/audit/seat/postmerge.py` took D5 seat s6 to 4520 of `ledger.max_units` 4500, so `check_scopes.py` refused the live scopes. Not main's: both commands pass at origin/main 3deb75ef54 and at the merge base (`## Figures`). Repaired here by the re-cut the ledger rule names (`tools/audit/{archscore,round4}/**` to s8), as a20ca56b and d9a36421 did; no cap raised. Cheaper detector: `python3 -I tools/audit/check_scopes.py --repo .` refuses the same tree in 26 s locally (measured here); `tools/pr/prepr.sh` runs no `check_scopes.py` step (`grep -rln check_scopes tools/pr/` prints nothing), so the 26 s would be added to each prepr run whose diff touches a D5 universe path. This is the third ledger-cap red of this shape (d9a36421, a20ca56b, this one), so its cost test and countermeasure-or-refusal are owed by a separate root-cause seat (`defect-root-cause.md`), not by this fix.
- `gate` (job 146422642583): `FAIL run(s) [47747198486] at this head are still being judged; their gate decides` -- it reads the instrument-self-tests run above, no separate cause.

## Forward-carry

- Carry 0 (body item 547df84e, landed by the orchestrator 2026-12-07 at 47e522f054): the stranded-queue replay of design section 1 (R4): each line of the orchestrator box's `$S/train/roster-drain.queue` (13 lines at the design's measurement, 11 from postmerge, 2 `by=board-a2d10ec8`) re-enqueued through `roster_queue.enqueue(Q, ...)` with its own key, per-line outcome recorded, then the file renamed `.retired-<utc>`. Not run: the file is on the orchestrator's box, not reachable from this cloud seat. Re-measure the line count there before replaying. Lands in R11-TRAIN-THROUGHPUT's brief in `dev/programme/rosters/wave-r11-groups.json` on `handoff/audit-r11-roster`, a later part of this group (the box that holds the file). Carry: R11-TRAIN-THROUGHPUT
- Carry 1 (body item 44735550, landed by the orchestrator 2026-12-07 at 47e522f054): a second producer, `by=board-a2d10ec8`, writes ops into the train's state-dir queue `$S/train/roster-drain.queue`, which no drain reads (design section 1, "Stranded queue", 2 lines). This head moves postmerge's own ops to Q; the board seat's writer is untouched and is that seat's to move. Control: after this merges, any new line in `$S/train/roster-drain.queue` is that producer's. Lands in R11-TRAIN-THROUGHPUT's brief in `dev/programme/rosters/wave-r11-groups.json` on `handoff/audit-r11-roster`, for routing to the board seat's own brief. Carry: R11-TRAIN-THROUGHPUT

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

