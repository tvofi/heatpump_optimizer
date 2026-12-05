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

Pending: this PR merges only on tvofi's approving review. The diff changes `dev/governance/dimensions/DX0.md` (policy): one sentence in `## The universe` naming the default 30-day window, the success-run scope inside S5, the cutoff in the denominator, and when a full scan runs. To stay inside the file's caps without a raise, the same diff cuts prose already carried elsewhere (listed under Red checks); what DX0 requires is unchanged.

## Head

`6e8bb6e68a4e71c3340e8d5af50196724b9b1b30`, the handoff tip: the previous head `a2871065` plus one commit paying for the DX0.md sentence inside its caps. Merge base `3a02542a12`; main at `659e9bd5d7` (2026-12-04T23:23Z), and `git merge-tree --write-tree origin/main HEAD` reports no conflict.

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
- `python3 tests/closure.py select --diff 3a02542a12`: `MODE: SCOPED -- 1 script(s) run`, which is `tests/entities.py`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. No budget changed.
- `node tools/policy/policy_lint.mjs --budgets` at this head: `dev/governance/dimensions/DX0.md  60 60  799 799` (lines, cap, tokens, cap); 65 lines and about 875 tokens at `a2871065`.
- `node tools/policy/policy_lint.mjs` (the corpus run `policy-docs`, `env-matrix` and the entities template arm execute) at this head: exit 0.
- `PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` at this head: 33 ok, 11 skip, 1 refusal, `pinned graders`: `unclassified .github/workflows/release.yml:release`. Inherited: this branch changes no workflow and no `tools/pr/` file (three-dot diff empty); it is the same pin verdict the `prepr.sh --self-test` null control fails under `instrument-self-tests`, and `release.yml` last changed on main in `326b7dc3ec` (2026-12-03).

## Red checks

Read from the failure logs of run 47430854994 on the previous head `a2871065` (`failure_logs.sh 4096`).

- `governance / policy-docs`: `policy_lint` budgets, 2 errors on `dev/governance/dimensions/DX0.md`: 65 lines against a cap of 60, and about 875 tokens against a cap of 799.
  - Cause: the DX0 sentence this pull request adds (5 lines, about 76 tokens) on a file at its line cap on main. Introduced here.
  - Fixed at this head by paying, not raising (ratchet-budgets step 1): DX0.md is now 60 lines and about 799 tokens. Cut: the S5 line "An unreached unit is a denominator line with its reason" (`COMMON.md`'s `## The denominator` already requires every unreached item as `not_reached`); the Territory sentence "`ref_privacy.py` prevents at push; this dimension detects what is already published" (the harness paragraph names `ref_privacy.py` at push, and the owner's ask and Method 3 name what is already leaked); "as the seat account" and "both audit drivers dispatch" (`owner_only.py.md` carries both); the new sentence itself tightened ("(every in-window artifact)" dropped: only logs and check runs are limited); the second full path to `leak_detectors.py`; and re-wraps. No raise; no budget file touched.
  - Cheaper detector: `node tools/policy/policy_lint.mjs` on the author's tree names both errors. `--budgets` alone prints the table and exits 0, which is how the earlier read passed.
- `governance / env-matrix`: every failed arm is the same two DX0.md errors reaching the matrix (`pr`, `push-main`, `no-remote`, `shallow` lanes: policy_lint rc=1, and the mutants entry "exited 1 on the corpus as it stands"). Introduced here, same cause, fixed by the same commit.
- `tests / fast (3.14, 1/3)`: `tests/entities.py` failed one arm, "the template arm turns the acceptance red on a template that fails its own contract (and the real template keeps it green)": the real template's acceptance gave rc=1. That arm runs the whole `policy_lint.mjs` over the tree, so it is the same DX0.md budget red. Introduced here, same cause, fixed by the same commit; every other `FAIL` line in that log is a negative-control arm reporting its expected refusal.
- `governance / instrument-self-tests`: three steps. (1) `policy_lint_mutants.mjs`: "the entry point exited 1 on the corpus as it stands", the DX0.md red, fixed here. (2) The policy-lint step over the corpus: the same two DX0.md errors, fixed here. (3) `prepr.sh --self-test`: 589 passed, 11 failed, all in the codeowners pin verdict over the real `.github/workflows/*.yml` ("this script and these workflows pass the verdict (null control)" and ten "governance.yml perturbed (...) passes (null control)"). Inherited: this pull request touches no workflow and no `prepr.sh`, and PR #4082's run 47436153914 (job 145402268395) on the same main fails the same 11 arms with the same counts.
- `tests / nightly-status`: inherited. The scheduled nightly run 47242562693 (2026-12-04, main head `2747609`) failed in `nightly-ha (stable)` and `slow`; this pull request changes no product code and no test either lane runs. Owner of the fix: the nightly lane, not this pull request.
- `pr-contract / pr-contract`: refused the previous body for not naming `policy-docs` and `env-matrix` under Red checks. Answered by this section.
- `gate`: aggregates the reds above; no cause of its own.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

