R11-SELFTEST-SCOPE-P3, part 3 of R11-PRE-SHARED-FILES (design/R11-PRE-SHARED-FILES at 20cafac7), the self-test scope table seam, roster db492eae on handoff/audit-r11-roster.

Two production changes in `tools/ci/selftest_scope.py`:

- **The table's generator writes each read once (carry 0, item e5a080c4).** `compact_probes` returned `collapse(keep) + [the D/** probes]`, a list concatenation, so on the record path a step whose committed `D/**` probe was unioned (`union_entry`) with a measurement probing D's files one by one wrote `D/**` twice. It now returns the set union, and `write_table` writes every `LIST_KINDS` list sorted and unique, so the one writer of the table owns "once" for every kind. Alternative not taken: refuse duplicates in `drift`, the table's grader. That would detect the defect after a record had written it and turn main's drift step red, while fixing the generator removes the cause. The generator is run below over main's table at both ends.
- **`precheck` traces the merge base beside the head (carries 2 and 3, items 6aae4897 and f25ed2c6).** `base_drift` traced the refused steps at the merge base only after the head's trace had finished. Every precheck whose head drew main's standing drift therefore paid two full traces in series: on a diff touching `tools/pr/prepr.sh`, 1492.9 s and then 1512.8 s. A trace waits on the step far more than it computes (the 53m44s run used 3m23s of user CPU), so `base_trace` now starts the merge-base trace in a thread beside the head's, and `base_drift` grades it once the head's refusals are known. Same verdict and byte-identical notes, about half the wall time (`## Figures`). The step selection itself (`touched_steps`: a step's own script, part 1's departure) is kept. Carry 2's precondition for widening it (its wall time on a diff to a widely read file, and a way to keep `prepr.sh` inside a seat's two-hour run) is not met, because this part does not widen it. Alternatives not taken: skip the base trace when every refused item is absent at the merge base. That is sound, but on the measured case the refused items existed at the base, so it saves nothing there. Or read main's own drift-step result instead of tracing. That needs a CI read that `precheck` does not make offline. The cost of the concurrent trace: when the head draws no refusal, its wall time is the longer of the two traces rather than the head's alone, and two scratch clones exist at once.

## Repair (round 1 block on 8f186f9034)

- **The two merge-base mutants re-anchored.** This diff moved the merge-base trace (`trace_steps(root, was, hit, mb)`) and the base's table read (`parse_table(git("show", f"{mb}:{TABLE}"))`) out of `base_drift` into `base_trace`, and `tools/ci/selftest_scope_mutants.sh` still anchored those two mutants on the removed lines, so `governance / instrument-self-tests` printed `MUTANT NOT APPLIED` for each. Each now anchors on `base_trace`'s line (`base_trace traces the head again`, `base_trace grades the base against the head's table`) and is refused (`## Figures`).
- **The verdict's residual, built here (`Carry: R11-SELFTEST-SCOPE-P3`, own seam).** `base_trace`'s worker is a daemon thread; a head trace that raised left `precheck` with it unjoined, and an interpreter exit stops a daemon thread without `trace_steps`'s `finally`, leaking the base's `selftest-record-*` scratch clone. `precheck` now waits for the base's trace in a `finally` around the head's, and `base_drift` grades what that wait returned. Alternative not taken: `daemon=False`, which joins only at interpreter exit, so a caller that catches the exception keeps a base trace running behind it, and a second interrupt cannot stop the wait. The self-test check `precheck: a head trace that raises ... leaves the merge base's trace ended` drives a raising head trace; a new in-tree mutant drops the join.
- The second residual (interleaved base and head `OK/FAIL` lines) is dismissed in the verdict; not changed.

## Head

de94a1d62013cee3d003a8a5a9b60c444d1a49a2, merge base b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba; origin/main at 1059c04a8b693920217315c9ca6d52fd6fc25990 at 2026-11-29T01:36:23Z, `git merge-tree --write-tree origin/main HEAD` clean. The figures below the repair's own were taken at a81d1afe52 against merge base a59a1b0d; the repair touches only `precheck`'s join and the mutant table, which none of them read but the self-test count.

## Mutation proof

Each production line reverted alone, `python3 -I tools/ci/selftest_scope.py --self-test`, restored after each:

- `compact_probes` back to the list concatenation: `FAIL compact_probes writes a directory it collapses to once when the recording already names it whole (null control: the collapse to a directory not named is still made)` and `FAIL write_table lists each read of a step once in every list kind, read back from the written table`; `176 checks, 2 failed` (175 at that commit).
- `write_table`'s per-kind `sorted(set(...))` removed: `FAIL write_table lists each read of a step once in every list kind, read back from the written table`; 1 failed.
- `base_trace`'s `worker.start()` made serial (`worker.start(); worker.join()`): `FAIL precheck: the merge base's trace runs beside the head's, both trees' steps meeting at a rendezvous`; 1 failed.
- `precheck` starting `base_trace` after the head's `trace_steps`: the same check fails; 1 failed.

- The repair's join (`try: ... finally: based = pending()` around the head's `trace_steps`) replaced by an unguarded call: `FAIL precheck: a head trace that raises ("the head's trace stops") leaves the merge base's trace ended, never running on past precheck (ended: False)`; `177 checks, 1 failed`. The same check, added before the fix at 8f186f9034's code, failed the same way (`177 checks, 1 failed`), the failing test first.

At the merge base, the two write-once checks fail as written (`175 checks, 2 failed`), the failing test before the fix.

## Null control

- The rendezvous check's control: the head's step traced alone (`base_trace` stubbed to trace nothing) meets nobody: `alone == []`, with `1 step(s) traced ['a']` in its output, so the step ran.
- The collapse check's control: `compact_probes({"g/x", "g/y"}, set(), {"g/x", "g/y"}) == ["g/**"]`, so the collapse is still made where no `D/**` probe was recorded.
- The generator over main's committed table: `write_table` at the head and at the merge base each regenerate `tools/ci/selftest_closures.json` byte-identical (`cmp`), with 0 doubled items each. Main's table holds none now (#3551's union removed the 13 that were there), so that input reads flat at both ends. The companion below drives the record path, where the defect lives.

## Figures

- `python3 dev/audit/harnesses/selftest_table_once.py 33b1e089 a59a1b0d`: `RESULT doubled=319`; `... 33b1e089 HEAD`: `RESULT doubled=0` (the table main held when it carried 13 duplicates, at that commit's tree).
- `python3 dev/audit/harnesses/selftest_table_once.py a59a1b0d a59a1b0d`: `RESULT doubled=323`; `... a59a1b0d HEAD`: `RESULT doubled=0` (main's table at the merge base: the defect is live on the record path today).
- `precheck` on a diff appending one comment line to `tools/pr/prepr.sh` (scratch commit 6d058aff1f on a59a1b0d, `--base a59a1b0d`, 4-processor seat, strace present). At the merge base's code, `time python3 -I tools/ci/selftest_scope.py precheck --base a59a1b0d...`: head trace `OK 1492.9s prepr`, base trace `OK 1512.8s prepr`, `real 53m44.562s`, `user 3m22.939s`, rc 0. At the head's code, the same command through a driver loading the head's module (`precheck(Path(<probe tree>), base)`): both traces `OK 1507.7s prepr`, `wall=1748.6s`, rc 0. In both runs the one head refusal was main's standing drift (`note: the merge base draws it too, main's to absorb: UNDER-SCOPED step prepr: dirs misses ['dev/audit/rounds/round11/D3/harvest', ...]`), and the two note lines are byte-identical (`cmp`).
- `python3 tests/closure.py select --diff a59a1b0d`: `MODE: FULL` (`tools/ci/selftest_scope.py changes the gate itself`), left to CI per fixer.md step 5.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 tools/audit/archscore/score.py --diff a59a1b0d`: `Architecture score: dS +0.0000 NULL`.
- `python3 -I tools/ci/selftest_scope.py --self-test` at de94a1d620: `177 checks, 0 failed`; `python3 -I tools/ci/selftest_scope.py static`: `130 gated step(s), 0 problem(s)`.
- `sh tools/ci/selftest_scope_mutants.sh --self-test` at de94a1d620: rc 0, `SELFTEST-SCOPE MUTANTS: every mutant refused`, 57 `== ` report lines, no `NOT REFUSED` and no `MUTANT NOT APPLIED` line (`grep`). `base_trace traces the head again`: rc 1, 6 checks failed; `base_trace grades the base against the head's table`: rc 1, `FAIL precheck: a table that lost a read the step still makes is refused (the base's table held it)`; `precheck leaves the merge base's trace running when the head's raises`: rc 1, the one new check failed. Null control: the same command at 8f186f9034 prints `MUTANT NOT APPLIED: base_drift traces the head again` and `MUTANT NOT APPLIED: base_drift grades the base against the head's table`, rc 1.
- `python3 tests/closure.py select --diff b0a4ae22de` at de94a1d620: `MODE: FULL` (`tools/ci/selftest_scope.py changes the gate itself`); `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; `python3 tools/audit/archscore/score.py --diff b0a4ae22de`: `Architecture score: dS +0.0000 NULL`.

## Red checks

- `governance / instrument-self-tests` (at 8f186f9034, step `Show the self-test scope refusing each mutant of its trace rules`): this branch's defect, repaired here (`## Repair`). Cheaper detector: `sh tools/ci/selftest_scope_mutants.sh --self-test`, about 105 s on this seat. It existed already but was not in any local path the round-1 proof ran (only `selftest_scope.py --self-test`, which does not read the mutant table). It ran at this head with rc 0 (`## Figures`). No new countermeasure: `tools/pr/prepr.sh`'s `MUTANT_CMD` is the fixer's lever for a group's self-test, and fixer.md step 2 already names in-tree mutant harnesses.
- `tests / fast (3.14, 1/4)` (at 8f186f9034, `tests/entities.py`: `tests/features.py keeps the freeze ... tests/features.py has 105273 lines, above the 104695 tests/features_frozen_budgets.json records`, and its two null controls): inherited from the merge base b0a4ae22de. At that commit `tests/features.py` (105273 lines, `wc -l`) already exceeded its own manifest's `lines` (104695, `jq .lines`). Main re-recorded the manifest in 0c60d03229 (`lines` is 105273 at origin/main 1059c04a8b). This diff touches neither file (`git diff b0a4ae22de...HEAD --stat` lists neither). Cheaper detector: none owed by this branch, because the cause and its repair are main's.
- `tests / nightly-status` (at 8f186f9034): grades `main`'s nightly lanes, not this diff, and is outside `merge_train.py owed-reds`. Cause and owner: main's nightly, the orchestrator's lane.

## Brief carries

- Carry 0 (R11-PRE-SHARED-FILES carry 10, item e5a080c4, `write_table` lists an item twice through `compact_probes`): built here.
- Carry 2 (R11-PRE-SHARED-FILES carry 14, item 6aae4897, `precheck` selects a step by its own script): the selection is kept. Its precondition for the wider rule binds any later part that wants it back.
- Carry 3 (R11-PRE-SHARED-FILES carry 15, item f25ed2c6, the cost of a `prepr.sh` diff's two traces): built here, with the base trace beside the head's. The measured wall time is in `## Figures`.
- Carry 1 (R11-PRE-SHARED-FILES carry 13, item 8689c635, the job committing main's absorbed table): not built. The route it needs (a write grant and a table write outside delivery rows) is outside the 2026-11-18 D1/D2 ruling. Carry: R11-SELFTEST-SCOPE-P3 (pending owner ruling D1, D2) (items 8689c635)

## Forward-carry

none

## Friction

none
