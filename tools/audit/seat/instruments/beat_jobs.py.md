# `beat_jobs.py`

- `beat_jobs.py` — the rows of `beatd.jobs.json` (R10-FLY-STANDING-CONTRACTS
  P1): `beat_jobs.py ROW --state S` runs one row, and `beatd.py run --state S`
  runs them all from the table beside it. Rows: `tick-digest` (the board's
  actionable family; a `NOT REVIEWABLE` or `RED unanswered` line only once a
  second board carries it), `owed-check` (`owed_unactioned.py`, once per
  sweep), `roster-drain` (`roster_queue.py pass` per pending line of
  `S/roster-drain.queue`, done or refused read from the exact line
  `roster_queue.py --mark` rewrites and saved after each op, so a killed pass
  replays at most the op it died in, no op started past `ROSTER_PASS_BUDGET_S`
  into a pass, a refusal never retried, an op neither
  reported nor marked `UNRUN` and pending, a refusal by a worktree on no origin
  ref pending under one `CASCADE` line, `hold <tree-path> <op>` released once
  main carries the path and `HOLD-STALE` after 24 h), `postmerge-drain` (one `postmerge.py drain --queue-state S` pass over the merges the train spooled, a no-op while the train's own drain holds the lock: its `postmerge-drain: BACKLOG`, `OWED` and `UNREADABLE` lines, the rest of its output appended to `S/postmerge.drain.log`), `plan-beat` (`replan.py`
  with `--live-refs` and `--in-flight` from its own `git ls-remote` and `gh pr list`
  reads, the overlay's `plan_live_refs`/`plan_in_flight` overriding each, a failed
  read one `plan-beat: liveness by stage word` line, then `state_docs.py --push --mirror --plan`, `PLAN MOVED` when the
  mirrored `PLAN.html` changed, and a `pages.yml` dispatch after a state push that
  landed, so `plan_public.py` republishes the public page), `gantt` (`sweep_gantt.py`'s `GANTT-SLIP`,
  `GANTT-BASELINE` and `GANTT-ACK-STALE` lines), `verdict-audit` (`verdict_audit.py`'s `UNHELD`
  lines), `pulse` (into `S/beatd/pulse.txt`), `cancel-sweep`,
  `disk` (`worktree_gc.sh` under the floor), `opener` (one `open_driver.py
  --board` pass, its refusals and `STUCK` forwarded) `head-watch`
  (`HEAD-MOVED` events) and `audit-dispatch` (one `DISPATCH: planted-defect-audit
  arm=<arm> cut=<span>` line per sustained `would-trip` of a guardrail arm, never twice while the arm stays tripped; a failed run's `UNREADABLE` clears on the next readable run) and `outside-intake` (`outside_intake.py list` from the overlay's `intake_since`, with a cursor under `state/`: its `OUTSIDE` lines) and `churn` (`churn_guard.py scan` with the overlay's `repo`, the beat checkout and `--memory state/churn.json`, every 900 s: its `LEVEL` lines are the row's level, owed by `owed-check` through `--churn`; each `CHURN`, `CHURN-CP`, `CHURN-CLEAR` and `CHURN-ACT` transition to `events.txt`; a non-zero rc is its one `churn: UNREADABLE` line) and `bottleneck` (`bottleneck_check.py` with the beat checkout, the overlay's `train_log`, the `plan_slots` cap and `--memory state/bottleneck.json`: its `BOTTLENECK:` and `BOTTLENECK-UNREADABLE:` lines, each new once per trip; a failed run is `bottleneck: UNREADABLE`) and `scorecard` (`round_metrics.py produce`, then `scorecard.py report` into `S/beatd/scorecard.txt`; only a failure reaches the digest) and `ci-attempt` (one `gh api` read of ci.yml's newest 100 runs: a `CI-ATTEMPT: run <id> at attempt >= 20 on <branch> (#<pr>)` line per run re-attempted that often, R10-RCA-SWEEP-SETTLE-LOOP countermeasure B). `toolchain-promote` (`toolchain.py promote` with the overlay's `repo` and the beat checkout: a promotion of `toolchain/stable` or nothing newer writes nothing, `PROMOTE-HELD` is its line, a refusal or failed read is `toolchain-promote: rc=<n>`; the last answer is kept in `S/beatd/toolchain.txt`). `darwin-selftest` (Darwin hosts only; one cycle per `origin/main` tip runs `prepr.sh --self-test` and the `--self-test` of every `tools/audit/seat` script `selftest_wiring.py` reports as self-testing and wired, with CI's plain `python3`; each pass holds a heavy slot of `tests/gate_lock.py` around a detached worktree it makes and removes, starts no self-test past `DARWIN_PASS_BUDGET_S` and resumes the same tip next pass, because one whole cycle outlasts the row's `timeout_s` on a Mac; a finished cycle writes one `darwin-selftest: RED <instrument> <first FAIL line>` per red, nothing when green; CI runs these on Linux only, so this finds a Darwin-only red after the merge and prevents none; the host's beat is the macOS leg, no paid runner). `selftest-absorb` (`selftest_absorb.py beat --push` with the overlay's `repo`, its scratch clone under `state/`: `OWED selftest-absorb <n> read(s) <m> step(s) on handoff/selftest-absorb` while main's measured self-test reads wait on that standing ref or on a refused push, `RECORD-OWED: selftest-absorb ...` for a refusal absorb cannot repair, or `UNREADABLE`; nothing when main is clean). `designer-owed` (`DESIGNER OWED:` on a `revise` design verdict, excluding `seat-refused`, with no newer `design/` push or `dispatch/designer-<topic>`, reading `verdict.md` case-insensitively and reporting missing/ambiguous/failed reads `UNREADABLE`). `pr-unowned` (`PR-UNOWNED` per open pull request with no live holder in `fire_ledger`, `train_glob` or `unheld_skip`, every 1800 s, `UNREADABLE` on failed/truncated/missing reads). `carry-base-recheck` (`CARRY-CLOSED-CANDIDATE <gid> key=<key> hit=<sha12>` once per open unmarked carry whose key appears in `origin/main`'s log, first hit pinned until disposed). `origin-scan` (`origin_scan.py scan` with its state under `S/beatd/`: its `ORIGIN-LEAK` and `ORIGIN-UNREAD` lines, every 900 s; a crashed scan is an `ORIGIN-UNREAD` line). `loop-cwd` (checks `loop_cwd_patterns` for loops whose cwd disappeared or moved) and `cp-owed` (`owed_watch.py` over `fire_ledger` for overdue critical-path/outside PR steps). `plan-beat` hands the overlay's `train_log` to `state_docs.py --train-log`. Each writes only actionable lines to
  `S/digest/jobs/<row>`; `fold` concatenates them into `S/digest/digest.txt`,
  diffs `new.txt` and `gone.txt`, and touches `new.stamp` only on a new line,
  so the orchestrator's one wake reads `new.stamp` and `events.txt`. A null
  pass changes no byte. Session paths come from the sweep overlay
  (`S/sweep-overlay.json`, the JSON `sweep_render.py` reads); a row missing
  its key writes `UNREADABLE`, never nothing. No row moves the checkout or
  touches a seat's alive file. When: under `beatd.py run`; by hand, one row,
  to see what it would forward. `--self-test` runs every row's planted case
  and null on a throwaway state with the instruments faked, the fixture board
  under `fixtures/beat_jobs/`, and one mutant per row predicate
  (`beat_jobs_selftest.py`).
