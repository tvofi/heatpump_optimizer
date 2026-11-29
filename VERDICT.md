Fix review: blocked df3dbd867c142d727d11c8eb9681ff67ea4a6d9e ci-red: required gate red at this head, inherited from base a59a1b0 (tests/features.py over its freeze budget in fast 1/4); diff clean, merges cleanly with main, which fixes it

bus-nonce: dc9c8cca742eda0af00bb0d902440307

Round 1 (first review, full scope).

## Block

`python3 tools/audit/seat/merge_train.py classify df3dbd867c142d727d11c8eb9681ff67ea4a6d9e --pr 3944` prints `RED df3dbd867c142d727d11c8eb9681ff67ea4a6d9e pending: none red: gate` (ev/classify.log). A head that is still red cannot take a merge verdict (C8). The red is not caused by this diff. The cause is fast shard 1/4 (job 141178965473): `tests/entities.py` prints `3 of 2800 ENTITY CHECKS FAILED`, and all three are the features freeze: `tests/features.py has 104990 lines, above the 104695 tests/features_frozen_budgets.json records`. Both files are byte-identical at base a59a1b0 (the #3940 merge) and at this head. This diff touches neither. origin/main 1059c04 records `lines: 105273` for a 105273-line file. `git merge-tree --write-tree origin/main df3dbd867c142d727d11c8eb9681ff67ea4a6d9e` exits 0 (ev/inherited-red.txt). Remedy: merge current main into the branch (or let the train re-prove it on current main) and re-run CI. The code review below carries to that head if its own diff is unchanged (review_carry.py).

## Red checks

- `tests / fast (3.14)` (1/4) and `gate` (both in the owed-reds set): inherited from main at a59a1b0, cause outside this diff. The PR body's `## Red checks: none` predates the red.

## Findings

- Residual: `Meter.__call__` forwards `headers` on neither arm under test. Mutating `return get(path, params, headers, meter=self)` to drop `headers`, or the injected arm to `self._inner(path, params)`, survives both self-tests (ev/mutants.txt). No metered caller passes headers today: prelude.py and the paginate calls never do, and the only header user is alert_list's SARIF read, which is unmetered. So the docstring's "a `get` of the same signature" is unpinned rather than broken. Carry: dismissed: dormant, no metered caller passes headers at this head; a future metered header caller owes its own check
- Residual: `Meter.slept`'s `path.split("?")[0]` survives deletion. It only matters when a paginate next-page URL carrying a query string meets a 5xx, and then only in how the nap's path is spelled in the timing line, which decides nothing. Carry: dismissed: cosmetic label in an output that decides nothing
- Residual: `timing`'s `local_s = wall_s - api_s - sleep_s` survives dropping `- meter.sleep_s`, because the prelude L3 check runs with zero sleep. The sleep accounting itself is pinned by ghapi's 502-then-200 Meter check. Carry: dismissed: informational field, the omitted term is pinned at its source

## Evidence

- Self-tests at the head: `ghapi self-test: 36 checks, 0 failed`, `prelude self-test: 168 checks, 0 failed`. These match the body's figures (ev/selftests-head.txt).
- Mutation proof re-run (my driver, disclosed as mine; it runs both self-tests per mutant and restores the file). All 9 of the body's named mutants are killed with the named check failing. Extra kills: the sleep t0 not reset, `calls` dropped, `sleep_s` dropped, report to stdout, attempt constant. 15 killed, 4 survived (Findings), 1 refused for a non-unique site (ev/mutants.txt).
- Fail-closed behaviour is unchanged: the rate limit still exits 3 with `RATE-LIMITED` first. Exceptions other than RateLimited propagate after `finally` reports. `timing` is fed only int run ids (prelude.py:719), so the `finally` cannot itself raise on `defer`.
- The live prelude at this head runs programs restored from base a59a1b0 (job 141178965984, "programs restored from"). So no `PRELUDE-TIMING` line can appear in this PR's own CI; the first one will appear on a run after the merge. Not a defect: the base-trust design.
- The finder's harness: the body names none. #3885 is an external CI-usage report, and L3 is an instrument; the self-tests are the fixer's.
- VERSION, the manifest and RELEASE_NOTES are untouched, as are tests/golden and the claim files (ev/version-untouched.txt). `env_drift.py --claims-only` rc 0, and `STRUCTURE RATCHET PASSED` (ev/claims.txt, ev/structure.txt).
- The role-contract diff merge-base...origin/main is empty. The body's head SHA equals the head I measured.
- Figures not re-derived: the archscore dS and entities 2794 at 59c100b6. I cite CI's arch-score success at this head instead.
