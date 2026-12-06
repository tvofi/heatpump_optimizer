Design review: approve 5c5df3bc4fc16fbecb5bbb5110effca3a117cc7f

Round 2. I reviewed the delta 15161bec49..5c5df3bc4f (design.md only) against base origin/main 66f542ec14. Prior verdict: origin/design-verdict/r11-train-throughput 8aea51bcb5. The full re-review was not needed: the delta stays inside the seams already reviewed.

Prior revise points:
1. Resolved. design.md §1 "One directory (R1)" puts the spool, lock and log under Q = the beat's S for every writer and drainer, and its test row "1 one dir" drains a train-spooled record by the beat_jobs path. Drainer step 5 adds unlock, re-list, re-lock, with the "1 re-list" test row. O1(b) carries the same loop.
2. Resolved. Step 3: one roster_sync per pass under one writer_lease hold. When the lease is not obtained in 600 s, every record stays pending and no set-stage fallback is queued. Rows "1 one sync" and "1 lease". Alternative (C) records why per-record sync was rejected.
3. Resolved. The step 4 carry detector checks each body's `Carry: <GROUP>` items against the destination or the pass's carry_plan refusals, else `OWED carry` with the ledger event. Test row "1 detector" uses the hand-queued-done fixture.
4. Resolved. §1 "Stranded-queue replay (R4)" sends each line through roster_queue.enqueue into Q, records the per-line outcome in the PR body, and retires the file. The by=board producer goes to finding-propagation. O1 passes `--state-dir $S`, and install step 3 replays the 13 lines.
5. Resolved. O1(a) spawns the drainer with DEVNULL stdin, output appended to the log, start_new_session and close_fds; the shim is stdlib only; any other argv or a write error is exec'd to the real postmerge. O1(b) uses the train's interpreter with cwd=pm-wt. Install step 1 runs the communicate() acceptance check (<5 s against a 60 s stub) plus the --self-test exec check. Install step 2 puts the temp file in the same directory and waits for no postmerge child of 29583. The train-side p1 spawn names the same fd discipline.
6. Resolved. §"Classification (R6)" names INERT_EXCEPT membership, the entities.py and doc_claims.py scoped scripts, the dev/README.md rows 398-399 plus a new beat_jobs->postmerge row, and four instrument docs (all four exist at base). The beatd row is `class: null`, with the reason. merge_main_bot.py: the tools/pr/ INERT prefix (tests/closure.py:370) and no INERT_EXCEPT entry are confirmed.
7. Resolved. The O1 Rollback has 5 ordered steps: stop spooling by an atomic mv back; drain to empty and reconcile against spooled.txt and the MERGED lines, re-running any gap by hand; remove the shim before any update or relaunch; clean `git status`; remove pm-wt.

Decisions routed:
- decision: owner. 3c (closures split) stays pending owner confirmation. No build item depends on it.

Notes for the fixer (carried, not revise points):
- Drainer step 3 defines the lease-timeout outcome, but not that of a sync that ran and returned non-zero (for example a lint-gate refusal of the roster). Specify it: records stay pending, the BACKLOG line names the refusal detail, and a sync refused N passes in a row raises an OWED line, so a persistently refusing roster never sits silent in the spool. Carry: R11-TRAIN-THROUGHPUT (item sync-refused)
- O1(b)'s per-record roster_sync still runs without writer_lease beside the beat's roster-drain pass. The note's wording "the roster race with the train path is gone" is true only for the train path. The drainer may import roster_lib from pm-wt (the shim's stdlib-only rule does not bind it) and take writer_lease($S, 600) around each record; or accept the race as today's and say so in the overlay log. Carry: R11-TRAIN-THROUGHPUT (item o1-lease)
- O1(a)'s write-error fallback execs the real postmerge with the train's own argv (`--state-dir $S/train`), so that one path still queues into the train-state file. Rewrite `--state-dir` to $S in the fallback argv. Carry: R11-TRAIN-THROUGHPUT (item o1-fallback-dir)
- The overlay spool and lock share p1's paths and `v: 1`. Keep the overlay record's keys a subset of p1's ({v, pr, repo, spooled_at}), so a record left over at the p1 switch drains under p1 instead of being reported as unknown. Carry: R11-TRAIN-THROUGHPUT (item o1-p1-format)

Seat token count: not reported by this harness.
