STATUS: READY

# Pre-work for #4645 (agy_cloud_admin_merge.py, the ruleset-toggle merge path)

- Base SHA: `346ae68de9e2cdf7ddaffe199717bb5b7afb1b34` (origin/main when the branch was cut, 2026-12-19)
- Code head SHA: `1606eaecd8e173dfd595f1ebfb6a076f4236318f` (the commit below this file; measured 2026-12-19T20:36Z)
- Branch: `prework/r12/4645`. Commits: failing test `7c6639f066`, fix `9e17d675ec`, then two test-only commits.
- Findings: D11-k3-9 and D11-k3-8 are closed in code. D11-k2-7 is closed going forward, for merges made through this driver. D11-k2-10 is partly closed (see the end of this file).

## What changed (`tools/audit/seat/agy_cloud_admin_merge.py`, production lines above `run_self_test`)

- `check_gh_ci_coverage`: a check that GitHub ran and saw fail now refuses whatever the receipt names. Red here means `FAILURE`, `TIMED_OUT`, `CANCELLED`, `STARTUP_FAILURE`, or a status context's `ERROR`; a status context's `state` is now read. The receipt still covers a check that has not run (pending, `ACTION_REQUIRED`, `STALE`). An aggregate (`gate`, `sweep-self`) that is not green is admitted only when an unrun check the receipt covers explains it.
- `check_reviews` (new) runs before any ruleset write. It enforces the review rules that disabling the ruleset also lifts:
  - some reviewer's latest decisive review is APPROVED at the head;
  - no reviewer's latest review is CHANGES_REQUESTED;
  - when a changed path, or a rename's source, is code-owned in `origin/main:.github/CODEOWNERS`, an approval at the head carries the owner's pinned identity.
  It reads REST, paged at 100, and refuses a file list at GitHub's 3000 cap. Each concept is imported from its one owner: code-owned paths from `dependabot_merge.owned`, owner identity from `budget_raise_gate._is_owner`.
- Self-test: one arm for every refusal before the ruleset is disabled. Each arm asserts its own REFUSE text, that the ruleset was never disabled, and that nothing merged. The happy paths now cover: owner approval on a code-owned path, an owner-less CODEOWNERS line, a later COMMENTED review, a held run, and a green status context.
- `instruments/agy_cloud_admin_merge.py.md` is updated to match.

Alternatives considered:
- Retiring the toggle for a ruleset bypass actor, or making the receipt a required status check (the issue's k2-7 suggestion). This changes GitHub configuration and the sanctioned path in `orchestrator.md` section 11 and `RULINGS.md` (2026-10-25). It is policy and out of this seat; see "Owed" below.
- Checking who pushed `verdict/<pr>` and `probe/ci-*`. Git cannot authenticate a pusher. Instead, the GitHub-authenticated approving review now has to be present at the head, so the unauthenticated VERDICT.md is no longer the only reviewer evidence.

## Harness, before and after

The harnesses were fetched from `origin/r12pre/find/D11-k3` (`harnesses/C1/h/`) and run from the repository root with `PYTHONPATH=tests/hastub`:
- `admin_merge.py` sha1 `c5bc779442970121ce51f340c3fb9c93128d7a2e`
- `admin_merge_perturb.py` sha1 `73a4f3b11ef2bb4c492f040413033e3f786fdeba`

| harness | base 346ae68 | head 1606eae |
|---|---|---|
| `admin_merge.py` arm 1 (receipt PASS, pr-contract COMPLETED/FAILURE on GitHub) | `ruleset_disabled=1 merges=1 (returned)` | `ruleset_disabled=0 merges=0 (REFUSE GitHub checks red on GitHub, which no receipt covers)` |
| arm "receipt Status FAIL", arm "PR state CLOSED", arm "live head differs" | 0/0 REFUSE each | 0/0 REFUSE each (unchanged) |
| `admin_merge_perturb.py` (receipt names `other`) | 0/0 REFUSE not covered | 0/0 REFUSE red on GitHub |
| null arm: `null_arm.py` (arm 1 with pr-contract IN_PROGRESS, plus an approval at the head and non-code-owned files) | 1/1 returned | 1/1 returned: the fix refuses the red check, not the unrun check the receipt covers |
| k3-8 dead-control enumerator `deadctl.sh` (each `raise SystemExit(` above `run_self_test` turned into `print(`, then `--self-test` run; rc 0 counts as a dead control) | `refusal_lines=24 dead=16 live=8` (dead: 62 79 85 89 98 102 105 132 135 181 189 192 194 196 217 244) | `refusal_lines=33 dead=0 live=33` |

The issue says 15 dead controls. Its own line list names 16, and 16 is what this enumerator measures.

Scratch scripts used here, to be landed or re-created by the round-12 fixer under `dev/audit/harnesses/` (fixer.md step 18):

`deadctl.sh` is the enumerator above.

`null_arm.py` rewrites `admin_merge.py` with these changes:
- pr-contract becomes `IN_PROGRESS` with no conclusion;
- the stub answers `pulls/7/reviews` with one APPROVED review at the head;
- it answers `pulls/7/files` with `x.py`;
- it answers CODEOWNERS with `/CLAUDE.md @tvofi`.

D11-k2-7 and D11-k2-10 measure GitHub's merge history. A change to the tree cannot move them, so they read flat at both ends:
- `conformance.py` (sha1 `9aea3c46f83b23d68031b69609600d3f4381c803`, from `origin/r12pre/find/D11-k2`, using its cached JSON) gives `ruleset_met_at_merge=80/116` and `ruleset_unmet_with_substitute=32/36` at both ends.
- `accountability.py` could not run here: its `fetch_window.py` needs a live API.
- The companion that reads the defect at the base and not at the head is the set of self-test arms "no approving review at all", "approval only at an older commit", "a reviewer's latest review requests changes" and "code-owned path without the owner's approval at the head". All four merge at the base: they are among the 18 failing checks of `7c6639f066`. All four refuse at the head.

## PROOF

`PROOF tools/audit/seat/agy_cloud_admin_merge.py:174 LINE_REVERT: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit`

The same check gives a second proof on the green-predicate line 175, also `LINE_REVERT`.

The full diff draw ran `mutant_run.py --diff <base>...HEAD --path tools/audit/seat/agy_cloud_admin_merge.py --cmd '... --self-test'`:
- No mutant survives on a production line (lines 1 to 394).
- The first run left three survivors, all of which are now killed by test changes, each checked by hand (rc 1):
  - `PAGE = 101`: the stub now pages as GitHub does;
  - `FILES_API_CAP = 3001`: the arm now uses a literal 3000;
  - the CHANGES_REQUESTED name field: the arm now asserts `by tvofi`.
- 74 survivors sit inside `run_self_test`. They are test-arm deletions or edits to stub constants: a test mutating itself, not an unpinned production site.
- Both runs reported a kernel out-of-memory kill somewhere in the session. The hand re-runs above are the controls for the three that matter.

## Tests run (head 1606eae)

- `python3 tools/audit/seat/agy_cloud_admin_merge.py --self-test`: `59 checks, 0 failed`. At the base, the self-test commit `7c6639f066` reads `56 checks, 18 failed`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. No budget moved and no raise is needed.
- `tests/closure.py select --diff <merge-base>`: `MODE: SCOPED -- 0 script(s) run, 43 scoped out`. The changed files are the driver and its instrument doc.
- `python3 tools/pr/ci_predict.py`: `no closures, fast, governance or instrument red predicted against 346ae68de9e2`.
- `tools/audit/archscore/score.py --diff <merge-base>`: `Architecture score: dS +0.0000 NULL`.

## What the round-12 fixer must still do to open the PR

1. Delete this `PREWORK.md`. It is an unclassified tracked file, and `tests/entities.py` would force a FULL suite on it. Carry its figures into the body's `## Figures`.
2. Re-run steps 2 to 8 at the round's own base (merge `origin/main`, never rebase).
3. Run `tools/pr/prepr.sh` scoped (`PREPR_SKIP_CLOSURES=1`), with `MUTANT_CMD` set to this self-test.
4. Re-take the figures above with a `date -u` stamp.
5. Check the self-test closures. The driver now imports `tools/pr/dependabot_merge.py` and `tools/policy/budget_raise_gate.py` (which loads `tests/layout.py`). The `agy-local-ports` step in `tools/ci/selftest_closures.json` lists neither. `ci_predict.py` predicted no red, but the selftest-scope job may still call it under-scoped. That is `ci-autofix.md`'s to repair; do not duplicate it.
6. Land `deadctl.sh` and `null_arm.py` as harnesses (step 18) and classify them with `ci_predict.py --apply-inert`.
7. Author the PR through `tools/pr/app_push.sh` / `handoff_push.sh`. It is not code-owned: no CODEOWNERS line matches the two changed paths.

Owed beyond this code. Each is policy or GitHub configuration, so this seat made none of them:

- **D11-k2-7 (retire the toggle).** Replacing disable, merge and restore with a recorded ruleset bypass actor, or with the receipt as a required status check, changes the sanctioned path in `orchestrator.md` section 11. That needs the owner's ruling and a ruleset change. The driver now enforces every review rule the ruleset carries, so the toggle bypasses only the required `gate` check.
- **D11-k2-10 (bypasses outside this driver).** Merges made by hand-toggling the ruleset, outside this driver, are not covered. The fix is the post-merge detector the issue suggests: a reader over every first-parent merge that reddens on an unmet ruleset with no substitute. It is a new CI lane, an instrument-scale change, and is left for the round-12 plan to place.
- **Pusher authentication** of `verdict/<pr>` and `probe/ci-*` (k2-7, second half). It needs a GitHub ruleset restricting who may push those refs. That is configuration, not tree.
