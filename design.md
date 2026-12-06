# R11-TRAIN-THROUGHPUT -- architect note (designer seat)

Order: tvofi 2026-12-06 ~15:55Z, "Build 1-3 asap, local overlay first if possible ... goes to a designer first".
Code read at `origin/main` 66f542ec14 (no predecessor handoff). The live train (pid 29583, launched
13:35Z by `tools/audit/seat/train.sh`) runs `tools/audit/seat/merge_train.py` loaded in memory from
the orchestrator's worktree at 0718b3c629; its subprocesses (`postmerge.py`, `roster_sync.py`) are
read from disk in that worktree at each call. Instrument-only: no `custom_components/` line moves.

## Evidence, measured (train-full.log batch 20261206-133553, Actions run 47660252061, beatd journal)

| interval | wall | what spent it |
|---|---|---|
| 13:35 -> 13:55Z | 20 m | pre-flight admission of 20 PRs (first admission approval 13:55:19Z) |
| 14:05 -> 14:20Z | ~15 m | `Train.pre_approve`, serial, BEFORE the proof push (10 entries; last approval #4120 14:20:00Z, proof commit f873b728 14:20:04Z) |
| 14:24:32 -> 15:12:52Z | 48 m | `tests / closures`, the proof run's critical path: the C2 full re-record of every closure (`tests.yml` "Re-record the closures") |
| 15:12:53 -> 15:18:01Z | 5 m | `gate` queued for a runner |
| 15:21 / 15:31 / 15:49Z | 10 m, 18 m | merges #4097, #4122, #4124: each followed by a synchronous `postmerge.py` -> `roster_sync.py --apply` (postmerge #4124 started ~15:50Z, still running at 15:59Z: 9 m and counting, the train idle behind it) |

Corrections to the brief's reading, which change the design:
- **The TRAIN HOLD lines paused nothing.** `hold_refresh` is the train holding the *record beat*
  (`.github/workflows/nightly.yml` reads `refs/heads/train-hold`), never the reverse; each line is the
  refresh before one 243 s proof poll (`wait_ci`), 15 lines = 15 polls of a proof whose run took 59 m.
- **"no baseline" is a pulse artefact, not a cause.** `one_job_pulse` takes its baseline from the SAME
  run's job listing; a proof dispatch has one run, so a job name never has a completed sibling.
- **roster_sync races the roster drain.** Both push the round roster through roster_edit's lint gate;
  `postmerge` runs `roster_sync` without `roster_lib.writer_lease`, while the beat's `roster-drain` pass
  holds it and itself timed out at 900 s (beatd `PASS 15:49:27Z roster-drain dur=975 outcome=timeout`).
- **Sibling defect found:** the train passes `--state-dir $S/train`, so postmerge's fallback ops land in
  `$S/train/roster-drain.queue`, which no drain reads (2 `by=postmerge` lines there, e.g.
  `set-stage R11-RELAY-UPDATE-CONFLICT done` 13:13:58Z, absent from `$S/roster-drain.queue`).
- The bot moves (#4067 -> 6371f533, #4106 -> 6bc900bf, both 15:27Z, after #4097's merge) are
  `tools/pr/merge_main_bot.py` resolving a driver-file DIRTY. Both were *serial* entries the train
  recarries at their turn anyway; the bot's move adds a CI run per pushed head (contending for the
  runners the proof needs), voids the approval at the old head (#4067 is a budget raise: owner approval
  at head) and forces re-admission.

## Owning seams

1. `tools/audit/seat/postmerge.py` owns post-merge bookkeeping; `merge_train.py` and `merge_pr.sh` only call it.
2. `tools/pr/merge_main_bot.py` owns the skip; `merge_train.py`'s `hold_refresh` owns the train-hold
   ref and so the claim it carries (one ref, one writer). Two modules, two roles (writer, reader of one
   contract): not a split concern, the same shape as the hold today (train writes, nightly reads).
3. `merge_train.py` owns batch ordering and the pulse; `.github/workflows/tests.yml` owns `closures`.

## 1. Post-merge bookkeeping off the merge path

Shape. `postmerge.py <pr> --defer` writes one spool record and returns in under a second;
`postmerge.py drain --state-dir D` runs the records.
- Spool: `D/postmerge.spool/<merged_at_ns>-<pr>.json` = `{pr, sha?, repo, queue_state, spooled_at}`,
  created `O_EXCL` (a second `--defer` for the same PR finds it and appends nothing).
- Drain: takes `fcntl.flock(D/postmerge.drain.lock, LOCK_EX|LOCK_NB)` (held: exit 0, the holder
  re-lists before exiting so a record spooled meanwhile is not stranded); runs records oldest first by
  calling the existing `postmerge()` in-process; moves each to `done/` (rc 0) or `owed/` (rc 1); a
  crash leaves the record in place and the next drain re-runs it.
- `roster_sync --apply` inside the drain runs under `roster_lib.writer_lease(queue_state, 600)`, so
  it never races the roster-drain pass.
- Queue ops go to `--queue-state` (default `$HPO_STATE_DIR`, the beat's `S`), never the train's state:
  fixes the orphaned queue above.
- `merge_train.post_merge` passes `--defer --queue-state <beat state>` and then spawns `postmerge.py
  drain` detached (`start_new_session=True`, output to `D/postmerge.drain.log`), and goes straight on
  to the next entry. A spool refusal (rc 2) falls back to today's synchronous call. `merge_pr.sh`
  keeps the synchronous form (one merge, a human waiting on its lines).
- Backstop + board: a beatd row `postmerge-drain` (`tools/audit/seat/beatd.jobs.json`, interval 120 s,
  timeout 1800 s) runs `beat_jobs.py postmerge-drain`, which calls the same drain and writes via
  `write_job`: `postmerge-drain: BACKLOG <n> oldest <m>m` when the oldest record is > 10 m old, and
  `postmerge-drain: OWED #<pr> <sha8> <why>` per `owed/` record whose ledger `postmerge-owed` is still open.

```
train ── MERGED #a ── post_merge: spool(a), spawn drain ── next entry: approve/merge #b ── ...
drain ─────────────── [lock] record(a) · roster_sync(a) under writer lease · classify(a) ── record(b) ...
beatd ── every 120 s: drain (no-op while locked) · BACKLOG / OWED lines ──> board
```

Invariants. Ordering: one drainer, FIFO by merge time, so records and stage writes land in merge
order. Idempotency (at-least-once is safe): the record step reads the thread first ("already on #N:
nothing posted"), `roster_sync` is a reconciler, queue ops are keyed (`postmerge_key`), the ledger event
is per PR+SHA. The train reads the roster once per run (`_roster_group`'s `cp_read`), so a lagging
stage changes no train decision. A failure never touches a merge (unchanged).

Alternatives lost. (A) enqueue `set-stage done` on the roster drain and drop `roster_sync` from the
path: `roster_sync` also appends merged bodies' `Carry: <GROUP>` items and applies the HELD rule, and
nothing else runs it (`beat_jobs.py` plan-beat calls `state_docs.py --push`, not `beat --apply`).
(B) a thread inside `merge_train.py`: dies with the train, no crash recovery, and grows the hottest file.

## 2. merge-main bot skips PRs a live batch claims

Shape. Claim marker = the train-hold commit's message, so it shares the hold's publication, refresh and
expiry. `hold_refresh` writes `train hold pid=<pid>` (first line unchanged: `tools/release/stamp.py`
parses `pid=`) plus `claims: <pr>=<head12> ...` for every entry of the running batch not yet merged,
skipped or parked. `hold_release` deletes it; a crashed train's claim expires at `HOLD_MAX_AGE_S`.
In `merge_main_bot.run`, before the PR loop: one `GET repos/<r>/commits/train-hold`; age below the bound
read by source from `nightly.yml` (as stamp.py does) -> the claimed set; each claimed PR prints
`MERGE-MAIN: #N skip-train-claimed (train-hold <sha8>, <age>s)` and is not pushed. Absent, stale,
future-dated or unreadable hold -> no claims (today's behaviour; the bot is a convenience, the train
recarries what it needs). Every other PR is decided exactly as now. The skipped PR is resolved by the
train's own turn recarry, or by the first merge-main run after the hold is released.

Alternatives lost. A `train-claimed` label: a PR write per entry that survives a crash with no
expiry and needs a sweeper. A second ref `train-claim`: a second freshness rule to keep equal to the
hold's. Disabling merge-main.yml during a batch: stops it for every PR, which the order excludes.
Out of scope by reasoning: the autofix jobs in `tests.yml` push only on a run of the PR's own head,
which the train is already waiting on; only merge-main fires on the train's own merges.

## 3. Proof critical path

3a. `pre_approve` after the proof push. `batch()` calls `pre_approve` then `settle` (push + wait).
Split `settle` at its push: push the proof, then `pre_approve`, then wait. The approvals' own `CI review`
runs still finish long before the serial entries' turns (the proof wait is ~60 m). Saves ~15 m per batch.
3b. Pulse baseline from the last six completed proof runs (`ci.yml` workflow_dispatch on `batch/*`),
read once per proof wait; `no baseline` only when none exists. Log `TRAIN HOLD` at create, take-over
and failure only; a refresh writes nothing to `train.log`.
3c. NOT in the build set, `pending owner confirmation`: the 48 m `closures` re-record is C2 by design
(main's push consumes it by tree hash). Splitting its three lanes over a matrix of runners with a join
job would cut it to roughly one lane, but it spends more concurrent runners; the owner's 2026-11-01
ruling excludes gate shortening pitched as CI capacity, so this needs his word before anyone designs it.

## Sibling sites (commands)

- `grep -rn "postmerge.py" tools .github --include=*.py --include=*.sh --include=*.yml` -> merge_train.py:3866 (deferred), merge_pr.sh:566 (stays synchronous; gains `--queue-state`).
- `grep -rn "train-hold" .github tools --include=*.py --include=*.yml` -> nightly.yml (age only, untouched), stamp.py (`pid=` parse, untouched), merge_train.py (writer), merge_main_bot.py (new reader).
- `grep -n "git push\|\"push\"" tools/pr/merge_main_bot.py` -> the one push in `run`.
- `grep -n "pre_approve(\|def settle" tools/audit/seat/merge_train.py` -> one call site in `batch`.

## Evidence plan (fixer steps 2-4), by file

| change | failing test first | null control | mutant (target line) |
|---|---|---|---|
| 1 defer | merge_train.py self-test: postmerge stub sleeping 600 s (fake clock); next entry's MERGED is logged before the stub returns | no `--defer` (merge_pr.sh path): synchronous, byte-identical lines | drop `--defer` at `# mut:postmerge` -> red |
| 1 drain | postmerge.py self-test: 3 spooled records drain FIFO; a killed drain re-runs the record once, no second comment | empty spool: drain exits 0, writes nothing | sort reversed; lock taken blocking-free removed |
| 1 lease | roster_sync step under a held writer lease waits, then runs | lease free: runs at once | lease call removed |
| 1 queue | `--queue-state` routes ops to the beat state; train state receives none | unset: `$HPO_STATE_DIR` as today | queue path back to `state_dir` |
| 1 board | beat_jobs.py self-test: BACKLOG and OWED lines from a fixture spool | fresh spool: no lines | age threshold inverted |
| 2 bot | merge_main_bot.py self-test: a DIRTY driver-only PR claimed by a fresh hold -> `skip-train-claimed` | no hold / stale / other PR claimed -> `merge` as today | claim check removed; bound read off by 0 |
| 2 train | merge_train.py self-test: hold message lists unmerged batch entries; a merged entry leaves at the next refresh | `batch/` rehearsal publishes nothing (existing) | claims line dropped |
| 3a | merge_train.py self-test: proof push precedes the first `pre-approved at batch start` line; P628 (vi) order still holds | no serial entries: order unchanged | call moved back before the push |
| 3b | `one_job_pulse` with a history listing prints p50/max | no history: `no baseline` | history ignored |

No golden fixture moves; no claim file is touched.

## Classification, budgets, hot files, split

New files: none (drain is a `postmerge.py` subcommand; board row is a `beat_jobs.py` row). All edits sit
under `tools/audit/` (INERT by prefix in `tests/closure.py`) and `tools/pr/merge_main_bot.py` (already in
`tools/ci/selftest_closures.json`); register the new self-test checks where `selftest_wiring.py` asks.
`tests/structure_budgets.json` measures `custom_components/` only: no movement. `tests/ci_budgets.json`:
no script added to a gate run. Hot: `merge_train.py` (serialise behind any open train PR),
`beatd.jobs.json`. Split: **p1** = 1 + 3a + 3b (train-local, one fixer); **p2** = 2 (bot + hold
message; after p1, same hot file). Carries: none owed or received.

## Local overlay (designed, NOT applied; orchestrator applies)

O1 -- item 1, no restart. The live train execs `tools/audit/seat/postmerge.py` relative to its cwd,
the orchestrator's worktree, at each merge; `merge_train.py` itself is in memory.
- Files in `$S/overlay/train-throughput/`: `postmerge_shim.py` (writes
  `$S/train/postmerge.spool/<ns>-<pr>.json` with `O_EXCL`, prints `postmerge #<pr> SPOOLED`, spawns the
  drainer detached, exits 0; on any write error execs the real postmerge synchronously) and
  `postmerge_drain.py` (non-blocking `fcntl` lock `$S/train/postmerge.drain.lock`; FIFO; runs the REAL
  postmerge from `$S/overlay/train-throughput/pm-wt`, a detached worktree at origin/main refreshed before
  each record, with `--state-dir $S/train` exactly as today; timestamped log `$S/train/postmerge.drain.log`;
  `done/`, `owed/`). Owed steps surface through the ledger `postmerge-owed` event the real postmerge
  already opens.
- Install between merges (no postmerge child of 29583 running): copy the original to
  `postmerge.py.bak-train-throughput`, then `cp shim tmp && mv tmp tools/audit/seat/postmerge.py` (atomic).
- Rollback: `git -C <train worktree> checkout -- tools/audit/seat/postmerge.py`; run the drainer once
  by hand to empty the spool.
- Risk to the in-flight batch: none to merges (a postmerge failure never stopped one). The train log
  loses its `#N main ...`/OWED lines (they move to the drain log). Any `merge_pr.sh` run from that
  worktree also defers. `base_fresh.py tree` there reports the file dirty: intended, it is an overlay.
O2 -- item 2: none possible; the bot runs main's copy in Actions. O3 -- 3a/3b: `merge_train.py` is
in memory, so a patched copy takes effect only at the next `train.sh` launch; not recommended before
the PR, because 3a reorders the batch.
