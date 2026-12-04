The owner ordered this on 2026-12-04, with an S5 addition the same day. By default, the DX0 corpus mirror now reads only the last 30 days of GitHub text and CI instead of the whole history. `--full` restores the whole-history read. The instrument freeze exempts an owner order.

**This changes policy.** `dev/governance/dimensions/DX0.md`, `## The universe`, gains one sentence naming the default window and the cutoff in the denominator. It also names the two cases that run a full scan: the owner's request, or a new detector in `tools/audit/leak_detectors.py`. This pull request merges only on tvofi's approving review.

What changes:
- `tools/audit/seat/corpus_mirror.py` adds `--since <ISO UTC>` and `--full`. The default window is the last `WINDOW_DAYS` (30) days before the pass starts.
  - S3: the issue, issue-comment and review-comment lists ask `since=`. Rows the API still serves from before the cutoff are dropped by the mirror too, so the GraphQL batches hold only the window's issues and pull requests. The issue events list is read newest first and stops after the first page that ends before the cutoff. A page that is not newest first is read whole.
  - S4: releases published before the cutoff, and their assets, are not read. The site, the plan page and the alert lists are read whole.
  - S5: the run list asks `created=>=<cutoff>`. Only artifacts of the window's runs are read. Inside the window (owner addition, 2026-12-04), a run whose conclusion is `success` has its logs and check runs skipped. Its artifacts are still read.
  - S2 is unchanged.
  - Each skip is one `window:` not_reached line per source in MANIFEST.json, plus one line per skipped kind for successful runs. Each line names the cutoff (or `successful run, owner scope 2026-12-04`), a count and an enumerator. `MANIFEST.json` also records `window`.
  - Cursor: the cursor stores the window and its cutoff. A resume under the same window keeps the saved cutoff. A run under another window resumes nothing: it starts a new pass and prints `nothing is resumed`. A page count left by a pass under another cutoff is reset, so a shorter list never inherits stale pages. Under `--full`, consecutive passes behave as they did before this change.
- `tools/audit/seat/owner_only.py launch` passes `--since` or `--full` through to the mirror. With neither, the mirror uses its own 30-day default. Giving both is refused before any probe runs.
- Both instrument pages are updated to match.

## Approval

Pending: this PR merges only on tvofi's approving review. The diff changes `dev/governance/dimensions/DX0.md` (policy): one sentence in `## The universe` naming the default 30-day window, the success-run scope inside S5, the cutoff in the denominator, and when a full scan runs.

## Head

`edcfdb5e9c68443b24940294c35b332ee1cc458e`, merge base `53ff7caacb`. `git merge-tree --write-tree origin/main HEAD` reports no conflict.

## Mutation proof

These mutants are drawn in-tree by each tool's own `--self-test` (the `MUTANTS` table; a mutant is killed only when the named arm prints `FAIL`). The window mutants each fail the arm named here:
- the `since=` asked, an old issue kept, the `<` at the cutoff made `<=`, and the newest-first stop removed: `window S3 ...`;
- the newest-first guard: `an events list not served newest first is walked whole`;
- `created>=` not asked, and an old run kept: `window S5: the run list asks created>= ...`;
- successful runs not skipped, failed runs skipped, and the skip not counted: `window S5 middle ground ...`;
- artifacts not limited to the window's runs, and artifacts limited to non-successful runs: `artifacts are read regardless of conclusion`;
- the window line not written, and an old release kept: `window not_reached ...`;
- `--full` mapped to the default, and the full cutoff made 30 days: `window spec` and `window --full reads everything`;
- the window-mismatch check removed: `window cursor: ... not resumed under another`;
- the cutoff recomputed on resume: `window cursor null`;
- the page reset removed: `counts only the pages its own walk stored`.

The `owner_only.py` mutants are `window: since passed`, `window: full passed` and `window: exclusive`, each failing the `launch window` arm.

## Null control

- `window --full reads everything` runs the same stub as the window arms (old and new issues, runs, artifacts and releases) under `--full`. It reads every issue, run, log, check run, artifact and asset, and every events page, asks no `since=` or `created=`, and writes no `window` line.
- `window cursor null` resumes a paused default-window pass three days later under the same window. The pass number stays 1 and the paths carry the original cutoff.
- Every arm that existed before this change now runs under `--full` and passes unchanged.

## Figures

- `python3 -I tools/audit/seat/corpus_mirror.py --self-test`: at the merge base, 64 arms; at the head, 75 arms and 94 mutants killed (20 new), `ok (with mutants)`.
- `python3 -I tools/audit/seat/owner_only.py --self-test`: at the merge base, 71 arms and 70 mutants; at the head, 72 arms and 73 mutants, `ok (with mutants)`.
- `python3 tests/closure.py select --diff 53ff7caacb`: `MODE: SCOPED -- 1 script(s) run`, which is `tests/entities.py`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. No budget changed.
- `node tools/policy/policy_lint.mjs --budgets` exits 0. `node tools/policy/brief_lint.mjs`: 0 errors.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
