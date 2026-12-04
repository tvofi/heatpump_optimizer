Fix review: blocked 4da978a06af7a18adda1de298128bd2302bec574 mutation-vacuous: E-SLURP-DEL E-PAGINATE-SLURP-DEL C-CODE-CHECK-DEL D-ISINSTANCE-DEL survive record_beat.py --self-test; dropping --slurp makes thread_holds read False on a recorded merge live, the duplicate-post defect

bus-nonce: 9af63486c67d64e76c8cfb467075f6e7

## Block

Round 2 (the prior verdict was mutation-vacuous at 6676ba1849a8). Every survivor my driver runs at this head report, by key:

- E-SLURP-DEL (`"--paginate", "--slurp",` to `"--paginate",`, record_beat.py `thread_holds`): SURVIVED under `record_beat.py --self-test`. Against the live #3394 thread (783 comments, 8 pages) the mutant returns False for the recorded `Merged #4078 f5bbe88ebf...`, where the head returns True (`ev/live-thread.txt`). A dropped flag therefore silently restores the duplicate posting this PR fixes. The self-test's fake `gh api` answers the slurped `[[...]]` shape whatever the argv is, so no arm pins the read command. One fix is an arm whose fake answers per argv: the slurped shape only when both flags are present, and gh's unslurped shape otherwise.
- E-PAGINATE-SLURP-DEL (both flags dropped): SURVIVED. Live, it returns None, which settles nothing, so the post goes ahead. A thread longer than one page cannot be read correctly without both flags.
- C-CODE-CHECK-DEL (`if code == 0 else None` dropped): SURVIVED. The caller cannot tell this mutant from the head on the gh outputs I tried, because an error text raises ValueError and becomes None. The repair either answers it with an arm (gh exiting non-zero while printing a JSON list) or marks it equivalent.
- D-ISINSTANCE-DEL (`isinstance(c, dict) and` dropped): SURVIVED. It is reachable only on a non-dict comment element. Answer it with an arm or mark it equivalent.

The diff-mode survivors (`ev/mutant_run-diff.txt`) are all on test-code lines, so they are listed for survivor_list and owe no production arm:
tools/audit/seat/record_beat.py:279 tools/audit/seat/record_beat.py:291 tools/audit/seat/record_beat.py:293 tools/audit/seat/record_beat.py:294 tools/audit/seat/record_beat.py:296 tools/audit/seat/record_beat.py:297 tools/audit/seat/record_beat.py:299 sit inside `self_test()`. tools/audit/seat/beat_jobs_selftest.py:317 tools/audit/seat/beat_jobs_selftest.py:318 tools/audit/seat/beat_jobs_selftest.py:319 tools/audit/seat/beat_jobs_selftest.py:320 tools/audit/seat/beat_jobs_selftest.py:321 tools/audit/seat/beat_jobs_selftest.py:322 are the new pin's own lines, and my diff run tested them with the record_beat command, not beat_jobs.py, so they are unmeasured there. My manual run of the class_wait_s 60 mutant under `beat_jobs.py --self-test --no-mutants` gives `172 checks, 1 failed` (the body's figure, re-derived).

## Evidence

- RESULT head self-tests: `record_beat self-test: 25 checks, 0 failed`; `beat_jobs self-test: 172 checks, 0 failed` (`ev/head-selftests.txt`).
- RESULT the body's M2 (post-refusal guard off) and the pre-post guard off (B-PREPOST-OFF) are both KILLED. With thread_holds returning None (base behaviour), 3 arms fail, which confirms the new arms fail on the base.
- RESULT null controls: the driver reports `SURVIVED NULL`. Live thread_holds returns False for #4078 with another sha, and True for #3412 (page 1) and #4078 (page 8), so pagination reads the whole thread at this head.
- RESULT figure: `jq '[.jobs[]|select(.class)|.timeout_s]|max' tools/audit/seat/beatd.jobs.json` prints 900. VERSION, the manifest, RELEASE_NOTES.md and tests/golden are untouched (three-dot).
- RESULT merge-tree against origin/main: rc 0, no conflict (`ev/merge-tree.txt`).
- RESULT CI: `GREEN 4da978a06af7a18adda1de298128bd2302bec574 pending: none red: none` (merge_train classify, `ev/classify.txt`). nightly-status, red in the packet digest, is outside the owed-reds set, so it is unowed.
- Carry 4 routes to the PR's own group under a pending owner confirmation, which is a fixer.md own-group exception. Carry 5 is a dismissal with its reason.
