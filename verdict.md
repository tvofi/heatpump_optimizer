Fix review: merge 9d6a1e5c622b443bae9488e5c7e483a8c3714ecf

pending-ci: gate

Round 2, a delta review: `git diff 4be447b997eb4ed15da2a274957a7c49b31ef61d 9d6a1e5c622b443bae9488e5c7e483a8c3714ecf`, one file, `tests/stress.py`. Reviewed from a detached worktree at the head; merge base 7aaeca63f4714c93fc586e68efb0b3bde8ec762a. No production code is in the diff, so nothing widened it. No nonce yet; signing is a separate job.

## The delta

`sweep_budget_verdict` now judges the summed same-host solve CPU at `SWEEP_SOLVE_CPU_FACTOR` (1.414x) through `solve_cpu_over_verdict`, instead of at 1.05x. `SWEEP_BASE_FACTOR`, `SWEEP_BASE_TARGET`, their environment override and their blind guard are gone, with no reference left in the tree. The fallback to 68.54x without a baseline is unchanged. P807(a), P807(b) and the four raised rows are byte-identical to the reviewed head.

## Findings of round 1

- Resolved: the 1.05 factor left too little room for an unchanged tree. The two readings that failed since, 1.0659x and 1.0508x (`probe/r12-4850-retention`), pass at this head and are pinned as controls. Carry: dismissed: resolved by this delta
- Not resolved, and now wider: with a baseline the absolute 68.54x budget is not enforced, and a series of pushes each under 1.414x (was 1.05x) is not refused by this check. The per-scenario ratio table and ceiling still bound accumulated growth. Carry: dismissed: P845's binding chooses the same-host comparison
- Unchanged by the delta: the stale-cheap arm at a 1.0 record. Carry: dismissed: unreachable on CI and the cloud image, as round 1 found
- Unchanged by the delta: `--record-memory` and `--record-budgets` do not apply `MIN_RSS_ATTRIB_MB`. Carry: dismissed: fails closed with a message naming the remedy
- Unchanged by the delta: the attributable-RSS arm is blind on CI below the inherited watermark. Carry: dismissed: pre-existing and identical at both caps
- Unchanged by the delta: `traced_peak_mb` on `summer/1z/space/valve` reads near its threshold. Carry: dismissed: pre-existing record, untouched here
- Of the five surviving extra mutants, the `_blind` guard one is moot, since the guard is removed. The call site replaced by `True` still survives (re-run here). The two-dot and the two input-guard mutants sit on code the delta leaves alone and were not re-run. Carry: dismissed: test-side guards the body does not claim are pinned

## Findings of this round

- Note: binding-deviation: P845's binding asks that a planted 10% slowdown reads fail. This head does not meet that; nothing under 1.414x fails. The body says so, claims no 10% detection and marks it pending owner confirmation. The change was directed by an orchestrator note, which is not that confirmation, so tvofi's review at this head should settle it together with the budget raise. Carry: dismissed: stated in the body for tvofi's required review
- Note: overlap: for a uniform slowdown the check now duplicates the median channel. What it adds is a slowdown in re-planned scenarios, or in a dear minority of scenarios. The second new check pins both cases, and the `sum_to_median` mutant fails it. Carry: dismissed: the check has a use of its own, shown by its test

## Evidence

- RESULT mutants: 12 run, 11 killed, 1 survived (`call_site_true`, above), control green (`ev/mutants.txt`). All five P845 mutants in the body's table are killed. The driver in `ev/tools/` is reviewer-built, not a finder's; it lifts the PR's own check statements by AST. P845 names no finder harness.
- RESULT cheap checks, all exit 0 (`ev/checks.txt`): `closure.py selftest` 137 pins, `comment_ratchet.py`, `structure.py`, `score.py --diff` dS +0.0000 NULL, `tmp_paths.py`, `ref_privacy.py` (203 lines, as the body has), `rules_sync.mjs`, `fragments_sync.mjs`, `codeowners_gap.py`, `brief_lint.mjs`.
- `tests/entities.py`: not finished; stopped when this seat was told to publish. No suite assertion had failed up to then, and the P807 lane check was among the passes. The log prints 58 `FAIL` lines, every one a planted-bad case (`a3:` to `a13:`, `hb:`) that the suite's next assertion confirms was caught. This verdict replaces the one at `probe/pre-4850-9d6a1e5c`, whose text wrongly called those lines failures.
- `env_drift.py --all`: not finished when this seat was told to publish. The diff touches no production, golden, claim, `VERSION` or notes file.
- Not run here: `tests/stress.py` end to end. The body's figures for it (136 checks passed, sweep 0.9522x) are the fixer's and are not verified by this review.
- No CI has run at this head: the PR is a draft and its checks read skipped or cancelled. The `fast` lane, which runs `tests/stress.py` for this diff, must be green before the merge.
- `review_carry.py 6324fd22305d862a5cb4fabc73a46f979c0283e7 9d6a1e5c622b443bae9488e5c7e483a8c3714ecf` prints CARRY. `git merge-tree --write-tree origin/main 9d6a1e5c622b443bae9488e5c7e483a8c3714ecf` exits 0.
- The body names this head. `budget-raise-gate` waits on tvofi's review; round 1's judgement of the raise stands, since no row moved.
