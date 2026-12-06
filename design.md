# R11-TRAIN-THROUGHPUT -- architect note (designer seat), revision 2

Order: tvofi 2026-12-06 ~15:55Z, "Build 1-3 asap, local overlay first if possible ... goes to a designer first".
Code read at `origin/main` 66f542ec14 (no predecessor handoff). The live train (pid 29583, launched
13:35Z by `tools/audit/seat/train.sh`) runs `tools/audit/seat/merge_train.py` loaded in memory from
the orchestrator's worktree at 0718b3c629 (`tools/` byte-identical to 66f542ec14); its subprocesses
(`postmerge.py`, `roster_sync.py`) are read from disk there at each call. Instrument-only.
Revision 2 answers verdict `design-verdict/r11-train-throughput` 8aea51bcb5, points 1-7 (marked R1-R7).

## Evidence, measured (train-full.log batch 20261206-133553, Actions run 47660252061, beatd journal)

| interval | wall | what spent it |
|---|---|---|
| 13:35 -> 13:55Z | 20 m | pre-flight admission of 20 PRs (first admission approval 13:55:19Z) |
| 14:09:08 -> 14:20:00Z | ~11 m | `Train.pre_approve`, serial, BEFORE the proof push (#4104 first, #4120 last; proof commit f873b728 14:20:04Z) |
| 14:24:32 -> 15:12:52Z | 48 m | `tests / closures`, the proof run's critical path: the C2 full re-record (`tests.yml` "Re-record the closures") |
| 15:12:53 -> 15:18:01Z | 5 m | `gate` queued for a runner |
| 15:21 / 15:31 / 15:49Z | 10 m, 18 m | merges #4097, #4122, #4124, each followed by a synchronous `postmerge.py` -> `roster_sync.py --apply`; postmerge #4124 was still running at 16:01Z (11 m 30 s), its roster_sync inside `brief_lint.mjs` on the roster beside the roster-drain pass's own brief_lint |

What the evidence corrects:
- **The TRAIN HOLD lines paused nothing.** `hold_refresh` holds the *record beat*
  (`.github/workflows/nightly.yml` reads `refs/heads/train-hold`); each line precedes one 243 s proof poll.
- **"no baseline" is a pulse artefact.** `one_job_pulse` takes its baseline from the same run's listing.
- **The postmerge cost is the roster lint gate's wall time under load, plus the race:** roster_sync
  runs without `roster_lib.writer_lease` beside the beat's roster-drain pass (which timed out at 900 s, 15:49:27Z).
- **Stranded queue:** the train passes `--state-dir $S/train`, so postmerge's ops land in
  `$S/train/roster-drain.queue`, which no drain reads: 13 lines, 11 from postmerge (9 in the legacy
  `# postmerge <sha>` form, 2 keyed `by=postmerge`), 2 `by=board-a2d10ec8`.
- The bot moves (#4067 -> 6371f533, #4106 -> 6bc900bf, 15:27Z) are `tools/pr/merge_main_bot.py`
  resolving a driver-file DIRTY on serial entries the train recarries at their turn anyway; each move
  adds a CI run, voids the approval at the old head (#4067: owner approval) and forces re-admission.

## Owning seams

1. `tools/audit/seat/postmerge.py` owns post-merge bookkeeping; `merge_train.py`, `merge_pr.sh` and the
   new `beat_jobs.py` row only call it.
2. `tools/pr/merge_main_bot.py` owns the skip; `merge_train.py`'s `hold_refresh` owns the train-hold ref
   and the claim it carries (one writer, one new reader of one contract, as nightly reads it today).
3. `merge_train.py` owns batch ordering and the pulse; `.github/workflows/tests.yml` owns `closures`.

## 1. Post-merge bookkeeping off the merge path

**One directory (R1).** Spool, drain lock and drain log live under the QUEUE STATE `Q` = the beat's `S`
(`--queue-state`, default `$HPO_STATE_DIR`), never the train's `--state-dir`: `Q/postmerge.spool/`,
`Q/postmerge.drain.lock`, `Q/postmerge.drain.log`. Every writer (train, `merge_pr.sh`) and every drainer
(train-spawned, beatd row `--state $S`) derives it the same way; postmerge's own record bodies and roster
ops also take `Q`, which retires the train-state queue for good.

**Writer.** `postmerge.py <pr> --defer --queue-state Q` creates `Q/postmerge.spool/<merged_at_ns>-<pr>.json`
= `{v: 1, pr, repo, spooled_at}` with `O_EXCL` (a second defer for the PR appends nothing) and returns.
`merge_train.post_merge` passes it, logs `#N postmerge SPOOLED`, then spawns `postmerge.py drain
--queue-state Q` with stdin DEVNULL, stdout/stderr to `Q/postmerge.drain.log`, `start_new_session=True`,
`close_fds=True` (never PIPE: `Train._run` waits for EOF on both pipes). A spool refusal falls back to the
synchronous call. `merge_pr.sh` keeps the synchronous form, with `Q` explicit.

**Drainer, one pass (R1, R2):**
1. `flock(Q/postmerge.drain.lock, LOCK_EX|LOCK_NB)`; held -> exit 0. A record `v` it does not know is
   left in place and reported, never run.
2. List the spool; for each record, oldest first: record step, carry marks, `main` classify (every
   step except the roster sync). Each step is idempotent: the record reads the thread first, ops are
   keyed (`postmerge_key`), the ledger event is per PR+SHA.
3. **One `roster_sync --apply` for the whole pass** (it reconciles every merged PR), under ONE
   `roster_lib.writer_lease(Q, 600)` hold. Lease not obtained in 600 s: no sync, no `set-stage` fallback
   queued, every record stays `pending` for the next pass. The refused-sync fallback that exists today is
   dropped from the deferred path, because a stage closed by the queue first is never a transition, and
   roster_sync appends a body's `Carry: <GROUP>` items only on the transition pass (`derive`'s
   transitions, `carry_plan`).
4. **Carry detector (R3).** After a sync that returned 0, for each record: every `Carry: <GROUP>` item in
   the merged body (carry_audit's parser) must be present in its destination group, or named in that
   pass's `carry_plan` refusals. Otherwise `OWED carry #<pr> <GROUP> <text>`, opening the ledger
   `postmerge-owed` event. This catches the hand-queued `set-stage <G> done` that lands before the
   deferred sync (today: two for R11-RELAY-UPDATE-CONFLICT in `$S/roster-drain.queue`, `by=orchestrator`
   14:14:47Z and `by=standing-dispatch` 14:20:24Z).
5. Move each record to `done/` (nothing owed) or `owed/`; unlock; **re-list; when records remain, go to 1.**
   A record spooled between the last listing and the unlock is never stranded.
6. SIGTERM handler: finish the current step's `finally` (roster_sync's mkdtemp worktree removal), leave
   the remaining records in the spool, exit.

**Backstop and board.** A beatd row `postmerge-drain` in `tools/audit/seat/beatd.jobs.json`: argv
`beat_jobs.py postmerge-drain --state $S`, interval 120 s, timeout 1800 s, **`class: null`** (as
roster-drain; a class row at 1800 would raise `class_wait_s` from 900 to 1800 for every class job, which
`beat_jobs_selftest.py` pins). It runs the same pass and writes via `write_job`:
`postmerge-drain: BACKLOG <n> oldest <m>m` (oldest > 10 m) and `postmerge-drain: OWED #<pr> <sha8> <why>`
per `owed/` record whose ledger event is open.

```
train ── MERGED #a ── spool(a) · spawn drain (detached) ── approve/merge #b ── spool(b) ...
drain ─── [lock] steps(a) · steps(b) · ONE roster_sync under lease · carry check · done/owed · unlock · re-list
beatd ─── every 120 s: same pass (no-op while locked) · BACKLOG / OWED ──> board
```

Invariants: one drainer at a time; records processed in merge order; at-least-once with idempotent steps;
no record is dropped (a missing lease leaves it pending, an unknown version leaves it in place); the train
reads the roster once per run (`_roster_group`'s `cp_read`), so a lagging stage changes no train decision.

**Stranded-queue replay (R4), one-shot, by the p1 fixer as a script in the PR's evidence:** each line of
`$S/train/roster-drain.queue` goes through `roster_queue.enqueue(Q, ...)` with its own key (keys dedupe;
the editor check refuses what the roster tip already holds); per-line outcome (QUEUED / already / refused
+ reason) is written to the PR body; then the file is renamed `.retired-<utc>`. The 2 `by=board-a2d10ec8`
lines show a second producer writing the train-state queue: routed by finding-propagation into the
board seat's brief, not fixed here.

Alternatives lost. (A) Enqueue `set-stage done` and drop roster_sync: loses the transition-gated carry
appends and the HELD rule, and nothing else runs roster_sync (`beat_jobs.py` plan-beat calls
`state_docs.py --push`, not `beat --apply`). (B) A thread inside `merge_train.py`: dies with the train, no
recovery, grows the hottest file. (C) roster_sync per record: holds the writer lease nearly continuously
at today's ~10 m per roster write and starves the roster drain.

## 2. merge-main bot skips PRs a live batch claims

The claim rides in the train-hold commit message, so it shares the hold's publication, refresh and
expiry. `hold_refresh` writes `train hold pid=<pid>` (first line unchanged: `stamp.py` reads the pid with
`partition("pid=")`) plus `claims: <pr>=<head12> ...` for every batch entry not yet merged, skipped or
parked; it is refreshed on each merge, skip and park too, so a parked PR leaves the claim at once.
`hold_release` deletes it; a crashed train's claim expires at `HOLD_MAX_AGE_S`. `merge_main_bot.run`
reads `GET repos/<r>/commits/train-hold` once; younger than the bound (read by source from `nightly.yml`,
as stamp.py does) -> claimed PRs print `MERGE-MAIN: #N skip-train-claimed (train-hold <sha8>, <age>s)`.
Absent, stale, future-dated or unreadable -> no claims, today's behaviour. Every other PR is decided as now.
Alternatives lost: a label (a PR write that survives a crash with no expiry); a second ref (a second
freshness rule); disabling merge-main.yml in a batch (stops it for every PR). The tests.yml autofix jobs
push only on a run of the PR's own head, which the train waits on; only merge-main fires on its merges.

## 3. Proof critical path

3a. Split `settle` at its push: push the proof, then `pre_approve`, then wait. Saves ~11 m per batch.
Exactly once per batch on every `settle` path (a red first proof that loops, culprit sub-proofs, the
`len(kept) < 2` lone merge with no push, where it runs before the merge).
3b. Pulse baseline from the last six completed proof runs (`ci.yml` dispatches on `batch/*`), read once per
wait; log `TRAIN HOLD` at create, take-over and failure only.
3c. Not built, `pending owner confirmation`: splitting the 48 m `closures` re-record across runners
spends more concurrent runners; the owner's 2026-11-01 ruling excludes gate shortening pitched as CI
capacity. No build item depends on it.

## Sibling sites (commands)

- `grep -rn "postmerge.py" tools .github --include=*.py --include=*.sh --include=*.yml` -> merge_train.py (deferred), merge_pr.sh (synchronous, `Q` explicit), the new beat_jobs.py row.
- `grep -rn "train-hold" .github tools --include=*.py --include=*.yml` -> nightly.yml and stamp.py (untouched readers), merge_train.py (writer), merge_main_bot.py (new reader).
- `grep -rn "roster-drain.queue\|--state-dir" tools/audit/seat/postmerge.py tools/audit/seat/merge_train.py` -> every place a queue path is derived; each moves to `Q`.
- `grep -n "pre_approve(\|def settle" tools/audit/seat/merge_train.py` -> one call, every settle exit.

## Evidence plan (fixer steps 2-4), by file

| change | failing test first | null control | mutant |
|---|---|---|---|
| 1 defer | merge_train.py: postmerge stub sleeping 600 s (fake clock); the next MERGED is logged before it returns | no `--defer` (merge_pr.sh): synchronous, same lines | drop `--defer` at `# mut:postmerge` |
| 1 one dir | postmerge.py: a record spooled by the train path is drained by the beat_jobs row path | `Q` unset: `$HPO_STATE_DIR` | spool path back to `state_dir` |
| 1 re-list | a record spooled during the pass (hook between listing and unlock) is drained in the same run | empty spool: exit 0, nothing written | re-list removed |
| 1 one sync | N=3 records -> exactly one roster_sync | 1 record -> one | sync moved back into the per-record loop |
| 1 lease | lease held past 600 s: no sync, no `set-stage` queued, all records pending | lease free: sync at once | fallback enqueue restored |
| 1 detector | fixture: group already `done` by a queued op, body carries `Carry: G2` absent from G2 -> `OWED carry` | carry present -> nothing owed | detector removed |
| 1 version | a `v: 2` record is left in place and reported | `v: 1` drains | version check removed |
| 1 board | beat_jobs_selftest.py: BACKLOG and OWED lines from a fixture spool; class_wait_s pin still green | fresh spool: no lines | threshold inverted |
| 2 bot | merge_main_bot.py: driver-only DIRTY PR claimed by a fresh hold -> `skip-train-claimed` | no hold / stale / other PR -> `merge` | claim check removed |
| 2 train | hold message lists unmerged entries; a merged or parked entry leaves at once | `batch/` rehearsal publishes nothing | claims line dropped |
| 3a | proof push precedes the first `pre-approved at batch start`; once per batch on each settle path; P628 (vi) still holds | no serial entries: unchanged | call moved back |
| 3b | `one_job_pulse` with history prints p50/max | no history: `no baseline` | history ignored |

Plus one measurement for 3a: approvals' `CI review` runs start beside the proof's first jobs; the proof's
first-job start is compared with the old order as the null. No golden or claim file moves.

## Classification, budgets, hot files, split (R6)

No new files. `merge_train.py`, `postmerge.py` and `beat_jobs.py` are on `tests/closure.py`'s
INERT_EXCEPT (read by `tests/entities.py` and `tests/doc_claims.py`), so the scoped gate runs both.
`merge_main_bot.py` is INERT by the `tools/pr/` prefix. Edited docs: `dev/README.md` rows 398-399 (the
quoted `tool("postmerge"), str(pr), "--repo"` argv gains `--defer`; postmerge's roster_sync row moves to
the drain), plus a new `beat_jobs.py | runs | postmerge.py` row with its quote, all checked by
`machinery_edge_findings` in `tests/doc_claims.py`; `tools/audit/seat/instruments/merge_train.py.md`,
`postmerge.py.md`, `beat_jobs.py.md`, `beatd.py.md`. `tests/structure_budgets.json` measures
`custom_components/` only; `tests/ci_budgets.json` gains no gate script. Hot: `merge_train.py`,
`beat_jobs.py`, `beatd.jobs.json` (open #4127 and #4115 touch them). Split: **p1** = 1 + 3a + 3b + the
replay; **p2** = 2, after p1.

## Local overlay O1 (designed, NOT applied; the orchestrator applies)

The live train execs `tools/audit/seat/postmerge.py` relative to its cwd (the orchestrator's worktree,
call it T) at each merge and reads its output through `Train._run`'s PIPE + `communicate()`.
Files in `$S/overlay/train-throughput/`:
- (a) `postmerge_shim.py`. Stdlib only, imports no seat module (`-I` on 3.14 implies `-P`). If argv is
  exactly `<PR> --repo R --state-dir D`: write `$S/postmerge.spool/<ns>-<pr>.json` (`O_EXCL`, `v: 1`),
  print `postmerge #<pr> SPOOLED`, spawn the drainer with stdin DEVNULL, stdout/stderr appended to
  `$S/postmerge.drain.log`, `start_new_session=True`, `close_fds=True`, exit 0. Any other argv
  (`--self-test`, `--dry-run`, `--retry`, no PR, an unknown flag such as a later `--defer`), or any spool
  write error: `os.execv` the real postmerge in pm-wt synchronously.
- (b) `postmerge_drain.py`: the pass above minus the board row, with the R1 loop (unlock, re-list,
  re-lock while records remain). It runs the REAL `tools/audit/seat/postmerge.py <pr> --repo R --state-dir $S`
  per record with `$S/venv-ci/bin/python3 -I` (the train's interpreter) and **cwd = pm-wt**, because
  `roster_check(checkout=".")` and roster_sync's `--checkout .` read cwd. Overlay simplification, stated:
  it keeps postmerge's per-record roster_sync (the real tool unchanged) but serialises the records, so
  the roster race with the train path is gone; the per-pass sync and the carry detector come with p1.
- (c) pm-wt: `git worktree add --detach $S/overlay/train-throughput/pm-wt origin/main`, refreshed
  (`git checkout --detach origin/main` after a fetch) before each record.
- (d) `spooled.txt`: one line per spooled PR with UTC, appended by the shim (the record of what the
  overlay deferred, should the drainer crash).

Install, in order:
1. Acceptance check before install, in a scratch copy: run the shim under
   `Popen([py, "-I", shim, "1", "--repo", R, "--state-dir", D], stdout=PIPE, stderr=PIPE).communicate()`
   with a drainer stub that sleeps 60 s; it must return in under 5 s. Then run it with `--self-test` and
   confirm it execs the real tool.
2. Between merges (no postmerge child of 29583: `pgrep -P 29583`): copy the original to
   `T/tools/audit/seat/postmerge.py.bak-train-throughput`; copy the shim to a temp file IN
   `T/tools/audit/seat/` (same filesystem), then `mv` it over `postmerge.py`.
3. Replay the 13 stranded lines into `$S` as in section 1 (the overlay no longer adds to that file, as it
   passes `--state-dir $S`, the value merge_pr.sh already uses; record bodies land in `$S/postmerge/`).

Risk to the in-flight batch: none to merges (a postmerge failure never stopped one). The train log
loses `#N main ...`/OWED lines (they move to the drain log). A `merge_pr.sh` run from T also spools.
`base_fresh.py tree` in T reports the file dirty: intended. With no backstop, the drainer's own loop is
what empties the spool after the batch's last merge.

Rollback (R7), in order:
1. Stop new spooling: `mv postmerge.py.bak-train-throughput postmerge.py` in `T/tools/audit/seat/`
   (or `git -C T checkout -- tools/audit/seat/postmerge.py`).
2. Run the drainer until the spool is empty; check that `done/` + `owed/` equals `spooled.txt` and the
   MERGED lines logged since install. A PR in `spooled.txt` with no record in either is re-run by hand
   with the real postmerge.
3. The shim must be gone before T is updated to a main carrying p1 and before any train relaunch (p1's
   train passes `--defer --queue-state`; the shim would exec those synchronously, which is safe but
   wastes p1).
4. Delete `postmerge.py.bak-train-throughput` and any temp file in `T/tools/audit/seat/`; `git -C T status`
   is clean.
5. `git worktree remove $S/overlay/train-throughput/pm-wt`.

O2 (item 2): none possible; the bot runs main's copy in Actions. O3 (3a/3b): `merge_train.py` is in
memory; a patched copy takes effect only at the next `train.sh` launch; not recommended before the PR.
