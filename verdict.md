Fix review: merge a6a0a90d2398abd0a46930b789c4ddd263dbe36f

bus-nonce: 110ee7bf8b0565e94392b8ba9d49f1dc

Round 2 of #4841, a delta review: `git diff c0ebda6c...a6a0a90d` and the findings of the block at c0ebda6cf2b19dc5016d13ac779af1e4b72ac6e5. All three block items are resolved. The delta changes no production logic: under `.github` and `tools` it holds comments, one docstring and two self-test rows.

pending-ci: gate. No `tests / *` or `governance / *` unit has run at this head. The `gate` failures there read `FAIL prelude: cancelled` and `FAIL tests: no run at this head judged base 'main'`: cancelled or absent runs, not a failed check.

## Prior findings

1. Resolved: `tests.yml` guards. `_rerec_drive` runs the step's own `run:` and each guard is held by its own rows. `ts_linux_exit0`, `ts_linux_exit_deleted`, `ts_empty_exit0` and `ts_empty_exit_deleted` are now killed. Two mutants of my own, dropping the blank-list strip and replacing the host exit with `true`, are killed too. Carry: dismissed: resolved at this head.
2. Resolved: the existing-ci step. `_mm_joined` runs that step and then the dispatch step over the file it wrote. `cli_out_empty`, `mm_out_other_file` and `mm_pat_guard_inverted` are now killed. Carry: dismissed: resolved at this head.
3. Resolved: `selftests_touched`. Two mixed rows kill `sel_any_to_all`. Carry: dismissed: resolved at this head.
4. Resolved: the stale comments in `main-cancel.yml`, `merge-main.yml` and the `merge_main_bot.py` docstring now match the code. Carry: dismissed: resolved at this head.

Note: ruling-unrecorded: the body now says that nothing in the tree verifies the cited authorisation of 2026-12-22 and leaves it to tvofi's code-owned review. Carry: dismissed: settled by that review.

Note: stub-ignores-repo: a mutant of my own that passes a wrong slug to `existing-ci --repo` survives (`mm_existing_reads_other_input`), because the `gh` stand-in matches on the head alone. A wrong slug would fail the listing and fall open to a duplicate dispatch, never a missed one. Carry: dismissed: negligible, fails open.

## Evidence

- RESULT mutants, the round-1 specs re-run at this head: prelude 9 of 9 killed; workflow specs 17 of 18, `gv_drop_schedule` surviving; merge_main_bot 15 of 17 with its self-test and `lazy.py` together, `bad_chunk_none` and `exhausted_pages` surviving. These three are the ones round 1 did not ask to be pinned. NULL survived in every run. `cli_out_empty` survives the self-test alone and is killed by the new `tests/entities.py` check (`ev/mut_mm_lazy.txt`).
- RESULT checks: `ev/harness/lazy.py` selects 11 checks, 0 failed. It is the round-1 reviewer's instrument, not the finder's; I added the three new labels to its selection. The specs are that reviewer's; `own.json` and the subset `mm_lazy.json` are mine.
- RESULT self-tests: prelude 181, merge_main_bot 103, gate 180, selftest_scope 185, cancel_superseded 88, all 0 failed, matching the body.
- RESULT closures: under `strace -f` the selected checks and their children read 24 tracked files, none unrecorded for `tests/entities.py`; the added `inert_reads` path is covered by `INERT`.
- RESULT ratchets: `tests/structure.py` passed; comment_ratchet prints 2250 and 2250, OK.
- Merge: `git merge-tree --write-tree origin/main` at e24da1b7f0 exits 0. VERSION, notes, manifest, goldens and budgets are untouched.
- Not run: a full `tests/entities.py` (it is CI's, and has not run at this head), the `prepr.sh` self-test, `owed-reds`, and the body figures carried from earlier heads.
