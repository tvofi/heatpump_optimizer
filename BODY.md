Closes the review gaps on `R13-PLAN-one-date` without altering product files:
- End-to-end check from `durations.json` through `replan.closing_inputs` and `replan.closing_plan` to `closing.error` and the rendered tile (`tools/plan/replan.py`, `tools/audit/seat/plan_page.py`).
- `rca-done` fixture commit dated inside the Jan 1–8 window (`2026-01-06T00:00:00Z`), proving it counts toward merged weight (`(5.1, 3)`).
- Refusal by name when a `done` / `rca-done` group records a pull request with no merge on `origin/main` (`tools/plan/replan.py`), plus merged `done` PR acceptance (`merges(("M", "done", {"pr": 7})) == (1.6, 1)`) and exclusive window-end check (`edge_sha` at `2026-01-08T00:00:00Z` -> `(0.0, 0)`).
- Larger-weight preservation in `merged_weight`, day-not-minute labels on the issue chart, next-round tab, and CLI (`print_waves`), CLI closing-date line, and `projection_record` using `_closure_of` for A and B (`tools/audit/seat/plan_audit.py`, `dev/audit/harnesses/r10_plan_page_mutants.py`).

## Head

`1976bd64d4427ed6b8483d12e86453a3e23d2563`

## Mutation proof

Each fault was planted by hand one at a time in a clean checkout of `1976bd64d4427ed6b8483d12e86453a3e23d2563` (`logs/faults/`):
- `01_closing-error-input-replan` (`out["error"] = None` in `closing_inputs`): rc 1, `self-test: 2 failed`
- `02_closing-error-input-page` (`out["error"] = None` in `closing_inputs`): rc 1, `plan_page self-test: 183 checks, 1 failed`
- `03_closing-error-plan-replan` (`"error": None` in `closing_plan`): rc 1, `self-test: 1 failed`
- `04_closing-error-plan-page` (`"error": None` in `closing_plan`): rc 1, `plan_page self-test: 183 checks, 1 failed`
- `05_closing-rca-done` (`DONE_STAGES + (HELD_STAGE,)` -> `("done", HELD_STAGE)`): rc 1, `self-test: 2 failed`
- `06_closing-pr-merge-max` (`by_sha[sha] = max(...)` -> `by_sha[sha] = w`): rc 1, `self-test: 1 failed`
- `07_closing-done-pr-missing` (`if unmerged_done:` -> `if False:`): rc 1, `self-test: 2 failed`
- `08_closing-done-pr-stage-guard` (`res.get("stage") in roster_lib.DONE_STAGES` -> `== "done"`): rc 1, `self-test: 1 failed`
- `09_closing-done-pr-merged` (`sorted(set(by_pr) & done_pr)` -> `sorted(done_pr)`): rc 2, `refused: the merge of #7 was not found on origin/main`
- `10_closing-merge-window-end` (`if a <= at < z:` -> `if a <= at <= z:`): rc 1, `self-test: 1 failed`
- `11_closing-shallow-word` (dropped `: the clone is shallow`): rc 1, `self-test: 1 failed`
- `12_closing-cli-day` (dropped `[:10]` on `day` in `print_waves`): rc 1, `self-test: 1 failed`
- `13_closing-cli-line` (`if z.get("at"):` -> `if False:` in `print_waves`): rc 1, `self-test: 1 failed`
- `14_closing-issue-day` (`cl.strftime("%d %b")` -> `_when(iso_(cl))`): rc 1, `plan_page self-test: 183 checks, 1 failed`
- `15_closing-next-day` (`_date(nr["starts_at"])` -> `_when(nr["starts_at"])`): rc 1, `plan_page self-test: 183 checks, 1 failed`
- `16_projection-record-closure-of-a` (`_closure_of(a)` -> `a["summary"]["closure"]`): rc 1, `plan_audit self-test: 124 checks, 1 failed`
- `17_projection-record-closure-of-b` (`_closure_of(b)` -> `b["summary"]["closure"]`): rc 1, `plan_audit self-test: 124 checks, 1 failed`
- `18_r10_page_mutants_new` (`dev/audit/harnesses/r10_plan_page_mutants.py closing-issue-day closing-next-day`): rc 0, both `verdict=killed`, `RESULT survived=0`
- `19_phases_cut_since`: `dev/audit/harnesses/r10_plan_page_mutants.py phases-cut-since` aborts with rc 2 (`anchor occurs 0 times in tools/audit/seat/plan_phases.py`).

## Null control

- `REPLAN_MUTATION_CHILD=1 python3 tools/plan/replan.py --self-test` unmutated: rc 0 (`model self-test: 0 failed`, `self-test: 0 failed`, `logs/faults/00_replan_null.log`).
- Unmutated suites at `1976bd64d4427ed6b8483d12e86453a3e23d2563`:
  - `python3 tools/plan/replan.py --self-test`: rc 0 (`self-test: 0 failed`; 123 mutations ok)
  - `python3 tools/audit/seat/plan_page.py --self-test`: rc 0 (`plan_page self-test: 183 checks, 0 failed`)
  - `python3 tools/audit/seat/plan_audit.py --self-test`: rc 0 (`plan_audit self-test: 124 checks, 0 failed`)
  - `python3 tools/audit/seat/sweep_gantt.py --self-test`: rc 0 (`sweep_gantt self-test: 28 checks, 0 failed`)
  - `python3 tests/structure.py`: rc 0 (`STRUCTURE RATCHET PASSED`)
  - `env -u PYTHONDONTWRITEBYTECODE PYTHONPATH=tests/hastub python3 tests/entities.py`: rc 0 (`ALL 3533 ENTITY CHECKS PASSED`)
  - `python3 tests/doc_claims.py`: rc 0 (`ALL 493 checks PASSED`)

## Figures

none

## Red checks

- `19_phases_cut_since` (`r10_plan_page_mutants.py phases-cut-since`): rc 2 pre-existing anchor drift in `tools/audit/seat/plan_phases.py` (out of scope for this test repair; carried under `R13-PLAN-one-date`).

## Forward-carry

- `dev/audit/harnesses/r10_plan_page_mutants.py`: `phases-cut-since` anchor text no longer exists in `tools/audit/seat/plan_phases.py`. Carry: `R13-PLAN-one-date`
- `tools/plan/replan.py`: from round 13 the roster reader turns a `done` without a proven carry into `carries-open`, so the unmerged-PR refusal reaches only proven `done` groups and round 12's roster. Carry: `R13-PLAN-one-date`

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: none
