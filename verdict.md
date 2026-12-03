Fix review: merge 3735c63ab3e9d882b9fb6ba48e82642b59b75399

bus-nonce: bf7fa64787698e42be78e590b3a815c0
pending-ci: tests / closures

Round 2. This is a delta review of `git diff 65aade9c109e0a306913861dad0a84328f82f746 3735c63ab3e9d882b9fb6ba48e82642b59b75399`. The delta is one line in `tools/audit/seat/mutant_run.py` (ev/delta.diff). The round-1 verdict was blocked `tests-red` (probe/rev-4034-rev4034-, tip 6bc3b317e744).

## Findings

- Note: test-coverage: round 1 asked for a self-test arm that drives a renamed-and-edited killing check through `--probe` and expects PROOF. The fix did not add one, and the body says "the pin is unchanged". The site is still pinned: `tests/closure.py selftest`'s RENAME_SITES census refuses the reverted line (see Evidence). The behaviour is pinned only by that static census, not by an end-to-end probe arm. Carry: dismissed: the census pin kills the reverting mutant at this exact site, and the throwaway-repo probe below shows the behaviour; an extra arm would duplicate the pin

## Evidence

- Prior block resolved. `diff_files` now runs `git diff --no-renames --name-only --no-color --diff-filter=AM <rng>` (mutant_run.py:762).
- RESULT: `python3 tests/closure.py selftest` at the head: `ALL 118 closure shrink pins PASSED`, rc 0 (ev/closure_selftest_head.log).
- RESULT: mutation. I put the round-1 line back (`--no-renames` removed) in a worktree at the head. `closure.py selftest` then gives `FAIL no rename-detecting --name-only diff under RENAME_SITES [tools/audit/seat/mutant_run.py:762 ...]` and `1 of 118 closure shrink pins FAILED`, rc 1. The fix is killed (ev/closure_selftest_mutant.log).
- RESULT: behaviour. In a throwaway repo, `check_a.py` is renamed to `check_b.py` and edited, and git reports `R080`. The head's `mutant_run.diff_files(root, 'HEAD~1..HEAD')` returns `{'check_b.py'}`. Round 1 got `set()` for the same case (ev/rename_probe.txt).
- RESULT: `python3 -I tools/audit/seat/mutant_run.py --self-test` at the head: `123 checks, 0 failed`, rc 0. This matches the body's `## Figures` (ev/mutant_run_selftest_head.log). The body's `## Red checks` gives `111 checks ... with 5 host skips` for another host. That is a host-dependent count, not a contradiction.
- RESULT: `git merge-tree --write-tree origin/main 3735c63ab3...`: rc 0, no conflict (ev/merge_tree.txt).
- Round-1 note `root-cause-detectable`: the body's `## Red checks` now answers `tests / fast (3.14, 4/4)`. It gives the cause, names the cheaper detector (`closure.py selftest`, about 5 s) and records "Countermeasure: none built here" with the reason. Settled.
- Scope: the delta touches no `custom_components/` code, so the review does not widen. Round 1 left items for "the next round": the `## Figures` counts and the `mutation_table.py` kill claims. They are outside this delta and are not re-derived here.
- CI: `merge_train.py classify 3735c63ab3e9d882b9fb6ba48e82642b59b75399 --pr 4034` printed `WAIT 3735c63ab3e9d882b9fb6ba48e82642b59b75399 pending: gate red: none` (rc 3) on every run for over 30 minutes (ev/classify_last.txt). The live check-runs not yet green are `tests / closures` (in progress), `gate` (failure, the aggregate that waits on it) and `tests / nightly-status` (failure). `tests / nightly-status` is not in `owed-reds`, so it is not answered here. The required `tests / fast (3.14)` that blocked round 1 is green at this head.
