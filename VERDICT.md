Fix review: merge 32e1463b06cca8ca97d7cac54f26aaf9eb321696

bus-nonce: e7ea3749d0af99d5d8d79932f80fb4aa

## Round

First review of #4178, measured at head 32e1463b06cca8ca97d7cac54f26aaf9eb321696 (re-read from the PR before writing: unchanged). Merge base with origin/main 0f62c9d2cc74fede129f514a484e58f5d0f5da92. `git merge-tree --write-tree origin/main <head>` exit 0: no conflict.

## Evidence

- RESULT classify: `GREEN 32e1463b06cca8ca97d7cac54f26aaf9eb321696 pending: none red: none` (rc 0), ev/classify.txt. No red check on this head, so no `## Red checks` answer is owed.
- RESULT self-tests at the head: `postmerge self-test: 70 checks, 0 failed`; `beat_jobs self-test: 302 checks, 0 failed`; `merge_train self-test: 931 checks, 0 failed` (ev/selftest-*.log). The body's 290 and 929 were taken at 5cc664645e. The difference comes from checks added by origin/main merges into this head, not from this diff.
- RESULT postmerge tracked mutants: all eight the body names are killed by the check it names: defer_syncs_per_record, sync_per_record, defer_fallback_queued, no_relist, no_detector, no_version_check, backlog_inverted, q_ignored. beat_jobs `postmerge_relay_all` is killed by the postmerge-drain digest check (ev/selftest-postmerge.log, ev/selftest-beat_jobs.log).
- RESULT drawn LINE_REVERTs (`mutant_run.py --list --diff <base>...HEAD` drew five at this head, ev/mutant-list.log). Each `--probe` with its file's `--self-test --no-mutants` printed `PROOF ... killed by <file>, which the diff changed; green on the head and on an inert edit` for postmerge.py:219, beat_jobs.py:210, merge_train.py:2178, merge_train.py:2204 and merge_train.py:5549 (ev/probe-*.log). Line numbers moved from the body's 2171/2197/5520/202 because of the main merges.
- RESULT hand mutants: these are the reviewer's own (driver ev/drive.py). Each was applied to a `git archive` copy of the head, with the replacement asserted to match once, then run with `merge_train.py --self-test`. All were killed, each by the check the body states (ev/mut-*.log):
  - drop_defer and q_is_train_state: `1 defer` and `1 defer null control`.
  - history_ignored: `3b ... history give the p50/max baseline`.
  - hold_logged_every_refresh: `3b: TRAIN HOLD is logged at the hold's creation only`.
  - pushfirst_removed (`pushed()  # mut:pushfirst` changed to `pass`): `3a: the batch's serial pre-approval runs after the proof push`.
  - pushed_never_on_lone, my own extra mutant on the no-proof branch of `settle`: `REJOIN (a)` and `P628 (vi)`.
- RESULT vacuous probe (round note, proto/vacuous-probe, against this head and the merge base, with the PR body): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)` (ev/vacuous-probe.log).
- RESULT `tools/audit/archscore/score.py --diff <base>`: `Architecture score: dS +0.0000 NULL`. `tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- No `*_budgets.json`, VERSION, manifest, RELEASE_NOTES heading, golden or claim file is in the diff. The diff touches no `custom_components/` or `www/` path, so the D12 matrix (owner order) and the `--kernels` run are not reached.
- Adversarial read of the drain:
  - `postmerge.drain` takes a non-blocking flock, then unlocks and re-lists. A record spooled while the lock is held is seen by the holder's post-unlock re-list. A record spooled after that re-list starts its own drainer, which gets the free lock. I found no lost-record window.
  - Records left pending (no lease, or a sync refused) are in `seen`, so the run does not busy-loop on them; the beat row is the backstop.
  - `merge_train.detach` uses start_new_session, stdin DEVNULL, appended log and close_fds, so there is no PIPE for `Train._run` to wait on.
- Forward-carry: both items are in R11-TRAIN-THROUGHPUT's brief on origin/handoff/audit-r11-roster (items 547df84e and 44735550). Each states its precondition or control: re-measure the line count on the box before replaying; any new line in `$S/train/roster-drain.queue` after merge is the board producer's.
- Figures not re-derived: the scoped-gate `MODE: SCOPED -- 2 script(s) run` line. Per the brief I did not re-run the gate; CI's required checks are GREEN at this head.

## Notes

- Note: carry-own-group: both forward-carries name the PR's own group, R11-TRAIN-THROUGHPUT. The orchestrator landed them on the roster on 2026-12-07, which counts as the orchestrator-ruling exception in fixer.md. Item 0 needs the orchestrator box's file, and item 1 is routed onward to the board seat. Carry: dismissed: landed by the orchestrator in R11-TRAIN-THROUGHPUT's roster brief, which is its destination
- Note: figures-stale: the body's self-test counts (929, 290) and line numbers are from 5cc664645e. The re-taken figures above are at this head. Carry: dismissed: paperwork only; the head's diff from 5cc664645e is main merges

## Findings

none
