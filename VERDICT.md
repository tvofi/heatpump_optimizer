Fix review: request-changes b23403f34ee0bc4bc089eb25f54cde1b73355051

Reviewed `R12-TEXT-comments-tests` (G12) from a detached checkout at `b23403f34ee0bc4bc089eb25f54cde1b73355051` (merge-base with `origin/main` `307d9a2dff98b8aba4b1923a1c78984931011e71` is `463533c559bff0b71d7bbfaf04ce4f56f1624565`; 4 commits, 40 files under `tests/`, +174/-211). Also read `refs/heads/probe/agy-g12` (`892814f39d5777f66b6e9b6db153b108e2a32398`).

Zero code, directive comment (`# noqa`, `# type: ignore`, `# pragma:`, `# coding:`), test assertion, or runtime check-string changes exist anywhere in the 40-file diff. However, this branch's sole deliverable is accurate prose in `tests/`, and two rewritten comments introduce outright false factual statements about the code and workflows beside them, plus one dropped temporal qualifier makes a historical cap read against a changed rule.

## Blocking points (fix before merge)

1. `tests/nightly_status.py:168-171` — **false statement introduced in rewritten comment.**
   - Old: `a scheduled run of this workflow skips fast, browser, typing, closure-scope and every autofix job by design, so treating a skip as a failure would report red every single night.`
   - New: `skipped matters for jobs skipped by design in tests.yml (such as fast, browser, typing and closure-scope), so treating a skip as a failure would report red.`
   - Actual code: `tests/nightly_status.py:137` sets `DEFAULT_WORKFLOW = "nightly.yml"`. None of `fast`, `browser`, `typing`, or `closure-scope` exist in `.github/workflows/nightly.yml` (its jobs are `nightly-gate`, `mutation-nightly`, `mutation-ledger-plan`, `mutation-ledger`, `mutation-ledger-push`, `slow`, `setup-outcomes`, `nightly-ha`, `nightly-gate-record`, `record-autofix`); those four jobs live in `.github/workflows/tests.yml` (lines 190, 596, 778, 2021). `OK_CONCLUSIONS` covers `nightly.yml` jobs skipped by condition (for example `nightly-gate` on `push` or `inputs.lanes == 'beat'`, and `record-autofix` conditions). Fix the comment to describe `nightly.yml`, not `tests.yml`.
2. `tests/closure.py:245-247` — **false selection claim introduced in rewritten comment.**
   - New: `NOT inert: arch_score.py, case_select.py, closure.py, doc_claims.py, entities.py, layout.py, setup_outcomes.py and structure.py import it, so an edit selects them.`
   - Actual `tests/closures.json` at `b23403f34ee0bc4bc089eb25f54cde1b73355051`: the scripts whose closures actually contain `tests/throwaway_git.py` are `tests/arch_score.py`, `tests/class_ratchet.py` (omitted from the comment), `tests/doc_claims.py`, `tests/entities.py`, and `tests/layout.py`. `tests/structure.py` is in `closures.json` **without** `tests/throwaway_git.py` (it imports `throwaway_git` only in its self-test at line 7495), and `tests/case_select.py`, `tests/closure.py`, and `tests/setup_outcomes.py` are not in `closures.json` at all. Separate importers from closure-selected scripts, include `class_ratchet.py`, and drop the false selection claim for the other four.
3. `tests/issue996_count.py:36` — **dropped temporal qualifier leaves stale cap unexplained.**
   - Old: `` `ci-autofix.md` capped that family at two jobs when this was written ``
   - New: `` `ci-autofix.md` capped that family at two jobs ``
   - Actual rule: `dev/governance/rules/ci-autofix.md:13` now reads `Same-repo PRs run three jobs`. Restore `when this was written` (or update the note to match the current rule).

## What was run (detached checkout at `b23403f34ee0bc4bc089eb25f54cde1b73355051`, `nice -n 18`, `logs/*.log` have SHA first and exit code last)

- `rev_ast_check.py 463533c559bff0b71d7bbfaf04ce4f56f1624565 b23403f34ee0bc4bc089eb25f54cde1b73355051` (independent AST + `tokenize` + directive-comment + JS non-comment + `.txt` non-comment check; `logs/rev_ast_check.log`): `rc=0` | `Checked 40 file(s) (36 .py, 3 .mjs, 1 .txt, 0 other): PASS`
- `node --check tests/card_rig.mjs tests/dom_stub.mjs tests/md_tables.mjs` (`logs/node_check.log`): `rc=0` | `Checked 3 .mjs files: PASS`
- `git merge-tree --write-tree 307d9a2dff98b8aba4b1923a1c78984931011e71 b23403f34ee0bc4bc089eb25f54cde1b73355051` (`logs/merge_tree.log`): `rc=0` | clean tree `6979db0031ec09e4ac32ec237616cd0db3b7fe14` (3 files changed on both sides — `tests/features_dhw.py`, `tests/manual_plan.py`, `tests/nightly_ha.py` — merge cleanly with zero conflicts).
- `env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub TMPDIR=<tmp> <venv-python> tests/closure.py no-copies` (`logs/closure_no_copies.log`): `rc=0` | `closure: no test file defines a symbol production also defines`
- `env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub TMPDIR=<tmp> <venv-python> tests/comment_ratchet.py --text-only 463533c559bff0b71d7bbfaf04ce4f56f1624565` (`logs/comment_ratchet_text_only.log`): `rc=0` | `RESULT code_changed_files=0 line_shifted_hunks=33`
- `env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub TMPDIR=<tmp> <venv-python> tests/structure.py` (`logs/structure.log`): `rc=0` | `STRUCTURE RATCHET PASSED`
- `env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub TMPDIR=<tmp> <venv-python> tests/doc_claims.py` (`logs/doc_claims.log`): `rc=0` | `ALL 493 checks PASSED`
- `env -u PYTHONDONTWRITEBYTECODE PYTHONPATH=tests/hastub TMPDIR=<tmp> <venv-python> tests/entities.py` (`logs/entities.log`): `rc=1` | `4 of 3527 ENTITY CHECKS FAILED`. All 4 failures are confirmed environment/clone false alarms unrelated to this diff:
  1. `the coverage job reuses only an entry main's push run saved, keyed on the runner's OS` — `.github/workflows/tests.yml:972` invokes plain `python`, which was not on `PATH` because `<venv-bin>` was omitted (G12's `probe/agy-g12` passed `3527/3527` with `PATH=<venv-bin>:...`).
  2. `the window reader asks the reviews endpoint... (#1471)` and 3. `and it asks whether or not the window posted a review... (#1471)` — `fetchWindow` returned `{'error': 'no github remote on origin', ...}` because the detached review clone used `origin=<repo>` instead of a GitHub remote URL.
  4. `the release ZIP holds the integration folder at its root...` — `.github/workflows/release.yml:200` invokes `zip`, which is absent on the server (known server limitation).

## What was not run

- Re-running `tests/entities.py` (54 min under contention) with `PATH=<venv-bin>:...`, a `zip` binary, and a GitHub `origin` URL was not repeated; 3523/3527 passed here and `probe/agy-g12` already logged `ALL 3527 ENTITY CHECKS PASSED` (`rc=0`) with `PATH=<venv-bin>:...`.
- Mutation proof (`fix-review.md` step 1) and `env_drift.py --all` (step 4): N/A — `code_changed_files=0` and zero production, test-logic, golden, or claim files changed.
- `tests/` runtime test suite and `prepr.sh`: not run for the same reason (`code_changed_files=0`).
- Live PyPI wheel metadata lookup for `PyYAML 6.0.5` (`tests/requirements-ci.txt:15`): offline; verified `pyyaml==6.0.5` is the actual pin at `tests/requirements-ci.txt:691`.
- Issue threads `#4384`, `#4393`, `#4394`, `#4395`, `#5758`, `#5759`, `#5760`, `#5765`, `#5783`, `#5784`, `#5790`: not fetched over network; verified against code, `probe/agy-g12/TABLE.tsv`, `origin/handoff/audit-r13-roster`, and `origin/handoff-wip/r13-*` branches.

## Readers, contract checks, and `TABLE.tsv` verification

- `VERSION`, `manifest.json`, `RELEASE_NOTES.md`: untouched (`git diff` empty).
- `dev/governance/roles/` drift on `origin/main` since merge-base: none.
- CODEOWNERS: diff edits comments/docstrings in 9 `@tvofi`-owned files (`tests/closure.py`, `tests/delivery_status.py`, `tests/env_drift.py`, `tests/lane_skip.py`, `tests/host_probe.py`, `tests/ci_ratchet.py`, `tests/nightly_status.py`, `tests/typing_ruler.py`, `tests/layout.py`).
- External text/AST readers checked (`tests/entities.py:1142,22490,28717,30964,49392`, `tests/comment_ratchet.py:312`, `tools/audit/enumerate.py:185`, `tools/pr/outside.py:166`): all unaffected; `doc_claims.py` (493/493) and `entities.py` (all non-env checks) passed.
- `__doc__` CLI help/usage readers: 4 files print edited docstrings at runtime via `print(__doc__)` or `argparse(description=__doc__)`: `tests/ci_ratchet.py:1716`, `tests/ha_floor.py:760`, `tests/nightly_ha.py:4026`, `tests/throwaway_git.py:441`. Zero test assertions or check strings changed.
- `TABLE.tsv` (146 rows: 66 `done`, 2 `done (comment only; code deferred)`, 4 `already true at the base`, 70 `later`, 2 `not found`, 2 `not reached`):
  - All 11 `later: branch:r13-*` branches exist on origin, have `merged_into_main=False`, and touch every file cited under them.
  - All 13 real roster groups cited under `later:` are open in `origin/handoff/audit-r13-roster:dev/programme/rosters/wave-r13-groups.json` (`merged` empty/`None`) and reference every cited file.
  - `already true at the base` (4 rows) and `not found` (2 rows: `tests/assistant.py`, `tests/hastub/homeassistant/components/ai_task.py`) confirmed at merge-base `463533c559bff0b71d7bbfaf04ce4f56f1624565`.
  - Every other changed sentence across the remaining 37 files was verified against HEAD code/data (including `card_rig.mjs` 4 importers, `ci_ratchet.py` local imports `archscore`/`gh_read`/`unread`, `coverage_budgets.json` 5 numeric keys, `coverage.py` default pragma regex `r'#\s*(pragma|PRAGMA)[:\s]?\s*(no|NO)\s*(cover|COVER)'`, `delivery_status.py:554,558` missing `check=True`, `edge.py:244-249`, `env_drift.py:250-253` 5 sets, `dhw_planner.py:1948-2032` `walk_from`, `ha_contract.py:879,3881` `UNMODELLED` and `nightly_ha.py:3708-3709` mount, `ha_floor.py:368` `emit("Y", ...)`, `binary_sensor.py` 4 `device_class` declarations, `hacs.json` `2025.6.0`, `hastub/.../entity.py` 5 members, `golden.py:1170` `schema_fingerprint`, `hastub/.../dt.py` UTC-aware default, `host_probe.py`/`probe_bridge.py`/`PROBE_STEP`, `lane_skip.py:193`, `layout.py:522-565`, `md_tables.mjs` `round9/` tracked, `nightly_ha.py:967` `{"data": payload}`, `nightly_status.py:202` `VERIFYING_EVENTS`, `open_meteo.py:50-60,340` and `drift.py:26`, `plan_view.py:179-194`, `plants.py:204-211` and `solve_state.py:20,22`, `profiles.py` peaks and ratios (`0.22`, `0.12`, `0.25`, `0.21`, `0.51`), `rolling.py:470-471`, `throwaway_git.py:96-99`, `typing_ruler.py:788`, `validate.py:166-170`, `heat_price.py:137-189` (`raw_heat_prices`, `space_heat_cops`), `coordinator.py:1588,2649` and `log_latch.py:72`).

## Notes

- Note: docs-accuracy: `tests/hastub/homeassistant/data_entry_flow.py:16` drops `2025.2.0` from `line 886`, making that line reference ambiguous against the `2025.6.0` floor cited in the same sentence. Carry: `R12-TEXT-comments-tests` (when fixing the blocking points) or `R13-TEXT-VERIFY`.
- Note: docs-accuracy: `tests/doc_claims.py:5864` states `no tests/ or production comment or docstring`, slightly broader than `comment_ratchet.in_scope` (`tests/*.{py,mjs,sh}`, `CARD`, and top-level `custom_components/heatpump_optimizer/*.py`, excluding subpackages). Carry: `R13-TEXT-VERIFY`.
- Note: docs-accuracy: `tests/deployment_shape.py:41-44` (marked `not reached` in `TABLE.tsv` as `#5783:D5-s8-25`) is genuinely stale — it claims three closures reach every production file, while `tests/closures.json` has four (`tests/arch_score_head.py`, `tests/class_ratchet.py`, `tests/deployment_shape.py`, `tests/entities.py`, all 181/181). Carry: `R13-TEXT-VERIFY`.
- Note: cache-invalidation: `tests/requirements-ci.txt:15` is factually accurate (`pyyaml==6.0.5` at line 691), but `.github/workflows/tests.yml:937` hashes `tests/requirements-ci.txt`, so the 1-character comment edit invalidates the coverage cache key on merge. dismissed: accurate comment update carried from `late-review-carries.md:33`; cache rebuilds once on merge.
- Note: table-bookkeeping: `TABLE.tsv` cites `later: R13-MIXED-summary` for `#5790:D5-s1-54` and `#5790:D5-s8-31`; `R13-MIXED-summary` does not exist in `wave-r13-groups.json` or `wave-r12-groups.json`. Carry: `R13-TEXT-VERIFY`.
- Note: cli-help-changed: 4 docstrings printed via `__doc__` changed (`tests/ci_ratchet.py:1716`, `tests/ha_floor.py:760`, `tests/nightly_ha.py:4026`, `tests/throwaway_git.py:441`). dismissed: CLI help text matches current code and no test or gate asserts the old help wording.
- Note: historical-line-count: `tests/worker_deadlines.py:5` retains `these 387 lines` while the file is now 1012 lines (historical extraction size). dismissed: unchanged count from base, refers to the original extraction.
- Note: env-false-alarm: `tests/entities.py` exited 1 here with 4/3527 failures (`_cov_trust` needing `python` on `PATH`, `#1471` `fetchWindow` needing a GitHub `origin` remote, `release.yml:200` needing `zip`). dismissed: all 4 are confirmed runner/clone artifacts unrelated to this comment-only diff; `probe/agy-g12` passed 3527/3527.
- Note: diff-overlap: `tests/features_dhw.py`, `tests/manual_plan.py`, and `tests/nightly_ha.py` also changed on `origin/main` since merge-base, and `git merge-tree --write-tree` merged cleanly (`6979db0031ec09e4ac32ec237616cd0db3b7fe14`). dismissed: clean three-way merge with zero conflicts.
- Note: codeowners: 9 edited files are owned by `@tvofi` in `.github/CODEOWNERS`. dismissed: expected for tests/ comment-only review; owner/bridge handles approval.

Docs: none: comment/docstring-only diff under tests/ (code_changed_files=0) | none | none
