Fix review: merge 1976bd64d4427ed6b8483d12e86453a3e23d2563

Fresh adversarial review **R2** of `R13-PLAN-one-date` (`refs/heads/handoff-wip/r13-plan-one-date-d` at `1976bd64d4427ed6b8483d12e86453a3e23d2563`, merge-base `4a56951fdb79024aee6ab0f2222a0be2eccc716f`, clean `merge-tree` with `origin/main` `307d9a2dff98b8aba4b1923a1c78984931011e71` -> `d8f3c5c5ab2709f4680addac0c65e456764422e1`, rc `0`). Reviewed from a detached worktree at the full SHA. Diff touches 7 non-product files (`dev/audit/harnesses/r10_plan_page_mutants.py`, `tools/audit/seat/instruments/plan_page.py.md`, `tools/audit/seat/plan_audit.py`, `tools/audit/seat/plan_page.py`, `tools/audit/seat/sweep_gantt.py`, `tools/plan/durations.json`, `tools/plan/replan.py`); `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, and both golden claim files are untouched. Head re-read via `ls-remote` before publishing: unchanged (`1976bd64d4427ed6b8483d12e86453a3e23d2563`).

Every prior blocking point and requested check is closed by executed evidence at `1976bd64d4427ed6b8483d12e86453a3e23d2563`, including the delta `1893be665c9..1976bd64d44` (`merges(("M", "done", {"pr": 7})) == (1.6, 1)` and `edge_sha` at exact closing minute `2026-01-08T00:00:00Z` -> `(0.0, 0)`).

## What was run (command, exit code, count line)

At head `1976bd64d4427ed6b8483d12e86453a3e23d2563`:
- `python3 tools/plan/replan.py --self-test` -> rc `0`, `self-test: 0 failed` (123 mutations ok) [`logs/head_replan_selftest.log`]
- `python3 tools/audit/seat/plan_page.py --self-test` -> rc `0`, `plan_page self-test: 183 checks, 0 failed` [`logs/head_plan_page_selftest.log`]
- `python3 tools/audit/seat/plan_audit.py --self-test` -> rc `0`, `plan_audit self-test: 124 checks, 0 failed` [`logs/head_plan_audit_selftest.log`]
- `python3 tools/audit/seat/sweep_gantt.py --self-test` -> rc `0`, `sweep_gantt self-test: 28 checks, 0 failed` [`logs/head_sweep_gantt_selftest.log`]
- `python3 tests/structure.py` -> rc `0`, `STRUCTURE RATCHET PASSED` [`logs/head_structure.log`]
- `python3 tests/doc_claims.py` -> rc `0`, `ALL 493 checks PASSED` [`logs/head_doc_claims.log`]
- `env -u PYTHONDONTWRITEBYTECODE PYTHONPATH=tests/hastub python3 tests/entities.py` -> rc `1`, `1 of 3533 ENTITY CHECKS FAILED` [`logs/head_entities.log`] — lone failure is `tests.yml` `covtrust` calling plain `python`, absent on the test host. Standalone repro [`logs/head_covtrust_with_pyshim.log`]: rc `0`, `without_pyshim: (False, False, 0, 'bash: line 5: python: command not found')`, `with_pyshim: (True, True, 0, '')`.
- `python3 dev/audit/harnesses/r10_plan_page_mutants.py phases-discovered closing-second-tile closing-second-note closing-block-drawn closing-approved-tile closing-parts closing-unread-why closing-unread-stamp closing-unread-line closing-names-capped closing-tile-error closing-tile-day closing-dark-post-bars closing-dark-post-finish closing-issue-day closing-next-day closing-list-after` -> rc `0`, `RESULT survived=0` (all 17 killed) [`logs/head_page_mutants_closing.log`]
- `python3 dev/audit/harnesses/r10_plan_page_mutants.py phases-cut-since` -> rc `2`, `anchor occurs 0 times in tools/audit/seat/plan_phases.py` [`logs/head_phases_cut_since.log`] (pre-existing, same at base)
- `python3 -I tools/audit/seat/loop_ledger.py --propose-cause 4a56951fdb79024aee6ab0f2222a0be2eccc716f 1976bd64d4427ed6b8483d12e86453a3e23d2563 --files tools/plan/replan.py,tools/audit/seat/plan_page.py,tools/audit/seat/plan_audit.py,tools/audit/seat/sweep_gantt.py,tools/plan/durations.json,dev/audit/harnesses/r10_plan_page_mutants.py` -> rc `0`, `{"cause": null, "candidates": ["#2517", "#2558", "#2833", "#3267", "#3428", "#3622", "#3676", "#3703", "#4172", "#4804", "#4954", "#4985"], "lines": 41, "why": "no one pull request holds most of the lines"}` [`logs/head_loop_ledger.log`]
- Reviewer's live-roster and edge-case probe (`adv_probe2.py`, reviewer-built, not a committed finder harness) -> rc `0` [`logs/head_adv_probe2.log`]:
  - Live `wave-r13-groups.json` at `origin/main` (`307d9a2dff9`), `--start 2027-01-04T00:00:00Z`, synthetic capacity: `replan live rc: 0`, `summary.closure = 2027-01-16T22:24:00Z`, `unread = []`, `check_plan = []`, `error = {early_days: 22, late_days: 27, ...}`, `page has id=closing: True`, `page has 'without pauses': False`, `closure _when before Swimlanes: False`.
  - Live `wave-r13-groups.json` without capacity file: `replan no-cap rc: 0`, `closure: None`, `unread: [{'input': 'accounts', 'why': 'no capacity file was given'}]`, `check_plan: []`.
  - Dark plan derived from live plan with `post_closure` group carrying `segments`: `dark_seg leaks: []`, `dark_seg leaks closure_without_pauses: False`.
  - Planted unmerged PR `#99999` on live r13 roster (`start=2027-01-04T00:00:00Z`): `stage=done` and `stage=rca-done` produce `unread=[{'input': 'pace', 'why': 'the merge of #99999 was not found on origin/main'}]`; `stage=carries-open` produces `unread=[]`.
  - `merged_weight` edge cases: exact start `[a]` -> `(1.6, 1)`; exact end `[z]` -> `(0, 0)`; short commit + larger PR -> `(2.5, 1)`; commit + unmerged PR on same `done` group -> `(1.6, 1)`; `done(commit=m7, pr=8) + carries-open(pr=8)` -> `(1.6, 1)`; string `pr='7'` -> raises `PlanError` naming `#7`; `size='XXL'` outside weights -> `(0.0, 0)`; whitespace commit -> raises `PlanError`.
- Stale-capacity CLI `print_waves` check on live r13 roster -> rc `0` [`logs/head_stale_cap_cli.log`].
- Null control: `REPLAN_MUTATION_CHILD=1 python3 tools/plan/replan.py --self-test` in the clean mutation worktree -> rc `0`, `self-test: 0 failed` [`logs/mut_null_replan.log`].

At merge-base `4a56951fdb79024aee6ab0f2222a0be2eccc716f`:
- `REPLAN_MUTATION_CHILD=1 python3 tools/plan/replan.py --self-test` -> rc `0`, `self-test: 0 failed` [`logs/base_replan_selftest.log`]
- `python3 tools/audit/seat/plan_page.py --self-test` -> rc `0`, `plan_page self-test: 174 checks, 0 failed` [`logs/base_plan_page_selftest.log`]
- `python3 tools/audit/seat/plan_audit.py --self-test` -> rc `0`, `plan_audit self-test: 122 checks, 0 failed` [`logs/base_plan_audit_selftest.log`]
- `python3 tools/audit/seat/sweep_gantt.py --self-test` -> rc `0`, `sweep_gantt self-test: 25 checks, 0 failed` [`logs/base_sweep_gantt_selftest.log`]
- `python3 dev/audit/harnesses/r10_plan_page_mutants.py phases-cut-since` -> rc `2`, `anchor occurs 0 times in tools/audit/seat/plan_phases.py` [`logs/base_phases_cut_since.log`]

## Mutation proof (31 single-fault runs in `logs/muts/`)

Re-executed delta and prior faults (16/16 red):
- `01_done_pr_merged` (`sorted(set(by_pr) & done_pr)` -> `sorted(done_pr)`): rc `2`, `refused: the merge of #7 was not found on origin/main`
- `02_merge_window_end` (`if a <= at < z:` -> `if a <= at <= z:`): rc `1`, `self-test: 1 failed`
- `03_error_input_replan` (`out["error"] = None`): rc `1`, `self-test: 2 failed`
- `04_error_input_page` (`out["error"] = None`): rc `1`, `plan_page self-test: 183 checks, 1 failed`
- `05_error_plan_replan` (`"error": None`): rc `1`, `self-test: 1 failed`
- `06_error_plan_page` (`"error": None`): rc `1`, `plan_page self-test: 183 checks, 1 failed`
- `07_rca_done` (`DONE_STAGES + (HELD_STAGE,)` -> `("done", HELD_STAGE)`): rc `1`, `self-test: 2 failed`
- `08_pr_merge_max` (`by_sha[sha] = max(...)` -> `by_sha[sha] = w`): rc `1`, `self-test: 1 failed`
- `09_done_pr_missing` (`if unmerged_done:` -> `if False:`): rc `1`, `self-test: 2 failed`
- `10_done_pr_stage_guard` (`res.get("stage") in roster_lib.DONE_STAGES` -> `== "done"`): rc `1`, `self-test: 1 failed`
- `11_proj_closure_a` (`_closure_of(a)` -> `a["summary"]["closure"]`): rc `1`, `plan_audit self-test: 124 checks, 1 failed`
- `12_proj_closure_b` (`_closure_of(b)` -> `b["summary"]["closure"]`): rc `1`, `plan_audit self-test: 124 checks, 1 failed`
- `13_cli_day` (drop `[:10]` on `day` in `print_waves`): rc `1`, `self-test: 1 failed`
- `14_cli_line` (`if z.get("at"):` -> `if False:` in `print_waves`): rc `1`, `self-test: 1 failed`
- `15_issue_day` (`cl.strftime("%d %b")` -> `_when(iso_(cl))`): rc `1`, `plan_page self-test: 183 checks, 1 failed`
- `16_next_day` (`_date(nr["starts_at"])` -> `_when(nr["starts_at"])`): rc `1`, `plan_page self-test: 183 checks, 1 failed`

New adversarial faults (10 killed, 5 survived — analysed under Notes):
- Killed (rc `1`): `22_new_by_sha_hit_min`, `23_new_error_always_r13`, `24_new_approved_absorbs`, `25_new_closing_plan_unread_next`, `29_new_sweep_dark_seed`, `30_new_sweep_dark_slip`, `31_new_page_error_when_dark`, `32_new_page_cap_when_dark`, `33_new_notes_open_guard`, `34_new_cli_unread_no_guard`.
- Survived (rc `0`): `20_new_window_start_excl`, `21_new_done_pr_mixed_key`, `26_new_allowance_reset_if`, `27_new_read_accounts_reset_if`, `28_new_allowance_unsorted_acc`.

## What was not run

- `prepr.sh`, the full CI scoped gate, and `tests/mutation_table.py`.
- Full `tests/entities.py` re-run under venv `python` on `PATH` (standalone `covtrust` check was executed instead; see above).
- Chromium screenshot inspection of rendered `PLAN.html` (HTML/SVG checks were run via `plan_page.py --self-test` and `r10_plan_page_mutants.py`).

## Notes

- Note: `tools/plan/replan.py:print_waves` still prints a second closing date (`without`) on its `capacity:` line even when `closing.unread` is non-empty (`logs/head_stale_cap_cli.log`: `summary: closure not known | ...` beside `capacity: closure not known with pauses, 2027-01-16 without | ...`), and `replan.py`'s self-test pins that format. `plan_page.py` suppresses it when `closing` is present. Carry: R13-PLAN-one-date
- Note: unpinned edge case `20_new_window_start_excl` (`if a <= at < z:` -> `if a < at < z:`, rc `0`): no fixture commit sits at exact window start `a` (live probe verified exact start returns `(1.6, 1)`). Carry: R13-PLAN-one-date
- Note: unpinned edge cases `26_new_allowance_reset_if` (`while a[0] <= t:` -> `if a[0] <= t:`, rc `0`), `27_new_read_accounts_reset_if` (`while reset <= start:` -> `if reset <= start:`, rc `0`), and `28_new_allowance_unsorted_acc` (`for a in sorted(acc):` -> `for a in acc:`, rc `0`): multi-week reset loops and spend order across differently-resetting accounts are not exercised by `replan.py --self-test`. Code is sound. Carry: R13-PLAN-one-date
- Note: `21_new_done_pr_mixed_key` (dropping `book is by_pr` from `done_pr.add(key)`, rc `0`): dismissed: equivalent under str commit SHAs vs int PR numbers (when `book is by_sha`, `key` is `res.get("commit")`, which never intersects int PR keys in `by_pr`).
- Note: from round 13, `roster_lib` turns an unproven `done` into `carries-open`, where an unmerged PR still counts 0 silently (`logs/head_adv_probe2.log`: `stage=done` and `stage=rca-done` refuse `#99999`; `stage=carries-open` returns `unread=[]`). Live `wave-r11/r12/r13-groups.json` on `origin/main` have zero `done`/`carries-open` PR-without-commit rows and zero string PRs. Carry: R13-PLAN-one-date
- Note: `dev/audit/harnesses/r10_plan_page_mutants.py phases-cut-since` aborts with rc `2` (anchor missing in `tools/audit/seat/plan_phases.py`); verified pre-existing at merge-base `4a56951fdb79024aee6ab0f2222a0be2eccc716f`. Carry: R13-PLAN-one-date
- Note: `tools/audit/seat/plan_page.py:hero` docstring still says "with and without pauses", and `plan_audit.py.md` / `sweep_gantt.py.md` do not yet describe the dark-plan behaviour; no user-facing doc sentence is false. Carry: R13-PLAN-one-date
- Note: builder figures match independent runs (`123` replan mutations, `183`/`124`/`28` self-test checks, `493` doc_claims, structure ratchet passed, `PLAN.json` on `origin/plan/r13` gives 15 to 60 late groups -> midpoint `37.5`); `durations.json` labels assumed inputs and the back-test source for `early_days: 22, late_days: 27`.
- Note: `loop_ledger.py --propose-cause` returned `cause: null` across 41 lines and 12 candidate PRs ("no one pull request holds most of the lines").

Docs: closing date as a day with measured error on hero tile and closing block; no second date on page when closing is present; no closing date while a proven done group has an unmerged PR on origin/main | closing date, projected programme close, without pauses, used up, closure_without_pauses, closing_inputs, closing_plan, closing.unread, replan.py, plan_page.py, plan_audit.py, sweep_gantt.py | none false in README.md, docs/, strings.json, services.yaml, blueprints/, plan_page.py.md, plan_audit.py.md, or sweep_gantt.py.md
