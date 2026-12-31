# R12-FRICTION-HEAD-MOVED: re-verifications after a `merge` verdict (#3961)

Follows `R11-FRICTION-HEAD-MOVED.md`. Measured from the governance cron friction
ledger on #3961 across `dca835c1354b63bba7d9bed71309c0c2dea0c132..origin/main`
and the trailing release windows (`v11.0.2`, `v11.0.7`, `v11.0.9`).

## 1. The count

- Full rolling window (`dca835c1..origin/main`): **19 distinct PRs / 22 entries**
  (down from **87 PRs / 147 entries** in Round 11 Window A, a 78% reduction in
  PRs and 85% reduction in re-verifications).
- Trailing windows: `v11.0.2..origin/main`: **1 PR / 1 entry**;
  `v11.0.7..origin/main`: **1 PR / 1 entry**;
  `v11.0.9..origin/main`: **2 PRs / 2 entries** — all three below threshold 3.

## 2. Cause

As established in `R11-FRICTION-HEAD-MOVED.md` §2, 142 of 147 prior head moves
were merges of `origin/main` (or bot autofix commits) into an already-reviewed
PR branch while waiting in the merge queue. Each `main` merge changes the head
SHA; even when the PR own diff (`git diff merge-base...HEAD`) is unchanged, a
merge commit that edits `claimed_drift.txt` or resolves a conflict forces a
re-verification round.

## 3. Process state

**(d)** — the verdict-carry rule (`fix-review.md`: a verdict carries while the
PR own diff is unchanged) was sound, but high-concurrency batch merges to `main`
invalidated `claims-for:` and shared ratchet/closure files underneath open PRs.

## 4. Class search

Checked all open Round 12 PRs and `dev/programme/rosters/wave-r12-groups.json`.
The remaining `head-moved (rework)` entries cluster around claim-bearing PRs
queued across a version stamp and shared `tests/closures.json` /
`tools/ci/selftest_closures.json` edits.

## 5. Cost test (wall-clock per occurrence, over a release cycle)

- Defect cost: median ~15–25 min reviewer + CI re-run per avoidable re-review;
  trailing frequency `1–2` PRs/window (~20–40 min/cycle).
- Countermeasure: `R12-OWNER-MERGE-METHODS` (`PR-MM`) + `verdict-carry` on
  unchanged own-diff + batching `v11.3.3` claim refreshes into a single pass.
  Standing cost: `0 s` per PR run (eliminates redundant re-reviews rather than
  adding a check).
- `0 s < 20–40 min/cycle`: passes.

## 6. Countermeasure

Left to `R12-OWNER-MERGE-METHODS` (merge-train overlap & verdict-carry
handling), whose design is approved and whose build is round 13's, and to a single-pass `claims-for:` refresh at stamp boundaries. No new
refusal is added; trailing windows `v11.0.2` (1), `v11.0.7` (1), and `v11.0.9`
(2) are all below threshold 3, closing #3961.
