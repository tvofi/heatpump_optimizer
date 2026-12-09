R11-TRAIN-THROUGHPUT part 1, as the approved design note `design/r11-train-throughput` at 5c5df3bc4f sections 1, 3a and 3b split it (p2 = section 2, the merge-main bot's train claim, after this). Owner order tvofi 2026-12-06 ("Build 1-3 asap"); no issue is closed.

- **1, post-merge bookkeeping off the merge path.** `merge_train.Train.post_merge` runs `postmerge.py <pr> --defer --queue-state Q`, logs `#<pr> postmerge SPOOLED` and starts `postmerge.py drain --queue-state Q` through `merge_train.detach` (own session, stdin DEVNULL, output appended to `Q/postmerge.drain.log`, never a PIPE `Train._run` would wait on). Q is `$HPO_STATE_DIR`, the beat's S, never the train's `--state-dir`. A spool refusal (exit 2) runs the synchronous form as before. `merge_pr.sh` is unchanged (synchronous). The drain: one non-blocking lock; each record's steps but the sync once; ONE `roster_sync.py --apply` per pass under one `roster_lib.writer_lease` (no lease or a refused sync: no fallback op, every record pending, the pass counted); the carry detector after a clean sync; `done/` or `owed/`; re-list. The beat row `postmerge-drain` (120 s, timeout 1800 s, `class: null` so no class job's `class_wait_s` rises) is the backstop and relays the drain's `BACKLOG`, `OWED` and `UNREADABLE` board lines.
- **3a.** `settle` runs the batch's serial pre-approval (P628) once, right after the first proof's push, so the approvals' `CI review` runs start beside the proof's jobs; with no proof (one entry kept, or nothing to prove) it runs before the return, ahead of any merge.
- **3b.** `one_job_pulse` takes its p50/max from the check runs of the last six completed proof runs (`Train.proof_history`, read once per proof wait), so a proof's one slow job no longer prints `no baseline`. `TRAIN HOLD` is logged when the hold is created or taken over (a `POST`), never on each refresh.

O1 overlay format: an overlay spool record's keys (`v`, `pr`, `repo`, `spooled_at`, design section O1 (a)) are a subset of this head's v1 record, so a spool the overlay wrote drains under this head; the drain's version check (`mut:version`) is what decides it, pinned by the self-test's `1 version` check (a `v: 2` record is left in place and reported, the `v: 1` beside it drains).

The design's stranded-queue replay (section 1, "Stranded-queue replay (R4)") is not in this head: it reads the orchestrator box's `$S/train/roster-drain.queue`, which this cloud seat cannot reach. See Forward-carry.

## Head

`cfd31efab03ac0f9ef05b49736c9e64ba1bba50b`, merge base `2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe` (origin/main at 2026-12-09T00:58Z): `0fd1f47104da909bd2333d81128f7b322c4a4291` plus 5196227875 (the earlier seat's D5 re-cut, never applied) plus a merge of origin/main 2d1d24a48c. `git merge-tree --write-tree --name-only origin/main 0fd1f471` reported two content conflicts, resolved:

- `tools/audit/seat/beat_jobs.py`, the `ROWS` tuple: this PR added `postmerge-drain`, main added `churn` (R11-CHURN-GUARD) to the same lines. Resolved as the union, both rows in `ROWS` (`RUN`, the row docs and `beatd.jobs.json` auto-merged with both). `git diff origin/main -- tools/audit/seat/beat_jobs.py` removes one line, main's `ROWS` line, re-added with `postmerge-drain`; `git diff 0fd1f471 -- tools/audit/seat/beat_jobs.py` removes only lines main rewrote (the owed-check doc and call, now with `--churn`).
- `dev/audit/config/scopes.json`, D5 seat s6's files: 5196227875 moved `tools/audit/{archscore,round4}/**` from s6 to s8; main landed the same move (2c22955e7d, d9ca51fd8d) and moved `tools/plan/**` from s6 to s10 (7d28869eee). Resolved to main's side, so this PR now leaves `scopes.json` byte-identical to main (`git diff origin/main --stat -- dev/audit/config/scopes.json` prints nothing) and 5196227875 is absorbed.

prepr: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <this body>` (scoped, owner ruling restated 2026-12-05) at cfd31efab0 printed `PRE-PR: cfd31efab03ac0f9ef05b49736c9e64ba1bba50b ... rc=0`, every step ok or skip.

## Mutation proof

The merge adds no line of its own beyond the `ROWS` union; that line is pinned by `beat_jobs.py --self-test`'s check `every ROWS entry has its beatd.jobs.json row, and every beat_jobs.py row is in ROWS`. Hand mutants at cfd31efab0, `python3 -I tools/audit/seat/beat_jobs.py --self-test`:

- `churn` dropped from `ROWS` (main's side lost): `302 checks, 4 failed`, rc 1.
- `postmerge-drain` dropped from `ROWS` (this PR's side lost): `302 checks, 3 failed`, rc 1.
- unmutated: `302 checks, 0 failed`, rc 0.

The PR's own mutation proof (the `postmerge.py:219 LINE_REVERT` PROOF, postmerge's eight tracked mutants, beat_jobs' `postmerge_relay_all`, merge_train's five hand mutants) was taken at 5cc664645e and 5196227875; postmerge.py and merge_train.py have no merge hunk, and their self-tests, which carry the tracked mutants, pass at cfd31efab0 (`## Figures`).

`python3 vacuous_probe.py --repo . --head cfd31efab0 --base 2d1d24a48c --body <this body>` (round note, `proto/vacuous-probe`): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)`.

## Null control

- Both sides' self-tests at the merged tree: this PR's `beat_jobs_selftest.py` (`302 checks, 0 failed`) and main's `beat_jobs_selftest.py` (2d1d24a48c's copy swapped into a detached worktree of cfd31efab0: `296 checks, 0 failed`, rc 0). A first try in a non-git `git archive` copy printed one FAIL, `darwin-selftest: the wired set is the real tree's seat self-tests`, which reads the git tree and so cannot pass outside one; the worktree run is the valid one.
- `1 defer null control` (merge_train self-test), postmerge's empty-spool and fresh-spool nulls, beat_jobs' no-spool and no-board-line nulls, 3a's no-serial-entries null and 3b's no-history null: all inside the self-tests run green at cfd31efab0.

## Figures

All at cfd31efab0, merge base 2d1d24a48c:

- `python3 -I tools/audit/seat/beat_jobs.py --self-test`: `beat_jobs self-test: 302 checks, 0 failed` (290 at 5196227875; main's churn cases account for the rest).
- `python3 -I tools/audit/seat/postmerge.py --self-test`: `postmerge self-test: 70 checks, 0 failed`.
- `python3 -I tools/audit/seat/merge_train.py --self-test`: `merge_train self-test: 931 checks, 0 failed`.
- `python3 tests/closure.py select --diff 2d1d24a48c`: `MODE: SCOPED -- 2 script(s) run, 38 scoped out.` (`tests/doc_claims.py`, `tests/entities.py`); `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 461 checks PASSED`; `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 2926 ENTITY CHECKS PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/archscore/score.py --diff 2d1d24a48c`: `Architecture score: dS +0.0000 NULL`.
- `python3 -I tools/audit/check_scopes.py --repo .`: `ok D5 mode=cells seats=10 ...`, s6 `115f/0loc/3871u` against `ledger.max_units` 4500 (4520 at 0fd1f47104, the cause of that head's instrument-self-tests red).

## Red checks

- `gate` (jobs 146501738791, 146501736378, 146501720004, 146498554179 at 0fd1f47104): `FAIL tests: no run at this head judged base 'main'`: the gate read a head whose test run was cancelled (below), not a code failure. This merge is a new head; its own run decides. No cheaper detector: the gate reading an unfinished run is the gate itself.
- `governance / instrument-self-tests` (job 146497441670 at 0fd1f47104, not in `merge_train.py owed-reds`): `FAIL SCOPES null` (dev/audit/harnesses/owner_only_channel.py) and `check_scopes.py --self-test`'s live-scopes arms, from D5 s6 at 4520 of 4500 units. At cfd31efab0 the s6 total is 3871 (`## Figures`), from main's re-cut that this merge takes.
- `tests / nightly-status`: grades `main`, not this pull request (main's nightly slow-lane red); not in the owed set.
- `tests / closures`, `tests / fast (3.14, 1/3)`, `tests / lane-proofs`, `tests / claims-autofix`, `tests / closures-autofix`, `tests / ci-ratchet`: `cancelled` at 0fd1f47104, no failure claimed; the run at this head decides.

## Forward-carry

- Carry 0 (body item 547df84e, landed by the orchestrator 2026-12-07 at 47e522f054): the stranded-queue replay of design section 1 (R4): each line of the orchestrator box's `$S/train/roster-drain.queue` (13 lines at the design's measurement, 11 from postmerge, 2 `by=board-a2d10ec8`) re-enqueued through `roster_queue.enqueue(Q, ...)` with its own key, per-line outcome recorded, then the file renamed `.retired-<utc>`. Not run: the file is on the orchestrator's box, not reachable from this cloud seat. Re-measure the line count there before replaying. Lands in R11-TRAIN-THROUGHPUT's brief in `dev/programme/rosters/wave-r11-groups.json` on `handoff/audit-r11-roster`, a later part of this group (the box that holds the file). Carry: R11-TRAIN-THROUGHPUT
- Carry 1 (body item 44735550, landed by the orchestrator 2026-12-07 at 47e522f054): a second producer, `by=board-a2d10ec8`, writes ops into the train's state-dir queue `$S/train/roster-drain.queue`, which no drain reads (design section 1, "Stranded queue", 2 lines). This head moves postmerge's own ops to Q; the board seat's writer is untouched and is that seat's to move. Control: after this merges, any new line in `$S/train/roster-drain.queue` is that producer's. Lands in R11-TRAIN-THROUGHPUT's brief in `dev/programme/rosters/wave-r11-groups.json` on `handoff/audit-r11-roster`, for routing to the board seat's own brief. Carry: R11-TRAIN-THROUGHPUT

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

