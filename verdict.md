Fix review: blocked c0ebda6cf2b19dc5016d13ac779af1e4b72ac6e5 mutation-vacuous: sel_any_to_all, cli_out_empty, mm_out_other_file, mm_pat_guard_inverted, ts_linux_exit0, ts_linux_exit_deleted, ts_empty_exit0, ts_empty_exit_deleted (code to pin); bad_chunk_none, exhausted_pages, gv_drop_schedule (equivalent or negligible, listed for completeness)

bus-nonce: fd77d2a828ff4da172a289e7c6482406

First review of #4841. The production logic reads correct at this head; the block is that three of the behaviours the body claims can be removed with every check that names them still green.

## Block

1. **`tests.yml`, both fail-closed guards (body item 3).** Deleting the `exit 1` of the non-Linux guard (ts_linux_exit_deleted) or of the empty-`SCOPE_SCRIPTS` guard (ts_empty_exit_deleted), or turning either into `exit 0` (ts_linux_exit0, ts_empty_exit0), leaves "closures recording refuses non-Linux hosts and empty scoped script lists" green. `_rerec_guards_ok` in `tests/entities.py` asks only for one `exit 1` anywhere in the step, so each guard's exit is covered by the other's. The body's `ts:drop_linux_guard` and `ts:drop_empty_scripts_guard` mutate the condition, never the refusal. Closing it: run the step's guard lines under bash with `uname` stubbed and with an empty list, and assert rc 1, or tie each `exit 1` to its own condition.
2. **`merge-main.yml` step and `merge_main_bot.py existing-ci` (body item 2).** No check runs the subcommand or the step. Writing an empty `--out` file (cli_out_empty), writing it to a path the dispatch step never reads (mm_out_other_file), or exiting early on every token push, the one case the step exists for (mm_pat_guard_inverted), all survive; each restores the duplicate dispatch the item removes. `_mm_dispatched` hands the dispatch step a hand-written `ci-present.txt`, and the self-test pins `existing_ci_heads` alone, so what joins the two is unpinned. Closing it: drive the existing-ci step's own `run:` with the API stubbed, then the dispatch step over the file it wrote.
3. **`prelude.selftests_touched` (body item 4).** `any` changed to `all` survives (sel_any_to_all): every planted list is wholly inside or wholly outside `tools/` and `tests/`. Under that mutant a pull request changing production code and its test gets `selftests=none` and skips `instrument-self-tests`. Closing it: one mixed row in the table, such as `const.py` with `tools/ci/gate.py`, wanting `picked`.

Not asked to be pinned: bad_chunk_none (a null chunk raises TypeError, caught to the same None), exhausted_pages (needs over 1000 `ci.yml` runs at one head), gv_drop_schedule (the body already states it: a schedule's empty inputs satisfy the last arm).

Note: stale-comment: `.github/workflows/main-cancel.yml` lines 11-12 still say every main push run starts at once and the `CI-main` group is retired, which this diff makes false. The `merge_main_bot.py` docstring lists its push conditions (verdict, pin chain) without the new green/active-CI one, and `merge-main.yml`'s header still says each driver-resolvable DIRTY pull request is refreshed. Correct them in the same repair.

Note: ruling-unrecorded: the code and body cite an owner authorisation of 2026-12-22 for these changes. The `dev/programme/RULINGS.md` section of that date holds none of them, so I could not verify it; the owner's code-owned review settles it.

## Evidence

- RESULT mutants: prelude 9 run, 8 killed, 1 survived; merge_main_bot 17 run, 14 killed, 3 survived; workflow pins 18 run, 11 killed, 7 survived. NULL survived in all five driver runs. Specs are in `ev/harness/`, output in `ev/mut_*.txt`.
- The tool mutants ran against each tool's own `--self-test`; no other tracked test names `selftests_touched` or calls `existing-ci` beyond a substring check on the step.
- The workflow mutants ran against `ev/harness/lazy.py`, built by me, not the finder: it evaluates 8 `R.check` statements of `tests/entities.py` with the bindings they read. All 8 pass at the head. It is not a full `tests/entities.py` run, which I did not make.
- prepr elapsed check, run on the functions extracted as the script extracts them: unedited passes (t=1000, after=1000); constants 0, 999, 1005 and an absent value fail. The two-second pause was not re-run.
- Self-tests at the head: prelude 179, merge_main_bot 103, gate 180, selftest_scope 185, cancel_superseded 88, all 0 failed, matching the body. `tests/structure.py` passed. comment_ratchet prints 2250 and 2250, OK.
- `ci_predict.self_test_hosts` re-derived: `tests/entities.py` for prelude, codescan_wait and gh_read_run at the merge base, empty for all of them at the head (`ev/ci_predict_hosts.txt`).
- Coalescing: by code read, `prelude.push_range` skips cancelled runs when it picks a push's base, so a pending push that GitHub replaces stays inside the next push's range.
- Live read: `mergeable_state` is `dirty` on all six open pull requests with `mergeable` false, drafts included, so the stricter condition does not drop them. `head_ci_state` read all six as active, so the new rule would have skipped each at that moment.
- Merge: `git merge-tree --write-tree origin/main` at d61fb33c08 exits 0. VERSION, notes, manifest, goldens, closures and budgets are untouched.
- CI: `classify` still printed `WAIT ... pending: gate red: none` at the last poll. The code run's `gate` is success; the older edit run's `gate` is failure. The verdict does not turn on it.
- Red checks: the body answers the `tests / fast (3.14, 3/4)` red at a3b383331e and names its cheaper detector. I did not run `owed-reds`.
- The review packet refused `head-ready` because its live-head read uses GraphQL, which this seat cannot reach; the live head was read over REST and equals c0ebda6cf2b19dc5016d13ac779af1e4b72ac6e5.
- Not re-derived: the remaining figures under the body's "Carried unchanged" list, and its merge trees against older mains.
