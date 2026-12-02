Refs #2731: the round-11 roster lists it in this group's `issues` and in no group's `fixes`, so this pull request does not close it.

pr-contract.yml's eight `gh` reads (PR naming, body, author, title, pull JSON, commits, red check-runs) now run as `python3 -I tools/audit/seat/gh_read_run.py gh api ...`, and the runner joins the job's base restore beside `gh_read.py`, so one transient answer (#2579's non-JSON `invalid character 'S'`) is retried under gh_read's 4-read, 5/15/45 s rule instead of failing the contract. field_coverage.mjs's two `pending` declarations are dropped: both entries are now graded in the derived set. The git transport half is already on main (`merge_train.py` `_reads_retried`, `gh_read.run_git_retry`).

Alternatives: arming the runner in tests.yml's `graders-head-copy` instead of a `_PT_EXEMPT` reason lost because every read pr-contract hands it needs `pull-requests: read` or `checks: read` and that job's token holds `contents: read` only (the same reason `budget_raise_gate.py` and `codescan_wait.py` carry); an arm there would read only metadata the runner never reads in pr-contract.

## Head

39dca10afc78ab04e56bad8118fd57d833795e29, on origin/main 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc, measured 2026-12-02 17:01 UTC.

## Mutation proof

- Workflow reverted to main's (`git checkout origin/main -- .github/workflows/pr-contract.yml` in a detached worktree of the head): `node tools/policy/field_coverage.mjs` exits 1, `DEAD registry: DECLARED pinned tools/audit/seat/gh_read.py is no longer in the derived set` and the same for `gh_read_run.py`, `FIELD COVERAGE REFUSED`.
- Same tree, `PYTHONPATH=tests/hastub python3 tests/entities.py`: `FAIL every gh command in pr-contract runs through gh_read_run.py, restored from the base (#2731)` naming all 8 bare sites and `tools/audit/seat/gh_read_run.py is not restored from the base`.
- `_PT_EXEMPT`'s new entry deleted (head before the second commit): `FAIL every pinned grader given a token runs its own copy under the Actions token on the pull request` with `unarmed=['tools/audit/seat/gh_read_run.py']`.

## Null control

- Main at 95e30c6d: `tests/entities.py` `ALL 2851 ENTITY CHECKS PASSED`; `field_coverage.mjs` `FIELD COVERAGE ok` with both entries printed `pending` (dead=0).
- In-test controls at the head: one read unwrapped refuses exactly that site; the runner's pathspec removed refuses on `is not restored from the base` alone.
- Predicate domain: 18 generated run lines (bare, `$(...)`, pipe, `;`, `&&`, single and double quoted `gh`, `env A=1`, `gh pr view`, tab, a continuation before and after the prefix, a comment, `GH_TOKEN`/`gh_read_run.py`/`./gh`/`tools/gh`/`x-gh` lookalikes, another program's argv, the runner without `-I`), each read as expected.

## Figures

- gh read sites in pr-contract.yml: 8, all wrapped. Rule: `_grr_census` in tests/entities.py, every `gh` command word in the job's comment-stripped, continuation-joined run blocks; `PYTHONPATH=tests/hastub python3 tests/entities.py` (2854 checks, 0 failed).
- `node tools/policy/field_coverage.mjs`: `RESULT read=62 ignored=29 declared_none=40 blind=0 dead=0 refused=0`, `FIELD COVERAGE ok` (main: declared_none=38 with 2 pending).
- `python3 -I tools/audit/seat/gh_read_run.py --self-test`: 13 checks, 0 failed; it carries the spent-budget fixture (five transient failures, refused after exactly 4 calls at 5/15/45 s) and the classifier rows (transport EOF, #2579 non-JSON, 5xx retried; 404 and 422 refused after one read; writes never run).
- `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check`: `uncovered_files=0`, rc 0.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 3 script(s) run`; `tests/doc_claims.py` (449 checks, 0 failed), `tests/entities.py`, `tests/harness_headers.py` (112 checks passed) run green.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. No production file changed, so no architecture score is owed.

## Red checks

- `governance / policy-docs`: inherited from main, not this diff. Its `machinery_ratchet.py --check` step refuses on `FAIL target nonproduction_merges 453 <= 430 + band 5 (296 merge(s) past anchor b3831ff64eca, 48 down per 290)`; the same command with `--head origin/main` at 5b5d86ff38 prints the identical line, so every non-production candidate is refused at this main. PR #4012 (`machinery target: re-anchor at 95e30c6d40, cap 454`) re-anchors the target and clears it; this diff (pr-contract.yml, tests/entities.py, tools/policy/field_coverage.mjs) changes no input of that metric. Every other `prepr.sh` step at the head is ok.

## Forward-carry

none

## Friction

none

## Approval

.github/workflows/pr-contract.yml is code-owned: this merges only on the owner's approving review at its head.
