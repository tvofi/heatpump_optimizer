Fix review: merge ccf6ba31bc4ee7b1cc43b00bd609990f36d3155c

Delta review of `R12-TEXT-comments-tests` (G12) from a detached checkout at `ccf6ba31bc4ee7b1cc43b00bd609990f36d3155c` (parent `b23403f34ee0bc4bc089eb25f54cde1b73355051`, merge-base with `origin/main` is `463533c559bff0b71d7bbfaf04ce4f56f1624565`; full branch: 5 commits, 40 files under `tests/`, +178/-211; delta `b23403f34e..ccf6ba31bc`: 3 files, +11/-7). Also read `refs/heads/probe/agy-g12` at `fa34076ddb0dacb93055c6a6735054cdf5a00949` and the previous R4 verdict at `30698242745a403e1f2b68ac4d19d7fc2ea1caf0`.

All three blocking points from the previous R4 verdict at `b23403f34ee0bc4bc089eb25f54cde1b73355051` are resolved. Zero code, directive comment (`# noqa`, `# type: ignore`, `# pragma:`, `# coding:`), non-docstring string constant, JS/txt non-comment line, or version/policy file changes exist anywhere in the delta or the full 40-file branch (`code_changed_files=0`).

## Prior R4 blocking points — verification

1. `tests/nightly_status.py:168-171` — **resolved.**
   - Changed from naming `tests.yml` jobs (`fast`, `browser`, `typing`, `closure-scope`) to naming `` `nightly.yml` jobs skipped by condition (such as `nightly-gate` on `push` or `inputs.lanes == 'beat'`) ``.
   - Verified against `.github/workflows/nightly.yml:73-74` (`if: github.event_name != 'push' && inputs.lanes != 'beat'`) and `tests/nightly_status.py:137` (`DEFAULT_WORKFLOW = "nightly.yml"`). Sentence length: 27 words. (Subtle scope nuance recorded as a non-blocking `Note` below.)
2. `tests/closure.py:245-249` — **resolved.**
   - Changed to list the exact five scripts carrying `tests/throwaway_git.py` in `tests/closures.json` (`arch_score.py`, `class_ratchet.py`, `doc_claims.py`, `entities.py`, `layout.py`) separately from the four other `tests/` scripts that import it outside those recorded closures (`case_select.py`, `closure.py`, `setup_outcomes.py`, and `structure.py`'s self-test).
   - Verified against `tests/closures.json["closures"]` at `ccf6ba31bc4ee7b1cc43b00bd609990f36d3155c` and at `origin/main` `5d4513b465e22e06619aaa85cc5be2b5debe917a` (exact match: all five and no others; `inert_reads` contains `dev/audit/harnesses/throwaway_git_sites.sh`, not `tests/throwaway_git.py`), and via AST scan of all `tests/**/*.py` (exact 8 importers; `tests/structure.py:7495` is inside `unsettled_row_self_check()`). Sentence lengths: 17 and 15 words. (Pre-existing line 244 nuance recorded as a non-blocking `Note` below.)
3. `tests/issue996_count.py:36-38` — **resolved.**
   - Restored `when this was written` and added `(now three)`: `` `ci-autofix.md` capped that family at two jobs when this was written (now three) ``.
   - Verified against `dev/governance/rules/ci-autofix.md:13` (`Same-repo PRs run three jobs`) and lines 67-71 (`closures-autofix`, `claims-autofix`, `mutation-autofix`), both at `ccf6ba31bc4ee7b1cc43b00bd609990f36d3155c` and `origin/main`. Sentence length: 28 words.

## What was run (detached checkout at `ccf6ba31bc4ee7b1cc43b00bd609990f36d3155c`, Linux runner, `nice -n 18`, `logs/*.log` have SHA first and exit code last)

- `rev_ast_check.py 463533c559bff0b71d7bbfaf04ce4f56f1624565 ccf6ba31bc4ee7b1cc43b00bd609990f36d3155c` (`logs/rev_ast_check.log`): `rc=0` | `Checked 40 file(s) (36 .py, 3 .mjs, 1 .txt, 0 other): PASS` (also ran locally over delta `b23403f34e..ccf6ba31bc`: `rc=0`, `Checked 3 file(s) (3 .py, 0 .mjs, 0 .txt, 0 other): PASS`).
- `ast_check.py 463533c559bff0b71d7bbfaf04ce4f56f1624565 ccf6ba31bc4ee7b1cc43b00bd609990f36d3155c` (`logs/ast_check_builder.log`): `rc=0` | `Checked 40 file(s) (36 .py, 4 non-.py), strings identical: 40/40: PASS`.
- `node --check tests/card_rig.mjs tests/dom_stub.mjs tests/md_tables.mjs` (`logs/node_check.log`): `rc=0` | `Checked 3 .mjs files: PASS`.
- `env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub PATH=<venv-bin>:/usr/local/bin:/usr/bin:/bin <venv-python> tests/comment_ratchet.py --text-only 463533c559bff0b71d7bbfaf04ce4f56f1624565` (`logs/comment_ratchet_text_only.log`): `rc=0` | `RESULT code_changed_files=0 line_shifted_hunks=32`.
- `env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub PATH=<venv-bin>:/usr/local/bin:/usr/bin:/bin <venv-python> tests/closure.py no-copies` (`logs/closure_no_copies.log`): `rc=0` | `closure: no test file defines a symbol production also defines`.
- `env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub PATH=<venv-bin>:/usr/local/bin:/usr/bin:/bin <venv-python> tests/structure.py` (`logs/structure.log`, rerun after updating the private detached clone's `origin/main` from stale `371bff4f1b403d40a307716fa81c9fc435ead14c` to `307d9a2dff98b8aba4b1923a1c78984931011e71`): `rc=0` | `STRUCTURE RATCHET PASSED` (initial run exited `1` solely because `recorded_at 054dccdb97fd` was not an ancestor of the stale `origin/main`; all 25 metrics passed in both runs).
- `env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub PATH=<venv-bin>:/usr/local/bin:/usr/bin:/bin <venv-python> tests/doc_claims.py` (`logs/doc_claims.log`): `rc=0` | `ALL 493 checks PASSED`.
- `env -u PYTHONDONTWRITEBYTECODE PYTHONPATH=tests/hastub PATH=<venv-bin>:/usr/local/bin:/usr/bin:/bin <venv-python> tests/entities.py` (`logs/entities.log`): `rc=1` | `2 of 3527 ENTITY CHECKS FAILED`. Both failures are unrelated to this comment-only diff (`tests/entities.py` is untouched):
  1. `the release ZIP holds the integration folder at its root, and its check refuses a hacs.json naming another file` (`[the build step fails]`) — `zip` binary is absent on this burst host.
  2. `a stand-in on PATH wins in a bash -c under a BASH_ENV that re-prepends a toolchain (#2835)` (`control='stand-in' (want 'toolchain') read='stub'`) — standalone reproduction of the same `_bash_env_reads()` control snippet on the same host with the same Python and `PATH` returned `'toolchain'` (`rc=0`), and `probe/agy-g12` logged `ok` on `#2835` and `ALL 3527 ENTITY CHECKS PASSED` (`rc=0`) at this exact commit `ccf6ba31bc4ee7b1cc43b00bd609990f36d3155c`.
- `git merge-tree --write-tree origin/main ccf6ba31bc4ee7b1cc43b00bd609990f36d3155c` against `origin/main` `5d4513b465e22e06619aaa85cc5be2b5debe917a` (re-read before verdict): `rc=0`, clean tree `374538b59de5a23912fef49d026be1d81b597dec` (zero conflict; 6 of the 40 branch files also changed on `origin/main` since merge-base, none of them the 3 delta files).
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md` untouched; `dev/governance/roles/` unchanged on `origin/main` since merge-base `463533c559bff0b71d7bbfaf04ce4f56f1624565`.

## What was not run

- Re-running `tests/entities.py` on a host with `zip` installed: not repeated; 3525/3527 passed here and `probe/agy-g12` already logged `ALL 3527 ENTITY CHECKS PASSED` (`rc=0`) at `ccf6ba31bc4ee7b1cc43b00bd609990f36d3155c`.
- Mutation proof (`fix-review.md` step 1), `env_drift.py --all` (step 4), runtime test suite, and `prepr.sh`: N/A — `code_changed_files=0`, zero production/test-logic/golden/claim changes.
- Re-auditing the 37 non-delta files from `b23403f34ee0bc4bc089eb25f54cde1b73355051`: delta review per `fix-review.md` step 12 (the previous R4 verdict verified all 37 files at `b23403f34ee0bc4bc089eb25f54cde1b73355051`).

## Notes

- Note: docs-accuracy: `tests/nightly_status.py:168-171` names `nightly-gate` skipped on `push` or `inputs.lanes == 'beat'`; that is true in `.github/workflows/nightly.yml:73-74`, though `nightly_status.py` itself filters out `push` (`VERIFYING_EVENTS`, line 203) and `lanes=beat` (`is_beat()`, lines 214-216) before calling `failing_jobs()`, so in graded runs `skipped` mainly covers gate-satisfied lanes and `ref != main` skips. Carry: `R13-TEXT-VERIFY`.
- Note: docs-accuracy: `tests/closure.py:244` (unchanged from merge-base `463533c559bff0b71d7bbfaf04ce4f56f1624565`) says `throwaway_git.py`'s `--check` and `--self-test` run in governance's `instrument-self-tests`, "which is never scoped", while `.github/workflows/governance.yml:1579` gates that step on `if: steps.scope.outputs.throwaway-git-helper == 'true'`. Carry: `R13-TEXT-VERIFY`.
- Note: env-false-alarm: `tests/entities.py` exited `1` with 2/3527 failures (`release.yml` ZIP build needing `zip`; `#2835` control returning `'stand-in'` during the loaded run while returning `'toolchain'` standalone). dismissed: `tests/entities.py` is untouched (`code_changed_files=0`), and `probe/agy-g12` passed `3527/3527` (`rc=0`) at `ccf6ba31bc4ee7b1cc43b00bd609990f36d3155c`.
- Note: table-bookkeeping: in `probe/agy-g12:TABLE.tsv`, rows `#4393:D5-k2-6..8` still display the pre-repair `b23403f34e` snippet in the `new` column (while `#4393:D5-k2-5` notes the `ccf6ba31bc` fix). Carry: `R13-TEXT-VERIFY`.
- Note: docs-accuracy: carried forward from previous R4 verdict — `tests/hastub/homeassistant/data_entry_flow.py:16` drops `2025.2.0` from `line 886`. Carry: `R13-TEXT-VERIFY`.
- Note: docs-accuracy: carried forward from previous R4 verdict — `tests/doc_claims.py:5864` states `no tests/ or production comment or docstring`, slightly broader than `comment_ratchet.in_scope`. Carry: `R13-TEXT-VERIFY`.
- Note: docs-accuracy: carried forward from previous R4 verdict — `tests/deployment_shape.py:41-44` (`#5783:D5-s8-25`, marked `not reached`) says three closures reach every production file while `tests/closures.json` has four. Carry: `R13-TEXT-VERIFY`.
- Note: table-bookkeeping: carried forward from previous R4 verdict — `TABLE.tsv` cites non-existent `R13-MIXED-summary` for `#5790:D5-s1-54` and `#5790:D5-s8-31`. Carry: `R13-TEXT-VERIFY`.
- Note: codeowners: 2 of the 3 delta files (`tests/closure.py`, `tests/nightly_status.py`) and 9 of the 40 branch files are owned by `@tvofi` in `.github/CODEOWNERS`. dismissed: expected for `tests/` comment-only review; owner/bridge handles approval.
- Note: diff-overlap: 6 of the 40 branch files (`tests/doc_claims.py`, `tests/features_dhw.py`, `tests/ha_contract.py`, `tests/manual_plan.py`, `tests/nightly_ha.py`, `tests/wood_advisor.py`) also moved on `origin/main` since merge-base, and `git merge-tree --write-tree origin/main ccf6ba31bc4ee7b1cc43b00bd609990f36d3155c` succeeded cleanly (`374538b59de5a23912fef49d026be1d81b597dec`). dismissed: clean three-way merge with zero conflicts.

Docs: none: comment/docstring-only delta under tests/ (code_changed_files=0) | none | none
