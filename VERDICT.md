Fix review: merge 12f88e80f0c62cc500dd3ad05c951a327ed5a567
Docs: none: comment/docstring-only diff across tools/ and .claude/ (no runtime or user-facing behavior changed) | none | none

No seat id configured.
Reviewed from detached worktree at `12f88e80f0c62cc500dd3ad05c951a327ed5a567` (`refs/heads/handoff-wip/r12-text-comments-tooling-agy`).
Merge base: `463533c559bff0b71d7bbfaf04ce4f56f1624565`.
`origin/main` at review time: `307d9a2dff98b8aba4b1923a1c78984931011e71`.
Builder results ref read: `refs/heads/probe/agy-g2` (`df4552d1f3ef691b87a4e52a18e7ad5e2b8e1bf8`).
Diff size: 133 files (94 `.py`, 20 `.sh`, 19 `.js`/`.mjs`), 422 insertions, 475 deletions, 317 `git diff -U0` hunks, 11 commits.
By directory: `.claude/hooks` (4), `.claude/workflows` (4), `tools/audit` (84, including 46 in `tools/audit/seat/`), `tools/ci` (8), `tools/coverage` (1), `tools/devices` (1), `tools/plan` (3), `tools/policy` (16), `tools/pr` (9), `tools/release` (1), `tools/replay` (1), `tools/site` (1).
Why `merge` under C5 (`fix-review.md`): zero code, AST, pragma, shebang, test, harness, or user-facing text changes; all 13 checks exit 0. Eight developer-comment defects introduced by the diff (garbled splices, duplicated text, typo, minor imprecision) are recorded below as `Note:` lines with `Carry: R12-TEXT-verify-dev`.

## Pre-checks and static verification

- Role contract drift: `git diff 463533c559bf...origin/main -- dev/governance/roles/` returned empty.
- Protected files untouched: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, and `tests/structure_budgets.json` have zero diff lines.
- Merge-tree vs `origin/main`: `git merge-tree --write-tree origin/main 12f88e80f0c62cc500dd3ad05c951a327ed5a567` exited 0 (tree `77f9925a3f5b0139f8ca1198c6423f0d1d810d44`).
- Overlap with `origin/main` since base: only `tools/audit/seat/r10_deeplink_mutants.py` (`cf6f4c24b39` updated line 147 `DIAG`; this branch edits only line 249 comment).
- Python AST + pragma + coding + shebang + embedded Python (`HPO_PRE_BASH_GUARD_PY` in `.claude/hooks/pre-bash.sh`) + non-Python inline-comment-stripped code equality: 133/133 passed (`logs/ast_check.log`).
- Docstring-reader check: 80 Python files had docstring edits; 51 had module-docstring edits; 4 changed line 1 of the module docstring (`tools/audit/archscore/planted/perturb/N1c_reformat_explode_call.py`, `tools/audit/archscore/planted/redteam/10_writers_setattr_init.py`, `tools/audit/archscore/planted/redteam/11_params_kwargs_bag.py`, `tools/audit/archscore/planted/redteam/59_private_rename_public.py`), and none of those old phrases is read by any tool or test in `tools/` or `tests/` (`expected.json` keys on filenames only).
- Shifted-line citation scan: 35 files changed total line count; 0 `path:line` citations pointing into those 35 files were found in tracked `CLAUDE.md`, `AGENTS.md`, `README.md`, `docs/`, `dev/governance/`, `tests/`, `tools/`, or `.claude/` (excluding `.json`, `/fixtures/`, `/archive/`).
- Diff-wide comment check: read all 3,605 lines of `git diff 463533c559bf...12f88e80f0c62cc500dd3ad05c951a327ed5a567`, checked modified sentences against the surrounding/referenced code, and ran automated duplicate-phrase and broken-splice scans across all 317 `-U0` hunks (findings in Notes below).

## What was run

All server runs executed detached at `nice -n 18` on Python 3.14 (`venv-ci`) with `TMPDIR` outside the repo; `entities.py` ran with `env -u PYTHONDONTWRITEBYTECODE`, a `python -> python3` shim on `PATH`, and GitHub `origin` URL. Logs under `logs/` begin with `SHA=12f88e80f0c62cc500dd3ad05c951a327ed5a567` and end with `EXIT=0`, with machine prefixes scrubbed.

| Check | Command | Exit | Count / summary line | Log |
|---|---|---|---|---|
| ast_check | independent AST + embedded-py + pragma + shebang + non-py comment-only check | 0 | `Checked 133 file(s) (94 py, 20 sh, 19 js/mjs, +1 embedded py): 133 ok, 0 failed` | `logs/ast_check.log` |
| rules_sync_check | `node tools/policy/rules_sync.mjs --check` | 0 | `RULES-SYNC ok: every generated rule is the generated form of its source` | `logs/rules_sync_check.log` |
| policy_lint_budgets | `node tools/policy/policy_lint.mjs --budgets` | 0 | `The working band applies to the five aggregate caps only; every per-file cap above is compared exactly.` | `logs/policy_lint_budgets.log` |
| closure_selftest | `PYTHONPATH=tests/hastub python3 tests/closure.py selftest` | 0 | `ALL 188 closure shrink pins PASSED` | `logs/closure_selftest.log` |
| structure | `PYTHONPATH=tests/hastub python3 tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` | `logs/structure.log` |
| doc_claims | `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py` | 0 | `ALL 493 checks PASSED` | `logs/doc_claims.log` |
| entities | `env -u PYTHONDONTWRITEBYTECODE PYTHONPATH=tests/hastub python3 tests/entities.py` | 0 | `ALL 3527 ENTITY CHECKS PASSED` | `logs/entities.log` |
| fragments_sync | `node tools/policy/fragments_sync.mjs --check` | 0 | `FRAGMENTS ok: 13 canonical fragment(s) [...] match every copy across 3 script(s)` | `logs/fragments_sync.log` |
| pre_bash_selftest | `bash .claude/hooks/pre-bash.sh --self-test` | 0 | `176 passed, 0 failed` | `logs/pre_bash_selftest.log` |
| pre_edit_selftest | `bash .claude/hooks/pre-edit.sh --self-test` | 0 | `38 passed, 0 failed` | `logs/pre_edit_selftest.log` |
| stop_selfcheck_selftest | `bash .claude/hooks/stop-selfcheck.sh --self-test` | 0 | `42 passed, 0 failed` | `logs/stop_selfcheck_selftest.log` |
| churn_guard_selftest | `python3 -I tools/audit/seat/churn_guard.py --self-test` | 0 | `churn_guard self-test: 159 checks, 0 failed` | `logs/churn_guard_selftest.log` |
| policy_lint_selftest | `node tools/policy/policy_lint.mjs --self-test` | 0 | `FIXTURE ok: 98 error(s) hold 340 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/` | `logs/policy_lint_selftest.log` |

## What was not run

- Finder harnesses on `handoff/r12-finder-cut` (`INTAKE.json`, `REVERIFY.tsv`) for `#4382`, `#4383`, `#4385`, `#4386`, `#4390`, `#4391`, `#4392`, `#4396`, `#4397` were not fetched or re-run at base/head.
- Mutation proof / null control / ablation / visual check: not applicable to a comment/docstring-only diff.
- Full `tests/run.sh`, `tools/policy/agreement.mjs`, `tools/policy/brief_lint.mjs` full run, `policy_lint.mjs --corpus/--record/--stats` (network/API modes), and individual `--self-test` modes of the other modified scripts were not run.
- Shifted-line citation scan skipped `.json`, `/fixtures/`, and `/archive/`, so JSON rosters/fixtures were not checked for line-number citations.

## Notes

Note: comment-splice: `tools/policy/policy_lint.mjs:3320-3322` — garbled splice and duplicated sentence introduced by this diff (`any active window.` left dangling; `The histogram still PRINTS the class and its count` appears twice). Carry: R12-TEXT-verify-dev
Note: comment-duplicate: `tools/release/stamp.py:1809-1810` — duplicated phrase left beneath the edited line (`# this check's own source above it.` right under `# rindex: these literals also occur in this check's own source above main().`). Carry: R12-TEXT-verify-dev
Note: comment-splice: `tools/policy/policy_lint.mjs:143-144` — garbled sentence splice (`...excluded via the move map in the grep below` followed by `excludes wholesale for a reason the comment above states.`). Carry: R12-TEXT-verify-dev
Note: comment-typo: `tools/policy/brief_lint.mjs:945` — typo `lintFiles` in `// skipped here (default run lintFiles workflowFiles only)`; default run also lints `carryFiles()`. Carry: R12-TEXT-verify-dev
Note: comment-splice: `tools/policy/brief_lint.mjs:1375-1376` — broken sentence seam (period before lowercase `so the symbol check goes quiet on a merge even though lintBrief is live.`). Carry: R12-TEXT-verify-dev
Note: comment-splice: `tools/policy/brief_lint.mjs:1510-1512` — orphan dangling line `// keeps the three control briefs from quietly citing something.` left beneath `(one expected error from stale-count; warnings pass).`. Carry: R12-TEXT-verify-dev
Note: comment-splice: `tools/policy/policy_lint.mjs:4191-4192` — orphan dangling word `// silent.` left beneath `// pr-body: rotten and healthy bodies under prepr/ (loop reads all of them).`. Carry: R12-TEXT-verify-dev
Note: comment-imprecise: `tools/audit/seat/body_push.sh:8-9` — states `only an empty ls-remote makes a parentless commit`, whereas line 264 catches `ls-remote` failure with `|| kt=""`, so a failed `ls-remote` also yields a parentless commit (push still refuses if non-FF). Carry: R12-TEXT-verify-dev
Note: bookkeeping: `probe/agy-g2` `TABLE.tsv` holds 498 data rows (250 `corrected`, 2 `cut`, 63 `already true at the base`, 183 `not reached`), vs 305 passages summed across commit subjects (`35+28+31+6+39+33+30+36+37+27+3`) and 317 `git diff -U0` hunks; `probe/agy-g2` omitted `tests/doc_claims.py` (run here, `EXIT=0`, 493 passed). Carry: R12-TEXT-verify-dev
Note: deferred-items: `probe/agy-g2` `RESULT.md` leaves absent passage lists (`#5771`, `#5772`, `#5773`, `#5781`, `#5785`, `#5789`, `#5791`, R11 D5 items `D5-s5-09`, `D5-s5-12`, `D5-s5-15`, `D5-s6-08`, `D5-s10-08`) and two lead points (`#5515` `D6-s7-15`, `tools/replay/debug_replay.py` `D5-k3-134`) untouched. Carry: R12-TEXT-verify-dev
Note: scope-boundary: diff touches `tools/ci/` (8), `tools/pr/` (9), `tools/policy/` (16), `.claude/hooks/` (4), `.claude/workflows/` (4), and `tools/audit/seat/` (46), all verified comment/docstring-only. dismissed: assigned explicitly as R3 (`G2`) in `r13-reviews-0102-1300.prompt.md`; flagged here so Claude confirms before posting or merging.
Note: main-overlap: `tools/audit/seat/r10_deeplink_mutants.py` changed on `origin/main` since base (`cf6f4c24b39` line 147 `DIAG`); this branch edits only line 249 comment, and `git merge-tree --write-tree` exits 0 (`77f9925a3f5b0139f8ca1198c6423f0d1d810d44`). dismissed: clean merge with `origin/main`.
Note: env-rerun: initial `tests/structure.py` failed on stale `refs/remotes/origin/main` (`33fe6194ce6a`) in the review clone; re-ran after updating `origin/main` to `307d9a2dff98` (`EXIT=0`). Initial `tests/entities.py` failed 3/3527 on missing plain `python` on `PATH` (`covtrust`) and local clone `origin` URL (2 `fetchWindow` checks); re-ran with a `python -> python3` shim and GitHub `origin` URL (`EXIT=0`, `ALL 3527 ENTITY CHECKS PASSED`). dismissed: review-clone environment setup, not a branch defect.
Note: ast-inline-comments: first local AST check flagged trailing inline comments on unchanged code lines in `tools/policy/brief_lint.mjs` (2 lines) and `tools/pr/app_comment.sh` (1 line); updated checker strips inline comments outside quotes and passes 133/133 (`logs/ast_check.log`). dismissed: code prefixes verified byte-identical.
Note: role-steps-na: no mutation proof, null control, ablation, or finder harness re-run applies/ran for this comment-only branch. dismissed: verified by independent AST/pragma/shebang equality and 12 executed checks; absent finder runs are disclosed under What was not run.
