Head: 1976bd64d4427ed6b8483d12e86453a3e23d2563 (fast-forward from 1893be665c991db67d69b8741257fc14fcbdeccb on handoff-wip/r13-plan-one-date-d).
Status: done (all named scripts exited 0 at this head; all 17 hand-planted faults red; null controls clean).
Delta: added `and merges(("M", "done", {"pr": 7})) == (1.6, 1)` and `edge_sha` at `2026-01-08T00:00:00Z` (`merges(("M", "done", {"commit": edge_sha})) == (0.0, 0)`) in `tools/plan/replan.py`.
- `python3 tools/plan/replan.py --self-test` -> rc 0 (`model self-test: 0 failed`; `self-test: 0 failed`; 123 mutations ok) [`logs/replan_selftest.log`, `logs/replan_selftest.rc`]
- `python3 tools/audit/seat/plan_page.py --self-test` -> rc 0 (`plan_page self-test: 183 checks, 0 failed`) [`logs/plan_page_selftest.log`, `logs/plan_page_selftest.rc`]
- `python3 tools/audit/seat/plan_audit.py --self-test` -> rc 0 (`plan_audit self-test: 124 checks, 0 failed`) [`logs/plan_audit_selftest.log`, `logs/plan_audit_selftest.rc`]
- `python3 tools/audit/seat/sweep_gantt.py --self-test` -> rc 0 (`sweep_gantt self-test: 28 checks, 0 failed`) [`logs/sweep_gantt_selftest.log`, `logs/sweep_gantt_selftest.rc`]
- `python3 tests/structure.py` -> rc 0 (`STRUCTURE RATCHET PASSED`) [`logs/structure.log`, `logs/structure.rc`]
- `env -u PYTHONDONTWRITEBYTECODE PYTHONPATH=tests/hastub python3 tests/entities.py` -> rc 0 (`ALL 3533 ENTITY CHECKS PASSED`) [`logs/entities.log`, `logs/entities.rc`]
- `python3 tests/doc_claims.py` -> rc 0 (`ALL 493 checks PASSED`) [`logs/doc_claims.log`, `logs/doc_claims.rc`]
- Null control: `REPLAN_MUTATION_CHILD=1 python3 tools/plan/replan.py --self-test` -> rc 0 (`self-test: 0 failed`) [`logs/faults/00_replan_null.log`, `logs/faults/00_replan_null.rc`]
- Faults 01-17 (one fault at a time): 16 exited rc 1 with FAIL assertions; `09_closing-done-pr-merged` exited rc 2 (`refused: the merge of #7 was not found on origin/main`) [`logs/faults/summary.txt`, `logs/faults/01_*.log`..`17_*.log`]
- `python3 dev/audit/harnesses/r10_plan_page_mutants.py closing-issue-day closing-next-day` -> rc 0 (`RESULT survived=0`, both `verdict=killed`) [`logs/faults/18_r10_page_mutants_new.log`, `logs/faults/18_r10_page_mutants_new.rc`]
- Note: page mutant `phases-cut-since` aborts its driver (`rc 2`, anchor occurs 0 times in `tools/audit/seat/plan_phases.py`) [`logs/faults/19_phases_cut_since.log`, `logs/faults/19_phases_cut_since.rc`]
